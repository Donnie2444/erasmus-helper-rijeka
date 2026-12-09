"""Streamlit interface for the source-grounded Erasmus Helper."""
import csv
import html
import json
import os
import uuid
from datetime import datetime

import streamlit as st

from retriever import HERE, Retriever, load_kb
from smalltalk import small_talk_reply, strip_greeting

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


ACCENT = "#E8590C"

STYLE = """
<style>
.block-container {padding-top: 2.2rem; max-width: 860px;}
.eh-hero {background: linear-gradient(135deg, #FFF4EC 0%, #FFFFFF 60%, #EEF4FF 100%);
  border: 1px solid #F3D9C6; border-radius: 18px; padding: 1.6rem 1.8rem 1.3rem; margin-bottom: 1.1rem;}
.eh-kicker {color: #E8590C; font-weight: 700; letter-spacing: .08em; font-size: .78rem; text-transform: uppercase;}
.eh-hero h1 {font-size: 2.1rem; line-height: 1.15; margin: .35rem 0 .5rem; padding: 0;}
.eh-hero p {color: #4A4F57; font-size: 1.02rem; margin: 0 0 .9rem;}
.eh-chips {display: flex; flex-wrap: wrap; gap: .45rem;}
.eh-chip {background: #FFFFFF; border: 1px solid #E6E8EC; border-radius: 999px; padding: .25rem .7rem;
  font-size: .82rem; color: #3A3F47; white-space: nowrap;}
.eh-section {font-weight: 700; font-size: 1.05rem; margin: .6rem 0 .4rem;}
.eh-tile {font-size: 1.6rem; line-height: 1;}
.eh-tile-title {font-weight: 700; margin: .35rem 0 .15rem;}
.eh-tile-text {color: #6B7079; font-size: .86rem; min-height: 2.6em;}
.eh-card {border: 1px solid #E6E8EC; border-left: 5px solid #2F9E44; border-radius: 12px;
  padding: .9rem 1.1rem .8rem; background: #FFFFFF; margin: .2rem 0 .5rem;}
.eh-card.warn {border-left-color: #F08C00;}
.eh-card.alt {border-left-color: #ADB5BD;}
.eh-card h4 {margin: .35rem 0 .35rem; padding: 0; font-size: 1.15rem;}
.eh-card p {margin: 0 0 .55rem; color: #2B2F36; line-height: 1.55;}
.eh-badges {display: flex; flex-wrap: wrap; gap: .4rem; align-items: center;}
.eh-badge {font-size: .74rem; font-weight: 600; border-radius: 999px; padding: .12rem .6rem;}
.eh-ok {background: #EBFBEE; color: #2B8A3E;}
.eh-maybe {background: #FFF4E6; color: #D9480F;}
.eh-topic {background: #F1F3F5; color: #495057; text-transform: capitalize;}
.eh-caution {background: #FFF9DB; border: 1px solid #FFE066; border-radius: 8px; padding: .5rem .7rem;
  font-size: .9rem; color: #5C4A00; margin: 0 0 .6rem;}
.eh-source {font-size: .88rem; color: #495057; border-top: 1px dashed #DEE2E6; padding-top: .5rem;}
.eh-source a {color: #1C7ED6; text-decoration: none; font-weight: 600;}
.eh-checked {color: #868E96; font-size: .8rem;}
.eh-notsure {border: 1px solid #D0EBFF; background: #F3F9FF; border-radius: 12px; padding: .85rem 1.1rem;
  color: #1C3D5A; margin-bottom: .5rem;}
.eh-hello {border: 1px solid #F3D9C6; background: #FFF8F2; border-radius: 12px; padding: .85rem 1.1rem;
  color: #3A3F47; margin-bottom: .3rem;}
.eh-footer {color: #868E96; font-size: .8rem; text-align: center; margin-top: 2rem;}
@media (max-width: 640px) {
  .block-container {padding-top: 1rem;}
  .eh-hero {padding: 1.1rem 1.1rem 1rem;}
  .eh-hero h1 {font-size: 1.6rem;}
}
</style>
"""


