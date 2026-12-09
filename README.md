<div align="center">

# 🎓 Erasmus Helper — Rijeka

**A friendly, source-linked chatbot for exchange students at the University of Rijeka.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-web%20app-FF4B4B?logo=streamlit&logoColor=white)
![No LLM](https://img.shields.io/badge/answers-retrieval%20only%2C%20no%20LLM-2E7D32)
![No API key](https://img.shields.io/badge/API%20key-not%20needed-555555)
![Knowledge base](https://img.shields.io/badge/knowledge%20base-108%20passages%20%C2%B7%2065%20sources-F08A24)

<img src="docs/figures/demo.gif" alt="Clicking a sample question and getting the answer at the top of the page" width="820">

*Click a question, get a short answer with its official source.*

</div>

---

## 💡 Why I built this

When I arrived in Rijeka as an Erasmus student, I had many small questions: Where do I register my address? How do I get a bus pass? Where can I eat cheaply? The answers existed, but they were spread over long PDFs and many websites. Erasmus Helper puts them in one place. It does **not** invent answers: it finds the best matching passage from official university, student-centre, city and transport sources and always shows the link, so you can check it yourself.

## 📸 What it looks like

<table>
  <tr>
    <td width="50%"><img src="docs/figures/screen_home.png" alt="Start screen"><br><b>Start screen.</b> Six topic cards, 43 sample questions and a short "how it works" guide.</td>
    <td width="50%"><img src="docs/figures/screen_answer_overview.png" alt="Answer about where Rijeka is"><br><b>A clear answer.</b> The newest answer is always at the top, with its source.</td>
  </tr>
  <tr>
    <td><img src="docs/figures/screen_answer_bus.png" alt="Answer with a caution note"><br><b>Honest about conflicts.</b> When official sources disagree, a caution note says so.</td>
    <td><img src="docs/figures/screen_warning.png" alt="Answer with a warning"><br><b>Careful when unsure.</b> Unknown words (here "password") trigger a warning, with other topics to click.</td>
  </tr>
  <tr>
    <td><img src="docs/figures/screen_refusal.png" alt="Refusal of an off-topic question"><br><b>Says "I don't know".</b> Off-topic questions are refused instead of guessed, with the closest topics as buttons.</td>
    <td><img src="docs/figures/screen_welcome.png" alt="Welcome screen"><br><b>Welcome.</b> An optional first name; nothing else is asked.</td>
  </tr>
</table>

## 🚀 Try it in one minute (Windows)

1. Install [Python 3.10 or newer](https://www.python.org/downloads/) and tick **"Add Python to PATH"**.
2. Download this repository (green **Code** button → **Download ZIP**) and unzip it.
3. Double-click **`start_chatbot.bat`**. The chatbot opens in your browser.

Prefer the terminal? Run `py -m pip install -r requirements.txt` and then `py -m streamlit run app.py` (on macOS or Linux use `python3`).

## ⚙️ How it works

<img src="docs/figures/fig1_architecture.png" alt="Architecture of the Erasmus Helper" width="820">

| The chatbot... | When |
|---|---|
| ✅ **answers** with the passage and its source | the best match is strong enough (or every topic word of a short question is in the passage) |
| 🤔 **warns** and shows the closest passage | the question has words that never appear in the knowledge base |
| 🙅 **refuses** and points to the International Mobility Office | nothing in the knowledge base matches well |

Three search methods are written in plain Python, with no compiled libraries: **BM25**, **TF-IDF** on words and **TF-IDF on character n-grams**. You can switch between them in the sidebar.

## 📊 Results at a glance

On 30 held-out questions that were frozen before the final changes (first run):

| Method | Correct passage first | Correct passage in top 3 | Off-topic questions answered with confidence |
|---|---|---|---|
| TF-IDF | 28/30 | 30/30 | 0/16 |
| **BM25** | **29/30** | **30/30** | **0/16** |
| Character n-grams | 28/30 | 30/30 | 0/16 |

### Pilot test with six students

Six students (3 Erasmus, 2 local, 1 other international) tried the chatbot and filled in an anonymous form. All six gave consent.

<p align="center"><img src="docs/figures/fig6_ratings.png" width="640" alt="Mean ratings from the pilot test"></p>

All six fully trusted the answers because they show the official source. The "not sure" message was the weakest point (3.5 of 5). For the open questions the testers had a printed list of example answers, so those answers are not independent.

After the pilot I made the "not sure" message clearer, added clickable topic suggestions, and made short questions such as "How do I get to Rijeka?" and "Is Rijeka expensive?" find the right passage. The held-out results did not change.

### A bigger knowledge base (108 passages)

In a last step I extended the guide from 75 to 108 passages (culture, sport, food, events, markets, student jobs and daily life; 41 more official or reputable sources, each with the date I checked it). Before the research I wrote and froze 40 new questions and 12 new off-topic questions (`tests_expansion.json`). Thresholds and methods were not changed.

| Method | New questions: Top-1 | New: correct shown / off-topic answered | Held-out Top-1 (before → after) | Held-out off-topic answered (before → after) |
|---|---|---|---|---|
| TF-IDF | 37/40 | 36 / 1 of 12 | 28 → 26 | 0 → 0 |
| BM25 | 37/40 | 37 / 3 of 12 | 29 → 27 | 0 → 1 |
| Character n-grams | 37/40 | 36 / 0 of 12 | 28 → 27 | 0 → 1 |

The bigger guide answers far more student questions, but it is less strict: each method lost one or two held-out questions, and a few off-topic questions (for example "Who won the football World Cup in 2018?") now get a confident answer. I kept the bigger guide and report the drop instead of tuning on the test questions. The results of the 75-passage version are kept in `results_before_expansion/`.

**Tried the chatbot? Please leave feedback:** [anonymous feedback form](https://docs.google.com/forms/d/e/1FAIpQLSdgFRZOhyJs2mDYsgUMjmmrLOcQr1sx7Xehui9F8FJEHXHVWg/viewform)

The full evaluation, including what still fails, is in the seminar paper in [`docs/`](docs/) and in the sections below.

---

## Features

- Works locally after installation; no API key or account is required.
- Offers a Streamlit chat interface and a simple command-line interface.
- Provides quick-start cards plus 43 clickable sample questions grouped by topic, conversation controls, and visible source-conflict notes in the web interface.
- Opens with an optional name prompt; the name is used only to personalize the current chat session.
- Includes three retrieval methods implemented in plain Python: BM25, TF-IDF on words, and TF-IDF on character n-grams (parts of words).
- Shows a warning instead of a confident answer when the question contains words that never appear in the knowledge base.
- Has 👍/👎 buttons and saves every question, answer decision and feedback to `feedback_log.csv` for user testing.
- Refuses questions when the best match falls below the selected method's threshold, unless every topic word of a short question appears in the best passage.
- Answers questions that only name the city ("Where is Rijeka?", "Tell me about Rijeka") with a short city overview.
- Shows the newest answer at the top of the page and scrolls to it, so you never have to search for the answer.
- Includes a reproducible evaluation set and script for comparing retrieval quality.

## Run the web app

1. Install Python 3.10 or newer.
2. Install the web interface dependency:

   ```bash
   py -m pip install -r requirements.txt
   ```

   On macOS or Linux, use `python3 -m pip install -r requirements.txt`.

3. Start the app from this folder:

   ```bash
   py -m streamlit run app.py
   ```

   On macOS or Linux, use `python3 -m streamlit run app.py`.

To use the terminal interface instead, run `py chat.py` (or `python3 chat.py`). Type `quit` to exit.

## Evaluate retrieval

Run `py evaluate.py` (or `python3 evaluate.py`) to compare the three methods on the development questions in `tests.json`. The script reports Top-1, Top-3, MRR, answer decisions (answer, warning, refuse) and failure examples, chooses the refusal thresholds and writes `results.json`.

Run `py evaluate.py tests_heldout.json` to test the frozen system on the 46 held-out questions. These questions were written before the last changes and never used for any choice. The result is written to `results-heldout.json`.

Run `py evaluate.py tests_expansion.json` for the 40 + 12 questions written before the knowledge base was extended to 108 passages; the result is written to `results-expansion.json`.

Run `py evaluate.py tests_beginner.json` for the 21 beginner questions (15 answerable, 6 off-topic) written on 8 December 2026 after a tester asked "Where is Rijeka?" and got a refusal. They were written before the fix, but the fix was made with them in view, so they show the before/after change and are not an unbiased test. The result is written to `results-beginner.json`. The first held-out run, before this fix, is kept in `results-heldout-run1.json`.

After the city overview passage (kb75) and the two new rules were added, the thresholds were not chosen again: `py evaluate.py --keep-thresholds` re-runs the development questions with the thresholds already in `results.json`.

Running the evaluation without `--keep-thresholds` replaces the thresholds in `results.json`. The web app and the terminal app read their refusal thresholds from this file, so re-running the evaluation can change when the chatbot refuses.

The saved `results.json` belongs to the final version (108 passages; 78 answerable and 16 out-of-scope development questions). The same files for the 75-passage version are in `results_before_expansion/`. The results of the first version (49 passages, 44 + 8 questions) are kept in `results-paper-baseline.json` for comparison. Each test question has a `set` label (`v1`, `v1-moved` or `v2`), and the script also reports results per set.

## Project files

| File | Purpose |
|---|---|
| `app.py` | Streamlit chat interface |
| `chat.py` | Terminal chat interface |
| `retriever.py` | Plain-Python BM25, TF-IDF and character n-gram retrieval |
| `kb.json` | Knowledge base and official source links |
| `tests.json` | Development set: 78 answerable and 16 out-of-scope questions |
| `tests_heldout.json` | Held-out set: 30 answerable and 16 out-of-scope questions |
| `results-heldout.json` | Results on the held-out set (second run, after kb75) |
| `results-heldout-run1.json` | First held-out run (74 passages) |
| `tests_beginner.json` | Beginner questions: 15 answerable and 6 out-of-scope |
| `results-beginner.json` | Results on the beginner questions |
| `tests_expansion.json` | Questions for the bigger knowledge base: 40 answerable and 12 out-of-scope, written before the new passages |
| `results-expansion.json` | Results on those questions |
| `results_before_expansion/` | Development, held-out and beginner results of the 75-passage version |
| `smalltalk.py` / `test_smalltalk.py` | Greetings and small talk, and their check |
| `feedback_log.csv` | Created when the web app is used; one line per question and per 👍/👎 |
| `evaluate.py` | Retrieval and refusal evaluation |
| `results.json` | Saved evaluation results and refusal thresholds |
| `results-paper-baseline.json` | Results of the first version (49 passages) |
| `requirements.txt` | Dependency for the web interface |

## How answers are selected

Greetings, thanks, goodbyes and questions such as "What can you do?" get a short friendly reply from `smalltalk.py` without a search, and a greeting at the start of a real question ("Hi, where is the dormitory?") is removed before the search. Run `py test_smalltalk.py` to check that none of the 217 test questions is caught by these rules.

The retriever normalizes the question and knowledge-base passages (title, text and a short keyword list of synonyms for each passage), ranks passages with the selected method, and returns the highest-ranked match. A question that only names the city gets the overview passage. A short city question about travel or cost ("How do I get to Rijeka?", "Is Rijeka expensive?") gets the passage marked with that `intent` in `kb.json` (added after the pilot test). If the score is below the method's threshold and the question is short, the chatbot still answers when every topic word of the question is in the best passage and none of its words is unknown. Otherwise, if the score is below the threshold, the chatbot says it has no reliable answer, offers the three closest topics as buttons, and gives the International Mobility Office e-mail. If the score is high enough but the question contains words that never appear in the knowledge base (for example "password"), it shows the closest passage with a warning and two other topics as buttons. Otherwise, it shows the passage and its official source. Related passages can also be opened for comparison.

The knowledge base contains 108 short summaries from University of Rijeka and Student Centre Rijeka resources, city and tourism pages, nature parks, sports and culture institutions, and transport providers (65 sources). The summaries are not university-approved. Some official resources contain conflicting details, including address-registration deadlines, the OIB office address, and student bus prices and requirements; the chatbot flags those conflicts and directs students to confirm current requirements with the relevant office. Newly added source links display when the page was checked.

## Sources by topic

- **University and student services:** [University of Rijeka](https://uniri.hr/) and [Student Centre Rijeka](https://scri.uniri.hr/)
- **Student meals and activities:** [SCRI dining](https://scri.uniri.hr/prehrana/), [daily menus](https://app.scri.hr/marende?page=1), and [student activities](https://scri.uniri.hr/slobodno-vrijeme/aktivnosti-za-sve/)
- **Places, food, beaches and culture:** [Visit Rijeka](https://visitrijeka.hr/en/) and the [City of Rijeka](https://www.rijeka.hr/en/)
- **Local transport:** [Autotrolej](https://www.autotrolej.hr/en/routes/) and University of Rijeka student guidance
- **Regional trips:** [HŽ Passenger Transport](https://hzpp.hr/en/timetable), [Arriva Croatia](https://www.arriva.com.hr/en-us/routes), and [Jadrolinija](https://www.jadrolinija.hr/en/homepage)

Menus, events, prices, opening hours and transport schedules can change. The chatbot links to the provider's current page for those details. ESN Rijeka's events page was unavailable when checked, so new event answers use current SCRI and Visit Rijeka sources instead.

## User test

1. Start the app with `py -m streamlit run app.py`. Streamlit prints a Local URL and a Network URL.
2. Testers on the same Wi-Fi can open the Network URL on their phone or laptop. (If the university Wi-Fi blocks this, let them use your laptop.)
3. Each tester asks at least five questions in their own words and presses 👍 or 👎 after each answer.
4. All questions and feedback are saved in `feedback_log.csv` in this folder. Delete the file before the test so it only contains the test.

For testers in other places, the app can be put online for free with Streamlit Community Cloud (it needs a GitHub account and this folder in a GitHub repository). Open the app address with `?admin=1` at the end to see a "Download test log" button in the sidebar. Files on the cloud server can be lost when the app restarts or sleeps, so download the log right after the test.

## Limitations

- BM25 and TF-IDF match words rather than meaning, so unfamiliar wording can lead to a weak result.
- The bigger knowledge base (108 passages) is less strict: a few off-topic questions with words from the new topics now get a confident answer, and each method lost one or two held-out questions.
- The evaluation questions were written by the project author and are a small sample; results may not reflect how other students phrase questions.
- The keyword lists for the first 49 passages were added after the first evaluation, partly to fix its failures, so the results on those 44 questions are optimistic. The 33 newer questions are a fairer measure.
- The summaries and source documents can become outdated. Check the linked official source for current rules, prices, and deadlines.
- The chatbot is currently English-only and does not cover every faculty-specific question.

## 📄 Documents

The seminar paper and all figures are in the [`docs`](docs/) folder. Testers can find simple instructions in [`HOW_TO_RUN.txt`](HOW_TO_RUN.txt).
