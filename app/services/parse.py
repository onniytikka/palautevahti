"""Turn pasted text or an uploaded file into a clean list of comments."""

import csv
import io
import re

# Column names that usually hold the free-text answer in a feedback export.
TEXT_COLUMNS = ("feedback", "comment", "comments", "palaute", "kommentti", "answer", "vastaus")


def split_comments(text: str) -> list[str]:
    """Split pasted feedback into comments.

    If the text has blank lines, each blank-line-separated block is one comment (so a comment can
    span several lines). Otherwise every non-empty line is one comment.
    """
    text = text.replace("\r\n", "\n").strip()
    if not text:
        return []
    if re.search(r"\n\s*\n", text):
        parts = re.split(r"\n\s*\n", text)
    else:
        parts = text.split("\n")
    return [" ".join(p.split()) for p in parts if p.strip()]


def comments_from_csv(data: str) -> list[str]:
    """Read comments from a CSV export.

    Uses the first column whose header looks like a feedback column; if none matches, the column
    with the longest text on average. Rows with an empty answer are skipped.
    """
    try:
        dialect = csv.Sniffer().sniff(data[:2048], delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    rows = list(csv.reader(io.StringIO(data), dialect))
    if not rows:
        return []
    header, body = [h.strip().lower() for h in rows[0]], rows[1:]
    column = next((i for i, h in enumerate(header) if h in TEXT_COLUMNS), None)
    if column is None:

        def avg_len(i: int) -> float:
            values = [r[i] for r in body if i < len(r)]
            return sum(len(v) for v in values) / max(len(values), 1)

        column = max(range(len(header)), key=avg_len)
    return [" ".join(r[column].split()) for r in body if column < len(r) and r[column].strip()]


def clean(comments: list[str], max_comments: int, max_chars: int) -> tuple[list[str], list[str]]:
    """Apply the size limits. Returns (comments, warnings) so the page can say what was cut."""
    warnings = []
    if len(comments) > max_comments:
        warnings.append(f"Only the first {max_comments} of {len(comments)} comments were analysed.")
        comments = comments[:max_comments]
    if any(len(c) > max_chars for c in comments):
        warnings.append(f"Comments longer than {max_chars} characters were shortened.")
        comments = [c[:max_chars] for c in comments]
    return comments, warnings
