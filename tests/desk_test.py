"""Stage 1 browser checks, next to preview_test.py. Use only disposable contexts."""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

from playwright.sync_api import sync_playwright

from preview_test import PRACTICE_READY, URL, key_closed, key_saved, key_until


MAIN = "hlo.solverstable.preview.1"
EXTRA = MAIN + ".desk.v1"
# The relevant fields of the two legacy saves in the stage 0 memo. Neither has the extra key.
MID = {**PRACTICE_READY, "stage": 2, "brief": True, "silent": True, "memoRead": [1, 2],
       "done": [{"id": i, "date": "2026-12-20"} for i in (4, 1)], "keyHints": {"2": {"count": 1}},
       "caseProgress": 2, "caseView": {"at": "hardens", "parts": 0}, "filedKeys": 1}
END = {**MID, "stage": 6, "caseProgress": 8, "caseView": {"at": "return", "parts": 0},
       "done": [{"id": i, "date": "2026-12-21"} for i in (4, 1, 2, 5, 6)],
       "posts": [0], "stamps": 13, "filedKeys": 3}


@contextmanager
def desk_page(browser, *, clock=False):
    ctx = browser.new_context(locale="ja-JP", viewport={"width": 320, "height": 700}, has_touch=True,
                              reduced_motion="reduce", timezone_id="Asia/Tokyo")
    errors = []
    try:
        ctx.set_default_timeout(5000)
        ctx.on("weberror", lambda err: errors.append(str(err.error)))
        ctx.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page = ctx.new_page()
        if clock:
            page.clock.install(time=datetime(2026, 12, 20, 23, 58, tzinfo=timezone(timedelta(hours=9))))
        page.goto(URL)
        assert page.evaluate("!!globalThis.DeskRecord?.create"), "record.js did not load"
        yield page
        assert not errors, errors
    finally:
        ctx.close()


def load_record(page, state):
    """Seed the game record only. Leave the incremental desk record in place across reloads."""
    page.evaluate("([k,v])=>localStorage.setItem(k,JSON.stringify(v))", [MAIN, state])
    page.reload()


def desk(page):
    return page.evaluate("k=>JSON.parse(localStorage.getItem(k))", EXTRA)


def hidden(page, value):
    # Headless tabs can all report visible and focused at once. Change the visibility signal explicitly.
    page.evaluate("""flag=>{
        Object.defineProperties(document,{
          hidden:{configurable:true,value:flag},
          visibilityState:{configurable:true,value:flag?'hidden':'visible'}
        });
        document.dispatchEvent(new Event('visibilitychange'));
    }""", value)


def review(page):
    page.click("#topSettings")
    page.click("#review")
    page.wait_for_selector("#recapTitle")


def starts_and_letters(browser):
    """B01 and B02. The transition to the stamp uses a fixture, keeping the same three opened papers."""
    for lang in ("ja", "en"):
        for case_first in (False, True):
            with desk_page(browser) as p:
                if lang == "en":
                    p.click("#lang")
                p.click("#archive")
                p.click('#boxBody [data-archive="0"]')
                p.click("#close")
                key_closed(p)
                p.click("#quiet")
                p.wait_for_selector("#beginCase")
                assert desk(p) is None, "the cover, archive and welcome page are outside the desk"
                p.click("#beginCase" if case_first else "#begin")
                p.wait_for_selector("#caseEnter" if case_first else "#senderMemo")
                assert not key_saved(p)["done"] and not key_saved(p)["stamps"]
                fresh = desk(p)
                assert fresh and fresh["version"] == 1 and fresh["started"] and not fresh["unknown"], fresh
                assert fresh["opened"] == []
                if not case_first:
                    continue
                p.click("#caseEnter")
                p.click("#caseNext")
                if p.is_visible("#readNotes"):
                    p.click("#readNotes")
                    p.click("#openReminder")
                assert not desk(p)["opened"]
                for selector in ('[data-paper="2"]', '[data-paper="0"]', "#pageBack", "#pageForward", '[data-paper="1"]'):
                    p.click(selector)
                    assert desk(p)["opened"] == [0] and key_saved(p)["stamps"] == 0, selector
                assert p.locator(".clipping img").count() == 3
                # Resume at the same letter's review page without completing the intervening puzzle.
                load_record(p, {**key_saved(p), "caseView": {"at": "hardens", "parts": 0},
                                "resumeCase": True, "caseProgress": 2, "stamps": 0})
                p.click("#quiet")
                p.click("#caseKey")
                p.wait_for_selector("#box[open] .keyBook")
                p.click("#close")
                key_closed(p)
                assert key_saved(p)["filedKeys"] == 1 and key_saved(p)["stamps"] == 0
                assert desk(p)["opened"] == [0] and p.is_hidden("#caseNext")
                p.click("#caseSeal")
                assert key_saved(p)["stamps"] == 1 and desk(p)["opened"] == [0]
                p.click("#caseNext")
                p.wait_for_selector('#story[data-scene="hold"]')
                for selector in (None, "#pageBack", "#pageForward", "#lang", "#titleHome"):
                    if selector:
                        p.click(selector)
                    assert desk(p)["opened"] == [0, 1] and key_saved(p)["stamps"] == 1, selector
                p.reload()
                p.click("#quiet")
                p.wait_for_selector('#story[data-scene="hold"]')
                assert desk(p)["opened"] == [0, 1] and key_saved(p)["stamps"] == 1
                assert desk(p)["generation"] == fresh["generation"] and not key_saved(p)["done"]
    print("PASS B01/B02: both starts, papers and history, filing, one stamp and two letters in both languages")


