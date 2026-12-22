"""Desktop, narrow and keyboard checks. IME/OSK/AT checks here are simulations only."""
from desk_test import END, EXTRA, URL, desk, desk_page, key_saved, load_record, review
from playwright.sync_api import sync_playwright


def fixture(p, lang="ja", **prefs):
    extra = {"version": 1, "generation": "ui-check", "opened": [0, 1, 2, 3],
             "unknown": [], "started": "2026-12-20", "seconds": 301}
    p.evaluate("([k,v])=>localStorage.setItem(k,JSON.stringify(v))", [EXTRA, extra])
    load_record(p, {**END, "lang": lang, "generation": extra["generation"], **prefs})
    review(p)


def showing(p, selector):
    return p.evaluate("s=>document.activeElement.matches(s)", selector)


def player_preferences(browser):
    """Use fabricated text only, in a fresh context. Never echo the name to test output."""
    for lang in ("ja", "en"):
        with desk_page(browser) as p:
            if lang == "en":
                p.tap("#lang")
                p.emulate_media(forced_colors="active")
            p.tap("#quiet")
            field = p.locator("#playerName")
            assert field.input_value() == "" and field.get_attribute("aria-describedby")
            assert ("本名や連絡先は不要です。" if lang == "ja" else "No real name") in p.inner_text("#playerNote")
            assert p.eval_on_selector("#box", "d=>d.scrollWidth<=d.clientWidth")
            initial = "あ" * 19 + "か\u3099"  # 20 graphemes
            field.fill("  " + initial + "  ")
            assert key_saved(p)["playerName"] == initial
            for invalid in (initial+"X", "a\nb", "a\u0007b", "\u202eabc", "\u200b"):
                field.fill(invalid)
                assert field.get_attribute("aria-invalid") == "true" and p.is_visible("#playerError")
                assert key_saved(p)["playerName"] == initial
            p.tap("#begin")
            assert showing(p, "#playerName")
            field.dispatch_event("compositionstart")
            field.fill("a")
            assert key_saved(p)["playerName"] == initial
            field.dispatch_event("compositionend")
            assert key_saved(p)["playerName"] == "a"
            p.tap("#begin")
            p.wait_for_selector("#senderMemo")
            p.tap("#topSettings")
            assert field.input_value() == "a"
            probe = "<i>&</i>"
            field.fill(probe)
            p.tap('[data-pace="fast"]')
            assert p.get_attribute('[data-pace="fast"]', "aria-pressed") == "true"
            assert p.eval_on_selector("#box", "d=>d.scrollWidth<=d.clientWidth")
            p.reload()
            p.tap("#quiet")
            p.wait_for_selector("#senderMemo")
            p.tap("#topSettings")
            assert field.input_value() == probe and p.is_visible('[data-pace="fast"][aria-pressed=true]')
            assert "playerName" not in desk(p)
            p.tap("#close")
            fixture(p, lang, playerName=key_saved(p)["playerName"])
            p.tap(".dk-toggle")
            assert p.input_value(".dk-sign") == probe
            assert p.evaluate("""()=>document.querySelector('.dk-sign').getBoundingClientRect().bottom
                <=document.querySelector('.dk-frame').getBoundingClientRect().top""")
            p.tap(".dk-read")
            assert probe in p.inner_text(".dk-text") and not p.locator(".dk-text i").count()
            p.fill(".dk-sign", "XXX")
            assert key_saved(p)["playerName"] == probe and "XXX" in p.inner_text(".dk-text")
            p.tap("#watchEnding")
            credit = p.locator("#deskEnding .endPlayer strong")
            assert credit.text_content() == probe and credit.locator("i").count() == 0
            p.tap("#endRecord")
            p.tap(".dk-toggle")
            assert p.input_value(".dk-sign") == probe
            p.tap("#topSettings")
            field.fill(" ")
            p.tap("#close")
            assert "playerName" not in key_saved(p)
            p.tap("#watchEnding")
            assert credit.text_content() == ("あなた" if lang == "ja" else "You")
            p.tap("#endRecord")
            p.tap("#topSettings")
            field.fill(probe)
            p.tap("#reset")
            p.tap("#eraseRecord")
            assert "playerName" not in key_saved(p)
            p.reload()
            p.tap("#quiet")
            assert field.input_value() == ""
            print("PASS player preferences, card, credits, erase and Fast at 320", lang)


