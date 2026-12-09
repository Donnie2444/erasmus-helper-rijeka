"""Streamlit interface for the source-grounded Erasmus Helper."""
import csv
import json
import os
import uuid
from datetime import datetime

import streamlit as st

from retriever import HERE, Retriever, load_kb

st.set_page_config(
    page_title="Erasmus Helper | Rijeka",
    page_icon="🎓",
    layout="centered",
)


@st.cache_resource
def get_retriever():
    sources, entries = load_kb()
    return sources, entries, Retriever(entries)


@st.cache_data
def get_thresholds():
    """Use thresholds selected by evaluate.py when its results are available."""
    path = os.path.join(HERE, "results.json")
    defaults = {"bm25": 7.05, "tfidf": 0.19, "chars": 0.24}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        return {method: data[method]["threshold"] for method in defaults if method in data}
    return defaults


def source_markdown(entry, sources):
    source_ids = [source_id for source_id in entry.get("sources", []) if source_id in sources]
    links = [
        f"[{sources[source_id]['name']}]({sources[source_id]['url']})"
        for source_id in source_ids
    ]
    if links:
        st.markdown("**Official source:** " + " · ".join(links))
        checked_dates = sorted({
            sources[source_id]["checked_on"]
            for source_id in source_ids
            if sources[source_id].get("checked_on")
        })
        if checked_dates:
            st.caption("Source pages checked: " + ", ".join(checked_dates))


def show_entry(entry, sources):
    st.markdown(f"#### {entry['title']}")
    st.write(entry["text"])
    if entry.get("caution"):
        st.warning(entry["caution"], icon="⚠️")
    source_markdown(entry, sources)


LOG_PATH = os.path.join(HERE, "feedback_log.csv")
LOG_FIELDS = ["time", "session", "turn", "event", "method", "question", "decision",
              "passage_id", "passage_title", "score", "unknown_words", "feedback"]


def log_event(**row):
    """Append one line to feedback_log.csv (used for the user test)."""
    new_file = not os.path.exists(LOG_PATH)
    row = {field: row.get(field, "") for field in LOG_FIELDS}
    row["time"] = datetime.now().isoformat(timespec="seconds")
    row["session"] = st.session_state.setdefault("session_id", uuid.uuid4().hex[:8])
    try:
        with open(LOG_PATH, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=LOG_FIELDS)
            if new_file:
                writer.writeheader()
            writer.writerow(row)
    except OSError:
        pass  # logging must never stop the chatbot


sources, entries, retriever = get_retriever()
thresholds = get_thresholds()

if "history" not in st.session_state:
    st.session_state.history = []

if "display_name" not in st.session_state:
    st.caption("ERASMUS HELPER · RIJEKA")
    with st.container(border=True):
        st.markdown("##### YOUR UNIVERSITY OF RIJEKA GUIDE")
        st.title("A little help settling in.")
        st.write(
            "Get clear, source-linked answers about your exchange, from finding a dorm "
            "to registering your residence."
        )
        with st.form("welcome_form"):
            entered_name = st.text_input(
                "What should I call you?",
                placeholder="Your first name or nickname",
                max_chars=40,
            )
            st.caption("Optional. Your name is used only to personalize this chat session.")
            start_chat = st.form_submit_button(
                "Start chatting",
                type="primary",
                use_container_width=True,
            )
    st.caption("Answers use university, student-centre, city and transport sources. No account or API key needed.")
    if start_chat:
        st.session_state.display_name = entered_name.strip() or "there"
        st.rerun()
    st.stop()

display_name = st.session_state.display_name

with st.sidebar:
    st.markdown("## 🎓 Erasmus Helper")
    st.caption("Your source-linked guide to student life in Rijeka.")
    with st.expander("Search settings"):
        method = st.radio(
            "Retrieval method",
            ["bm25", "tfidf", "chars"],
            format_func=lambda value: {"bm25": "BM25", "tfidf": "TF-IDF", "chars": "Character n-grams"}[value],
            help="Choose how the chatbot ranks official information.",
        )
        show_more = st.checkbox("Show other relevant passages", value=True)
    st.divider()
    st.caption("Answers use official university, student-centre, city and transport sources. Check linked pages for current details.")
    if st.session_state.history and st.button("Clear conversation", use_container_width=True):
        st.session_state.history = []
        st.rerun()
    if st.query_params.get("admin") == "1" and os.path.exists(LOG_PATH):
        with open(LOG_PATH, "rb") as file:
            st.download_button("Download test log", file.read(), file_name="feedback_log.csv",
                               mime="text/csv", use_container_width=True)
    if st.button("Change name", use_container_width=True):
        st.session_state.history = []
        st.session_state.pop("display_name", None)
        st.rerun()

