import pytest

from app.services.redact import redact, redact_all


@pytest.mark.parametrize(
    "text, expected",
    [
        ("mail me: matti.m@metropolia.fi", "mail me: [email]"),
        ("call 040 123 4567 please", "call [phone] please"),
        ("call +358 40 1234567", "call [phone]"),
        ("my student number is 1234567", "my student number is [number]"),
    ],
)
def test_redacts_personal_data(text, expected):
    assert redact(text)[0] == expected


def test_leaves_ordinary_numbers_alone():
    text = "Weeks 4-6 took 20 hours each, 5 credits, room 2023"
    assert redact(text) == (text, 0)


def test_counts_replacements_across_comments():
    comments, n = redact_all(["a@b.fi and c@d.fi", "nothing here"])
    assert comments == ["[email] and [email]", "nothing here"]
    assert n == 2
