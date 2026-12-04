from app.services.parse import clean, comments_from_csv, split_comments


def test_trailing_blank_lines_are_ignored():
    assert split_comments("good\n\n") == ["good"]


def test_lines_without_blank_lines():
    assert split_comments("first\r\nsecond\nthird") == ["first", "second", "third"]


def test_blank_lines_separate_multiline_comments():
    text = "line one\nstill one\n\nsecond comment"
    assert split_comments(text) == ["line one still one", "second comment"]


def test_empty_input():
    assert split_comments("   \n ") == []


def test_csv_uses_feedback_column():
    data = "id;palaute;arvosana\n1;Hyvä kurssi;5\n2;;3\n3;Liian kiire;2\n"
    assert comments_from_csv(data) == ["Hyvä kurssi", "Liian kiire"]


def test_csv_without_known_header_picks_longest_column():
    data = "a,b\n1,This is the long free text answer\n2,Another long answer here\n"
    assert comments_from_csv(data) == [
        "This is the long free text answer",
        "Another long answer here",
    ]


def test_clean_applies_limits_and_warns():
    comments, warnings = clean(["x" * 20, "y", "z"], max_comments=2, max_chars=10)
    assert comments == ["x" * 10, "y"]
    assert len(warnings) == 2


def test_clean_without_limits_hit_has_no_warnings():
    assert clean(["a", "b"], 10, 10) == (["a", "b"], [])
