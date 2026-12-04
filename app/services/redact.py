"""Remove obvious personal data before any text leaves the server.

Course feedback is meant to be anonymous, but students still write emails, phone numbers and
student numbers into it. These are replaced with placeholders before the model sees the text.
Names are NOT detected (see README, "Not done yet").
"""

import re

PATTERNS = [
    ("[email]", re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")),
    # Finnish mobile and landline numbers: +358 40 123 4567, 040-1234567, 09 1234 5678 ...
    ("[phone]", re.compile(r"(\+358|\b0)[\s-]?\d{1,3}([\s-]?\d){5,8}\b")),
    # Long digit runs such as student numbers (6-10 digits).
    ("[number]", re.compile(r"\b\d{6,10}\b")),
]


def redact(text: str) -> tuple[str, int]:
    """Return the text with personal data replaced, and how many replacements were made."""
    total = 0
    for placeholder, pattern in PATTERNS:
        text, n = pattern.subn(placeholder, text)
        total += n
    return text, total


def redact_all(comments: list[str]) -> tuple[list[str], int]:
    """Redact every comment. Returns the new list and the total number of replacements."""
    results = [redact(c) for c in comments]
    return [text for text, _ in results], sum(n for _, n in results)