def elapsed_time(browser):
    """D01. Real UI and storage with an accelerated clock. Supply the completed save for the last scene."""
    with desk_page(browser, clock=True) as p:
        p.click("#quiet")
        p.click("#begin")
        p.wait_for_selector("#senderMemo")
        assert desk(p)["started"] == "2026-12-20"
        p.clock.run_for(120_000)
        hidden(p, True)
        first = desk(p)["seconds"]
        assert abs(first - 120) < 2, first
        p.clock.fast_forward(600_000)
        assert desk(p)["seconds"] == first
        hidden(p, False)
        p.clock.run_for(180_000)
        p.click("#archive")
        p.wait_for_selector("#box[open]")
        elapsed = desk(p)["seconds"]
        assert abs(elapsed - 300) < 3, elapsed
        p.clock.run_for(35_000)
        assert desk(p)["seconds"] == elapsed
        p.click("#close")
        key_closed(p)
        p.click("#titleHome")
        # The end date comes from the main record. No clock value is written by the test.
        today = p.evaluate("new Date().toLocaleDateString('sv-SE')")
        assert today == END["done"][-1]["date"]
        load_record(p, {**key_saved(p), **END})
        review(p)
        last = desk(p)
        p.clock.run_for(120_000)
        assert desk(p) == last and abs(last["seconds"] - 300) < 4, last
        assert last["started"] == "2026-12-20" and key_saved(p)["done"][-1]["date"] == today
        assert p.evaluate("n=>DeskRecord.formatTime(n)", last["seconds"]) == "約5分"
    print("PASS D01: two dates, about five minutes, no time in background, archive or recap")


def older_records(browser):
    """B01/D02. Unknown past times stay unknown even after the next actual visit."""
    for state, opened, damaged in ((MID, [0], False), (END, [1], False), (END, [1], True)):
        with desk_page(browser) as p:
            if damaged:
                p.evaluate("k=>localStorage.setItem(k,'{broken')", EXTRA)
            load_record(p, state)
            if state is END:
                review(p)
                with p.expect_download() as image:
                    p.click("#savePNG")
                assert image.value.failure() is None
                p.click("#toTable")
            p.click("#quiet")
            p.wait_for_selector('#lesson[data-key="2"]' if state is MID else "#graph .bar")
            read = desk(p)
            assert read and read["started"] is None and set(read["unknown"]) == {"started", "seconds", "opened"}, read
            assert read["opened"] == opened
            actual = key_saved(p)
            for k in ("stage", "done", "posts", "stamps", "filedKeys"):
                assert actual[k] == state[k], k
    with desk_page(browser) as p:
        p.evaluate("""k=>{
            const set=Storage.prototype.setItem;
            Storage.prototype.setItem=function(key,value){
                if(key===k)throw new DOMException('denied','QuotaExceededError');
                return set.call(this,key,value);
            };
        }""", EXTRA)
        p.click("#quiet")
        p.click("#begin")
        p.wait_for_selector("#senderMemo")
        assert desk(p) is None and key_saved(p)["intro"]
        assert p.inner_text("#notice").count("追加の記録") == 1
        p.click("#lang")
        assert p.inner_text("#notice").count("Extra details") == 1 and key_saved(p)["lang"] == "en"
    print("PASS B01/D02: mid-practice, completed, damaged and unwritable extra saves")


def erase_and_tabs(browser):
    """D02. Two tabs share a context and a clock. Only the designated visible tab may accrue time."""
    with desk_page(browser, clock=True) as p:
        p.click("#quiet")
        p.click("#begin")
        p.wait_for_selector("#senderMemo")
        original = desk(p)["generation"]
        p.clock.run_for(30_000)
        hidden(p, True)
        other = p.context.new_page()
        other.goto(URL)
        other.click("#quiet")
        other.wait_for_selector("#senderMemo")
        p.clock.run_for(60_000)
        hidden(other, True)
        assert abs(desk(p)["seconds"] - 90) < 4, desk(p)
        p.bring_to_front()
        hidden(p, False)
        p.click("#topSettings")
        p.click("#reset")
        p.clock.run_for(800)
        p.click("#eraseRecord")
        key_closed(p)
        cleared = key_saved(p)
        assert not cleared["intro"] and cleared["generation"] != original and desk(p) is None
        hidden(other, False)
        other.click("#lang")
        p.clock.run_for(35_000)
        assert desk(p) is None and key_saved(p) == cleared
        other.close()
        p.bring_to_front()
        assert desk(p) is None and key_saved(p) == cleared
        p.click("#quiet")
        p.click("#beginCase")
        p.wait_for_selector("#caseEnter")
        reset = desk(p)
        assert reset["generation"] == cleared["generation"] and not reset["opened"] and reset["seconds"] < 2
    print("PASS D02: one timer across tabs, erase generations, stale tab close and new visit")


def run_desk(browser):
    starts_and_letters(browser)
    elapsed_time(browser)
    older_records(browser)
    erase_and_tabs(browser)


if __name__ == "__main__":
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        try:
            run_desk(chromium)
        finally:
            chromium.close()