st.caption("ERASMUS HELPER · RIJEKA")
if st.session_state.history:
    st.title("Your conversation")
else:
    st.title(f"Hi, {display_name}.")
    st.write("What would you like to know about studying and living in Rijeka?")

# The answers are shown here, above the sample questions, so that a student who
# clicks a sample question sees the answer at once without scrolling down.
answer_area = st.container()

quick_questions = [
    (
        "🍲 Affordable food",
        "Student meals, canteens and local options.",
        "Where can I find affordable meals in Rijeka?",
        "Find affordable meals",
    ),
    (
        "🌆 Explore the city",
        "Places to visit, beaches and day trips.",
        "What sights can I see in Rijeka city centre?",
        "Explore Rijeka",
    ),
    (
        "🎉 Student activities",
        "Events, trips and ways to meet people.",
        "How can I join student activities and meet people?",
        "Find student activities",
    ),
]

if not st.session_state.history:
    st.markdown("#### A few places to start")
    cards = st.columns(3, border=True)
    for index, (column, card) in enumerate(zip(cards, quick_questions)):
        title, description, prompt, button_label = card
        with column:
            st.markdown(f"#### {title}")
            st.caption(description)
            if st.button(button_label, key=f"quick_question_{index}", use_container_width=True):
                st.session_state["suggested_query"] = prompt

question_groups = {
    "First steps: Rijeka basics": [
        "Where is Rijeka?",
        "What is the weather like in Rijeka?",
        "Do people speak English?",
        "Is Rijeka safe?",
    ],
    "University and courses": [
        "When does the winter semester start?",
        "How do I choose my courses?",
        "Who should sign my Learning Agreement?",
        "Where can I find the academic calendar?",
    ],
    "Accommodation": [
        "When can I apply for a student dormitory?",
        "When will I hear back about my dorm application?",
        "How much is rent for a private room?",
        "Is there a waiting list if I don't get a dorm room?",
    ],
    "Residence and practical documents": [
        "Do I need a visa to study in Croatia?",
        "When do I need to register my address?",
        "What documents do I need for my residence permit?",
        "Where do I get an OIB number?",
    ],
    "Getting around and daily life": [
        "How do I get a student bus pass?",
        "How do I travel from Zagreb Airport to Rijeka?",
        "Is tap water safe to drink?",
        "Are pharmacies open on Sundays?",
    ],
    "Health and student life": [
        "Can I use my European Health Insurance Card in Croatia?",
        "Who can help me find private accommodation?",
        "What can the ESN Rijeka or my Erasmus buddy help me with?",
        "Where can I find student activities and trips?",
        "How can I find events happening this week?",
    ],
    "Food and affordable meals": [
        "Where can I find affordable meals in Rijeka?",
        "Where can I see today's student canteen menu?",
        "Which student restaurants and canteens are there?",
        "Where can I find local or vegan food?",
    ],
    "Places to visit and day trips": [
        "Which museums and sights can I visit in Rijeka?",
        "Which beaches can I visit in Rijeka?",
        "What nearby towns are good for a day trip?",
        "Where can I go walking or cycling?",
    ],
}

with st.expander("Browse all 33 sample questions"):
    for group_index, (group_name, questions) in enumerate(question_groups.items()):
        st.markdown(f"**{group_name}**")
        left, right = st.columns(2)
        for question_index, question in enumerate(questions):
            column = left if question_index % 2 == 0 else right
            button_key = f"sample_{group_index}_{question_index}"
            if column.button(question, key=button_key, use_container_width=True):
                st.session_state["suggested_query"] = question

query = st.chat_input("Ask anything about studying and living in Rijeka")
if st.session_state.get("suggested_query"):
    query = st.session_state.pop("suggested_query")

entries_by_id = {entry["id"]: entry for entry in entries}

# A click on one of the suggested topics under a "not sure" answer shows that passage.
picked_id = st.session_state.pop("picked_suggestion", None)
if picked_id in entries_by_id and not (query and query.strip()):
    picked = entries_by_id[picked_id]
    turn = len(st.session_state.history) // 2 + 1
    st.session_state.history.append({"role": "user", "content": f"Show me: {picked['title']}"})
    st.session_state.history.append({"role": "assistant", "turn": turn, "entry": picked,
                                     "unknown": [], "alternatives": []})
    log_event(turn=turn, event="suggestion", method=method, question=f"Show me: {picked['title']}",
              decision="suggestion", passage_id=picked["id"], passage_title=picked["title"])

