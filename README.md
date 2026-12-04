# Palautevahti

[![CI](https://github.com/onniytikka/palautevahti/actions/workflows/ci.yml/badge.svg)](https://github.com/onniytikka/palautevahti/actions/workflows/ci.yml)

A small Flask app that turns a pile of open-ended course feedback into themes a teacher can act
on: how many students said it, real quotes, one concrete change to try, and a draft
"you said, we will" message to the class. Built as the coding assignment for Metropolia's
*Student coders for AI projects* application. All sample feedback is fictional.

![Result page for the fictional sample (keyword baseline; model screenshot to come)](docs/screenshots/2-result-baseline.png)

## The problem

At the end of every course, Metropolia asks students for feedback. The numeric questions are
easy to read, but the open-ended answers are where the useful detail is, and there can be dozens
or hundreds of them per course. Reading and grouping them by hand takes hours, so they often get
skimmed. Students then rarely hear what changed, which makes them less likely to answer next
time.

Palautevahti does the first pass in under a minute. The teacher still reads and decides; the app
makes sure the big themes aren't missed and gives a starting point for replying to the class.

## How it works

1. The teacher pastes the comments (one per line, or separated by blank lines) or uploads a
   `.txt` / `.csv` export. "Load fictional sample" fills in 32 comments in English and Finnish.
2. The app cleans the input (max 300 comments, 1000 characters each) and **removes emails,
   phone numbers and student numbers** before anything leaves the server.
3. The comments are numbered and sent to Gemini with a JSON schema. The model returns themes,
   each with a title, summary, sentiment, suggestion and **the numbers of the comments** that
   belong to it, plus a draft message to students.
4. The app **checks the answer**: comment numbers that don't exist are dropped, each comment is
   kept in one theme only, empty themes are removed, and themes are sorted by size.
5. The result page shows each theme with its share of comments, up to three quotes (more behind
   "All comments"), the suggestion, comments that fit no theme, and the editable draft message.

Without an API key, or if the model call fails, the app uses a **keyword baseline** instead
(word stems in English and Finnish) and says so on the page.

![Start page](docs/screenshots/1-start.png)

## Main choices

- **The model picks comment numbers; the app writes the quotes and counts.** An LLM asked for
  "quotes" can paraphrase or invent them, and its counts can be wrong. Here every quote is copied
  from the input by index and every number is `len(comment_ids)`, so the page can't show a quote
  nobody wrote. Trade-off: the model can still put a comment in the wrong theme; that is visible,
  because the quote is right there.
- **Redaction before sending.** Feedback should be anonymous, but students write contact details
  into it. Regexes catch emails, Finnish phone numbers and long digit runs. Trade-off: names are
  not caught (see below).
- **A keyword baseline next to the model.** The app works with no key, and comparing the two on
  the same input shows what the model adds: the baseline puts "the teacher answered questions
  fast" under *workload* because of the word "fast" and can't suggest anything. It is also the
  fallback when the API is down or out of quota.
- **Gemini over plain REST with `urllib`.** No SDK dependency, and the whole request is in one
  short function (`app/services/llm.py`). The key goes in a header, not the URL, so it doesn't end
  up in logs. Structured output (`responseSchema`) makes the answer parseable; validation makes it
  trustworthy.
- **Nothing is stored.** No database: the result is rendered straight from the POST request.
  Simple, and the safest option for student feedback. Trade-off: you can't come back to an
  earlier analysis.

## Tech

Python 3.12, Flask (application factory + blueprint), Jinja templates, plain CSS, no JS framework
(a few characters of JS for the Copy button). Gemini 2.5 Flash via REST. pytest, ruff, GitHub
Actions (lint, tests, Docker build + smoke test). Docker image runs as a non-root user; `render.yaml`
for Render.

## Run it

```bash
python -m venv .venv
.venv\Scripts\activate             # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
copy .env.example .env             # macOS/Linux: cp; then put your key in .env (optional)
flask --app app run --debug        # http://127.0.0.1:5000
```

A free Gemini key: <https://aistudio.google.com/apikey>. Without it the app runs in baseline mode.

With Docker: `docker build -t palautevahti . && docker run -p 8000:8000 --env-file .env palautevahti`

Tests: `pytest` (no key needed: every test uses a fake model client). Lint: `ruff check .`

## Testing

37 tests cover parsing (lines, blank-line blocks, CSV column detection, limits), redaction (what
is removed and what ordinary numbers are left alone), validation of the model's answer (invented
numbers, a comment in two themes, empty themes, unknown sentiment, garbage input), the fallbacks
(no key, API error, no usable theme), the Gemini client (JSON parsing, key in header, HTTP errors)
and the routes, including a test that personal data never reaches the model. By hand: the
fictional sample in baseline and model mode.

## Not done yet

- **Names aren't redacted.** Next step: a Finnish/English name list or a small NER model, run
  before sending.
- **Long courses.** Over 300 comments only the first 300 are analysed. Next: analyse in batches
  and merge themes.
- **No measured accuracy.** Next: label the sample by hand and report how often the model's theme
  for a comment matches mine, against the baseline's.
- **Comparing courses or years** (did the workload complaints drop after the change?) would need
  storage and login, so it was left out on purpose.

## How AI was used to build this

I designed the app and its rules (comment numbers instead of quotes, redaction, the baseline) and
built it with Claude Code as a pair programmer. The repo's `.claude/` folder contains the skills I
use to learn while building: the AI explains each step, I write core logic myself when I can, and
it quizzes me before I commit. I can explain every file.
