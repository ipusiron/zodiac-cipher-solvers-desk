"""Day140 optional assets, Chromium. Run with python -B optional_test.py.
Only the isolated browser sees a missing response. No files in the prototype are changed.
"""
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright


OPTIONAL = ("record.js", "desk-art.js", "desk-art.css", "gestures.js", "gestures.css",
            "chapter-end.js", "card.js", "card.css")
SITE = "http://127.0.0.1"
KEY = "hlo.solverstable.preview.1"


def assets():
    folder = Path(__file__).resolve().parent
    complete = json.loads((folder / "fixtures" / "complete.json").read_text(encoding="utf-8"))
    assert complete["stage"] == 6 and complete["stamps"] == 13
    return folder.parent, complete


def optional_ui(browser, cases=OPTIONAL):
    root, complete = assets()
    for missing in cases:
        failures, errors = [], []
        context = browser.new_context(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce",
                                      accept_downloads=True, service_workers="block")
        try:
            def serve(route):
                # A private, intercepted origin: no server, outbound request or user profile.
                request = route.request
                path = (root / unquote(urlsplit(request.url).path).lstrip("/")).resolve()
                if not request.url.startswith(SITE + "/") or not path.is_relative_to(root) or not path.is_file():
                    errors.append(("unexpected request", request.url))
                    return route.abort()
                if path == root / missing:
                    return route.abort("failed")
                return route.fulfill(path=path)

            def console(msg):
                if msg.type == "error":
                    if msg.location.get("url") == SITE + "/" + missing and "net::ERR_FAILED" in msg.text:
                        return
                    errors.append(msg.text)
                if msg.type == "warning" and "Day140 /" in msg.text:
                    errors.append(msg.text)

            context.route("**/*", serve)
            page = context.new_page()
            page.set_default_timeout(6000)
            page.on("requestfailed", lambda req: failures.append(req.url))
            page.on("console", console)
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.add_init_script("localStorage.setItem(" + json.dumps(KEY) + "," + json.dumps(json.dumps(complete)) + ")")
            page.goto(SITE + "/index.html")
            assert failures == [SITE + "/" + missing], (missing, failures, errors)
            assert page.is_visible("#resumePlace"), missing
            page.click("#topSettings")
            page.click("#review")
            page.wait_for_selector("#recapTitle")
            assert page.locator("#caseSeal").count() == 1 and page.is_visible("#watchEnding"), missing
            assert page.is_visible(".dk-toggle") == (missing not in ("record.js", "card.js", "card.css")), missing
            with page.expect_download() as capture:
                page.click("#savePNG")
            png = capture.value
            assert png.suggested_filename.startswith("solvers-desk-") and png.suggested_filename != "solvers-desk-keepsake.png"
            with png.path().open("rb") as stream:
                header = stream.read(24)
            assert header[:8] == b"\x89PNG\r\n\x1a\n" and int.from_bytes(header[16:20], "big") == 1500, missing
            page.click("#watchEnding")
            page.wait_for_selector("#deskEnding[open] #endRecord")
            assert page.locator("#deskEnding .endCopy").count() == 4, missing
            page.click("#endRecord")
            page.wait_for_selector("#deskEnding", state="detached")
            assert page.is_visible("#savePNG") and page.evaluate("document.activeElement.id") == "watchEnding", missing
            assert page.evaluate("key => JSON.parse(localStorage.getItem(key)).stamps", KEY) == 13, missing
            page.click("#toTable")
            assert page.is_visible("#resumePlace"), missing
            page.click("#quiet")
            page.wait_for_selector("#paperTitle")
            assert page.locator('#letters [aria-current="step"]').get_attribute("data-doc") == "6", missing
            assert page.is_visible("#helper") and page.is_visible("#helper img"), missing
            if missing in ("gestures.js", "gestures.css"):
                assert not page.locator(".df-actor").count(), missing
            if missing in ("record.js", "desk-art.js", "desk-art.css"):
                assert not page.locator(".deskArt:visible").count(), missing
            assert failures == [SITE + "/" + missing] and not errors, (missing, failures, errors)
            print("PASS:", missing, "missing; review, 1500 px PNG, four copies, ending, return", flush=True)
        finally:
            context.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            optional_ui(browser)
        finally:
            browser.close()
