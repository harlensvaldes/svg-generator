"""Check the sidebar layout against an already running Studio server."""

import argparse

from playwright.sync_api import expect, sync_playwright


def no_overlap(first, second):
    a, b = first.bounding_box(), second.bounding_box()
    assert a and b, "A layout element is not visible"
    assert a["x"] + a["width"] <= b["x"] + 1, (a, b)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8765")
    parser.add_argument("--browser-executable")
    args = parser.parse_args()

    with sync_playwright() as p:
        launch = {"headless": True}
        if args.browser_executable:
            launch["executable_path"] = args.browser_executable
        browser = p.chromium.launch(**launch)
        try:
            page = browser.new_page(viewport={"width": 800, "height": 900}, reduced_motion="reduce")
            page.goto(args.url, wait_until="networkidle")
            for width in (800, 700, 601):
                page.set_viewport_size({"width": width, "height": 900})
                for side in ("left", "right"):
                    toggle = page.locator(f"#{side}-panel-toggle")
                    if toggle.get_attribute("aria-expanded") == "false":
                        toggle.click()
                    expect(toggle).to_have_attribute("aria-expanded", "true")
                left = page.locator(".left-panel")
                canvas = page.locator(".canvas-section")
                right = page.locator(".settings-panel")
                no_overlap(left, canvas)
                no_overlap(canvas, right)
                assert canvas.bounding_box()["width"] >= 260, canvas.bounding_box()
                expect(page.locator("#generate")).to_be_visible()
                page.locator("#right-panel-toggle").focus()
                page.keyboard.press("Enter")
                expect(page.locator("#right-panel-toggle")).to_have_attribute("aria-expanded", "false")
                expect(page.locator("#mini-generate")).to_be_visible()
                no_overlap(canvas, right)
                page.keyboard.press("Enter")
                expect(page.locator("#right-panel-toggle")).to_have_attribute("aria-expanded", "true")
                no_overlap(canvas, right)

            page.locator("#focus-mode").click()
            expect(page.locator(".left-panel")).to_be_hidden()
            expect(page.locator(".settings-panel")).to_be_hidden()
            assert page.locator(".canvas-section").bounding_box()["width"] >= 600
            page.locator("#exit-focus").click()
            expect(page.locator("#left-panel-toggle")).to_have_attribute("aria-expanded", "true")
            expect(page.locator("#right-panel-toggle")).to_have_attribute("aria-expanded", "true")
            print("OK: sidebars do not overlap the canvas at 601–800 px; controls and focus work")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
