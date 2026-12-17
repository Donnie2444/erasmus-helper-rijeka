<div align="center">

# 🎓 Erasmus Helper — Rijeka

**A source-linked chatbot that answers the practical questions of exchange students at the University of Rijeka, and says so honestly when it does not know.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-web%20app-FF4B4B?logo=streamlit&logoColor=white)
![Retrieval only](https://img.shields.io/badge/answers-retrieval%20only%2C%20no%20LLM-2E7D32)
![No API key](https://img.shields.io/badge/API%20key-not%20needed-555555)
![Knowledge base](https://img.shields.io/badge/knowledge%20base-108%20passages%20%C2%B7%2065%20sources-F08A24)
![Pilot test](https://img.shields.io/badge/pilot%20test-6%20students-8E44AD)
[![Live app](https://img.shields.io/badge/live%20app-open-E8590C?logo=streamlit&logoColor=white)](https://erasmus-rijeka-guide.streamlit.app)

## [🌐 Try it online — no installation](https://erasmus-rijeka-guide.streamlit.app)

<sub>Live at <a href="https://erasmus-rijeka-guide.streamlit.app">erasmus-rijeka-guide.streamlit.app</a> (Streamlit Community Cloud). If it has been asleep, the first load takes about 30 seconds.</sub>

### [▶ Watch the 2.5-minute demo video](video/Erasmus_Helper_demo.mp4) · [📄 Read the seminar paper (PDF)](video/Seminar_Paper_Erasmus_Helper_Rijeka.pdf) · [🚀 Run it yourself](#-quick-start-windows)

<br>

<table>
  <tr>
    <td align="center" width="25%"><h2>📚 108</h2>passages from<br><b>65 official sources</b></td>
    <td align="center" width="25%"><h2>🎯 30/30</h2>held-out questions with the<br><b>right passage in the top 3</b></td>
    <td align="center" width="25%"><h2>🆕 37/40</h2>new student-life questions<br><b>answered with the right passage first</b></td>
    <td align="center" width="25%"><h2>🤝 5.0/5</h2>trust from the<br><b>pilot test with 6 students</b></td>
  </tr>
</table>

<sub>Numbers for the final version with BM25. Details and the less good numbers are in <a href="#-how-it-was-tested">How it was tested</a>.</sub>

</div>

---

## Contents

- [Why I built this](#-why-i-built-this)
- [Try these questions](#-try-these-questions)
- [Demo video and screenshots](#-demo-video-and-screenshots)
- [How it works](#%EF%B8%8F-how-it-works)
- [The approach: why keyword search and not an AI model](#-the-approach-why-keyword-search-and-not-an-ai-model)
- [How I built it, step by step](#%EF%B8%8F-how-i-built-it-step-by-step)
- [How it was tested](#-how-it-was-tested)
- [Quick start (Windows)](#-quick-start-windows)
- [Project structure](#-project-structure)
- [Sources](#-sources)
- [Limitations](#%EF%B8%8F-limitations)
- [How this repository connects to my seminar paper](#-how-this-repository-connects-to-my-seminar-paper)

---

## 💡 Why I built this

When I arrived in Rijeka as an Erasmus student, I had many small but important questions. Where do I register my address? How do I get a student bus pass? What does the police need for the residence permit? Where can I eat cheaply?

The answers existed, but they were spread over long PDF documents and many websites, and sometimes two official documents even said different things. For me this is a **communication problem** as much as a technical one: the university has sent the information, but students do not find it at the moment they need it. In my seminar paper (Chapter 6) I look at the chatbot as a new **communication channel** between the university and its students: it does not replace the Mobility Office, it helps students find the official message and then points them to a person when it cannot help.

Erasmus Helper puts those answers in one place. It **never invents text**. It finds the best matching passage from official university, student-centre, city, tourist-board and transport sources, and it **always shows the link**, so every student can check the answer.

| | |
|---|---|
| 🎯 **Users** | Incoming exchange students in Rijeka, before arrival and in the first weeks |
| 📚 **Knowledge** | 108 short passages written by hand from 65 sources |
| 🔎 **Search** | BM25, TF-IDF and character n-grams, written in plain Python |
| 🛡️ **Safety** | Three possible responses: answer, warning or refusal |
| 💻 **Runs on** | [Online in any browser](https://erasmus-rijeka-guide.streamlit.app), or on any ordinary laptop (no internet needed after installation). No account, no API key |

---

## 💬 Try these questions

Copy one into the [live app](https://erasmus-rijeka-guide.streamlit.app) and see what happens:

| Question | What the chatbot does |
|---|---|
| *What is OIB and how do I get it?* | ✅ **Answer.** Where to apply and what to bring, from the university's Welcome Letter, with the source link. |
| *How do I get a student bus pass?* | ✅ **Answer.** What to bring and where to get the application (the Autotrolej office), with the source link. |
| *Where can I eat cheap student meals?* | ✅ **Answer.** The Student Centre restaurants and subsidised meals, with a link to today's menus. |
| *What is the weather like in Paris?* | 🤔 **Warning.** The guide knows nothing about "Paris", so it shows the closest passage (weather in Rijeka) and says it is not sure. |
| *What is the password for university wifi?* | 🙅 **Refusal.** It does not guess. It suggests three topics and gives the International Mobility Office e-mail. |

---

## 🎬 Demo video and screenshots

<div align="center">
<a href="video/Erasmus_Helper_demo.mp4"><img src="video/screenshots/02_home_topics.png" alt="Click to watch the demo video" width="760"></a>

**[▶ Watch the demo video](video/Erasmus_Helper_demo.mp4)** (2.5 minutes, MP4). It shows the welcome screen, the topic cards and sample questions, answers with their sources, a refusal with suggested topics and a warning for an unknown word.
</div>

All screenshots below are taken from the video and are in [`video/screenshots/`](video/screenshots/).

<table>
  <tr>
    <td width="50%"><img src="video/screenshots/01_welcome.png" alt="Welcome screen"><br><b>1. Welcome.</b> An optional first name; nothing else is asked and the name is not saved.</td>
    <td width="50%"><img src="video/screenshots/03_sample_questions.png" alt="Sample questions"><br><b>2. Not sure what to ask?</b> 43 sample questions in ten groups, one click each.</td>
  </tr>
  <tr>
    <td><img src="video/screenshots/05_answer_rent.png" alt="Answer about rent prices"><br><b>3. A clear answer.</b> The passage, its topic, a green "Answer from an official source" label and the link.</td>
    <td><img src="video/screenshots/06_answer_meals.png" alt="Answer about student meals"><br><b>4. More than one source.</b> When a passage combines sources, all of them are linked, with the date I checked the page.</td>
  </tr>
  <tr>
    <td><img src="video/screenshots/08_refusal_suggested_topics.png" alt="Refusal with suggested topics"><br><b>5. Says "I don't know".</b> "What is the password for university wifi?" is refused instead of guessed, with three topics to click and the International Mobility Office e-mail.</td>
    <td><img src="video/screenshots/09_warning_unknown_word.png" alt="Warning for an unknown word"><br><b>6. Careful when unsure.</b> "What is the weather like in Paris?" The guide knows nothing about "Paris", so the closest passage is shown with an orange warning.</td>
  </tr>
</table>

---

## ⚙️ How it works

### The big picture

```mermaid
flowchart TD
    subgraph prep ["Prepared once"]
        direction LR
        S["65 official sources<br/>university, student centre,<br/>city, tourist board, transport"] -->|"summarised by hand"| KB["kb.json<br/>108 passages<br/>title, text, keywords,<br/>source, caution note"]
        KB --> TP["Text preparation<br/>lower case, no accents,<br/>stop words, light stemming"]
        TP --> IDX["Three indexes<br/>BM25 · TF-IDF ·<br/>character n-grams"]
    end
    subgraph live ["For every question"]
        direction LR
        Q["🧑‍🎓 Student question<br/>web app or terminal"] --> ST["Small talk rules<br/>+ same text preparation"]
        ST --> R["Rank all passages,<br/>check best score<br/>and unknown words"]
    end
    IDX --> R
    R --> A["✅ Answer<br/>passage + source link<br/>+ caution note"]
    R --> W["🤔 Warning<br/>closest passage<br/>+ 2 other topics"]
    R --> X["🙅 Refusal<br/>3 suggested topics<br/>+ Mobility Office"]
```

### From a question to a reply

This is exactly what `retriever.py` (the `decide` function) and `app.py` do with every message:

```mermaid
flowchart TD
    Q(["Student sends a question"]) --> SM{"Small talk only?<br/>hi · thanks · bye · what can you do"}
    SM -->|yes| SR["👋 Short friendly reply"]
    SM -->|no| CITY{"Only names the city,<br/>or asks how to get there<br/>or what it costs?"}
    CITY -->|yes| FIX["📍 Fixed passage:<br/>city overview, travel<br/>or living costs"]
    CITY -->|no| SCORE["Prepare the text, score all<br/>passages, take the best one"]
    SCORE --> T{"Best score ≥ threshold?"}
    T -->|yes| U{"Words that are not<br/>in the knowledge base?"}
    U -->|yes| WARN["🤔 Warning + closest passage<br/>+ 2 other topics"]
    U -->|no| ANS["✅ Answer: passage, source link,<br/>caution note if any"]
    T -->|no| FULL{"No unknown words, and every<br/>topic word in the best passage?"}
    FULL -->|yes| ANS
    FULL -->|no| REF["🙅 Refusal + 3 suggested topics<br/>+ International Mobility Office"]
```

**Why the "unknown words" check?** A question like *"What is the Wi-Fi password in the library?"* shares the words "Wi-Fi" and "library" with the guide, so the score can be high. But "password" appears nowhere in the knowledge base, so the passage is probably only about a related topic. The chatbot then warns instead of answering with confidence.

**Why caution notes?** While building the knowledge base I found places where official documents disagree (for example 24 or 48 hours for address registration, two different tax-office addresses, two different bus pass prices). Nine passages carry a yellow caution note that says so, instead of hiding the conflict.

---

## 🧠 The approach: why keyword search and not an AI model

The course material shows a Streamlit chatbot that searches web articles and, when it finds nothing, lets a large language model (Gemini) answer. I chose a different design on purpose:

| Question | My choice | Why |
|---|---|---|
| Generate text or show existing text? | **Show existing text (retrieval only)** | A language model can sound sure and still be wrong. For an Erasmus student, a wrong visa date is worse than no answer. |
| What if nothing matches? | **Refuse and point to a person** | An honest "I don't know" keeps trust; the pilot students trusted the answers *because* they showed a source. |
| Which search? | **BM25, TF-IDF and character n-grams, compared** | The vocabulary is small and specific (OIB, Learning Agreement, Autotrolej, X-card). A rare word like "OIB" should decide the result; a common word like "student" should count very little. |
| Which libraries? | **Plain Python only** | Windows Smart App Control blocked the usual machine-learning libraries on my laptop. I rewrote the formulas myself and checked that the results were identical. |
| Can I explain an answer? | **Yes, for every answer** | I can see which words matched and why, and explain it to a student or to the university. |

The three methods in one line each:

- **TF-IDF:** a word counts more when it is frequent in a passage and rare in the whole knowledge base.
- **BM25:** like TF-IDF, but repeated words saturate and long passages are normalised. This is the standard ranking function of search engines.
- **Character n-grams:** compares pieces of words, so "monthly" can still match "month".

You can switch between them in the sidebar of the web app (**Search settings**).

---

## 🛠️ How I built it, step by step

```mermaid
timeline
    title Erasmus Helper in five stages
    Stage 1 · First version : 49 passages from 4 University of Rijeka documents : TF-IDF vs BM25 on 44 + 8 questions
    Stage 2 · Bigger knowledge base : 74 passages with keyword lists : caution notes where sources disagree : rewrite in plain Python
    Stage 3 · Honest when unsure : warning for unknown words : third method, character n-grams : 👍/👎 feedback buttons : frozen held-out test
    Stage 4 · Fixes from real use : Where is Rijeka fix and short-question rule : pilot test with 6 students : clearer not-sure message and suggested topics : new design and small talk
    Stage 5 · More of student life : 108 passages from 65 sources : 40 + 12 new test questions
```

<p align="center"><img src="docs/figures/fig_build_stages.png" alt="The chatbot at different stages" width="760"><br><i>(a) an earlier start page · (b) an earlier answer with a caution note and the first refusal message · (c) the warning for an unknown word and the feedback buttons · (d) the final design</i></p>

---

## 🧪 How it was tested

I tested the chatbot in two ways: with my own question sets, and with real students.

```mermaid
flowchart LR
    D["Development set<br/>78 valid + 16 off-topic<br/><i>used to improve the system</i>"] --> H["Held-out set<br/>30 valid + 16 off-topic<br/><i>frozen, run once at the end</i>"]
    H --> B["Beginner questions<br/>15 valid + 6 off-topic<br/><i>before/after a fix</i>"]
    B --> P["Pilot test<br/>6 students + Google Form"]
    P --> E["Expansion test<br/>40 valid + 12 off-topic<br/><i>written before the new passages</i>"]
```

### 1. Held-out questions: the most honest numbers

30 valid and 16 off-topic questions, written and frozen before the final changes, never used for any decision (first run, before the knowledge base grew to 108 passages):

| Method | Correct passage first | Correct passage in top 3 | Off-topic questions answered with confidence |
|---|---|---|---|
| TF-IDF | 28/30 | 30/30 | 0/16 |
| **BM25** | **29/30** | **30/30** | **0/16** |
| Character n-grams | 28/30 | 30/30 | 0/16 |

No off-topic question got a confident answer. The price is that some valid questions were refused or got a warning: the system is careful on purpose.

### 2. Pilot test with six students

Six students (3 Erasmus, 2 local, 1 other international) tried the chatbot and filled in an [anonymous Google Form](https://docs.google.com/forms/d/e/1FAIpQLSdgFRZOhyJs2mDYsgUMjmmrLOcQr1sx7Xehui9F8FJEHXHVWg/viewform). All six gave consent for their answers to be used.

<p align="center"><img src="docs/figures/fig6_ratings.png" width="640" alt="Mean ratings from the pilot test"></p>

- **Trust: 5.0 / 5.** All six fully trusted the answers *because they showed an official source*.
- **Easy to use: 4.67 · Useful: 4.67 · Would use it: 4.33.**
- **The weakest point: the "not sure" message (3.5 / 5).** So I rewrote it, added clickable topic suggestions, and made short questions like "How do I get to Rijeka?" and "Is Rijeka expensive?" find the right passage. The held-out results did not change.

To be transparent: for the open questions the testers had a printed list of example answers, so those answers are not independent. Six students make this a small pilot, not a full usability study.

### 3. A bigger knowledge base (108 passages)

In the last stage I extended the guide from 75 to 108 passages (culture, sport, food, events, markets, student jobs and daily life; 41 more official or reputable sources, each with the date I checked it). Before the research I wrote and froze 40 new questions and 12 new off-topic questions. Thresholds and methods were not changed.

| Method | New questions: Top-1 | New: correct shown / off-topic answered | Held-out Top-1 (before → after) | Held-out off-topic answered (before → after) |
|---|---|---|---|---|
| TF-IDF | 37/40 | 36 / 1 of 12 | 28 → 26 | 0 → 0 |
| BM25 | 37/40 | 37 / 3 of 12 | 29 → 27 | 0 → 1 |
| Character n-grams | 37/40 | 36 / 0 of 12 | 28 → 27 | 0 → 1 |

The bigger guide answers far more student questions, but it is less strict. I kept it and report the drop honestly instead of tuning on the test questions. The 75-passage results are kept in `results_before_expansion/`.

**Tried the chatbot? Please leave feedback:** [anonymous feedback form](https://docs.google.com/forms/d/e/1FAIpQLSdgFRZOhyJs2mDYsgUMjmmrLOcQr1sx7Xehui9F8FJEHXHVWg/viewform)

<details>
<summary><b>Reproduce every number (evaluation commands)</b></summary>

```powershell
py evaluate.py --keep-thresholds        # development set, keeps the saved thresholds
py evaluate.py tests_heldout.json       # held-out set (46 questions)
py evaluate.py tests_beginner.json      # beginner questions (before/after only)
py evaluate.py tests_expansion.json     # questions for the 108-passage guide
py test_smalltalk.py                    # checks that no test question is caught by small talk
```

- The script reports Top-1, Top-3, MRR, the decisions (answer, warning, refuse) and failure examples.
- Running `py evaluate.py` **without** `--keep-thresholds` chooses the thresholds again and overwrites `results.json`, which the apps read. Use it only if you want new thresholds.
- `results-heldout-run1.json` is the first held-out run (74 passages); `results-paper-baseline.json` is the first version (49 passages, 44 + 8 questions).
- The keyword lists for the first 49 passages were added after the first evaluation, so the development results on those questions are optimistic. The held-out numbers are the fair ones.

</details>

---

## 🚀 Quick start (Windows)

> **Just want to try it?** Open the live version at **https://erasmus-rijeka-guide.streamlit.app**. The steps below are for running it on your own computer.

**Easiest way:**

1. Install [Python 3.10 or newer](https://www.python.org/downloads/) and tick **"Add python.exe to PATH"**.
2. Download this repository (green **Code** button → **Download ZIP**) and unzip it.
3. Double-click **`start_chatbot.bat`**. The chatbot opens in your browser.

**From PowerShell:**

```powershell
cd erasmus-helper-rijeka
py -m pip install -r requirements.txt
py -m streamlit run app.py      # web app in the browser
py chat.py                      # or: simple chat in the terminal (type quit to exit)
```

On macOS or Linux, use `python3` instead of `py`.

<details>
<summary><b>Running a user test with other students</b></summary>

1. The simplest way: send testers the live link, https://erasmus-rijeka-guide.streamlit.app. They need only a browser.
2. Or run it yourself with `py -m streamlit run app.py`. Streamlit prints a Local URL and a Network URL, and testers on the same Wi-Fi can open the Network URL on their phone or laptop. (If the university Wi-Fi blocks this, let them use your laptop.)
3. Each tester asks at least five questions in their own words and presses 👍 or 👎 after each answer.
4. On your own computer, questions, decisions and feedback are saved in `feedback_log.csv` (names are not saved). Delete the file before the test so it only contains the test.

On the live version (Streamlit Community Cloud) the log is temporary. Add `?admin=1` to the address to get a "Download test log" button in the sidebar, and download the log right after the test, because cloud files can be lost when the app sleeps.

</details>

---

## 📁 Project structure

```
erasmus-helper-rijeka/
├── app.py                  # Streamlit web app: cards, answers, feedback log
├── retriever.py            # text preparation, BM25 / TF-IDF / n-grams, decide()
├── smalltalk.py            # greetings, thanks, goodbyes, "what can you do?"
├── chat.py                 # the same logic as a terminal chat
├── evaluate.py             # runs the test sets, chooses thresholds, writes results
├── kb.json                 # knowledge base: 108 passages + 65 sources with links
├── tests*.json             # development, held-out, beginner and expansion questions
├── results*.json           # saved results and refusal thresholds
├── start_chatbot.bat       # one double-click to install and start (Windows)
├── docs/                   # seminar paper (Word) and all figures
└── video/                  # demo video, screenshots from it, paper as PDF
```

```mermaid
flowchart LR
    APP["app.py<br/>web page"] --> SMALL["smalltalk.py"]
    APP --> RET["retriever.py"]
    CHAT["chat.py<br/>terminal"] --> SMALL
    CHAT --> RET
    EVAL["evaluate.py"] --> RET
    RET --> KB[("kb.json")]
    EVAL --> RES[("results.json<br/>thresholds")]
    RES --> APP
    RES --> CHAT
    APP --> LOG[("feedback_log.csv")]
```

Because the knowledge base is a separate file, adding a new passage only means editing `kb.json`. No code has to change.

---

## 📚 Sources

All 65 sources are listed with their links in `kb.json` and in Appendix D of the seminar paper. The main groups:

- **University and student services:** [University of Rijeka](https://uniri.hr/) (Welcome Letter, Erasmus Key Data, International Student Guide, incoming Erasmus page) and [Student Centre Rijeka](https://scri.uniri.hr/)
- **Student meals and activities:** [SCRI dining](https://scri.uniri.hr/prehrana/), [daily menus](https://app.scri.hr/marende?page=1) and [student activities](https://scri.uniri.hr/slobodno-vrijeme/aktivnosti-za-sve/)
- **Places, food, beaches and culture:** [Visit Rijeka](https://visitrijeka.hr/en/) and the [City of Rijeka](https://www.rijeka.hr/en/)
- **Local transport:** [Autotrolej](https://www.autotrolej.hr/en/routes/)
- **Regional trips:** [HŽ Passenger Transport](https://hzpp.hr/en/timetable), [Arriva Croatia](https://www.arriva.com.hr/en-us/routes) and [Jadrolinija](https://www.jadrolinija.hr/en/homepage)

The summaries are my own and are **not approved by the university**. Menus, events, prices, opening hours and timetables change, so the chatbot always links to the provider's current page.

---

## ⚠️ Limitations

- BM25 and TF-IDF match **words, not meaning**, so unusual wording can lead to a weak result or a refusal.
- The bigger knowledge base (108 passages) is **less strict**: a few off-topic questions now get a confident answer, and each method lost one or two held-out questions.
- I wrote the knowledge base and all test questions myself, so the tests are **not independent** of me.
- The pilot test is **small** (six students), and the open answers were steered by a list of examples.
- The chatbot is **English only** and does not cover every faculty-specific question.
- Sources can become **outdated**: always check the linked page for current rules, prices and deadlines.

---

## 📖 How this repository connects to my seminar paper

The full paper is in [`video/Seminar_Paper_Erasmus_Helper_Rijeka.pdf`](video/Seminar_Paper_Erasmus_Helper_Rijeka.pdf) (Word version in [`docs/`](docs/Seminar_Paper_Erasmus_Helper_Rijeka.docx)). This table shows where each chapter can be found in the code and in this README.

| Paper chapter | In this repository |
|---|---|
| 1. Introduction | [Why I built this](#-why-i-built-this) |
| 2. Background and related work | [The approach](#-the-approach-why-keyword-search-and-not-an-ai-model) |
| 3. System design | [How it works](#%EF%B8%8F-how-it-works), [How I built it](#%EF%B8%8F-how-i-built-it-step-by-step), `retriever.py`, `app.py`, `kb.json` |
| 4. Evaluation method | `evaluate.py` and the `tests*.json` files |
| 5. Results | [How it was tested](#-how-it-was-tested) and the `results*.json` files |
| 6. The chatbot as a communication channel | [Why I built this](#-why-i-built-this), the refusal message that points to the Mobility Office |
| 7. Discussion and 8. Limitations | [Limitations](#%EF%B8%8F-limitations) |
| 9. Conclusion | The [live app](https://erasmus-rijeka-guide.streamlit.app) and the [demo video](video/Erasmus_Helper_demo.mp4) |
| Appendix A. How to run the chatbot | [Quick start](#-quick-start-windows) and [`HOW_TO_RUN.txt`](HOW_TO_RUN.txt) |
| Appendix B. Feedback form | [Anonymous feedback form](https://docs.google.com/forms/d/e/1FAIpQLSdgFRZOhyJs2mDYsgUMjmmrLOcQr1sx7Xehui9F8FJEHXHVWg/viewform) |
| Appendix D. Sources | [Sources](#-sources) and the `sources` list in `kb.json` |

---

<div align="center">

Made by **Adonay**, Erasmus student

**Seminar project** · Business Communication and Communication Technologies · Faculty of Informatics and Digital Technologies (FIDIT), University of Rijeka · 2026

[📄 Seminar paper (PDF)](video/Seminar_Paper_Erasmus_Helper_Rijeka.pdf) · [📝 Word version](docs/Seminar_Paper_Erasmus_Helper_Rijeka.docx) · [▶ Demo video](video/Erasmus_Helper_demo.mp4) · [📋 Simple instructions to try it](HOW_TO_RUN.txt)

</div>
