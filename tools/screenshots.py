"""Take the README screenshots from a running app.

Usage (app running on http://127.0.0.1:5000):
    pip install playwright && python -m playwright install chromium
    python tools/screenshots.py                 # baseline screenshots (no API key)
    python tools/screenshots.py --suffix model  # run again with GEMINI_API_KEY set

Files go to docs/screenshots/.
"""

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent.parent / "docs" / "screenshots"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:5000")
    parser.add_argument("--suffix", default="baseline")
    parser.add_argument("--chrome", default=None, help="path to a Chrome binary, if needed")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.chrome)
        page = browser.new_page(viewport={"width": 1000, "height": 900})
        page.goto(f"{args.url}/?sample=1")
        if args.suffix == "baseline":
            page.screenshot(path=OUT / "1-start.png", full_page=True)
        page.click("button[type=submit]")
        page.wait_for_selector(".summary", timeout=120_000)
        page.screenshot(path=OUT / f"2-result-{args.suffix}.png", full_page=True)
        browser.close()


if __name__ == "__main__":
    main()