def name_reset_tabs(browser):
    with desk_page(browser) as p:
        p.tap("#quiet")
        p.fill("#playerName", "aaa")
        p.tap("#begin")
        p.wait_for_selector("#senderMemo")
        other = p.context.new_page()
        other.goto(URL)
        other.tap("#quiet")
        other.wait_for_selector("#senderMemo")
        other.tap("#topSettings")
        assert other.input_value("#playerName") == "aaa"
        p.bring_to_front()
        p.tap("#topSettings")
        p.fill("#playerName", "")
        other.wait_for_function("document.querySelector('#playerName').value === ''")
        other.tap('[data-pace="fast"]')
        assert "playerName" not in key_saved(other)
        other.fill("#playerName", "bbb")
        p.wait_for_function("document.querySelector('#playerName').value.length === 3")
        p.tap("#reset")
        p.tap("#eraseRecord")
        other.wait_for_function("document.querySelector('#playerName').disabled")
        assert not other.input_value("#playerName") and "playerName" not in key_saved(other)
        other.close()
        print("PASS name changes and erase across two tabs")


def ending_playback(browser):
    with desk_page(browser) as p:
        p.set_viewport_size({"width": 1024, "height": 760})
        p.emulate_media(reduced_motion="no-preference")
        fixture(p, showGuide=True, slow=False, calm=False)
        before = desk(p)
        p.press("#watchEnding", "Enter")
        p.wait_for_selector("#deskEnding[open] #endHold")
        assert p.locator("#endFriend").count() == 1
        assert p.locator(".deskArt:visible").count() == 0 and p.locator(".endCopy").count() == 4
        start = p.evaluate("performance.now()")
        p.wait_for_selector("#deskEnding.endComplete", timeout=37000)
        duration = (p.evaluate("performance.now()") - start) / 1000
        assert 30.5 <= duration <= 36 and showing(p, ".endLine"), duration
        for repeat in (False, True):
            if repeat:
                p.keyboard.press("Enter")
                p.press("#endSkip", "Enter")
            p.press("#endRecord", "Enter")
            p.wait_for_selector("#deskEnding", state="detached")
            assert showing(p, "#watchEnding") and key_saved(p)["stamps"] == 13
            assert desk(p)["seconds"] == before["seconds"]
        print("PASS C03 playback, replay, skip, focus, stamps and elapsed", round(duration, 2))


def in_view(p, selector):
    return p.eval_on_selector(selector, """el => {
        const r=el.getBoundingClientRect(), bar=document.querySelector('#deskMarker');
        return r.height>0 && r.top>=bar.getBoundingClientRect().bottom && r.bottom<=innerHeight;
    }""")


def keepsake_desktop(browser):
    with browser.new_context(locale="ja-JP", viewport={"width":1366,"height":900}, reduced_motion="reduce") as ctx:
        p = ctx.new_page()
        p.goto(URL)
        fixture(p,"en")
        p.click(".dk-toggle")
        assert in_view(p,".dk-toggle") and in_view(p,".dk-canvas") and in_view(p,".dk-read")
        p.keyboard.press("Tab")
        assert showing(p,".dk-sign") and in_view(p,".dk-canvas")
        p.keyboard.press("Tab")
        assert showing(p,".dk-read") and in_view(p,".dk-canvas")
        p.hover(".dk-save")
        contrast = p.eval_on_selector(".dk-save", r"""el => {
            const style=getComputedStyle(el);
            const [a,b]=[style.color,style.backgroundColor].map(rgb=>{
                const [r,g,b]=rgb.match(/\d+/g).map(v=>v/255).map(v=>
                    v<=.04045 ? v/12.92 : ((v+.055)/1.055)**2.4);
                return .2126*r+.7152*g+.0722*b+.05;
            });
            return Math.max(a,b)/Math.min(a,b);
        }""")
        assert contrast>=4.5, contrast
        print("PASS keepsake desktop preview, Tab and hover contrast", round(contrast,2))