def put_html(markup):
    """Show trusted HTML built by this app (all knowledge-base text is escaped)."""
    st.markdown(markup, unsafe_allow_html=True)


def source_html(entry, sources):
    source_ids = [source_id for source_id in entry.get("sources", []) if source_id in sources]
    if not source_ids:
        return ""
    links = " · ".join(
        f'<a href="{html.escape(sources[s]["url"], quote=True)}" target="_blank">'
        f'{html.escape(sources[s]["name"])}</a>'
        for s in source_ids
    )
    checked = sorted({sources[s]["checked_on"] for s in source_ids if sources[s].get("checked_on")})
    checked_html = (f' <span class="eh-checked">· page checked {html.escape(", ".join(checked))}</span>'
                    if checked else "")
    return f'<div class="eh-source">🔗 Official source: {links}{checked_html}</div>'


def show_entry(entry, sources, kind="ok"):
    """Show one passage as a card. kind: ok (answer), warn (may not fit) or alt (other passage)."""
    badge = {
        "ok": '<span class="eh-badge eh-ok">✓ Answer from an official source</span>',
        "warn": '<span class="eh-badge eh-maybe">Closest passage, may not fit</span>',
        "alt": "",
    }[kind]
    topic = f'<span class="eh-badge eh-topic">{html.escape(entry.get("topic", ""))}</span>'
    caution = (f'<div class="eh-caution">⚠️ {html.escape(entry["caution"])}</div>'
               if entry.get("caution") else "")
    css = {"ok": "eh-card", "warn": "eh-card warn", "alt": "eh-card alt"}[kind]
    put_html(
        f'<div class="{css}"><div class="eh-badges">{badge}{topic}</div>'
        f'<h4>{html.escape(entry["title"])}</h4><p>{html.escape(entry["text"])}</p>'
        f'{caution}{source_html(entry, sources)}</div>'
    )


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

put_html(STYLE)

if "display_name" not in st.session_state:
    put_html(
        '<div class="eh-hero"><div class="eh-kicker">University of Rijeka · Erasmus Helper</div>'
        '<h1>A little help settling in.</h1>'
        '<p>Clear, source-linked answers about your exchange, from finding a dorm '
        'to registering your address.</p>'
        '<div class="eh-chips"><span class="eh-chip">📚 108 passages from official sources</span>'
        '<span class="eh-chip">🔗 Every answer shows its source</span>'
        '<span class="eh-chip">🛡️ It says so when it is not sure</span></div></div>'
    )
    with st.form("welcome_form", border=True):
        entered_name = st.text_input(
            "What should I call you?",
            placeholder="Your first name or nickname",
            max_chars=40,
        )
        st.caption("Optional. Your name is used only in this chat and is never saved.")
        start_chat = st.form_submit_button(
            "Start chatting",
            type="primary",
            use_container_width=True,
        )
    put_html('<div class="eh-footer">No account, no API key, no AI-generated text: '
             'every answer is a passage from an official document.</div>')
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
    st.markdown("**How it works**")
    st.caption("1. You ask a question in your own words.  \n"
               "2. The chatbot finds the best matching passage from official documents.  \n"
               "3. It shows the passage with its source, or says honestly that it is not sure.")
    st.caption("Need a person? E-mail the International Mobility Office: international@uniri.hr")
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

if not st.session_state.history:
    put_html(
        f'<div class="eh-hero"><div class="eh-kicker">Erasmus Helper · Rijeka</div>'
        f'<h1>Hi, {html.escape(display_name)}! 👋</h1>'
        f'<p>Ask me anything about studying and living in Rijeka, or start with a topic below.</p>'
        f'<div class="eh-chips"><span class="eh-chip">🏛️ University</span>'
        f'<span class="eh-chip">🏠 Housing</span><span class="eh-chip">🪪 Documents</span>'
        f'<span class="eh-chip">🚌 Transport</span><span class="eh-chip">🍲 Food</span>'
        f'<span class="eh-chip">🌊 Free time</span></div></div>'
    )

# The answers are shown here, above the topics and sample questions, so that a student
# who clicks a topic or a sample question sees the answer at once without scrolling.
answer_area = st.container()

