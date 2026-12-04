"""A keyword baseline: works with no API key and shows what the model adds.

Each theme has a list of word stems (English and Finnish). A comment goes to the first theme
whose stem appears in it. Sentiment is a crude count of positive and negative words. It is
deliberately simple: comparing it with the model's result is part of the demo.
"""

import re

from app.services.models import Analysis, Theme

THEMES = [
    (
        "Schedule and organisation",
        ["schedule", "room", "timetable", "organi", "aikataulu", "luokka", "järjest"],
    ),
    (
        "Workload and pace",
        ["workload", "too much", "pace", "fast", "busy", "time", "kiire", "työmäär", "aika"],
    ),
    (
        "Assignments and assessment",
        [
            "assignment",
            "exam",
            "grade",
            "grading",
            "deadline",
            "tehtäv",
            "tentti",
            "arvio",
            "palautus",
        ],
    ),
    (
        "Teaching and lectures",
        ["lecture", "teacher", "teaching", "explain", "luento", "opettaj", "opetus"],
    ),
    (
        "Materials and instructions",
        ["material", "slides", "instruction", "video", "example", "materiaal", "ohje", "esimerk"],
    ),
    (
        "Tools and environment",
        [
            "moodle",
            "tool",
            "install",
            "laptop",
            "software",
            "github",
            "työkalu",
            "asennu",
            "ohjelm",
        ],
    ),
    (
        "Help and feedback",
        ["help", "support", "feedback", "answer", "question", "apu", "tuki", "palaute", "kysy"],
    ),
]
POSITIVE = [
    "good",
    "great",
    "useful",
    "clear",
    "liked",
    "helpful",
    "enjoy",
    "hyvä",
    "hyödyll",
    "selke",
    "kiva",
    "tykkäsin",
]
NEGATIVE = [
    "bad",
    "unclear",
    "confusing",
    "too ",
    "hard",
    "difficult",
    "late",
    "missing",
    "huono",
    "epäselv",
    "vaike",
    "liian",
    "myöhä",
    "puuttu",
]


def _hits(text: str, stems: list[str]) -> int:
    return sum(1 for s in stems if re.search(r"(?<!\w)" + re.escape(s), text))


def sentiment(comments: list[str]) -> str:
    pos = sum(_hits(c.lower(), POSITIVE) for c in comments)
    neg = sum(_hits(c.lower(), NEGATIVE) for c in comments)
    if pos > 2 * neg:
        return "positive"
    if neg > 2 * pos:
        return "negative"
    return "mixed"


def analyse(comments: list[str]) -> Analysis:
    groups: dict[str, list[int]] = {title: [] for title, _ in THEMES}
    unassigned = []
    for i, comment in enumerate(comments, start=1):
        text = comment.lower()
        title = next((t for t, stems in THEMES if _hits(text, stems)), None)
        (groups[title] if title else unassigned).append(i)
    themes = [
        Theme(
            title=title,
            summary=f"{len(ids)} comment(s) mention words linked to this topic.",
            sentiment=sentiment([comments[i - 1] for i in ids]),
            comment_ids=ids,
            suggestion="Read these comments: the keyword baseline can't suggest changes.",
        )
        for title, ids in groups.items()
        if ids
    ]
    themes.sort(key=lambda t: t.count, reverse=True)
    return Analysis(
        themes=themes,
        unassigned_ids=unassigned,
        message_to_students="",
        source="baseline",
        warnings=["No model in use: this is the keyword baseline (see README)."],
    )
