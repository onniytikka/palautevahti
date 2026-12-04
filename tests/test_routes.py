import io

from tests.conftest import FakeClient


def test_health(client):
    assert client.get("/health").json == {"status": "ok"}


def test_index_and_sample(client):
    assert b"Analyse feedback" in client.get("/").data
    assert b"weekly coding exercises" in client.get("/?sample=1").data


def test_empty_submit_redirects_with_message(client):
    response = client.post("/analyse", data={"text": "  "}, follow_redirects=True)
    assert b"Paste some feedback" in response.data


def test_baseline_result_page(client):
    response = client.post("/analyse", data={"text": "Too much workload\nGreat lectures"})
    assert response.status_code == 200
    assert b"Keyword baseline" in response.data
    assert b"Too much workload" in response.data


def test_model_result_shows_verbatim_quotes_and_message(app, client):
    app.config["LLM_CLIENT"] = FakeClient(
        {
            "themes": [
                {
                    "title": "Workload",
                    "summary": "Too heavy",
                    "sentiment": "negative",
                    "comment_ids": [1],
                    "suggestion": "Cut one exercise",
                },  # fmt: skip
            ],
            "message_to_students": "Thanks, we will cut one exercise.",
        }
    )
    response = client.post("/analyse", data={"text": "Too much work\nok", "course": "Web 1"})
    html = response.get_data(as_text=True)
    assert "Gemini" in html and "Web 1" in html
    assert "“Too much work”" in html
    assert "Thanks, we will cut one exercise." in html
    assert "1 of 2 comments" in html


def test_personal_data_never_reaches_the_model(app, client):
    fake = FakeClient({"themes": [], "message_to_students": ""})
    app.config["LLM_CLIENT"] = fake
    client.post("/analyse", data={"text": "mail me at a.b@metropolia.fi\ncall 040 123 4567"})
    assert "metropolia.fi" not in fake.prompts[0]
    assert "040" not in fake.prompts[0]


def test_csv_upload(client):
    data = {"file": (io.BytesIO(b"id,feedback\n1,Lectures were clear\n"), "export.csv")}
    response = client.post("/analyse", data=data, content_type="multipart/form-data")
    assert b"Lectures were clear" in response.data
