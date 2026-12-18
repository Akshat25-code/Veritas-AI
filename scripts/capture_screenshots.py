"""Capture documentation screenshots from the running Streamlit app.

Usage:
    python -m streamlit run main.py --server.headless true --server.port 8501
    python scripts/capture_screenshots.py
"""

from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent.parent / "docs" / "images"
OUT.mkdir(parents=True, exist_ok=True)
URL = "http://localhost:8501"


def shot(page, name: str) -> None:
    page.screenshot(path=str(OUT / name), full_page=False)
    print("saved", name)


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.goto(URL, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(5000)
        shot(page, "ui-home.png")

        # Fast fact-check: click the Gita suggestion chip and wait for the reply.
        chip = page.locator("button", has_text="Bhagavad Gita 2.47")
        if chip.count() > 0:
            chip.first.click()
            page.wait_for_timeout(6000)
            shot(page, "ui-chat.png")

        # Switch to the 5-agent council and run the seeded claim.
        council_tab = page.locator("label", has_text="Council")
        if council_tab.count() > 0:
            council_tab.first.click()
            page.wait_for_timeout(2500)
            seed = page.locator("textarea")
            if seed.count() > 0 and not seed.first.input_value():
                seed.first.fill("Does Bhagavad Gita 2.47 guarantee results for our actions?")
            run_btn = page.get_by_role("button", name="Convene 5-agent council")
            if run_btn.count() > 0:
                run_btn.first.click()
                page.wait_for_timeout(7000)
                page.mouse.wheel(0, 520)
                page.wait_for_timeout(800)
                shot(page, "ui-council.png")

        # Light ("Archival paper") theme on the council view.
        light = page.locator('section[data-testid="stSidebar"] label', has_text="Archival paper")
        if light.count() > 0:
            light.first.click()
            page.wait_for_timeout(3000)
            shot(page, "ui-light.png")

        browser.close()


if __name__ == "__main__":
    main()