def layout_keys(browser):
    for lang in ("ja", "en"):
        with desk_page(browser) as p:
            fixture(p,lang)
            p.press(".dk-toggle","Enter")
            assert showing(p,".dk-toggle") and in_view(p,".dk-canvas") and in_view(p,".dk-read")
            p.keyboard.press("Tab")
            assert showing(p,".dk-sign") and p.get_by_role("textbox").count() == 1
            p.keyboard.press("Tab")
            assert showing(p,".dk-read")
            p.keyboard.press("Space")
            assert p.is_visible(".dk-text") and not p.locator(".dk-text").get_attribute("aria-live")
            assert in_view(p,".dk-text")
            p.keyboard.press("Shift+Tab")
            assert showing(p,"textarea.dk-sign") and p.get_by_role("textbox").count() == 1
            for w,h,zoom in [(320,640,1),(375,680,1),(768,900,1),(1024,768,1),(1440,900,1),
                             (640,320,1),(360,340,1),(720,750,2)]:
                p.set_viewport_size({"width":w,"height":h})
                p.evaluate("zoom=>document.documentElement.style.zoom=zoom",zoom)
                p.locator(".dk-sign").scroll_into_view_if_needed()
                stats = p.evaluate("""() => {
                  const range=[...document.querySelectorAll('.dk-card :is(button,textarea,label:has(input))')];
                  const field=document.querySelector('.dk-sign'), b=field.getBoundingClientRect();
                  const controls = range.every(n=>{
                    const r=n.getBoundingClientRect();
                    return r.height>=44 && r.width>=44 && r.left>=-1 && r.right<=innerWidth+1;
                  });
                  return [document.documentElement.scrollWidth<=innerWidth,
                    parseFloat(getComputedStyle(field).fontSize)>=16,controls,
                    document.elementFromPoint(b.x+b.width/2,b.y+b.height/2)===field,
                    [...document.querySelectorAll('.deskArt')].every(n=>
                      n.getAttribute('aria-hidden')==='true' && n.tabIndex<0),
                    !document.querySelector('.dk-body[aria-live],.dk-card[aria-live]')];
                }""")
                assert all(stats),(w,h,zoom,lang,stats)
            p.evaluate("document.documentElement.style.zoom=''")
            p.evaluate("""() => {
              window.notices=[];
              for (const el of document.querySelectorAll('.dk-card [role=status],.dk-card [role=alert]'))
                new MutationObserver(()=>{if(el.textContent) notices.push(el.getAttribute('role'))})
                  .observe(el,{subtree:true,childList:true,characterData:true});
            }""")
            p.keyboard.insert_text("abc\u202e")
            assert p.get_attribute(".dk-sign","aria-invalid") == "true"
            p.fill(".dk-sign", "")
            p.keyboard.press("Tab")
            assert showing(p,".dk-read")
            for sel in [".dk-dates",".dk-time",".dk-save"]:
                p.keyboard.press("Tab")
                assert showing(p,sel),sel
                if sel!=".dk-save":
                    p.keyboard.press("Space")
            with p.expect_download():
                p.keyboard.press("Enter")
            p.wait_for_function("notices.includes('status')")
            assert p.evaluate("notices")==["alert","status"], p.evaluate("notices")
            p.press(".dk-toggle","Enter")
            assert not p.is_visible(".dk-body") and showing(p,".dk-toggle")
            print("PASS E01 E02",lang,"keyboard, simulated viewport and zoom, error and save notifications")


if __name__ == "__main__":
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        try:
            player_preferences(b)
            name_reset_tabs(b)
            keepsake_desktop(b)
            layout_keys(b)
            ending_playback(b)
        finally:
            b.close()
