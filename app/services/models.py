"""The result of an analysis. Shared by the model path and the keyword baseline."""

from dataclasses import dataclass, field

SENTIMENTS = ("positive", "negative", "mixed")


@dataclass
class Theme:
    title: str
    summary: str
    sentiment: str
    comment_ids: list[int]
    suggestion: str

    @property
    def count(self) -> int:
        return len(self.comment_ids)


@dataclass
class Analysis:
    themes: list[Theme]
    unassigned_ids: list[int]
    message_to_students: str
    source: str  # "model" or "baseline"
    warnings: list[str] = field(default_factory=list)
