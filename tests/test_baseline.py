from app.services.baseline import analyse, sentiment


def test_groups_by_keyword_in_both_languages():
    result = analyse(["The workload was huge", "Liian kiire", "Lectures were fun", "ok"])
    titles = {t.title: t.comment_ids for t in result.themes}
    assert titles["Workload and pace"] == [1, 2]
    assert titles["Teaching and lectures"] == [3]
    assert result.unassigned_ids == [4]
    assert result.source == "baseline"


def test_sentiment():
    assert sentiment(["Great and useful", "clear"]) == "positive"
    assert sentiment(["Confusing and hard", "unclear"]) == "negative"
    assert sentiment(["good but confusing"]) == "mixed"
