"""Keepsake checks for Chromium. Run beside desk_test.py and preview_test.py."""
import base64
import struct

from playwright.sync_api import sync_playwright

from desk_test import END, EXTRA, desk, desk_page, key_closed, key_saved, load_record, review
from preview_test import KEY_SOUNDS


# Inspect the actual strings passed to the drawing context, including a signature split over two lines.
# Keep the synthetic signature and transcript inside the isolated page. Report only booleans.
WATCH = r"""() => {
    const canvas = document.querySelector('.dk-canvas'), ctx = canvas.getContext('2d');
    const real = ctx.fillText;
    let words = [], fits = true;
    ctx.fillText = function(value,x,y,...rest) {
        if (value === 'ゾディアック暗号解読机' || value === 'Zodiac Cipher Solver’s Desk') {
            words = []; fits = true;
        }
        const m = this.measureText(value), matrix = this.getTransform();
        for (const dx of [-m.actualBoundingBoxLeft,m.actualBoundingBoxRight])
          for (const dy of [-m.actualBoundingBoxAscent,m.actualBoundingBoxDescent]) {
            const p = matrix.transformPoint({x:x+dx, y:y+dy});
            if (p.x < 0 || p.x > canvas.width || p.y < 0 || p.y > canvas.height) fits = false;
          }
        words.push(value);
        return real.call(this,value,x,y,...rest);
    };
    const compact = s => s.replace(/\s/gu,'');
    window.matchesCard = () => fits && words.length > 0 &&
        compact(words.join('')) === compact(document.querySelector('.dk-text').textContent);
    const probe = 'qa-' + Math.random().toString(36).slice(2,12);
    window.enterProbe = () => {
        const field = document.querySelector('.dk-sign');
        field.value='  '+probe+'  ';
        field.dispatchEvent(new Event('input',{bubbles:true}));
    };
    window.probeIntact = () => document.querySelector('.dk-sign').value.trim() === probe &&
        document.querySelector('.dk-text').textContent.includes('　'+probe+'\n');
    window.privateOnly = () => ![location.href,JSON.stringify(history.state),
        JSON.stringify(localStorage),JSON.stringify(sessionStorage)].join('').includes(probe);
}"""


