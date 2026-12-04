"""Group feedback into themes with the model, and check its answer before showing it.

The key design rule: the model never writes quotes or counts. It only says which comment
numbers belong to which theme. The server then takes the quotes verbatim from the input and
counts the comments itself, so the page cannot show a quote nobody wrote or a wrong number.
"""

from app.services import baseline
from app.services.llm import LLMError
from app.services.models import SENTIMENTS, Analysis, Theme

MAX_THEMES = 8

SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "themes": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "title": {"type": "STRING"},
                    "summary": {"type": "STRING"},
                    "sentiment": {"type": "STRING", "enum": list(SENTIMENTS)},
                    "comment_ids": {"type": "ARRAY", "items": {"type": "INTEGER"}},
                    "suggestion": {"type": "STRING"},
                },
                "required": ["title", "summary", "sentiment", "comment_ids", "suggestion"],
            },
        },
        "message_to_students": {"type": "STRING"},
    },
    "required": ["themes", "message_to_students"],
}

PROMPT = """You help a university teacher read open-ended course feedback.

Below are {n} numbered student comments. Some may be in Finnish; write your answer in English.
Personal data has been replaced with placeholders like [email].

Group the comments into at most {max_themes} themes that a teacher could act on.
Rules:
- Put each comment in at most ONE theme: the one it is mostly about. Comments with nothing
  actionable (e.g. "ok", "no comments") go in no theme.
- comment_ids are the numbers in square brackets. Use only numbers that exist.
- title: 2-6 words. summary: one sentence on what students say.
- sentiment: positive, negative or mixed.
- suggestion: one concrete change the teacher could make next time (for a positive theme: what
  to keep doing). Do not invent facts about the course that the comments don't support.
- message_to_students: 3-5 sentences the teacher could send to the class: thank them, say what
  was heard and what will change ("you said, we will"). Write it as a draft for the teacher.

Comments:
{comments}"""


def build_prompt(comments: list[str]) -> str:
    numbered = "\n".join(f"[{i}] {c}" for i, c in enumerate(comments, start=1))
    return PROMPT.format(n=len(comments), max_themes=MAX_THEMES, comments=numbered)


def validate(raw: dict, n_comments: int) -> Analysis:
    """Turn the model's raw JSON into an Analysis, dropping anything that doesn't check out.

    - comment numbers outside 1..n are dropped (the model made them up)
    - a comment already used by an earlier theme is dropped from later ones
    - themes left with no comments are dropped
    - unknown sentiments become "mixed"; overly long text is cut
    Themes are sorted by how many comments they cover.
    """
    warnings = []
    used: set[int] = set()
    invented = 0
    themes = []
    raw_themes = raw.get("themes") if isinstance(raw, dict) else None
    for t in (raw_themes or [])[:MAX_THEMES]:
        if not isinstance(t, dict):
            continue
        ids = []
        for i in t.get("comment_ids") or []:
            if not isinstance(i, int) or not 1 <= i <= n_comments:
                invented += 1
            elif i not in used:
                used.add(i)
                ids.append(i)
        title = str(t.get("title") or "").strip()[:80]
        if not ids or not title:
            continue
        sentiment = t.get("sentiment") if t.get("sentiment") in SENTIMENTS else "mixed"
        themes.append(
            Theme(
                title=title,
                summary=str(t.get("summary") or "").strip()[:400],
                sentiment=sentiment,
                comment_ids=sorted(ids),
                suggestion=str(t.get("suggestion") or "").strip()[:400],
            )
        )
    if invented:
        warnings.append(f"Ignored {invented} comment number(s) the model made up.")
    themes.sort(key=lambda t: t.count, reverse=True)
    unassigned = [i for i in range(1, n_comments + 1) if i not in used]
    message = str(raw.get("message_to_students") or "").strip()[:1500]
    return Analysis(themes, unassigned, message, source="model", warnings=warnings)


def analyse(comments: list[str], client) -> Analysis:
    """Analyse with the model if there is a client; otherwise, or if the model fails, use the
    keyword baseline so the teacher always gets a result."""
    if client is None:
        return baseline.analyse(comments)
    try:
        raw = client.generate_json(build_prompt(comments), SCHEMA)
    except LLMError as e:
        result = baseline.analyse(comments)
        result.warnings.insert(0, f"{e}. Showing the keyword baseline instead.")
        return result
    result = validate(raw, len(comments))
    if not result.themes:
        fallback = baseline.analyse(comments)
        fallback.warnings.insert(0, "The model's answer had no usable themes. Showing baseline.")
        return fallback
    return result
