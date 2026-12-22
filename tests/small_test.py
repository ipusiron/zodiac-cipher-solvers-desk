import re

from preview_test import FINALE_READY, key_page, key_saved, key_store


def desk_small(browser):
    """§9.2 at 320 px, both languages. Stage 0's completed legacy record has only Z340 unstamped.
    Run on Chromium, Firefox and WebKit. No solving steps or edits to the game under test."""
    import struct

    def png(page, selector):
        with page.expect_download(timeout=20000) as delivery:
            page.click(selector)
        download = delivery.value
        assert download.failure() is None
        with download.path().open("rb") as image:
            header = image.read(24)
        assert header.startswith(b"\x89PNG\r\n\x1a\n") and header[12:16] == b"IHDR"
        width, height = struct.unpack(">II", header[16:])
        if selector == "#savePNG":
            assert width == 1500 and height > 0, (width, height)
            assert re.fullmatch(r"solvers-desk-\d{4}-\d{2}-\d{2}\.png", download.suggested_filename)
        else:
            assert (width, height) == (1200, 1500) and download.suggested_filename == "solvers-desk-keepsake.png"
            page.wait_for_function("()=>document.querySelector('.dk-png')?.naturalWidth===1200")
            assert page.is_visible(".dk-png") and page.eval_on_selector(".dk-png", "img=>img.naturalHeight") == height

    def fits(page, where):
        bounds = page.evaluate("""() => {
            const root = document.documentElement;
            const outside = [...document.querySelectorAll('.dk-card :is(button,textarea,canvas,img),#watchEnding,#savePNG')]
                .filter(el=>el.getClientRects().length && !el.closest('[hidden]'))
                .filter(el=>{const r=el.getBoundingClientRect();return r.left < -1 || r.right > innerWidth+1})
                .map(el=>el.id);
            return [root.scrollWidth,innerWidth,outside];
        }""")
        assert bounds[0] <= bounds[1] == 320 and not bounds[2], (where, bounds)

    for lang in ("ja", "en"):
        state = {**FINALE_READY, "lang": lang, "resumeCase": False, "caseView": {"at": "return", "parts": 0},
                 "done": [{"id": n, "date": "2026-12-21" if n in (5, 6) else "2026-12-20"} for n in (4, 1, 2, 5, 6)],
                 "posts": [0], "stamps": 13, "filedKeys": 3, "memoRead": [1, 2],
                 "hits": {str(n): 0 for n in (4, 1, 2, 5, 6)}, "keyHints": {"1": {"count": 1}, "2": {"count": 1, "slip": 1}},
                 "fixHints": {}, "caseHints": {}, "brief": True, "slow": True, "silent": True}
        for stamp in (False, True):
            page, errors = key_page(browser, 320, 640, touch=True, motion="reduce" if lang == "ja" else "no-preference")
            try:
                key_store(page, state)
                page.click("#topSettings")
                page.click("#review")
                page.wait_for_selector("#recapTitle")
                assert page.locator("#memory .dayPacket .inked").count() == 3
                assert page.is_enabled("#memory #caseSeal") and "Z340" in page.inner_text("#memory #caseSeal")
                assert page.is_enabled("#watchEnding") and page.is_enabled("#savePNG")
                fits(page, (lang, "record"))
                if not stamp:
                    # Enter and leave without pressing the fourth stamp. Static in JA, skip in EN.
                    page.click("#watchEnding")
                    page.wait_for_selector("#deskEnding[open]")
                    assert page.locator("#deskEnding .endCopy").count() == 4
                    if page.is_visible("#endSkip"):
                        page.click("#endSkip")
                    page.wait_for_selector("#deskEnding .endActions:not([hidden])")
                    fits(page, (lang, "ending"))
                    page.click("#endRecord")
                    page.wait_for_selector("#deskEnding", state="detached")
                    assert page.evaluate("document.activeElement.id") == "watchEnding"
                    assert key_saved(page)["stamps"] == 13 and page.is_enabled("#memory #caseSeal")
                    assert page.locator("#memory .dayPacket .inked").count() == 3
                else:
                    page.click(".dk-toggle")
                    page.click(".dk-read")
                    transcript = page.text_content(".dk-text")
                    partial = "確認できた開封数　1通以上" if lang == "ja" else "Case letters opened　At least 1"
                    assert partial in transcript and "Z340" in transcript.splitlines(), transcript
                    assert page.is_disabled(".dk-time") and page.is_enabled(".dk-dates")
                    assert not page.is_checked(".dk-dates") and "2026.12.21" not in transcript
                    assert page.eval_on_selector(".dk-sign", "el=>parseFloat(getComputedStyle(el).fontSize)") >= 16
                    fits(page, (lang, "card"))
                    page.evaluate("window.sounds.length=0")
                    page.click("#memory #caseSeal")
                    assert page.evaluate("window.sounds.filter(s=>s==='stamp').length") == 1
                    assert key_saved(page)["stamps"] == 15 and page.locator("#memory .dayPacket .inked").count() == 4
                    transcript = page.text_content(".dk-text")
                    assert partial in transcript and ("Z340　調査済" if lang == "ja" else "Z340　Reviewed") in transcript, transcript
                    assert ("調査済みの印　4個" if lang == "ja" else "Review stamps　4") in transcript
                    page.check(".dk-dates")
                    assert "2026.12.21" in page.text_content(".dk-text") and "2026.12.20" not in page.text_content(".dk-text")
                    png(page, "#savePNG")
                    png(page, ".dk-save")
                    fits(page, (lang, "PNG"))
                    page.reload()
                    page.click("#topSettings")
                    page.click("#review")
                    page.wait_for_selector("#recapTitle")
                    assert not page.locator("#memory #caseSeal").count() and page.locator("#memory .dayPacket .inked").count() == 4
                    assert page.get_attribute(".dk-toggle", "aria-expanded") == "false"
                saved = key_saved(page)
                for key in ("done", "filedKeys", "memoRead", "posts", "caseProgress", "stage"):
                    assert saved[key] == state[key], (lang, key, saved[key])
                assert not errors, errors
            finally:
                page.close()


if __name__ == "__main__":
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        for engine in (pw.chromium, pw.webkit, pw.firefox):
            browser = engine.launch()
            try:
                desk_small(browser)
                print("PASS: desk_small 320px JA/EN", engine.name)
            finally:
                browser.close()