topic_tiles = [
    ("🏛️", "University", "Courses, calendar and the Learning Agreement.",
     "How do I choose my courses?"),
    ("🏠", "Housing", "Dorms, waiting lists and private rooms.",
     "When can I apply for a student dormitory?"),
    ("🪪", "Documents", "Residence permit, address registration, OIB.",
     "What documents do I need for my residence permit?"),
    ("🚌", "Getting around", "Bus passes, airport transfers and trains.",
     "How do I get a student bus pass?"),
    ("🍲", "Food", "Student canteens and affordable meals.",
     "Where can I find affordable meals in Rijeka?"),
    ("🌊", "Free time", "Sights, beaches, sport, culture and events.",
     "Which beaches can I visit in Rijeka?"),
]

put_html('<div class="eh-section">Popular topics</div>')
for row in (topic_tiles[:3], topic_tiles[3:]):
    columns = st.columns(3, border=True)
    for column, (icon, title, description, prompt) in zip(columns, row):
        with column:
            put_html(f'<div class="eh-tile">{icon}</div><div class="eh-tile-title">{title}</div>'
                     f'<div class="eh-tile-text">{description}</div>')
            if st.button(f"Ask about {title.lower()}", key=f"topic_{title}",
                         use_container_width=True):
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
    "Culture, sport and events": [
        "When is the Rijeka Carnival?",
        "What is the HNK Rijeka stadium called?",
        "How long is the hike to Vojak on Učka?",
        "Where can I see an opera in Rijeka?",
        "Where can I watch independent films?",
        "Who invented the torpedo?",
    ],
    "Markets, shopping and practical life": [
        "When is the City Market open?",
        "How can I get a student job through the Student Service?",
        "How do I get to the island of Cres by catamaran?",
        "When is the Advent market on Korzo open?",
    ],
    "Places to visit and day trips": [
        "Which museums and sights can I visit in Rijeka?",
        "Which beaches can I visit in Rijeka?",
        "What nearby towns are good for a day trip?",
        "Where can I go walking or cycling?",
    ],
}

with st.expander(f"Browse all {sum(len(q) for q in question_groups.values())} sample questions"):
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
chat_reply = small_talk_reply(query.strip(), display_name) if query and query.strip() else None
if chat_reply:
    # Greetings, thanks and "what can you do?" get a short friendly reply without a search.
    turn = len(st.session_state.history) // 2 + 1
    st.session_state.history.append({"role": "user", "content": query.strip()})
    st.session_state.history.append({"role": "assistant", "turn": turn, "smalltalk": chat_reply})
    log_event(turn=turn, event="question", method=method, question=query.strip(),
              decision="small talk")
elif query and query.strip():
    query = query.strip()
    # "Hi, where is ...?": the greeting is removed before the search.
    decision, results, unknown = retriever.decide(strip_greeting(query), method,
                                                  thresholds[method], k=3)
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
        if message.get("smalltalk"):
            put_html(f'<div class="eh-hello">{html.escape(message["smalltalk"])}</div>')
            return
        if message.get("entry"):
            if message.get("unknown"):
                words = ", ".join(f"\"{word}\"" for word in message["unknown"])
                st.warning(
                    f"**This may not answer your question.** My guide has nothing about {words}. "
                    f"Here is the closest passage I found:",
                    icon="🤔",
                )
            show_entry(message["entry"], sources, kind="warn" if message.get("unknown") else "ok")
            if show_more and message.get("alternatives"):
                with st.expander("Explore other relevant passages"):
                    for alternative, _score in message["alternatives"]:
                        show_entry(alternative, sources, kind="alt")
        else:
            put_html('<div class="eh-notsure">🙁 <b>Sorry, I don\'t have a reliable answer to this '
                     'question,</b> so I won\'t guess. My guide only covers studying and living '
                     'in Rijeka.</div>')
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

put_html('<div class="eh-footer">Erasmus Helper · a student project at FIDIT, University of Rijeka · '
         'Answers are passages from official documents; always check the linked source for '
         'deadlines and prices.</div>')