new_answer = bool(query and query.strip()) or picked_id in entries_by_id
if query and query.strip():
    query = query.strip()
    decision, results, unknown = retriever.decide(query, method, thresholds[method], k=3)
    best, score = results[0]
    turn = len(st.session_state.history) // 2 + 1
    st.session_state.history.append({"role": "user", "content": query})

    if decision == "refuse":
        st.session_state.history.append({
            "role": "assistant",
            "turn": turn,
            "content": (
                "**Sorry, I don't have a reliable answer to this question,** so I won't guess. "
                "My guide only covers studying and living in Rijeka."
            ),
            "entry": None,
            "alternatives": [],
            "suggestions": [entry["id"] for entry, _score in results[:3]],
        })
    else:
        st.session_state.history.append({
            "role": "assistant",
            "turn": turn,
            "entry": best,
            "unknown": unknown,
            "alternatives": results[1:],
            "suggestions": [entry["id"] for entry, _score in results[1:3]] if unknown else [],
        })
    log_event(turn=turn, event="question", method=method, question=query, decision=decision,
              passage_id=best["id"], passage_title=best["title"], score="rule" if score != score else f"{score:.3f}",
              unknown_words=" ".join(unknown))

def render_message(index, message):
    with st.chat_message(message["role"], avatar="🎓" if message["role"] == "assistant" else None):
        if message["role"] == "user":
            st.write(message["content"])
            return
        if message.get("entry"):
            if message.get("unknown"):
                words = ", ".join(f"\"{word}\"" for word in message["unknown"])
                st.warning(
                    f"**This may not answer your question.** My guide has nothing about {words}. "
                    f"Here is the closest passage I found:",
                    icon="🤔",
                )
            show_entry(message["entry"], sources)
            if show_more and message.get("alternatives"):
                with st.expander("Explore other relevant passages"):
                    for alternative, _score in message["alternatives"]:
                        with st.container(border=True):
                            show_entry(alternative, sources)
        else:
            st.info(message["content"], icon="🙁")
        if message.get("suggestions"):
            st.markdown("**Did you mean one of these topics?**" if not message.get("entry")
                        else "**Other topics that might help:**")
            columns = st.columns(len(message["suggestions"]))
            for number, (column, entry_id) in enumerate(zip(columns, message["suggestions"])):
                if entry_id in entries_by_id and column.button(
                        entries_by_id[entry_id]["title"], key=f"suggest_{index}_{number}",
                        use_container_width=True):
                    st.session_state["picked_suggestion"] = entry_id
                    st.rerun()
            if not message.get("entry"):
                st.caption("You can also ask with other words, or e-mail the International "
                           "Mobility Office at international@uniri.hr.")
        if "feedback" in message:
            st.caption("Thanks for your feedback!")
        else:
            left, right, _ = st.columns([1, 1, 6])
            if left.button("👍", key=f"up_{index}", help="This answered my question"):
                message["feedback"] = "helpful"
            if right.button("👎", key=f"down_{index}", help="This did not answer my question"):
                message["feedback"] = "not helpful"
            if "feedback" in message:
                log_event(turn=message.get("turn", ""), event="feedback", method=method,
                          question=st.session_state.history[index - 1]["content"],
                          feedback=message["feedback"])
                st.rerun()


history = st.session_state.history
if history:
    with answer_area:
        # The newest question and answer come first; older ones are folded away.
        st.markdown('<div id="latest-answer" style="scroll-margin-top: 80px"></div>', unsafe_allow_html=True)
        st.markdown("#### Latest answer")
        last_user = max(i for i, m in enumerate(history) if m["role"] == "user")
        for index in range(last_user, len(history)):
            render_message(index, history[index])
        if last_user > 0:
            with st.expander(f"Earlier questions ({last_user // 2})"):
                for index in range(last_user):
                    render_message(index, history[index])
        st.divider()

if new_answer:
    # Scroll the page back to the latest answer (plain JavaScript, no extra package).
    # The turn number makes the script different each time, so the browser runs it again.
    script = (f"<script>/* turn {len(history)} */"
              "const go = () => { for (const doc of [document, window.parent.document]) {"
              "  const target = doc && doc.getElementById('latest-answer');"
              "  if (target) { target.scrollIntoView({block: 'start'}); return; } } };"
              "[100, 400, 900, 1500].forEach(ms => setTimeout(go, ms));</script>")
    # A new iframe is loaded for every new answer, so the script runs each time.
    if hasattr(st, "iframe"):
        st.iframe(script, height=1)  # newer Streamlit versions
    else:
        import streamlit.components.v1 as components  # older Streamlit versions
        components.html(script, height=0)
