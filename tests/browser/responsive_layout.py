"""Check the sidebar layout against an already running Studio server."""

import argparse

from playwright.sync_api import expect, sync_playwright


def no_overlap(first, second):
    a, b = first.bounding_box(), second.bounding_box()
    assert a and b, "A layout element is not visible"
    assert a["x"] + a["width"] <= b["x"] + 1, (a, b)


def above(first, second):
    a, b = first.bounding_box(), second.bounding_box()
    assert a and b, "A layout element is not visible"
    assert a["y"] + a["height"] <= b["y"] + 1, (a, b)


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

            page.set_viewport_size({"width": 390, "height": 600})
            above(page.locator(".canvas-section"), page.locator(".left-panel"))
            above(page.locator(".left-panel"), page.locator(".settings-panel"))
            # Both panel contents must remain reachable at a short height.
            page.locator("#generate").scroll_into_view_if_needed()
            expect(page.locator("#generate")).to_be_visible()

            # The actual mask controls remain usable and the image fits above
            # them even when the two sidebars leave a narrow central canvas.
            page.locator("#view-tab-mask").click()
            mask = page.locator("#mask-panel")
            expect(mask).to_be_visible()
            for width in (800, 700, 601):
                page.set_viewport_size({"width": width, "height": 900})
                page.locator("#zoom-fit").click()
                above(page.locator("#artboard"), mask)
                expect(page.locator("#threshold")).to_be_visible()
            # On phones, expanded sidebars stack below the canvas. Their
            # collapsed controls remain beside it and never overlap it.
            for width in (600, 390, 320):
                page.set_viewport_size({"width": width, "height": 900})
                left = page.locator(".left-panel")
                canvas = page.locator(".canvas-section")
                right = page.locator(".settings-panel")
                above(canvas, left)
                above(left, right)
                assert canvas.bounding_box()["width"] >= width - 2
                for side in ("left", "right"):
                    toggle = page.locator(f"#{side}-panel-toggle")
                    toggle.click()
                    expect(toggle).to_have_attribute("aria-expanded", "false")
                no_overlap(left, canvas)
                no_overlap(canvas, right)
                expect(page.locator("#mini-generate")).to_be_visible()
                page.locator("#zoom-fit").click()
                above(page.locator("#artboard"), mask)
                expect(page.locator("#threshold")).to_be_visible()
                for side in ("left", "right"):
                    toggle = page.locator(f"#{side}-panel-toggle")
                    toggle.click()
                    expect(toggle).to_have_attribute("aria-expanded", "true")
                above(canvas, left)
                above(left, right)

            page.locator("#focus-mode").click()
            expect(page.locator(".left-panel")).to_be_hidden()
            expect(page.locator(".settings-panel")).to_be_hidden()
            assert page.locator(".canvas-section").bounding_box()["width"] >= 318
            page.locator("#exit-focus").click()
            expect(page.locator("#left-panel-toggle")).to_have_attribute("aria-expanded", "true")
            expect(page.locator("#right-panel-toggle")).to_have_attribute("aria-expanded", "true")

            # Exercise the same layout in the color editor using generated layers.
            page.set_viewport_size({"width": 601, "height": 900})
            page.locator("#left-panel-toggle").click()
            page.locator("#generate").click()
            expect(page.locator("#view-tab-result")).to_be_enabled(timeout=180000)
            page.locator("#view-tab-result").click()
            page.locator("#toggle-color-editor").click()
            color = page.locator("#color-groups-panel")
            expect(color).to_be_visible()
            for width in (800, 700, 601):
                page.set_viewport_size({"width": width, "height": 900})
                page.locator("#zoom-fit").click()
                above(page.locator("#artboard"), color)
            page.set_viewport_size({"width": 390, "height": 900})
            page.locator("#right-panel-toggle").click()
            page.locator("#zoom-fit").click()
            above(page.locator("#artboard"), color)
            expect(page.locator("#analyze-color-groups")).to_be_visible()
            print("OK: sidebars, focus, mask and color layout at 320–800 px")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