def check_png(page):
    """Compare pixels after decoding the downloaded file, not just its name or its header."""
    with page.expect_download() as received:
        page.click(".dk-save")
    download = received.value
    assert download.suggested_filename == "solvers-desk-keepsake.png"
    png = download.path().read_bytes()
    assert png[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", png[16:24]) == (1200, 1500)
    assert page.evaluate("""async base64=>{
        const blob=new Blob([Uint8Array.from(atob(base64),c=>c.charCodeAt(0))],{type:'image/png'});
        const bitmap=await createImageBitmap(blob), target=document.createElement('canvas');
        target.width=1200;target.height=1500;
        const preview=document.querySelector('.dk-canvas'), png=document.querySelector('.dk-png');
        await png.decode();
        if(png.hidden || !preview.hidden || png.naturalWidth!==1200 || png.naturalHeight!==1500)return false;
        const pixels=c=>new Uint32Array(c.getContext('2d').getImageData(0,0,1200,1500).data.buffer);
        const expected=pixels(preview);
        for(const image of [bitmap,png]){
            target.getContext('2d').drawImage(image,0,0);
            if(!pixels(target).every((n,i)=>n===expected[i]))return false;
        }
        bitmap.close();
        return matchesCard();
    }""", base64.b64encode(png).decode("ascii"))


def check_signature(page, ja):
    field = page.locator(".dk-sign")
    assert page.evaluate("""() => {
        const field=document.querySelector('.dk-sign'), preview=document.querySelector('.dk-canvas');
        const r=preview.getBoundingClientRect();
        return parseFloat(getComputedStyle(field).fontSize)>=16 && Math.abs(r.width*1.25-r.height)<2 &&
          document.documentElement.scrollWidth<=innerWidth && document.querySelector('.dk-error[role=alert]') &&
          !!document.querySelector('.dk-status[role=status]');
    }""")
    for value in ("", " 　", "あ"*20, "e\u0301"*20, "🎨"*20, "W"*20, "<b>AB</b>"):
        field.fill(value)
        assert not page.is_disabled(".dk-save") and page.evaluate("matchesCard()")
        assert page.evaluate("""fallback=>{
            const input=document.querySelector('.dk-sign').value.trim();
            const text=document.querySelector('.dk-text');
            return !text.childElementCount && text.textContent.includes('　'+(input||fallback)+'\\n');
        }""", "あなた" if ja else "You")
    check_png(page)
    for bad in ("あ"*21, "e\u0301"*21, "\u200b", "\u202eX", "x\ny", "x\ty"):
        field.fill(bad)
        assert page.is_disabled(".dk-save") and page.is_hidden(".dk-canvas")
        assert field.get_attribute("aria-invalid") == "true" and page.text_content(".dk-error")
    # An overlong intermediate conversion must not show an error until the IME commits.
    page.evaluate("enterProbe()")
    field.evaluate("e=>e.dispatchEvent(new CompositionEvent('compositionstart',{bubbles:true}))")
    assert page.is_disabled(".dk-save") and not page.text_content(".dk-error")
    field.evaluate("""e=>{
        e.value='い'.repeat(21);
        e.dispatchEvent(new InputEvent('input',{isComposing:true,bubbles:true}));
    }""")
    assert page.is_disabled(".dk-save") and not page.text_content(".dk-error")
    field.evaluate("e=>e.dispatchEvent(new CompositionEvent('compositionend',{bubbles:true}))")
    assert page.is_disabled(".dk-save") and page.text_content(".dk-error")
    page.evaluate("enterProbe()")
    assert page.evaluate("probeIntact() && privateOnly() && matchesCard()")


def check_choices(page, ja):
    for dates, time in ((False, False), (True, False), (False, True), (True, True)):
        page.set_checked(".dk-dates", dates)
        page.set_checked(".dk-time", time)
        assert page.evaluate("""({dates,time,ja})=>{
            const s=document.querySelector('.dk-text').textContent;
            return ['2026.12.20','2026.12.21'].every(date=>s.includes(date)===dates) &&
                s.includes(ja?'約5分':'About 5 min')===time && probeIntact() && privateOnly() && matchesCard();
        }""", {"dates": dates, "time": time, "ja": ja})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.click("#topSettings" if page.is_visible("#topSettings") else "#settings")
    page.click("#creature")
    page.click("#close")
    key_closed(page)
    assert page.evaluate("""name=>!document.querySelector('.dk-text').textContent.includes(name) &&
        matchesCard() && probeIntact() && privateOnly()""", "ミジンコ" if ja else "Daphnia")
    assert page.is_checked(".dk-time") and page.is_checked(".dk-dates")


def check_failure(page, ja):
    # Only this card's canvas fails. The detailed image must still use its original path.
    page.eval_on_selector(".dk-canvas", "c=>{c.toBlob=cb=>cb(null)}")
    page.click(".dk-save")
    assert ("画像を作れませんでした" if ja else "Couldn’t create") in page.inner_text(".dk-status")
    assert page.is_enabled(".dk-save") and page.evaluate("matchesCard() && probeIntact() && privateOnly()")
    with page.expect_download() as received:
        page.click("#savePNG")
    detail = received.value
    assert detail.suggested_filename != "solvers-desk-keepsake.png"
    with detail.path().open("rb") as stream:
        assert struct.unpack(">I", stream.read(20)[16:20])[0] == 1500
    page.eval_on_selector(".dk-canvas", "c=>{delete c.toBlob}")
    check_png(page)
    assert page.evaluate("privateOnly()")


def check_card(browser):
    for lang in ("ja", "en"):
        ja = lang == "ja"
        with desk_page(browser) as p:
            extra = {"version": 1, "generation": "card-fixture", "opened": [0, 1, 2, 3],
                     "unknown": [], "started": "2026-12-20", "seconds": 301}
            p.evaluate("([k,v])=>localStorage.setItem(k,JSON.stringify(v))", [EXTRA, extra])
            load_record(p, {**END, "lang": lang, "generation": extra["generation"]})
            review(p)
            p.wait_for_selector("#memory .dk-toggle")
            assert p.locator("#memory .dk-card").count() == 1 and not p.is_visible(".dk-body")
            assert p.evaluate("!!document.querySelector('#pngstatus + .dk-card')")
            p.evaluate(WATCH)
            p.evaluate(KEY_SOUNDS)
            # Stamp with the preview open, then repeat the same update with the panel initially closed.
            if ja:
                p.click(".dk-toggle")
                p.click(".dk-read")
                assert p.evaluate("matchesCard() && document.querySelector('.dk-text').textContent.includes('Z340\\n')")
                p.evaluate("enterProbe()")
            p.click("#caseSeal")
            assert p.evaluate("window.sounds.filter(s=>s==='stamp').length") == 1
            assert key_saved(p)["stamps"] == 15 and p.locator("#memory .fileMail .inked").count() == 4
            assert desk(p)["opened"] == extra["opened"]
            if ja:
                assert p.evaluate("probeIntact() && matchesCard()")
            else:
                p.press(".dk-toggle", "Enter")
                p.press(".dk-read", "Enter")
            assert p.evaluate("""label=> ['Z408','Z340','Z13','Z32'].every(code=>
                document.querySelector('.dk-text').textContent.includes(code+'　'+label)) && matchesCard()""",
                              "調査済" if ja else "Reviewed")
            check_signature(p, ja)
            check_choices(p, ja)
            check_failure(p, ja)
            p.click(".dk-toggle")
            assert p.evaluate("""()=>!document.querySelector('.dk-sign').value &&
                !document.querySelector('.dk-text').textContent && !document.querySelector('.dk-canvas').width &&
                !document.querySelector('.dk-png').hasAttribute('src') && privateOnly()""")
            p.click(".dk-toggle")
            assert not p.is_checked(".dk-time") and not p.is_checked(".dk-dates") and p.is_hidden(".dk-text")
            p.evaluate("enterProbe()")
            p.click("#watchEnding")
            p.click("#endRecord")
            assert p.is_hidden(".dk-body") and p.evaluate("!document.querySelector('.dk-sign').value && privateOnly()")
            p.click("#toTable")
            assert p.locator("#memory .dk-card").count() == 0
    # A legacy save has a real finale date but no trustworthy start or total time.
    with desk_page(browser) as p:
        load_record(p, END)
        review(p)
        p.click(".dk-toggle")
        assert p.is_disabled(".dk-time") and p.is_visible(".dk-missing")
        p.check(".dk-dates")
        p.click(".dk-read")
        assert p.evaluate("""()=>{
            const t=document.querySelector('.dk-text').textContent;
            return t.includes('2026.12.21') && !t.includes('調査開始') && !t.includes('机を開いていた時間');
        }""")
        # A delayed blob from a panel just closed must never trigger a download.
        downloads = []
        p.on("download", lambda _: downloads.append(True))
        p.eval_on_selector(".dk-canvas", "c=>{c.toBlob=cb=>{window.completeLater=cb}}")
        p.click(".dk-save")
        assert p.get_attribute(".dk-save", "aria-busy") == "true"
        p.click(".dk-toggle")
        p.evaluate("completeLater(new Blob(['x'],{type:'image/png'}))")
        p.click(".dk-toggle")
        assert not downloads and p.is_hidden(".dk-png") and not p.text_content(".dk-status")
    print("PASS B03/D03/D04: stamp, signature, image, options, detailed save, failure recovery and cleanup")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            check_card(browser)
        finally:
            browser.close()
