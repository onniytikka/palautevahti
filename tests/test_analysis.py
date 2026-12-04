from app.services.analysis import analyse, build_prompt, validate
from app.services.llm import LLMError
from tests.conftest import FakeClient

COMMENTS = ["Too much work", "Lectures were great", "Deadline clash", "ok"]


def theme(title, ids, sentiment="negative"):
    return {"title": title, "summary": "s", "sentiment": sentiment, "comment_ids": ids,
            "suggestion": "do x"}  # fmt: skip


def test_prompt_numbers_comments_from_one():
    prompt = build_prompt(COMMENTS)
    assert "[1] Too much work" in prompt and "[4] ok" in prompt


def test_validate_drops_invented_ids_and_warns():
    result = validate({"themes": [theme("Workload", [1, 3, 99, 0])], "message_to_students": ""}, 4)
    assert result.themes[0].comment_ids == [1, 3]
    assert "made up" in result.warnings[0]


def test_validate_puts_each_comment_in_one_theme_only():
    raw = {"themes": [theme("A", [1, 2]), theme("B", [2, 3])], "message_to_students": ""}
    result = validate(raw, 4)
    assert [t.comment_ids for t in result.themes] == [[1, 2], [3]]
    assert result.unassigned_ids == [4]


def test_validate_drops_empty_themes_and_sorts_by_count():
    raw = {
        "themes": [theme("Small", [2]), theme("Empty", [42]), theme("Big", [1, 3, 4])],
        "message_to_students": "Thanks",
    }
    result = validate(raw, 4)
    assert [t.title for t in result.themes] == ["Big", "Small"]
    assert result.message_to_students == "Thanks"


def test_validate_fixes_unknown_sentiment():
    result = validate({"themes": [theme("A", [1], sentiment="angry")]}, 4)
    assert result.themes[0].sentiment == "mixed"


def test_validate_survives_garbage():
    result = validate({"themes": "nope"}, 4)
    assert result.themes == [] and result.unassigned_ids == [1, 2, 3, 4]


def test_analyse_uses_model_when_available():
    fake = FakeClient({"themes": [theme("Workload", [1])], "message_to_students": "Hi"})
    result = analyse(COMMENTS, fake)
    assert result.source == "model"
    assert len(fake.prompts) == 1


def test_analyse_falls_back_to_baseline_when_model_fails():
    result = analyse(COMMENTS, FakeClient(error=LLMError("Model API returned HTTP 429")))
    assert result.source == "baseline"
    assert "HTTP 429" in result.warnings[0]


def test_analyse_falls_back_when_model_gives_no_usable_theme():
    result = analyse(COMMENTS, FakeClient({"themes": [theme("X", [77])]}))
    assert result.source == "baseline"


def test_no_client_means_baseline():
    assert analyse(COMMENTS, None).source == "baseline"
