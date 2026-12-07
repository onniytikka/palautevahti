# Palautevahti

Coding assignment for Metropolia's "Student coders for AI projects" (deadline Mon 7.12.2026
23:59): a small Flask app showing an AI solution to a Metropolia problem, screenshots in the repo.
The interview will ask about the code, so Onni must be able to explain every line.

Problem: teachers get dozens to hundreds of open-ended feedback comments per course. The app groups
them into themes with real quotes, counts, a suggestion each and a draft message to students.

# Working agreement
- Small steps; after each, explain what changed and why, plus one alternative not chosen.
- Every behaviour change gets a test (including the failure case). `ruff` and `pytest` must pass.
- Don't commit or push. Onni reviews the diff and commits himself.
- Standard library and existing dependencies first; ask before adding one.
- Fictional data only. Never send real student feedback to the model in demos.

# Workflow
`/next-step` (add `coach` to write the core rule himself) → `/check` → `/review` → `/quiz` →
Onni commits. Before submitting: `/writeup`. A hook runs ruff on every Python file Claude edits.

# Design rules (don't break these)
- The model returns comment NUMBERS per theme, never quotes or counts. Quotes come from the input
  by index; counts are `len(comment_ids)`. `analysis.validate()` is the gate: drop invented
  numbers, one theme per comment, drop empty themes.
- `redact.redact_all()` runs before anything is sent to the model.
- If there is no key or the model fails, fall back to `baseline.analyse()` and say so on the page.
- Nothing is stored server-side.
- Routes stay thin; rules live in `app/services/` as plain functions.
- UI text English (the ad is in English); comments can be Finnish or English.

# Commands (Windows PowerShell, from the repo root)
- Venv: `.venv\Scripts\activate` · Install: `pip install -r requirements-dev.txt`
- Tests: `pytest` · Lint/format: `ruff check . --fix` then `ruff format .`
- Dev server: `flask --app app run --debug` (reads `.env`: GEMINI_API_KEY)
- Screenshots (server running): `python tools/screenshots.py` and, with a key,
  `python tools/screenshots.py --suffix model`

# Gotchas
- Tests never call the real API: `tests/conftest.py` has `FakeClient`; set
  `app.config["LLM_CLIENT"]`.
- Gemini free tier has rate limits (HTTP 429): the app then shows the baseline with a warning.
- Submitted to Metropolia on 5.12.2026 (repo link, README screenshots). Until they decide: no
  history rewrites, and keep the README images and the Gemini model setting working.
