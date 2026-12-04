"""Web routes. Kept thin: the rules live in app/services/."""

from pathlib import Path

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from app.services import analysis, parse, redact

web = Blueprint("web", __name__)

SAMPLE = Path(__file__).resolve().parent.parent / "sample" / "web_development_basics.txt"


@web.get("/health")
def health():
    return {"status": "ok"}


@web.get("/")
def index():
    sample = request.args.get("sample") == "1"
    text = SAMPLE.read_text(encoding="utf-8") if sample else ""
    return render_template(
        "index.html", text=text, model_on=current_app.config["LLM_CLIENT"] is not None
    )


@web.post("/analyse")
def analyse():
    upload = request.files.get("file")
    if upload and upload.filename:
        data = upload.read().decode("utf-8", errors="replace")
        if upload.filename.lower().endswith(".csv"):
            comments = parse.comments_from_csv(data)
        else:
            comments = parse.split_comments(data)
    else:
        comments = parse.split_comments(request.form.get("text", ""))

    if not comments:
        flash("Paste some feedback or choose a file first.")
        return redirect(url_for("web.index"))

    cfg = current_app.config
    comments, warnings = parse.clean(comments, cfg["MAX_COMMENTS"], cfg["MAX_COMMENT_CHARS"])
    comments, redactions = redact.redact_all(comments)
    result = analysis.analyse(comments, cfg["LLM_CLIENT"])
    result.warnings = warnings + result.warnings

    # Rendered directly (no redirect): the result is not stored anywhere on the server.
    return render_template(
        "result.html",
        result=result,
        comments=comments,
        course=request.form.get("course", "").strip()[:100],
        redactions=redactions,
    )
