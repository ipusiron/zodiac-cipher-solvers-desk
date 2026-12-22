"""Local Day140 smoke checks. Run with Python Playwright and Chromium installed.
Uses a fresh profile and local file only. No dependencies for the game itself.
"""
from collections import Counter
import csv
import json
from pathlib import Path
import re
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
URL = (ROOT / "index.html").as_uri()
# The note at the top of #proof: its text, up to the first element that is not a number kept with its unit
# (table.js keepUnits wraps 15行目 and the like in span.unbroken, so the note is no longer one text node).
NOTE_TEXT = """(() => { let s = ''; for (const n of document.getElementById('proof').childNodes) {
    if (n.nodeType === 3 || n.classList?.contains('unbroken')) s += n.textContent; else break } return s })()"""


def proof(page, stage, target, peak, letters, pairs):
    data = page.evaluate("s => PAPERS[s]", stage)
    sheet = data["sheet"]
    order = data["order"]
    assert sorted(order) == list(range(len(sheet)))
    if stage == 6:
        with (ROOT / "tests/fixtures/z340_readorder.tsv").open(encoding="utf-8") as src:
            rows = list(csv.DictReader(src, delimiter="\t", quoting=csv.QUOTE_NONE))
        assert order == [(int(row["row"])-1)*17 + int(row["col"])-1 for row in rows]
        assert [sheet[i] for i in order] == [row["symbol"] for row in rows]
        assert [data["key"][sheet[i]] for i in order] == [row["letter"] for row in rows]
    scores = []
    for gap in range(1, 31):
        counts = Counter(zip(sheet, sheet[gap:]))
        scores.append(sum(n-1 for n in counts.values()))
    assert scores[target-1] == peak == max(scores) and scores.count(peak) == 1
    assert page.locator(".bar").evaluate_all("bs => bs.map(b => +b.getAttribute('aria-label').match(/[0-9]+/g)[1])") == scores
    if stage == 6:
        assert scores[4] == 30 and scores[10] == 13
        # H28 (b): the row reading is the answer to the opening question, shown once a choice is made. The old
        # assumption ("for a long time, many people thought…") comes with the answer, not before the question (V1-9).
        assert "IRONCAOOI" not in page.inner_text("#premise") and "長いあいだ" not in page.inner_text("#premise")
        assert not page.locator("#premise .chapterLead").count()
        page.click('[data-row="no"]')
        assert "IRONCAOOI" in page.inner_text("#premise")
        assert page.inner_text("#rowNote").endswith("長いあいだ、多くの人は、Z340もZ408と同じく、順番の入れ替えはないと考えていました。")
        page.click('[data-p="5"]')
        assert "IAEMENAIS" in page.inner_text("#reading")
        assert page.is_hidden("#commit")
        page.click("#compare")
        assert page.input_value("#range") == "5"
        page.click(f'[data-p="{target}"]')
    else:
        page.click(f'[data-p="{target}"]')
    assert page.locator("#experiment").is_visible()
    if stage == 5:
        # Design 3.3, the owner's decision 4 (12/20 evening): the ? tiles and the guess on the second P are only for a
        # player who has not met homophonic substitution (neither Practice 3 nor Z408's guess done). Others read the
        # telegram's letters at once, from the key of Practice 3 or the one the desk prepared.
        record = json.loads(page.evaluate("localStorage.getItem('hlo.solverstable.preview.1')"))
        met = any(d["id"] == 2 for d in record["done"]) or record.get("caseProgress", 0) >= 2
        # The reading's row (the answer to the guess on reading across, over the graph, has one too).
        assert page.is_hidden("#commit") and page.locator("#reading .signalRow svg").count() == 8
        assert ("PEOPLEON" in page.text_content("#experiment")) == met
        page.click("#traceTypes button:last-of-type")
        assert page.locator(".sampled").evaluate_all("es=>es.map(el=>Number(el.dataset.index))") == list(range(0,136,17))
        page.click("#traceTypes button:first-of-type")
        if met:
            assert not page.locator("[data-decode]").count() and not page.locator("#decodePair").count()
        else:
            page.click('[data-decode="0"]')
            assert page.inner_text('[data-decode="0"] b') == "P" and page.inner_text('[data-decode="3"] b') == "?"
            page.click('[data-decode="3"]')
            assert page.inner_text('[data-decode="3"] b') == "P"
            same = "同じ英字" if page.locator("html").get_attribute("lang") == "ja" else "same letter"
            assert same in page.inner_text("#response")
            assert re.search("これが同音換字です|This is homophonic substitution", page.inner_text("#response .observation"))
            page.click("#decodePair")
        assert "".join(page.locator("#reading .signalRow b").all_text_contents()) == "PEOPLEON"
        assert "CE" in page.inner_text("#reading")
        assert "P" in page.inner_text(".twoSigns")
        assert page.locator(".twoSigns .signChip").count() == 2
        assert page.locator("#reading .pairSign .signChip svg").count() == 2
    if stage == 4:
        assert page.locator(".sample").count() == 7
    if stage in (4, 5):
        assert page.is_hidden("#commit")
        assert "続きを読む" not in page.inner_text("#goal") and "Read on" not in page.inner_text("#goal")
        page.click('[data-p="9"]')
    assert page.locator("#response [data-choice]").count() == 2
    assert not page.locator("#response [aria-pressed=true]").count()
    # A1 (the owner, 12/21): a card shows the opening of its reading, so it ends in "…".
    assert page.inner_text(f'[data-choice="{target}"] code') == {
        4: "THESHIP…", 5: "PEOPLEON…", 6: "IHOPEYOUA…"}[stage]
    order_before = page.locator(".slip code").all_text_contents()
    other = 5 if stage == 6 else 9
    page.click(f'[data-choice="{other}"]')
    assert page.is_visible("#response .checkedGap")
    if stage == 6:
        assert re.search("偶然|chance", page.inner_text("#response .observation"))
    assert page.locator(".slip code").all_text_contents() == order_before
    page.click(f'[data-choice="{target}"]')
    if stage == 6:
        assert page.is_visible("#foldTitle") and not page.is_visible("#skip")
        assert page.locator("#gridBox .division").evaluate("e => getComputedStyle(e).visibility") == "hidden"
        assert page.is_hidden("#sectionNote")
        assert page.locator("#fold [data-fold]").evaluate_all("bs => bs.map(b => b.dataset.fold)") == ["10", "9"]
        assert "代表" not in page.inner_text("#fold") and "representative" not in page.inner_text("#fold")
        page.click('[data-fold="10"]')
        # Going down the whole paper, as in practice: row 10 column 2, then row 11 column 4 (U). The first eleven
        # letters of a longer reading end in "…" (A1).
        assert page.inner_text("#foldOutcome .type") == "I HOPE YOU AAU…"
        assert not page.is_visible("#readNine")
        page.click("#lang")
        assert page.inner_text("#foldOutcome .type") == "I HOPE YOU AAU…"
        page.click("#lang")
        page.locator('[data-fold="9"]').press("Enter")
        assert page.inner_text("#foldOutcome .type") == "I HOPE YOU ARE…"
        assert [v[-1] for v in page.locator("#foldOutcome .foldKey span").all_text_contents()] == list("ARE")
        page.click("#readNine")
    assert page.is_visible("#pause")
    page.click("#pause")
    if stage == 4:
        for jump, needle in (("1", "14＝13＋1"), ("8", "反対側の端"), ("81", "予想どおり")):
            page.select_option("#jump", jump)
            assert needle in page.inner_text("#proof"), jump
        page.select_option("#jump", "1")
        page.click("#prev")
    if stage == 6:
        # From the wrap page the reading waits at letter 0 (H5), so the click above is Play: 64 ms later the reading goes
        # to letter 1 and waits there. Forward 1 right after Play raced that tick (letter 2 when the tick came first).
        # Wait for letter 1 and go back to 0, as Practice 1 does above, so that Forward 1 starts from 0.
        page.wait_for_function("() => document.getElementById('counter').textContent.startsWith('1 / ')")
        page.click("#prev")
        assert page.inner_text("#counter").startswith("0 / ")
    page.click("#step")
    assert page.inner_text("#counter").startswith("1 / ")
    if stage == 5:
        assert re.search("17 ?[＝=] ?15 ?[＋+] ?2", page.inner_text("#proof"))
    if stage == 6:
        assert page.locator("#gridBox .division").evaluate("e => getComputedStyle(e).visibility") == "visible"
        assert page.is_visible("#sectionNote") and re.search("区画|section", page.inner_text("#proof"))
    page.click("#prev")
    assert page.inner_text("#counter").startswith("0 / ")
    page.click("#step")
    page.click("#lang")
    assert page.inner_text("#counter").startswith("1 / ")
    page.click("#skip")
    assert page.locator(".cell.decoded").count() == len(sheet)
    actual = page.text_content("#translated")
    assert re.sub("[^A-Z]", "", actual) == "".join(data["key"][sheet[i]] for i in order)
    assert "".join(page.locator("#translated .target").all_text_contents()) == letters
    assert "".join(page.locator("#proofStrip mark").all_text_contents()) == letters
    assert page.locator("#proofStrip small").all_text_contents() == pairs
    if stage != 4:
        page.click("#flipPaper")
        assert page.locator("#gridBox.showCipher").count() == 1
    assert page.locator(".translation").count() == 1
    if stage == 6:
        assert page.is_visible("#spellNote") and not page.locator("#translated #spellNote").count()
        assert "340" in page.inner_text("#conclusion .verdict")
        assert not page.locator("#conclusion .finishTurn").count()
        page.click(".translation summary")
        assert "死" in page.inner_text(".translation")
        assert page.locator(".endings mark").all_text_contents() == ["LIFE IS", "LIFE IS"]
        # The three exceptions wait for the player's own fix (E10): a slider for row 15, a switch for the six
        # row-10 symbols, two switches for the last rows. Before / after, the reason and the finder come after it.
        # Until each exception is fixed, the paper and the running text show the reading as it stands (V-round 2):
        # 249 reads row 15 as written and stands on row 15, column 4 (cell 241); 301 has the six row-10 symbols on
        # the diagonal, so all 306 cells of the first two sections are read and the last is row 18, column 16
        # (cell 304); 307 reads the last rows diagonally and stands on row 19, column 1 (cell 306).
        unfixed = {249: (249, 241), 301: (306, 304), 307: (307, 306)}
        running = lambda: re.sub(r"\s+", " ", page.evaluate(
            "[...document.querySelectorAll('#translated .word')].map(w => [...w.querySelectorAll('.character.shown')].map(c => c.textContent).join('')).filter(Boolean).join(' ')"))
        for idx in (249, 17, 84, 10, 301, 307):
            page.select_option("#jump", str(idx))
            decoded, active = unfixed.get(idx, (idx, order[idx - 1]))
            assert page.locator(".cell.decoded").count() == decoded, idx
            assert page.locator(".cell.active").get_attribute("data-index") == str(active), idx
            assert page.locator("#pause").is_visible()
            assert page.locator(".traces .shift").count() == int(idx == 249)
            assert page.locator("#proof .fixPair").count() == 0
            assert page.locator("#fixTask").count() == int(idx in (249, 301, 307))
            if idx not in (249, 301, 307):
                continue
            # The task names what to move, not the answer.
            assert not re.search("4列目|column 4|はずす|横に読む", page.evaluate(NOTE_TEXT))
            assert {249: "WHERE ESERYONE ELHE HAS … SO TREY ARE", 301: "I FAM NOT AFREAID BECAUISE", 307: "ENWI EAEA EO LC LRAE YNI"}[idx] in page.inner_text("#fixLive")
            # The running text has the same symptom, never the fixed reading (V1, V2, V3, V4: the answer shown early).
            before = running()
            assert {249: before.endswith("WHERE ESERYONE ELHE HAS NOTHING WHEN THEY REACH PARADICE SO TR"),
                    301: before.endswith("SO THEY ALRE AFRAID IOF DEATH I FAM NOT AFREAID BECAUISE I VNOW TSHAT MY NEW"),
                    307: before.endswith("MY NEW LIFE IS E")}[idx], (idx, before[-90:])
            assert not re.search({249: "EVERYONE ELSE", 301: "I AM NOT AFRAID BECAUSE", 307: "LIFE IS L$"}[idx], before), (idx, before[-90:])
            if idx == 249:
                page.locator("#fixCol").fill("3")
                assert "SO TREY ARE" in page.inner_text("#fixLive") and not page.locator("#proof .fixPair").count()
                page.locator("#fixCol").fill("4")
            elif idx == 301:
                page.click('[data-saved="off"]')
            else:
                page.click('[data-way="across"]')
                assert "EFIL WILL EB NA EASY ENO" in page.inner_text("#fixLive") and not page.locator("#proof .fixPair").count()
                page.click("#fixBack")
            pair = page.inner_text("#proof .fixPair")
            # Found, the paper and the running text take the solved reading.
            assert page.locator(".cell.decoded").count() == idx and page.locator(".cell.active").get_attribute("data-index") == str(order[idx - 1]), idx
            assert running().endswith({249: "WHERE EVERYONE ELSE HAS NOTHING WHEN THEY REACH PARADICE SO TH",
                                       301: "I AM NOT AFRAID BECAUSE I VNOW THAT MY NEW L", 307: "MY NEW LIFE IS L"}[idx]), (idx, running()[-90:])
            assert {249: "WHERE ESERYONE ELHE HAS", 301: "I FAM NOT AFREAID BECAUISE", 307: "EFIL WILL EB NA EASY ENO"}[idx] in pair
            # The fixed line of each pair is plain English, with no misspelling left in it.
            assert {249: "WHERE EVERYONE ELSE HAS", 301: "I AM NOT AFRAID BECAUSE", 307: "LIFE WILL BE AN EASY ONE"}[idx] in pair
            assert page.is_visible("#proof .fixSource") and re.search("読み終えたら|When you are ready", page.inner_text("#proof .holdNote"))
            # The backward words are how the last rows were written, not a slip: no "before / after" there.
            if idx == 307:
                assert re.search("横に読むと|As written", pair) and not re.search("直す前|Before", pair)
        # FAN ends at letter 26. The note on its spelling appears there, in the full text only.
        page.select_option("#jump", "17")
        assert not page.locator("#proof .spellAside").count()
        for _ in range(9):
            page.click("#step")
        assert page.inner_text("#counter").startswith("26 / ") and "FAN" in page.inner_text("#proof .spellAside")
        page.click("#skip")
    if stage == 5:
        # M18: the case letters are named only in the case files.
        assert "事件編の1通目" in page.inner_text("#after .afterNote") and "Z408" not in page.inner_text("#after .afterNote")
    page.click("#nextLetter")


def check_map_card(page):
    """The two-step locator and local view share one bilingual, labelled figure."""
    card = page.locator("figure.bayMap.z32Map")
    assert card.is_visible() and "Z32" in card.get_attribute("aria-label")
    ja = card.get_attribute("lang") == "ja"
    assert ja == (page.locator("html").get_attribute("lang") == "ja")
    assert card.locator("svg[aria-hidden=true]").count() == 2
    assert card.locator(".z32Locator .z32Point").count() == 1
    assert card.locator(".z32Bay .z32Point").count() == 3
    labels = "".join(card.locator("svg text").all_text_contents()).replace(" ", "")
    names = (["アメリカ", "カリフォルニア", "サンフランシスコ", "湾", "太平洋", "オークランド", "バレーホ", "ディアブロ山"]
             if ja else ["UnitedStates", "California", "SanFrancisco", "Bay", "Pacific", "Oakland", "Vallejo", "Mt.Diablo"])
    assert all(name in labels for name in names), labels
    assert [s for s in card.locator(".z32Bay text").all_text_contents() if s.isdigit()] == ["0", "3", "6", "9"]
    assert ("西海岸" if ja else "west coast") in card.locator(".sr").text_content()
    assert card.locator("figcaption > span").count() == 3
    assert card.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def case_files(page):
    """Play the historical chapters, keeping mailing order separate from completion."""
    click = page.click
    scene = lambda: page.get_attribute("#story", "data-scene")
    assert scene() == "intro" and page.is_hidden("#deck")
    # One page says the practice letters were fiction before the real letters.
    assert page.locator("#story[data-preface]").count() == 1 and not page.locator(".mailOrder").count()
    assert re.search("制限時間はありません|no time limit", page.inner_text("#story .clockNote"))
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "preface"
    click("#caseEnter")
    assert scene() == "intro" and page.evaluate("document.activeElement.id") == "caseTitle"
    assert page.evaluate("scrollY") == 0 and not page.locator("#story[data-preface]").count()
    assert page.locator(".mailOrder strong").all_text_contents() == ["Z408", "Z340", "Z13", "Z32"]
    click("#caseNext")
    if page.is_visible("#readNotes"):
        click("#readNotes")
        assert page.evaluate("document.activeElement.id") == "caseLead"
        click("#openReminder")
        assert page.evaluate("document.activeElement.hasAttribute('data-paper')")
    click('[data-paper="2"]')
    click('[data-paper="0"]')
    assert page.is_hidden("#caseNext")
    click("#pageBack")
    assert page.locator("[data-paper]").count() == 2
    click("#pageForward")
    click('[data-paper="1"]')
    assert page.locator(".clipping img").count() == 3
    assert page.inner_text("#caseLead") in ("3社の手紙がそろった！", "All three pages are here!")
    # The Hardens' guess: I on the first symbol, then a KILL slip along row 1.
    z408 = json.loads((ROOT / "tests/fixtures/z408.json").read_text(encoding="utf-8"))
    click("#caseNext")
    assert scene() == "crib" and page.is_hidden("#caseNext")
    assert page.evaluate("CaseNight.step('crib')") == 1 and page.evaluate("CaseNight.step('hardens')") == 2
    assert page.evaluate("CaseNight.z408.ct") == z408["ct"]
    assert page.evaluate("(()=>{const z=CaseNight.z408;return [...z.ct].map(c=>z.key[c]).join('')})()") == z408["pt"]
    assert page.locator(".z408 .zc").count() == 408
    assert page.locator(".z408 .zc").evaluate_all("cs => cs.map(c => c.dataset.sign).join('')") == z408["ct"]
    assert page.evaluate("document.querySelector('#zs92').innerHTML !== document.querySelector('#zs47').innerHTML")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "crib"
    # Counting alone fails first: the commonest symbol, 16 times, stood for M.
    assert re.search("（16回）.+Mでした|16 times, stood for M", page.inner_text("#story .casePreface"))
    # Why counting failed: E is split among 7 symbols, none over 9. Donald first took the commonest symbol for E.
    preface = page.inner_text("#story .casePreface")
    e_signs = [c for c, v in z408["key"].items() if v == "E"]
    assert len(e_signs) == 7 and max(z408["ct"].count(c) for c in e_signs) == 9 and z408["pt"].count("E") == 54
    assert re.search("Eは全部で54か所.+7種類の記号.+9回までしか|E appears 54 times in all.+seven symbols.+nine times", preface, re.S)
    assert re.search("ドナルドも最初は|he, too, first took it for E", preface) and re.search("同音換字|homophonic substitution", preface)
    status = lambda: page.inner_text("#killStatus")
    picked = lambda: page.inner_text("#pickStatus")
    assert page.get_attribute("#killStatus", "role") == "status" and status() == ""
    assert page.get_attribute("#pickStatus", "role") == "status" and picked() == ""
    # Move 1: I on the first symbol fills all 14 copies of that symbol.
    click("#writeI")
    assert page.locator('.z408 [data-sign="9"] b').all_text_contents() == ["I"] * 14
    assert page.evaluate("document.activeElement.id") == "killDial" and "14" in status()
    # The page scrolls (smoothly unless motion is off) until row 4 is in view. The page's CSP rules out wait_for_function.
    row4 = "document.querySelector('.z408 .zc[data-i=\"67\"]').getBoundingClientRect().bottom <= innerHeight"
    for _ in range(30):
        if page.evaluate(row4):
            break
        page.wait_for_timeout(100)
    assert page.evaluate(row4)
    # Move 2: a position that clashes cannot be placed, and the status says why.
    for clash in ("1", "3", "4", "13"):
        page.locator("#killDial").fill(clash)
        assert page.is_disabled("#placeKill") and page.locator(".z408 .zc.clash").count() > 0, clash
        if clash == "1":
            assert re.search("もうIが入って|already shows I", status())
        if clash == "3":
            assert re.search("IとLの2つ|both I and L", status())
    page.locator("#killDial").fill("2")
    assert page.is_enabled("#placeKill") and not page.locator(".z408 .zc.clash").count()
    click("#placeKill")
    assert page.is_hidden("#caseNext") and page.locator(".z408 .pencil").count() > 0
    assert re.search("当てはめた所だけ|only where you placed", status())
    assert re.search("正しい位置なら、ほかの場所でもKILL|At the right position, KILL would show up somewhere else", status())
    click("#lang")
    click("#lang")
    assert page.input_value("#killDial") == "2" and page.is_hidden("#caseNext")
    page.locator("#killDial").fill("6")
    click("#placeKill")
    assert page.locator('.z408 [data-sign="/"] b').all_text_contents() == ["K"] * 6
    assert page.locator(".z408 .same").count() == 6 and page.inner_text('.z408 [data-i="55"] b') == "?"
    assert page.is_hidden("#caseNext") and page.get_attribute("#story", "data-mood") == "think"
    # The proof is a second KILL in row 17, and KI?L in row 4. The notes name the method.
    assert [re.sub(r"\D", "", tag) for tag in page.locator("#cribProof .stripTag").all_text_contents()] == ["17", "4"]
    assert re.search("17", page.inner_text("#caseLead")) and re.search("17", status())
    # Row 17 is /9%%, row 1 is /UB%: the same word, not the same symbols.
    assert not re.search("同じ記号の並び|same symbols", status())
    assert re.search("同音換字|homophonic substitution", page.inner_text("#cribBody"))
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "crib solved"
    # Move 3: a word for symbols 2-5 of row 1. HIKE and LIVE clash with letters already there. LIKE fits.
    assert page.locator("[data-pick]").all_text_contents() == ["HIKE", "LIKE", "LIVE"]
    # Read from the top: the KILL result and its strips, then the question about the third word (V1).
    order_of = "([a, b]) => !!(document.querySelector(a).compareDocumentPosition(document.querySelector(b)) & 4)"
    assert page.evaluate(order_of, ["#killStatus", "#cribProof"]) and page.evaluate(order_of, ["#cribProof", "#cribTools"])
    assert page.evaluate(order_of, ["#cribTools", "#pickStatus"])
    click('[data-pick="HIKE"]')
    assert re.search("2番目の記号には、もうL|Symbol 2 already shows L", picked()) and page.is_hidden("#caseNext")
    assert re.search("17", status())
    assert page.locator(".z408 .zc.clash").count() == 1 and page.get_attribute('[data-pick="HIKE"]', "aria-pressed") == "true"
    click('[data-pick="LIVE"]')
    assert re.search("4番目の記号には、もうK|Symbol 4 already shows K", picked()) and page.is_hidden("#cribGate")
    click('[data-pick="LIKE"]')
    for sign, letter in (("P", "I"), ("Z", "E")):
        assert page.locator(f'.z408 [data-sign="{sign}"] b').all_text_contents() == [letter] * z408["ct"].count(sign)
    assert page.is_visible("#caseNext") and page.is_visible("#cribGate") and page.get_attribute("#story", "data-mood") == "think"
    assert re.search("伝えられています|is said to", page.inner_text("#cribBody")) and not page.is_checked("#cribBrief")
    assert page.evaluate("document.querySelector('#cribGate').compareDocumentPosition(document.querySelector('#caseNext')) & 4")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "crib third word"
    kills = [i for i in range(len(z408["pt"])) if z408["pt"].startswith("KILL", i)]
    signs = lambda text: ["#zs%d" % ord(c) for c in text]
    for name in ("hardens", "hold", "name", "nameNote", "letter", "map", "return"):
        click("#caseNext")
        assert scene() == name, scene()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), name
        notes = page.inner_text("#caseLead + p")
        if name == "hardens":
            # The four KILLs, symbol by symbol: one symbol for K everywhere, the Ls change.
            strips = page.locator(".killFour .signStrip")
            assert strips.count() == 4 and page.locator(".killFour .zc.same").count() == 4
            assert [re.sub(r"\D", "", tag) for tag in page.locator(".killFour .stripTag").all_text_contents()] == [str(i//17 + 1) for i in kills]
            assert [s.locator("b").all_text_contents() for s in strips.all()] == [list("KILL")] * 4
            hrefs = strips.evaluate_all("ss => ss.map(s => [...s.querySelectorAll('use')].map(u => u.getAttribute('href')))")
            assert hrefs == [signs(z408["ct"][i:i+4]) for i in kills]
            assert {h[0] for h in hrefs} == {"#zs47"} and len({tuple(h[2:]) for h in hrefs}) == 3
            assert page.evaluate("new Set(['#zs66', '#zs37', '#zs35'].map(id => document.querySelector(id).innerHTML)).size") == 3
            assert page.locator(".tailSigns .zc").count() == 18
            assert "".join(page.locator(".tailSigns b").all_text_contents()) == z408["pt"][-18:]
            assert page.get_attribute("#story", "data-mood") != "joy"
            notes_days = page.locator(".newsDays .timeNote")
            assert notes_days.count() == 2 and notes_days.nth(1).is_visible()
            assert re.search("消印は|A postmark is", notes_days.nth(0).inner_text())
            assert re.search("回答が届いた日まで|only when the solution arrived", notes_days.nth(1).inner_text())
            # The letter follows the desk's "summary only" setting. Without it, the full text shows.
            brief = page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1')).brief === true")
            assert page.locator(".z408Text").count() == int(not brief)
            if brief:
                click("#caseBrief")
            assert re.sub("[^A-Z]", "", page.inner_text(".z408Text")) == z408["pt"]
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "hardens text"
            assert page.is_visible(".stamped .green")
            assert page.is_visible(".pressSlip")
            click("#caseIndex")
            assert page.locator(".pressTrail li").count() == 8
            assert page.locator(".pressTrail .printed").count() == 3
            page.keyboard.press("Escape")
            page.wait_for_selector("#box", state="hidden")
        if name in ("name", "nameNote", "letter", "map"):
            assert page.is_visible("#parked") and page.is_hidden('[data-doc="6"]')
        if name == "name":
            # Optional: fit letters to Z13's 8 kinds of symbol. A fit settles nothing; a known proposal clashes.
            click("#nameTry summary")
            assert page.locator(".nameLine .nc").count() == 13 and page.locator(".nk input").count() == 8
            assert page.locator(".nk svg").nth(4).locator("text").count() == 0 and page.locator(".nk svg").nth(7).locator("text").count() == 0
            for k, ch in enumerate("ABCDEFGH"):
                page.locator(".nk input").nth(k).fill(ch.lower() if k % 2 else ch)
            assert "".join(page.locator(".nameLine b").all_text_contents()) == "ABCDEFEGEHCAG"
            assert re.search("数千通り|thousands", page.inner_text("#nameStatus"))
            click("#tryNeuman")
            assert re.search("よく知られた案を外す|Remove the proposal", page.inner_text("#tryNeuman")) and page.is_visible("#nameKeep") and page.locator(".nk input:disabled").count() == 8
            assert "".join(page.locator(".nameLine b").all_text_contents()) == "ALFREDENEUMAN"
            assert page.locator(".nameLine .nc.clash").count() == 2 and re.search("3文字目と11文字目|Cells 3 and 11", page.inner_text("#nameStatus"))
            click("#tryNeuman")
            click("#clearName")
            assert "".join(page.locator(".nameLine b").all_text_contents()) == "" and page.inner_text("#nameStatus") == ""
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "name try"
            click("#parked")
            if page.is_visible("#showScans"):
                click("#showScans")
            assert page.get_attribute("#scan", "data-sheet") == "Z340"
            page.keyboard.press("Escape")
            page.wait_for_selector("#box", state="hidden")
            click("#lang")
            click("#lang")
            assert scene() == name
        if name in ("nameNote", "map"):
            assert page.inner_text(".stamped .amber") in ("未解読", "Unsolved")
        if name == "nameNote":
            assert re.search("続きも英語になるか|whether what follows is English too", notes)
        if name == "map":
            assert "29" in notes and "26" in notes and re.search("どの記号も英字を表すなら|If every symbol stands for a letter", notes)
        if name == "return":
            assert re.search("オランチャク|Oranchak", notes)
            done = {d["id"] for d in page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1')).done")}
            assert page.locator("#casePractice").count() == int(6 not in done and not {4, 5} <= done)
        if name == "map":
            assert page.is_visible(".bayMap") and page.is_visible(".mapPair .caseScan img")
            check_map_card(page)
            click("#parked")
            assert page.get_attribute("#scan", "data-sheet") == "Z340"
            page.keyboard.press("Escape")
            page.wait_for_selector("#box", state="hidden")
            assert scene() == "map" and page.evaluate("document.activeElement.id") == "parked"
        if name in ("hardens", "nameNote", "map"):
            if page.is_visible("#caseSeal"):
                assert page.is_hidden("#caseNext")
                page.locator("#caseSeal").press("Enter")
                assert page.evaluate("document.activeElement.id") == "caseNext"
            assert page.is_visible(".inkReceipt") and page.is_visible("#caseNext")
        if name == "return":
            click("#reopen")
            assert page.get_attribute("#scan", "data-sheet") == "Z340"
            page.keyboard.press("Escape")
            page.wait_for_selector("#box", state="hidden")
            assert scene() == "return" and page.evaluate("document.activeElement.id") == "reopen"
    assert page.is_hidden("#parked")
    click("#caseNext")
    assert page.is_visible("#deck") and "Z340" in page.inner_text("#paperTitle")


def run(browser):
    page = browser.new_page(locale="ja-JP", viewport={"width": 1130, "height": 800})
    errors = []
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.set_default_timeout(6500)
    page.goto(URL)
    page.click("#light")
    assert "事件の4通とは別" in page.inner_text(".disclaimer")
    page.wait_for_selector("#begin")
    assert "練習から始める" in page.inner_text("#box")
    assert "ヒント" in page.inner_text(".welcomeMap") and "最終章の本物の暗号" in page.inner_text("#begin")
    assert page.is_visible("#beginCase")
    page.click("#begin")
    page.click("#how")
    assert page.locator(".casefile article h3 b").all_text_contents() == ["Z408", "Z340", "Z13", "Z32"]
    page.keyboard.press("Escape")
    assert page.is_visible("#senderMemo") and page.is_hidden("#gridBox")
    assert "順番だけ" in page.inner_text(".seaSlip")
    assert "転置式暗号" in page.inner_text(".memoGuide.withGuide")
    assert "18:30" in page.inner_text("#caseClock") and "物語の中の時刻" in page.inner_text("#caseClock")
    assert "THEのTHやHE" in page.inner_text("#lesson") and "SEE" not in page.inner_text("#lesson")
    assert page.inner_text("#teach") == "手紙を広げる" and page.inner_text("#bypass") == "手順を飛ばしてグラフへ進む"
    assert page.locator(".methodExample h3").all_text_contents() == ["転置式", "換字式"]
    assert page.locator(".thisLetter .thisTag").inner_text() == "この手紙"
    assert page.locator(".tileDiagram[role=img][aria-label]").count() == 2
    assert page.locator(".memoTiles").evaluate_all(
        "rows=>rows.map(row=>[...row.children].map(x=>x.dataset.tile).join(''))"
    ) == ["SEA", "ASE", "SEA", "○△□"]
    page.click("#lang")
    assert "only the order" in page.inner_text(".seaSlip")
    assert "transposition cipher" in page.inner_text(".memoGuide")
    page.click("#lang")
    page.click("#settings")
    page.click("#creature")
    page.click("#close")
    assert not page.locator(".memoGuide.withGuide").count()
    assert "転置式暗号" in page.inner_text(".memoGuide")
    page.click("#settings")
    page.click("#creature")
    page.click("#close")
    page.click("#teach")
    assert page.is_visible("#gridBox") and page.is_hidden("#senderMemo")
    assert "1 / 5" in page.inner_text("#lesson")
    assert "物語" not in page.inner_text("#caseClock") and "たまたま隣に来た組" in page.inner_text("#lesson")
    page.click("#pageBack")
    assert page.is_visible("#senderMemo") and page.is_hidden("#gridBox")
    page.click("#pageForward")
    assert page.is_visible("#gridBox") and page.is_hidden("#senderMemo")
    page.click('.cell[data-index="0"]')
    assert "ヒント" in page.inner_text("#prompt") and "3文字目" not in page.inner_text("#prompt")
    page.click('.cell[data-index="40"]')
    assert page.locator(".cell.sampled").count() == 3 and page.is_hidden("#teach")
    page.click('.cell[data-index="39"]')
    assert page.locator(".stamps .found").count() == 1 and page.is_hidden("#teach")
    page.click("#lang")
    page.click("#lang")
    assert page.locator(".cell.sampled").count() == 3
    page.click('.cell[data-index="2"]')
    assert page.locator(".stamps .found span").all_text_contents() == ["EEE", "EE"]
    page.click("#teach")
    tiles = page.locator("#eePad button")
    drawn = page.locator("#eePad .drawn")
    assert drawn.count() == 0 and page.is_hidden("#teach")
    assert page.locator(".cell.sampled").count() == 0
    tiles.nth(2).click()
    tiles.nth(0).click()
    assert drawn.count() == 0 and page.is_hidden("#teach")
    tiles.nth(2).drag_to(tiles.nth(1))
    assert drawn.count() == 1 and page.is_hidden("#teach")
    assert page.locator(".cell.sampled").count() == 2
    tiles.nth(1).click()
    tiles.nth(2).click()
    assert drawn.count() == 1 and page.is_hidden("#teach")
    page.click("#bypass")
    assert drawn.count() == 0
    page.click("#pageForward")
    assert drawn.count() == 1
    tiles.nth(1).press("Enter")
    page.keyboard.press("ArrowLeft")
    page.keyboard.press("Space")
    assert drawn.count() == 2 and page.is_visible("#teach")
    assert "2組" in page.inner_text(".eeGuide") and page.is_visible(".eeGuide.withGuide")
    assert page.locator(".cell.sampled").count() == 5
    assert page.locator(".traces .sample").count() == 3
    page.click("#teach")
    page.click('.cell[data-index="13"]')
    assert page.is_hidden("#teach")
    page.click('.cell[data-index="27"]')
    assert page.locator("[data-guess]").count() == 2 and page.inner_text("#guessNote") == ""
    assert page.get_attribute(".guess", "role") == "group" and page.get_attribute("#guessNote", "role") == "status"
    page.click('[data-guess="more"]')
    assert page.get_attribute('[data-guess="more"]', "aria-pressed") == "true"
    assert "わかります" in page.inner_text("#guessNote") and "正解" not in page.inner_text("#lesson")
    assert page.locator(".cell.sampled").count() == 4
    page.click("#teach")
    # Independently count overlapping neighbors, including the end of each row.
    sheet = page.evaluate("PAPERS[4].sheet")
    freq = Counter(sheet[i:i+2] for i in range(len(sheet)-1))
    assert Counter(freq.values()) == {1: 61, 2: 10, 3: 3}
    assert not page.locator("#lesson .twoBars, #lesson .paths").count()
    # The button names the next step by its gap (N15); the lesson text itself still leaves gaps to 5 / 5.
    assert page.inner_text("#teach") == "次は2マス先と組にする（間隔2）"
    assert "間隔" not in page.inner_text("#lesson").replace(page.inner_text("#teach"), "")
    # H28 (a): the level of chance is the answer of a one-tap question right above the total, shown once one is chosen.
    assert "偶然だけでもそろう回数の目安" not in page.inner_text("#lesson") and "丸で囲んだ" in page.inner_text("#prompt")
    # R: lesson 1 already said it (D1, H12), so the question is one to think back on, with its own tag (not a guess).
    assert page.inner_text("#pairAsk .guessCall") == "思い出そう" and page.get_attribute("#pairNote", "role") == "status"
    assert page.evaluate("document.querySelector('#lesson .guess').nextElementSibling.classList.contains('tally')")
    page.click('[data-pairs="chance"]')
    assert page.get_attribute('[data-pairs="chance"]', "aria-pressed") == "true" and page.get_attribute('[data-pairs="near"]', "aria-pressed") == "false"
    assert page.inner_text("#pairNote").startswith("そのとおり、今の紙で隣どうしの2文字は、並べ替えでたまたま隣に来た組です。")
    assert "下の合計16回は、偶然だけでもそろう回数の目安になります" in page.inner_text("#pairNote")
    rows = page.locator(".tallyGroup")
    assert rows.count() == 2
    for row, n, example in zip(rows.all(), (3, 2), ("EE", "TH")):
        pairs = row.locator(".tallyMarks b").all_text_contents()
        assert pairs[0] == example and sorted(pairs) == sorted(k for k,v in freq.items() if v == n)
        assert row.locator(".tallyMarks small").all_text_contents() == [f"+{n-1}"] * len(pairs)
        assert row.locator(".tallyHead strong").inner_text() == f"{len(pairs)*(n-1)}回"
    assert page.inner_text(".tallyTotal b") == "6回 ＋ 10回 ＝ 16回"
    page.click("#lang")
    assert page.inner_text(".tallyTotal b") == "6 + 10 = 16"
    page.click("#lang")
    page.locator("#lessonDetail").scroll_into_view_if_needed()
    old_scroll = page.evaluate("window.scrollY")
    page.click("#lessonDetail")
    assert page.inner_text(".repeatTable tfoot td") == "16回"
    assert page.inner_text(".repeatTable caption") == "隣どうしの2文字"
    assert page.locator(".repeatTable tbody tr").count() == 13
    page.click("#close")
    assert abs(old_scroll - page.evaluate("window.scrollY")) <= 2
    page.click("#teach")
    assert page.locator(".paths.scan .hops b").all_text_contents() == ["TE", "NE", "EN", "ES"]
    assert page.locator(".twoBars strong").all_text_contents() == ["16回", "14回"]
    # A1 (the owner, 12/19 and 12/21): each bar shows the first five pairs at its gap and "…", from the data; gap 2 shows
    # its pairs from the start (no "?"). Read aloud, the pairs are spelled out letter by letter, with など for "…".
    bar_pairs = lambda gap: [sheet[i] + sheet[i + gap] for i in range(5)]
    bar_text = lambda gap: ", ".join(bar_pairs(gap)) + ",\u00a0…"
    assert page.locator(".twoBars code").all_text_contents() == [bar_text(1), bar_text(2)] == ["TN, NE, EE, EN, NS,\u00a0…", "TE, NE, EN, ES, NI,\u00a0…"]
    assert page.locator(".twoBars code[aria-hidden=true]").count() == 2
    assert page.locator(".twoBars .sr").all_text_contents() == ["、組は" + "、".join(a + " " + b for a, b in bar_pairs(g)) + "など、" for g in (1, 2)]
    for start in (1, 2, 3, 0):
        page.click(f'[data-start="{start}"]')
        assert page.locator(".cell.sampled").evaluate_all("els=>els.map(x=>+x.dataset.index)") == [start,start+2]
        assert page.locator(".paths.scan g:not(.rest)").count() == 1
        assert page.locator(".chosen b").all_text_contents() == list(["TE", "NE", "EN", "ES"][start])
    # Opening the tutorial breakdown must not reset the selected arrow or change stages.
    page.click('[data-start="3"]')
    def circled():
        return page.locator(".cell.sampled").evaluate_all("els=>els.map(e=>+e.dataset.index)")

    first, second = page.locator(".twoBars button").all()
    before = page.inner_text("#prompt")
    first.hover()
    assert circled() == [3, 4]
    second.hover()
    assert circled() == [3, 5] and second.locator("code").text_content() == bar_text(2)
    page.mouse.move(0, 0)
    assert page.inner_text("#prompt") == before
    assert "14回" in page.inner_text("#lessonDetail")
    page.focus("#lessonDetail")
    page.keyboard.press("Enter")
    assert page.inner_text("#box .tallyTotal b") == "4回 ＋ 10回 ＝ 14回"
    assert page.locator("#box .tallyMarks b").all_text_contents() == page.locator(".repeatTable tbody th").all_text_contents()
    assert page.inner_text(".repeatTable caption") == "間隔2でのくり返し"
    assert page.inner_text(".repeatTable tfoot td") == "14回"
    assert list(map(int, page.locator(".repeatTable tbody b").all_text_contents())) == [2, 2] + [1]*10
    page.keyboard.press("Escape")
    page.wait_for_selector("#lessonDetail:focus")
    assert page.get_attribute('[data-start="3"]', "aria-pressed") == "true"
    assert page.locator(".chosen b").all_text_contents() == ["E", "S"]
    page.click("#teach")
    assert page.inner_text(".paths.chain .hops b") == "TEN"
    # A1: the letters after TEN are only the start of what follows ("…").
    assert "「IOND…」" in page.inner_text("#lesson") and "偶然かもしれません" in page.inner_text("#lesson")
    assert "棒にふれると、その間隔で左上から読んだ7文字に丸が付きます。" in page.inner_text("#lesson .barGuide")
    for gap, bar in enumerate((first, second), 1):
        bar.hover()
        reading = "".join(sheet[i * gap] for i in range(7))
        assert circled() == [i*gap for i in range(7)]
        # A1: the bar keeps naming its pairs. The seven letters read at its gap are lit in the row and named above.
        assert bar.locator("code").text_content() == bar_text(gap)
        assert "".join(page.locator(".barRow .lit").all_text_contents()) == reading
        assert "「" + reading + "」" in page.inner_text("#prompt")
    page.mouse.move(0, 0)
    assert circled() == [0, 2, 4]
    first.focus()
    assert circled() == list(range(7))
    page.keyboard.press("Tab")
    assert circled() == list(range(0, 13, 2))
    page.keyboard.press("Tab")
    assert circled() == [0, 2, 4]
    page.click(".pairNote summary")
    assert "換字式" in page.inner_text(".pairNote") and "転置式" in page.inner_text(".pairNote")
    page.click(".pairNote summary")
    page.click("#lessonDetail")
    assert page.inner_text(".repeatTable tfoot td") == "14回"
    page.click("#close")
    assert page.inner_text(".paths.chain .hops b") == "TEN"
    page.click("#teach")
    assert page.input_value("#range") == "2"
    assert "「山」と呼びます" in page.inner_text("#prompt")
    assert "14" in page.inner_text("#reading")
    assert page.locator(".pairRun b").all_text_contents() == ["TNE", "THE", "TLE"]
    assert page.locator(".pairRun s").all_text_contents() == ["N", "H", "L"]
    assert page.inner_text(".pairSum strong") == "2回"
    page.click("#breakdown")
    assert page.locator(".repeatTable tbody th").all_text_contents()[:2] == ["TE", "HE"]
    assert list(map(int, page.locator(".repeatTable tbody b").all_text_contents())) == [2, 2] + [1]*10
    assert page.inner_text(".repeatTable tfoot td") == "14回"
    page.click("#close")
    page.wait_for_selector("#breakdown:focus")
    page.click("#helper")
    page.click("#nextHint")
    page.click("#nextHint")
    assert "26" in page.inner_text("#advice")
    page.click("#nextHint")
    page.click("#zoom")
    page.keyboard.press("ArrowDown")
    page.click("#unmark")
    page.click("#archive")
    # H19: the top bar's Archive opens the list of items; the scans wait behind Z340's warning as before. Nothing is
    # solved yet, so there are no keys: no shelf under the six, no key line on the letters' cards (key archive design 7.2).
    assert page.locator(".shelfList [data-archive]").count() == 6 and page.is_hidden("#showScans")
    assert not page.locator("#boxBody .keyShelf, #boxBody .shelfHead, #boxBody [data-archive='6'], #boxBody [data-archive='7']").count()
    page.click('[data-archive="1"]')
    page.click("#showScans")
    page.click("#enlarge")
    assert page.eval_on_selector("#scan img", "img => img.naturalWidth > 0")
    page.click("#locate")
    assert page.locator(".facsimile.positioned").count() == 1
    for a, part in [(0,0),(0,1),(0,2),(1,0),(2,0),(3,0),(4,0)]:
        page.click(f'[data-archive="{a}"]')
        if a == 0:
            page.click(f'[data-part="{part}"]')
        assert page.eval_on_selector("#scan img", "async img=>{await img.decode(); return img.naturalWidth>0}")
        # The rights line is words, not a tag code, for the letters. No key line before a letter is solved.
        if a < 4:
            assert "PD-US-no-notice" not in page.inner_text("#boxBody")
            assert re.search("パブリックドメイン|Public domain", page.inner_text("#boxBody .sources"))
            assert not page.locator("#boxBody .bookFile").count() and "対応表" not in page.locator("#boxBody .archiveMeta dt").all_text_contents()
        if a == 1:
            # Z340 was enlarged above. The archive restores each scan's zoom.
            assert page.locator("#scan.large").count() == 1
            page.click("#enlarge")
            assert page.locator("#scan.large").count() == 0
        page.click("#enlarge")
        assert page.locator("#scan.large").count() == 1
    page.click('[data-archive="5"]')
    assert page.locator(".cutting").count() == 3
    page.keyboard.press("Escape")
    proof(page, 4, 14, 26, "THTH", ["1 → 15", "14 → 28"])
    # Practice 1 leads to Practice 2 (stage 1). The telegram, Practice 4, opens from its envelope.
    assert page.evaluate("document.body.dataset.stage") == "1"
    page.click('[data-doc="5"]')
    assert page.is_visible("#senderMemo") and page.is_hidden("#gridBox")
    memo_lang = page.locator("html").get_attribute("lang")
    if memo_lang != "ja":
        page.click("#lang")
    # 3.3, H7: the telegram's note says neither that a letter has several symbols nor that they were rearranged (the
    # answers of the guesses that follow); the notebook asks whether it reads across with the key. The figure of the two
    # steps moved to the solved letter.
    assert "練習4" in page.inner_text("#issue") and "同音換字" not in page.inner_text("#senderMemo") and "順番" not in page.inner_text(".seaSlip")
    assert "机が用意してくれた" in page.inner_text(".memoGuide") and not page.locator("#lesson .methodExample").count()
    assert page.inner_text("#teachTitle") == "横に読めると思う？" and "対応表で英字にすると、この電信は横に読めると思う？" in page.inner_text("#acrossAsk")
    page.click("#lang")
    assert "homophonic" not in page.inner_text("#senderMemo") and "rearranged" not in page.inner_text(".seaSlip")
    assert page.inner_text("#teachTitle") == "Will it read across?" and "The desk has the key for this telegram ready." in page.inner_text(".memoGuide")
    if memo_lang == "ja":
        page.click("#lang")
    page.click("#teach")
    assert page.is_hidden("#senderMemo") and page.is_visible("#gridBox")
    proof(page, 5, 17, 19, "CECECE", ["122 → 139", "6 → 23", "170 → 187"])
    case_files(page)
    proof(page, 6, 19, 37, "ININ", ["97 → 116", "10 → 29"])
    assert page.locator(".memo").count() == 3
    assert page.locator(".caseRow .green").count() == 2
    assert page.locator(".caseRow .amber").count() == 2
    assert page.locator(".dayPacket").count() == 4
    assert page.locator(".caseLedger .ledgerNote").count() == 1
    if page.is_visible("#caseSeal"):
        assert page.locator(".ledgerSeal #caseSeal").count() == 1
        page.click("#caseSeal")
    assert page.locator(".dayPacket .inked").count() == 4
    page.click('[data-day-letter="3"]')
    assert page.get_attribute("#scan", "data-sheet") == "Z32"
    page.keyboard.press("Escape")
    with page.expect_download() as download:
        page.click("#savePNG")
    assert download.value.failure() is None
    assert download.value.path().read_bytes().startswith(b"\x89PNG")
    page.emulate_media(reduced_motion="reduce")
    page.set_viewport_size({"width": 320, "height": 640})
    page.reload()
    for selector in ["#quiet", '[data-p="19"]', "#commit", "#lang", "#skip", "#jumpEnd", "#nextLetter"]:
        assert page.evaluate("document.documentElement.scrollWidth <= 320")
        page.click(selector)
    assert page.locator(".memo").count() == 3
    page.locator(".memo .trials summary").last.click()
    page.click('#memory [data-letter="6"][data-gap="5"]')
    assert page.input_value("#range") == "5"
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#range")
    assert page.input_value("#range") == "5"
    page.click("#hunt")
    assert page.locator("#ledger .trials").count() == 0
    assert "37" not in page.get_attribute('[data-p="19"]', "aria-label")
    page.click('[data-p="3"]')
    assert page.is_hidden("#commit")
    page.click('[data-p="4"]')
    page.click("#commit")
    assert "次は" in page.inner_text("#response")
    assert page.locator("#range").is_visible()
    for resume in ("reload", "switch"):
        if resume == "reload":
            page.reload()
            page.click("#quiet")
        else:
            page.click('[data-doc="5"]')
            page.click('[data-doc="6"]')
        page.wait_for_selector("#graph.masked")
        assert page.input_value("#range") == "4"
        assert "37" not in page.get_attribute('[data-p="19"]', "aria-label")
        assert "IHOPEYOUA" not in page.inner_text("#experiment")
        assert page.locator("#ledger button").count() == 2
    page.click('[data-p="19"]')
    page.click("#commit")
    assert page.locator("#pause").is_visible()
    page.click("#skip")
    page.click("#nextLetter")
    # H15 (K16): the record keeps the gaps compared when the finale was first solved (19 and 5), not the review's (4).
    trail = page.locator(".memo .pathNote").last.inner_text()
    assert "採用　間隔19で" in trail and "間隔5で" in trail and "間隔4で" not in trail
    assert len(page.locator(".outbound a").all()) == 2
    assert not errors, errors
    print("PASS: three sheets, 90 scores, timeline, seven scans, tutorial, comparisons, translations, scene jumps, Z340 source, marked pairs, hints, controls, JA/EN, 320px, restart, PNG")
    page.close()


def navigation(browser):
    """Verify the learner's detours in a fresh, disposable local profile."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 320, "height": 760}, reduced_motion="reduce")
    page.set_default_timeout(4800)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.goto(URL)
    click = page.click

    def state():
        return page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'))")

    click("#quiet")
    click("#begin")
    page.wait_for_selector("#senderMemo")
    assert page.is_visible("#senderMemo") and page.evaluate("document.documentElement.scrollWidth <= 320")
    page.focus("#teach")
    page.keyboard.press("Enter")
    page.wait_for_selector("#gridBox")
    click("#zoom")
    page.keyboard.press("ArrowRight")
    page.keyboard.press("ArrowRight")
    page.wait_for_selector('.loupe [data-i="2"]:focus')
    page.keyboard.press("Enter")
    assert page.locator(".cell.sampled").count() == 2 and page.is_hidden("#teach")
    click(".cell[data-index='41']")
    click("#teach")
    click(".cell[data-index='40']")
    assert page.locator("#eePad .drawn").count() == 0 and page.is_hidden("#teach")
    click(".cell[data-index='39']")
    assert page.locator("#eePad .drawn").count() == 1 and page.is_hidden("#teach")
    click('[data-e="1"]')
    click('[data-e="2"]')
    click("#pageBack")
    assert page.locator("#eePad .drawn").count() == 1 and page.is_hidden("#teach")
    click("#pageForward")
    assert page.locator("#eePad .drawn").count() == 2 and page.is_visible("#teach")
    click("#teach")
    click(".cell[data-index='26']")
    # M9: TH found, the focus waits on the guess before the next step; a guess hands it on to the next step.
    assert page.evaluate("document.activeElement.dataset.guess") == "more"
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.dataset.guess") == "same"
    page.keyboard.press("Space")
    assert page.get_attribute('[data-guess="same"]', "aria-pressed") == "true"
    assert page.evaluate("document.activeElement.id") == "teach"
    assert page.evaluate("document.documentElement.scrollWidth <= 320")
    for _ in range(4):
        assert page.evaluate("document.documentElement.scrollWidth <= 320")
        click("#teach")
    click("#toPaper")
    assert page.locator("#gridBox").evaluate("el => el.getBoundingClientRect().top >= 0")
    click("#toGraph")
    click("#hunt")
    for g in (6, 10):
        click(f'[data-p="{g}"]')
    click("#againLesson")
    assert page.is_visible("#senderMemo")
    click("#bypass")
    assert page.is_visible("#graph.masked") and page.input_value("#range") == "10"
    click("#againLesson")
    click("#pageBack")
    page.reload()
    click("#quiet")
    page.wait_for_selector("#graph.masked")
    assert page.input_value("#range") == "10" and page.locator("#ledger button").count() == 2
    click('[data-p="14"]')
    click("#commit")
    click("#step")
    click("#reselect")
    assert page.input_value("#range") == "14" and page.is_visible("#graph.masked")
    click("#pageForward")
    assert page.inner_text("#counter") == "1 / 91"
    click("#skip")
    assert page.is_visible(".translation[open]")
    click(".translation summary")
    click("#nextLetter")
    click("#pageBack")
    assert page.is_visible(".translation:not([open])")
    assert "4" not in state()["hiddenRuns"]
    click("#pageForward")
    assert page.evaluate("document.body.dataset.stage") == "1"
    click('[data-doc="5"]')
    assert page.is_visible("#senderMemo") and not state().get("telegramOpened")
    page.focus("#teach")
    page.keyboard.press("Enter")
    assert state()["telegramOpened"]
    click('[data-p="17"]')
    click("#againLesson")
    assert "電信に戻る" in page.inner_text("#teach")
    click("#teach")
    assert page.input_value("#range") == "17"
    click("#decodePair")
    assert page.locator(".signalRow b").first.inner_text() == "P"
    click("#wordHint")
    assert "PEOPLE" in page.inner_text("#wordNote")
    click('[data-p="13"]')
    click('[data-choice="17"]')
    assert page.is_visible("#pause")
    assert "SPACE" not in page.text_content("#jump")
    page.select_option("#jump", "14")
    assert "SENT" in page.inner_text("#proof")
    for _ in range(4):
        click("#step")
    # The question names what to find on the paper: the two dotted red pairs (V1: the solid red line is the path).
    assert "赤い点線の2組" in page.inner_text("#beat")
    page.select_option("#jump", "38")
    assert "DISTANCES" in page.inner_text("#proof")
    assert "棒が低めに" in page.inner_text("#proof")
    assert page.locator(".pairExample mark svg").count() == 2
    assert page.evaluate("""() => {
        const {order, sheet, key}=PAPERS[5];
        const signs=[8,9,36,37].map(i=>sheet[order[i]]);
        return signs[0]===signs[2] && signs[1]!==signs[3] && signs.map(s=>key[s]).join('')==='CECE';
    }""")
    click("#skip")
    click("#nextLetter")
    case_files(page)
    assert page.is_visible("#brief")
    # The three tallest bars wait for the first bar or a hint, in the finale too (N30).
    assert page.is_hidden("#peaks")
    click("#helper")
    assert page.is_visible('[data-peak="19"]')
    click("#helper")
    click("#brief")
    click("#hunt")
    assert page.is_hidden("#peaks")
    click('[data-p="5"]')
    click("#helper")
    click("#nextHint")
    click("#nextHint")
    assert "つまみ" in page.inner_text("#advice") and "高い棒" not in page.inner_text("#advice")
    click("#helper")
    click("#commit")
    click("#lang")
    assert "WSOYO" in page.inner_text("#response")
    click("#lang")
    click('[data-p="19"]')
    click("#commit")
    assert page.is_visible("#fold") and not page.is_visible("#readNine")
    assert page.inner_text("#straight mark") == "HATMRN"
    click("#straight summary")
    assert "11行2列" in page.inner_text("#straight") and "10行2列" in page.inner_text(".foldMap")
    assert [v[-1] for v in page.locator("#straight .foldKey span").all_text_contents()] == list("AHA")
    click("#lang")
    assert page.is_visible("#straight[open]") and "cell 172" in page.inner_text("#straight")
    click("#lang")
    # G19: going down comes first; the way back up at row 9 is offered once going down has broken the English.
    assert page.is_hidden('[data-fold="9"]') and page.is_hidden('.foldMap [data-dest="9"]')
    click('[data-fold="10"]')
    click('[data-fold="9"]')
    click("#pageBack")
    assert page.is_visible("#graph.masked")
    click("#pageForward")
    assert page.inner_text("#foldOutcome mark") == "RE"
    click('[data-fold="10"]')
    assert [v[-1] for v in page.locator("#foldOutcome .foldKey span").all_text_contents()] == list("AAU")
    assert page.locator("#fold button .type").all_text_contents() == ["I HOPE YOU AAU…","I HOPE YOU ARE…"]
    assert page.evaluate("document.documentElement.scrollWidth <= 320")
    click("#readTen")
    assert page.is_hidden("#skip") and "YOU ARE" in page.inner_text("#fold .foldTip")
    assert page.is_visible("#briefFold") and page.is_checked("#briefFold")
    assert page.get_attribute(".foldMap .active", "data-dest") == "10"
    click("#readNine")
    assert "HAVING" not in page.text_content("#jump")
    page.select_option("#jump", "10")
    assert page.is_visible("#proof .clueStrip")
    # G3: the summary setting reads letters 1-91 as the full text does (I HOPE YOU … A POINT ABOUT ME).
    shown = lambda: page.evaluate("[...document.querySelectorAll('#translated .character.shown')].map(c => c.textContent).join('')")
    pt = page.evaluate("(() => { const {order, sheet, key}=PAPERS[6]; return order.map(x=>key[sheet[x]]).join('') })()")
    for pos in (10, 17, 84):
        page.select_option("#jump", str(pos))
        assert page.is_visible("#translated") and shown() == pt[:pos] and not page.locator("#proof .safeWord").count(), pos
    page.select_option("#jump", "84")
    click("#prev")
    # FAN is among the letters shown, so its note is too.
    assert page.inner_text("#counter") == "83 / 340" and "FAN" in page.inner_text("#proof .spellAside")
    page.select_option("#jump", "249")
    assert "HAVING" in page.text_content("#jump")
    assert page.is_hidden("#translated") and page.locator("#translated .character").count() == 91
    click('[data-doc="4"]')
    click("#pageBack")
    assert page.inner_text("#counter") == "249 / 340" and page.is_visible(".traces .shift")
    # The summary mode tries the fix too, with the same short stretches as the full text: none of them has a word
    # of death or violence, as the safe words of letters 1-100 (V1, V2: the status lines named English not shown).
    violent = re.compile(r"DEATH|DIE|KILL|SLAVE|GAS|CHAMBER")
    assert not page.locator("#proof .fixPair").count() and "SO TREY ARE" in page.inner_text("#fixLive")
    page.locator("#fixCol").fill("4")
    assert page.locator("#proof .fixPair").count() == 1 and "WHERE EVERYONE ELSE HAS" in page.inner_text("#proof .fixPair")
    assert not violent.search(page.inner_text("#proof"))
    page.select_option("#jump", "301")
    assert "I FAM NOT AFREAID BECAUISE" in page.inner_text("#fixLive") and not violent.search(page.inner_text("#proof"))
    page.click('[data-saved="off"]')
    assert re.sub("[^A-Z]", "", page.inner_text("#proof .fixLetters")) == "LIFEIS" and "I AM NOT AFRAID BECAUSE" in page.inner_text("#proof .fixPair")
    page.select_option("#jump", "307")
    assert not page.locator("#proof .fixPair").count() and "ENWI EAEA" in page.inner_text("#fixLive")
    assert not violent.search(page.inner_text("#proof"))
    click("#skip")
    assert page.is_hidden("#translated") and not page.locator(".translation").count()
    assert "340" in page.inner_text("#conclusion .verdict") and not page.locator("#spellNote").count()
    assert not page.locator("#conclusion .finishTurn").count()
    page.locator("#exception").scroll_into_view_if_needed()
    before_notes = page.evaluate("window.scrollY")
    click("#exception")
    assert page.locator("#box .clueNote").count() == 3
    assert "DEATH" not in page.inner_text("#box")
    click("#close")
    page.wait_for_selector("#exception:focus")
    assert abs(before_notes - page.evaluate("window.scrollY")) <= 2
    click("#nextLetter")
    click("#toTable")
    assert page.is_visible("#showLetter")
    click("#showLetter")
    assert page.is_visible("#translated") and page.is_visible(".translation")
    click(".translation summary")
    click("#lang")
    assert page.is_visible(".translation[open]")
    click("#lang")
    click("#hideLetter")
    assert page.is_hidden("#translated") and page.is_visible("#showLetter")
    click("#showLetter")
    click("#againGraph")
    assert page.is_visible("#graph.masked") and not page.locator("#scraps").count()
    click("#pageBack")
    click("#retry")
    assert page.locator(".cell.point").get_attribute("data-index") == "22"
    # A1: the six letters of the middle and the opening are parts of a reading: "…".
    assert page.locator("#scraps button>code").all_text_contents() == ["TIEVNO…", "TRYING…"]
    click("#wordHint")
    assert "TRY" in page.inner_text("#wordNote")
    click("#scraps button:last-child")
    assert page.is_hidden("#commit")
    click("#scraps button:first-child")
    assert page.is_hidden("#commit")
    assert page.locator("#scraps .unfolded").count() == 2
    assert page.inner_text("#scraps").count("これを選ぶ") == 2
    assert all("間隔" not in s and "回" not in s for s in page.locator("#scraps .unfolded").all_inner_texts())
    assert page.locator("#scraps .unfolded span code").all_text_contents() == ["INLSTNAEE…", "IHOPEYOUA…"]
    assert page.locator("#scraps [aria-pressed=true]").count() == 0
    click("#scraps button:last-child")
    assert page.locator(".cell.sampled").evaluate_all("els=>els.map(x=>1+Number(x.dataset.index))") == [23,42,61,80,99,118]
    assert page.locator(".traces .sample").count() == 5
    # A2: the six letters as read, straight from letter to letter (not the pairs as counted, which carry data-form).
    assert not page.locator(".traces [data-form]").count()
    assert "23 → 42 → 61 → 80 → 99 → 118" in page.inner_text("#scrapPath")
    assert page.is_visible("#commit") and page.input_value("#range") == "19"
    click("#manual")
    click('[data-p="6"]')
    click("#settings")
    click("#review")
    page.locator(".memo .trials summary").last.click()
    click('#memory [data-letter="6"][data-gap="5"]')
    assert page.is_visible("#graph.masked") and page.input_value("#range") == "5"
    click("#pageBack")
    assert page.locator(".memo .trials[open]").count() == 1
    click("#pageForward")
    click("#settings")
    click("#creature")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    page.wait_for_selector("#settings:focus")
    click("#settings")
    # Bottom-right corner, where the confirm button can open under the pointer.
    reset_box = page.locator("#reset").bounding_box()
    page.dblclick("#reset", position={"x": reset_box["width"] - 4, "y": 38})
    assert len(state()["done"]) == 3
    if page.is_visible("#keepRecord"):
        click("#keepRecord")
    page.focus("#reset")
    page.keyboard.down("Enter")
    page.keyboard.down("Enter")
    page.keyboard.up("Enter")
    assert len(state()["done"]) == 3
    if page.is_hidden("#eraseRecord"):
        click("#reset")
    click("#eraseRecord")
    assert state()["done"] == [] and page.is_visible("#light")
    assert state()["caseProgress"] == state()["stamps"] == 0 and not state()["resumeCase"]
    click("#quiet")
    click("#begin")
    page.wait_for_selector("#senderMemo")
    assert page.is_visible("#senderMemo") and not state().get("telegramOpened")
    assert page.is_disabled("#pageBack") and page.is_disabled("#pageForward")
    # The TH guess made before the reset ("same") is gone: the next player guesses afresh at 3 / 5.
    for sel in ("#teach", '.cell[data-index="0"]', '.cell[data-index="40"]', '.cell[data-index="39"]', '.cell[data-index="2"]', "#teach"):
        click(sel)
    tiles = page.locator("#eePad button")
    for a, b in ((0, 1), (1, 2)):
        tiles.nth(a).click()
        tiles.nth(b).click()
    click("#teach")
    click('.cell[data-index="13"]')
    click('.cell[data-index="27"]')
    assert page.locator("[data-guess]").count() == 2 and not page.locator('[data-guess][aria-pressed="true"]').count()
    assert page.inner_text("#guessNote") == ""
    assert not errors, errors
    print("PASS: history, mobile navigation, EE review, hidden peaks, hints, scene 14, summary, focus, safe reset, a fresh guess")
    page.close()


def finale_timing(browser, fast=False):
    """Motion on. Continuous play waits at the three exceptions; single steps pass through."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="no-preference")
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.clock.install()
    page.goto(URL)
    page.evaluate("""() => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify({lang: 'ja',
        posts: [], hiddenRuns: {}, latest: {}, trials: {}, hits: {4: 0, 5: 0, 6: 0},
        done: [{id: 4, date: '2026-12-19'}, {id: 5, date: '2026-12-19'}], stage: 6, calm: false, showGuide: true,
        caseProgress: 8, stamps: 15, intro: true, taught: true, telegramOpened: true}))""")
    page.reload()
    page.click("#quiet")
    page.clock.run_for(2000)
    page.click('[data-p="19"]')
    page.click('[data-p="5"]')
    page.click('[data-choice="19"]')
    page.click('[data-fold="10"]')
    page.click('[data-fold="9"]')
    page.click("#readNine")
    at = lambda: int(page.inner_text("#counter").split(" /")[0])
    if fast:
        page.click("#settings")
        page.click('[data-pace="fast"]')
        page.click("#close")
        assert key_saved(page)["basePace"] == "fast"
    # H5: from the wrap page, letter 0 says that the reading starts again from letter 1, and waits for Play.
    page.clock.run_for(15000)
    assert at() == 0 and "再生" in page.inner_text("#pause") and "1文字目からたどり直します" in page.inner_text("#proof")
    page.click("#pause")
    # Play waits where the sections are named (1), where the path wraps inside its section (10, H2), for the dotted
    # pair (17) and where it reads IN (84, G10), where the second section begins (154, G1), at the three exceptions and
    # where LIFE IS is read (306, H2): 10 and 306 at every width now.
    for stop in (1, 10, 17, 84, 154, 249, 301, 306, 307):
        for _ in range(400):
            page.clock.run_for(250)
            if at() >= stop:
                break
        assert at() == stop and "再生" in page.inner_text("#pause") and page.is_visible("#proof .holdNote"), stop
        page.clock.run_for(15000)
        assert at() == stop
        page.click("#pause")
    page.select_option("#jump", "249")
    page.click("#step")
    assert at() == 250
    assert not errors, errors
    print("PASS: finale waits at 0 from the wrap page, then at 1, 10, 17, 84, 154, 249, 301, 306 and 307 while playing", "fast" if fast else "normal")
    page.close()


def practice(browser):
    """Solve from visible paper only. The key and the archive must not change."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    click = page.click
    state = lambda: page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'))")
    page.goto(URL)
    for sel in ["#quiet", "#begin", "#bypass", '[data-p="14"]', "#helper", "#nextHint", "#nextHint"]:
        click(sel)
    assert "14" in page.inner_text("#advice") and "間隔14の棒を押して" not in page.inner_text("#advice")
    click('[data-p="9"]')
    assert "THESHIP" in page.inner_text("#advice")
    click('[data-choice="14"]')
    click("#skip")
    click("#nextLetter")
    click('[data-doc="5"]')
    click("#teach")
    page.locator("#range").evaluate("""el => {el.value = '17'; el.dispatchEvent(new Event('input'))}""")
    assert "PEOPLEON" not in page.text_content("#experiment")
    click('[data-p="17"]')
    click("#ledger summary")
    assert "PEOPLEON" not in page.inner_text("#experiment")
    click('[data-decode="0"]')
    click("#lang")
    assert page.inner_text('[data-decode="0"] b') == "P"
    click("#lang")
    click("#decodePair")
    click('[data-p="12"]')
    click('[data-choice="17"]')
    click("#skip")
    before = state()
    click("#after [data-post]")
    for i, (length, target, first, middle) in enumerate([
        (86, 13, "THETIDE", "THESAND"),
        (75, 8, "ITAPPED", "THEDOTS"),
        (67, 15, "TONIGHT", "STARMAP")
    ]):
        click(f'[data-note="{i}"]')
        lead = page.inner_text(".postLead")
        assert "1本の帯" in lead and "端のつなぎ方が違います" in lead and "間隔とは関係" not in lead
        paper = "".join(page.locator(".postGrid span").all_text_contents())
        assert len(paper) == length
        totals = []
        for gap in range(1, 31):
            pairs = Counter(zip(paper, paper[gap:]))
            totals.append(sum(v-1 for v in pairs.values()))
        assert page.locator(".postChart .bar").evaluate_all(
            "bs=>bs.map(b=>Number(b.getAttribute('aria-label').match(/[0-9]+/g)[1]))") == totals
        ranked = sorted(range(1, 31), key=lambda g: -totals[g-1])
        assert ranked.index(target) == (1 if i == 2 else 0)
        if i == 2:
            assert ranked[:2] == [8, 15]
            assert totals[7] == 10 and totals[14] == 9
        other = next(g for g in ranked if g != target)
        click(f'[data-step="{other}"]')
        assert not page.locator("[data-try]").count()
        page.locator(f'[data-high="{target}"]').press("Enter")
        click("#postPairs summary")
        assert str(totals[target-1]) + "回" in page.inner_text("#postPairs div")
        assert "左上" in page.inner_text("#postPairs div")
        click("#postPairs summary")
        candidates = page.locator(f'[data-try="{target}"] code')
        # Round 4, second half, T: an opening and a middle are only part of a reading, so each ends in "…" (the
        # owner's principle of 12/19 and 12/21, as on the desk's cards; post_ellipsis_round4b has the rest).
        assert candidates.all_text_contents() == [first + "…", middle + "…"]
        click('#paperTrack [data-part="1"]')
        assert page.locator(".pathSteps small").all_text_contents() == [
            str(1 + ((length//2+k)*target) % length) for k in range(7)]
        assert f"{length//2+1}文字目" in page.inner_text("#trailRule")
        click('[data-cell="0"]')
        assert f"紙の{(length//2)*target % length+1}番" in page.inner_text("#trailRule")
        click('#paperTrack [data-part="0"]')
        if i == 2:
            assert page.locator('[data-try="8"] code').all_text_contents() == ["THEMOON…", "EREALHH…"]
            assert page.locator('[data-try="8"]').evaluate("e=>getComputedStyle(e).backgroundColor") == page.locator('[data-try="15"]').evaluate("e=>getComputedStyle(e).backgroundColor")
            click('[data-cell="5"]')
            assert "76−67＝9" in page.inner_text("#trailRule")
        click(f'[data-try="{other}"]')
        assert page.inner_text("#postFeedback") and page.is_hidden(".written")
        if i == 0:
            click('#postHelp')
            click('#morePostHint')
            click('#morePostHint')
            assert "THETIDE" in page.inner_text("#postHint")
            click('#morePostHint')
            click('[data-note="2"]')
            click('[data-note="0"]')
            click("#pageBack")
            assert page.is_visible("#nextLetter")
            click("#pageForward")
            click("#lang")
            assert page.inner_text("#postTitle") == "From the shore"
            click("#lang")
            assert candidates.all_text_contents() == [first + "…", middle + "…"]
        page.locator(f'[data-try="{target}"]').press("Space")
        if i == 1:
            assert page.inner_text("#post .written").strip().endswith("They mean HELLO.")
        if i == 2:
            fact = page.inner_text(".postFact")
            assert "10回" in fact and "9回" in fact and "1回少ない" in fact and "偶然" in fact
        actual = re.sub("[^A-Z]", "", page.inner_text("#post .written").upper())
        decoded = "".join(paper[(k*target) % length] for k in range(length))
        assert decoded == actual
        assert page.is_visible("#post .translation[open]")
        assert state()["posts"] == list(range(i+1))
    for k in ["stage", "trials", "hits", "done", "latest", "hiddenRuns"]:
        assert state()[k] == before[k]
    click("#nextPost")
    assert page.is_visible("#nextLetter")
    page.reload()
    click("#quiet")
    assert state()["posts"] == [0,1,2]
    click("#settings")
    click("#reset")
    click("#eraseRecord")
    assert not state()["posts"]
    assert not errors, errors
    print("PASS: trial history, hints, direct choices, 3 other texts, 90 counts, 7-letter paths, restore & reset")
    page.close()


def case_first(browser):
    """Case files before practice: the guess, the shared summary setting, then the practice suggestion."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(6000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    click = page.click
    scene = lambda: page.get_attribute("#story", "data-scene")
    state = lambda: page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'))")
    z408 = json.loads((ROOT / "tests/fixtures/z408.json").read_text(encoding="utf-8"))
    page.goto(URL)
    click("#quiet")
    click("#beginCase")
    page.wait_for_selector("#caseEnter")
    assert scene() == "intro" and "物語の中の時刻で、制限時間はありません" in page.inner_text(".clockNote")
    click("#caseEnter")
    click("#caseNext")
    for i in range(3):
        click(f'[data-paper="{i}"]')
    click("#caseNext")
    # The guess shares the progress number of the three pages.
    assert scene() == "crib" and state()["caseProgress"] == 1
    click("#writeI")
    page.locator("#killDial").fill("6")
    click("#placeKill")
    click('[data-pick="LIKE"]')
    assert not page.is_checked("#cribBrief")
    click("#caseNext")
    assert scene() == "hardens" and state()["caseProgress"] == 2
    # No setting yet: the full text. The button is the desk's "summary only" setting.
    assert "brief" not in state() and page.locator(".z408Text").count() == 1
    assert re.sub("[^A-Z]", "", page.inner_text(".z408Text")) == z408["pt"]
    click("#caseBrief")
    assert state()["brief"] is True and page.locator(".z408Text").count() == 0
    assert page.evaluate("document.activeElement.id") == "z408Head"
    assert not re.search("殺|死", page.inner_text(".z408Letter p"))
    click("#caseBrief")
    assert state()["brief"] is False and page.locator(".z408Text").count() == 1
    assert page.evaluate("document.activeElement.id") == "z408Head"
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    click("#caseBrief")
    for name in ("hold", "name", "nameNote", "letter", "map", "return"):
        if page.is_visible("#caseSeal"):
            page.locator("#caseSeal").press("Enter")
        click("#caseNext")
        assert scene() == name, scene()
    # Practices 1 and 4 (the two the case files suggest) are both open: suggest Practice 1 first. The finale stays one tap away.
    assert page.is_visible("#casePractice") and "練習1" in page.inner_text("#casePractice")
    assert page.locator("#caseNext.primary").count() == 0 and page.is_visible(".caseAdvice")
    assert page.get_attribute("#casePractice", "aria-describedby") == "caseAdvice"
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator("#casePractice").press("Enter")
    assert page.is_visible("#deck") and page.is_hidden("#story")
    assert page.get_attribute('[data-doc="4"]', "aria-current") == "step"
    click("#pageBack")
    assert scene() == "return" and page.is_visible("#casePractice")
    click("#caseNext")
    assert page.is_visible("#deck") and "Z340" in page.inner_text("#paperTitle")
    # The same setting reaches the finale, and a change there reaches Z408.
    assert page.is_checked("#brief")
    click("#brief")
    assert state()["brief"] is False
    click("#pageBack")
    for name in ("return", "map", "letter", "nameNote", "name", "hold"):
        assert scene() == name, scene()
        click("#pageBack")
    assert scene() == "hardens" and page.locator(".z408Text").count() == 1
    # With Practice 1 done, the suggestion moves on to Practice 4 (the case files suggest only 1 and 4). With both done, it is gone.
    for done, suggestion in (([4], "練習4"), ([4, 5], None)):
        page.evaluate("""done => {
            const s = JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'));
            s.done = done.map(id => ({id, date: '2026-12-19'}));
            s.caseView = {at: 'return', parts: 0};
            s.resumeCase = true;
            localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(s));
        }""", done)
        page.reload()
        click("#quiet")
        page.wait_for_selector("#caseNext")
        assert scene() == "return"
        if suggestion:
            assert suggestion in page.inner_text("#casePractice") and page.locator("#caseNext.primary").count() == 0
        else:
            assert not page.locator("#casePractice, .caseAdvice").count() and page.locator("#caseNext.primary").count() == 1
    assert not errors, errors
    print("PASS: case files first, the Hardens' guess, shared summary setting both ways, practice suggestion, finale")
    page.close()


def crib_keys(browser):
    """The guess by keyboard alone. The slider speaks its position. A reload starts the guess again."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page.set_default_timeout(6000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    active = lambda: page.evaluate("document.activeElement.id")
    page.goto(URL)
    for sel in ("#quiet", "#beginCase", "#caseEnter", "#caseNext", '[data-paper="0"]', '[data-paper="1"]', '[data-paper="2"]'):
        page.click(sel)
    page.locator("#caseNext").press("Enter")
    assert page.get_attribute("#story", "data-scene") == "crib" and active() == "caseTitle"
    # Move 1 is a choice of three. A wrong choice keeps the focus and says why, without blame (G15).
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.dataset.ipick") == "most"
    page.keyboard.press("Enter")
    assert "Mを表していました" in page.inner_text("#killStatus") and page.get_attribute('[data-ipick="most"]', "aria-pressed") == "true"
    assert page.evaluate("document.activeElement.dataset.ipick") == "most" and not page.locator(".z408 .zc b:not(:empty)").count()
    page.keyboard.press("Tab")
    assert active() == "writeI"
    page.keyboard.press("Enter")
    assert active() == "killDial" and page.get_attribute("#killDial", "aria-valuetext") == "1行目の2番目から"
    page.keyboard.press("ArrowRight")
    assert page.get_attribute("#killDial", "aria-valuetext") == "1行目の3番目から"
    assert page.is_disabled("#placeKill") and "IとLの2つ" in page.inner_text("#killStatus")
    for _ in range(3):
        page.keyboard.press("ArrowRight")
    assert page.get_attribute("#killDial", "aria-valuetext") == "1行目の6番目から" and page.is_enabled("#placeKill")
    page.keyboard.press("Tab")
    assert active() == "killMore"
    page.keyboard.press("Tab")
    assert active() == "placeKill"
    page.keyboard.press("Enter")
    # The notes now name what the page shows. Reading goes on from their heading to the next step.
    assert active() == "caseLead" and page.is_hidden("#caseNext") and "17行目" in page.inner_text("#killStatus")
    page.keyboard.press("Tab")
    assert active() == "openReminder"
    page.keyboard.press("Enter")
    assert page.evaluate("document.activeElement.dataset.pick") == "HIKE"
    page.keyboard.press("Enter")
    assert "もうLが入って" in page.inner_text("#pickStatus") and page.get_attribute('[data-pick="HIKE"]', "aria-pressed") == "true"
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    assert active() == "caseLead" and page.is_visible("#caseNext") and "I\u00a0LIKE\u00a0KILL" in page.inner_text("#pickStatus")
    page.keyboard.press("Tab")
    assert active() == "cribBrief"
    page.keyboard.press("Tab")
    assert active() == "caseNext"
    # Wide screens: the notes stay below the bookmark bar while the page of symbols scrolls.
    page.evaluate("window.scrollTo(0, document.querySelector('.z408 .zc[data-i=\"300\"]').getBoundingClientRect().top + scrollY - 400)")
    assert page.evaluate("Math.round(document.querySelector('.caseNotes').getBoundingClientRect().top)") == 52
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#writeI")
    assert page.get_attribute("#story", "data-scene") == "crib" and page.is_hidden("#caseNext")
    assert not page.locator(".z408 .zc b:not(:empty)").count()
    assert not errors, errors
    print("PASS: the guess by keyboard, the slider's spoken position, focus after the guess, a fresh guess after reload")
    page.close()


def case_narrow(browser):
    """At 320px in English: the guess and its three hints, the four KILLs, the letter, the practice suggestion."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 320, "height": 640}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(6000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    click = page.click
    scene = lambda: page.get_attribute("#story", "data-scene")
    active = lambda: page.evaluate("document.activeElement.id")
    fits = lambda: page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.goto(URL)
    click("#quiet")
    click("#beginCase")
    page.wait_for_selector("#caseEnter")
    click("#lang")
    assert page.locator("html").get_attribute("lang") == "en" and "no time limit" in page.inner_text(".clockNote") and fits()
    click("#caseEnter")
    click("#caseNext")
    for i in range(3):
        click(f'[data-paper="{i}"]')
    click("#caseNext")
    assert scene() == "crib" and fits()
    click("#writeI")
    page.locator("#killDial").fill("3")
    assert page.get_attribute("#killDial", "aria-valuetext") == "Row 1, from symbol 3" and fits()
    # Three hints: where to look, how to think, then the answer. The third closes them.
    click("#cribHelp")
    assert page.get_attribute("#cribHelp", "aria-expanded") == "true" and active() == "cribMore"
    for level in (1, 2, 3):
        assert f"Hint {level} / 3" in page.inner_text("#cribHint") and fits(), level
        if level < 3:
            click("#cribMore")
    assert "symbol 6 in row 1" in page.inner_text("#cribHint")
    click("#cribMore")
    assert page.is_hidden("#cribHint") and active() == "cribHelp" and page.get_attribute("#cribHelp", "aria-expanded") == "false"
    page.locator("#killDial").fill("6")
    click("#placeKill")
    assert page.is_hidden("#caseNext") and fits()
    click("#cribHelp")
    assert "Hint 1 / 2" in page.inner_text("#cribHint") and fits()
    click("#cribMore")
    assert "Hint 2 / 2" in page.inner_text("#cribHint") and "L?K?" in page.inner_text("#cribHint")
    assert "below" not in page.inner_text("#cribHint") and "where ? can be any letter" in page.inner_text("#cribHint")
    click("#cribMore")
    assert page.is_hidden("#cribHint")
    click('[data-pick="LIKE"]')
    assert page.is_visible("#caseNext") and page.is_visible("#cribGate") and "finale" in page.inner_text("#cribBriefNote") and fits()
    click("#caseNext")
    assert scene() == "hardens" and page.locator(".z408Text").count() == 1 and fits()
    click("#caseBrief")
    assert page.locator(".z408Text").count() == 0 and fits()
    for name in ("hold", "name", "nameNote", "letter", "map", "return"):
        if page.is_visible("#caseSeal"):
            page.locator("#caseSeal").press("Enter")
        click("#caseNext")
        assert scene() == name and fits(), name
    assert "Practice 1" in page.inner_text("#casePractice") and fits()
    click("#lang")
    assert "練習1" in page.inner_text("#casePractice") and fits()
    assert not errors, errors
    print("PASS: 320px in English: the guess and its hints, the four KILLs, the letter, the practice suggestion")
    page.close()


def crib_motion(browser):
    """The guess's letters ink in with motion on. Reduced motion, or the desk's Motion off, shows only the result."""
    inked = {}
    for mode in ("motion", "reduce", "calm"):
        page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900},
                                reduced_motion="reduce" if mode == "reduce" else "no-preference")
        page.set_default_timeout(6000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(URL)
        for sel in ("#quiet", "#beginCase", "#caseEnter"):
            page.click(sel)
        if mode == "calm":
            page.click("#motion")
        assert page.evaluate("document.body.classList.contains('calm')") == (mode != "motion"), mode
        for sel in ("#caseNext", '[data-paper="0"]', '[data-paper="1"]', '[data-paper="2"]', "#caseNext"):
            page.click(sel)
        # Count the animations started on the page of symbols.
        page.evaluate("""() => {
            window.inked = 0;
            const animate = Element.prototype.animate;
            Element.prototype.animate = function (...args) {
                if (this.closest('.z408')) window.inked++;
                return animate.apply(this, args);
            };
        }""")
        page.click("#writeI")
        page.locator("#killDial").fill("6")
        page.click("#placeKill")
        assert page.locator('.z408 [data-sign="/"] b').all_text_contents() == ["K"] * 6, mode
        inked[mode] = page.evaluate("window.inked")
        slide = page.locator(".zSlip").evaluate("e => getComputedStyle(e).transitionDuration")
        assert (slide != "0s") == (mode == "motion"), (mode, slide)
        assert not errors, errors
        page.close()
    assert inked["motion"] >= 14 and inked["reduce"] == inked["calm"] == 0, inked
    print("PASS: the guess inks in with motion on, and holds still with reduced motion or Motion off")


def finishing(browser):
    """Dialogs keep their height, Escape always closes, card hints, history wording, the path recap."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    page.set_default_timeout(6000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    click = page.click
    page.goto(URL)
    page.evaluate("""() => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify({lang: 'ja',
        posts: [0, 1, 2], hiddenRuns: {}, latest: {4: [9, 14], 5: [13, 17], 6: [5, 19]}, trials: {4: [9, 14], 5: [13, 17], 6: [5, 19]},
        hits: {4: 0, 5: 2, 6: 1}, done: [{id: 4, date: '2026-12-19'}, {id: 5, date: '2026-12-19'}, {id: 6, date: '2026-12-19'}],
        stage: 6, calm: false, showGuide: true, caseProgress: 8, stamps: 15, intro: true, taught: true, telegramOpened: true}))""")
    page.reload()
    # The cover does not name Z408 yet: the first case letter and the finale can switch to a summary (E5, N27).
    assert "事件編の1通目と最終章は、要旨だけに切り替えて読めます" in page.inner_text(".disclaimer") and "Z408" not in page.inner_text(".disclaimer")
    click("#quiet")
    page.wait_for_selector("#range")
    # The archive keeps its height: × stays put from the warning to the scans and the timeline.
    pos = lambda: page.evaluate("(()=>{const r=document.getElementById('close').getBoundingClientRect();return [Math.round(r.left),Math.round(r.top)]})()")
    click("#archive")
    before = pos()
    if page.is_visible("#showScans"):
        click("#showScans")
    assert pos() == before
    click("#timeline")
    assert pos() == before
    # Escape closes the whole dialog, even on the timeline opened from the archive.
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    assert page.evaluate("document.activeElement.id") == "archive"
    click("#how")
    text = page.inner_text("#boxBody")
    assert "物語の中の時刻で、制限時間はありません" in text and "演出" not in text
    assert "記号の数です" in text and "新聞3紙に分けて送った" in text and "絞れません" not in text
    assert "最後の18個の記号" in page.text_content("#boxBody") and "末尾18文字" not in page.text_content("#boxBody")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    # The finale's key names the two Y-like signs as signs.
    click("#inspect")
    assert page.locator("#boxBody p .signChip").count() == 2 and "解読チームから借りた" in page.inner_text("#boxBody p")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    click('[data-p="19"]')
    assert page.locator("#reading .pairSign .signChip svg").count() == 2 and "英字では" not in page.inner_text("#reading")
    # The path of the night: the steps, one card per letter, the record under the solved chapters.
    click("#settings")
    click("#review")
    page.wait_for_selector("#recapTitle")
    assert page.locator(".pathType li").all_text_contents() == ["予想する（高い棒・多い記号・出てきそうな語）", "試し読み", "続きも英語か確かめる"]
    assert [t.split()[0] for t in page.locator(".pathCard .pathTag").all_text_contents()] == ["練習1", "練習4", "別の手紙", "Z408", "Z13・Z32", "最終章"]
    assert page.locator(".pathCard .clue").count() == 6 and page.locator(".pathCard .found").count() == 6
    assert "間隔14の山（26回）" in page.inner_text(".pathCard >> nth=0") and "間隔19の山（37回）" in page.inner_text(".pathCard >> nth=5")
    assert page.locator(".memo").count() == 3 and page.locator(".pathCard.memo .pathNote").count() == 3
    assert "Z13" in page.inner_text(".pathEnd") and "340" in page.inner_text(".pathEnd")
    path = page.inner_text(".pathway")
    for word in ("死", "殺", "暴力", "爆弾", "KILL", "DEATH", "ガス室"):
        assert word not in path, word
    # The Z408 card says the word could be read again, not that the symbols repeat. Most pairs, not all.
    assert "同じ記号の並び" not in path and "多く" in page.inner_text(".pathCard >> nth=0")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.set_viewport_size({"width": 320, "height": 640})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    click("#lang")
    assert page.locator(".pathType li").count() == 3 and "Your path" in page.inner_text("#pathTitle")
    assert "; compared gap" in page.locator(".memo .pathNote").last.inner_text()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    click("#lang")
    page.set_viewport_size({"width": 390, "height": 844})
    # The former trap: Escape on the timeline, then the review buttons and the hint respond.
    click("#archive")
    click("#timeline")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    click('[data-again-graph="6"]')
    page.wait_for_selector("#graph.masked")
    click("#helper")
    page.wait_for_selector("#advice:not([hidden])")
    # Retry with cards: the hint is there, and its third step names the card that works.
    click("#pageBack")
    page.wait_for_selector("#recapTitle")
    click('[data-retry="4"]')
    page.wait_for_selector("#scraps")
    assert page.is_visible("#helper") and page.inner_text("#premise") == ""
    click("#helper")
    click("#nextHint")
    click("#nextHint")
    assert "THESKY" in page.inner_text("#advice") and "THESHIP" in page.inner_text("#advice")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.set_viewport_size({"width": 320, "height": 640})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.set_viewport_size({"width": 390, "height": 844})
    with page.expect_download() as download:
        click("#pageBack")
        page.wait_for_selector("#recapTitle")
        click("#savePNG")
    assert download.value.path().read_bytes().startswith(b"\x89PNG")
    assert not errors, errors
    print("PASS: fixed dialog height, Escape closes, history wording, finale key, path recap, card hints, PNG")
    page.close()


def fixed_sheets(browser):
    """The archive, the timeline and the guide share one height, so × never moves. Nothing overflows at 320px."""
    for width, height in ((1280, 800), (390, 844), (740, 360), (320, 640)):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce")
        page.set_default_timeout(6000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        fits = lambda: page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.goto(URL)
        page.click("#quiet")
        page.click("#begin")
        page.wait_for_selector("#senderMemo")
        pos = lambda: page.evaluate("(()=>{const r=document.getElementById('close').getBoundingClientRect();return [Math.round(r.left),Math.round(r.top)]})()")
        page.click("#archive")
        warning = pos()
        # H19: the list first, then Z340's warning, then its scans. × stays put through all three.
        page.click('[data-archive="1"]')
        assert pos() == warning and fits(), (width, "warning")
        page.click("#showScans")
        assert pos() == warning and fits(), (width, "scans")
        z13 = page.locator('[data-archive="2"]').bounding_box()
        close = page.locator("#close").bounding_box()
        assert z13["y"] + z13["height"] <= close["y"] or z13["y"] >= close["y"] + close["height"] or z13["x"] + z13["width"] <= close["x"], width
        page.click("#timeline")
        assert pos() == warning and fits(), (width, "timeline")
        page.keyboard.press("Escape")
        page.wait_for_selector("#box", state="hidden")
        assert page.evaluate("document.activeElement.id") == "archive"
        page.click("#how")
        assert fits(), (width, "guide")
        # At 320px the guide's title takes two lines. × keeps to the top of the bar all the same.
        assert pos() == warning, (width, "guide")
        page.keyboard.press("Escape")
        page.wait_for_selector("#box", state="hidden")
        # The keys of the solved letters (key archive design 3.3, 7.2): their shelf on the list, each key's three tabs
        # and a letter's card with its key line keep × where it was too.
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                      {**FINALE_READY, "done": FINALE_READY["done"] + [{"id": 6, "date": "2026-12-20"}], "filedKeys": 3})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector("#paperTitle")
        page.click("#archive")
        assert pos() == warning and fits() and page.locator("#boxBody .keyShelf [data-archive]").count() == 2, (width, "keys' list")
        for key in ("6", "7"):
            page.click(f'#boxBody .keyShelf [data-archive="{key}"]')
            for tab in ("0", "1", "2"):
                page.click(f'#boxBody [data-tab="{tab}"]')
                assert pos() == warning and fits(), (width, "key", key, tab)
            page.click("#catalogTop")
        page.click('#boxBody [data-archive="0"]')
        assert pos() == warning and fits() and page.locator("#boxBody .bookFile").count() == 1, (width, "Z408's card")
        assert not errors, errors
        page.close()
    print("PASS: the archive (the keys' pages too), timeline and guide keep × in place at 1280, 390, 320 and a low landscape screen; 320px fits")


FINALE_READY = {"lang": "ja", "posts": [], "hiddenRuns": {}, "latest": {}, "trials": {}, "hits": {"4": 0, "5": 0, "6": 0},
                "done": [{"id": 4, "date": "2026-12-19"}, {"id": 5, "date": "2026-12-19"}], "stage": 6, "calm": False,
                "showGuide": True, "caseProgress": 8, "stamps": 15, "intro": True, "taught": True, "telegramOpened": True}


def reading_waits(browser):
    """Narrow screens keep the notes within reach. An exception scrolls its note and Play into view, Play
    returns to the paper, and a small screen also waits at a long note it cannot show under the paper."""
    for width, height in ((390, 844), (375, 667)):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce", has_touch=True)
        page.set_default_timeout(6000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.clock.install()
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", FINALE_READY)
        page.reload()
        page.click("#quiet")
        for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
            page.click(sel)
        # Only the fake clock moves the reading (play_to looks at the letter, then at Play: with real time running, the
        # reading could reach the stop between the two looks and be sent past it).
        page.clock.pause_at(page.evaluate("Date.now()") + 50)
        # Each exception is named where it is met, and row 10 is not a "section" before letter 1 names it.
        jump = page.text_content("#jump")
        assert not re.search("書き間違い|並べ替えなし|最後の2行|区画", jump), jump
        at = lambda: int(page.inner_text("#counter").split(" /")[0])
        top = lambda sel: page.evaluate("s => document.querySelector(s).getBoundingClientRect().top", sel)
        bottom = lambda sel: page.evaluate("s => document.querySelector(s).getBoundingClientRect().bottom", sel)
        bar = lambda: page.evaluate("(() => { const m = document.getElementById('deskMarker'); return m.hidden ? 0 : m.getBoundingClientRect().bottom })()")
        waiting = lambda: page.inner_text("#pause").strip() == "再生"

        def play_to(stop):
            for _ in range(800):
                page.clock.run_for(250)
                if at() >= stop:
                    return
                if waiting():
                    page.click("#pause")

        # Reduced motion starts paused at 0. Play runs the reading.
        assert at() == 0 and waiting()
        page.click("#pause")
        play_to(1)
        assert at() == 1 and top("#beat") >= bar()
        # The named sections wait for Play on every screen, with the note and Play in view.
        assert waiting() and page.is_visible("#proof .holdNote") and top("#pause") >= bar()
        assert bottom("#proof .holdNote") <= height
        if width == 375:
            page.click("#pause")
            assert top("#gridBox") >= 0, top("#gridBox")
            page.clock.run_for(300)
            assert at() > 1 and not page.locator("#proof .holdNote").count()
        else:
            page.click("#pause")
            page.clock.run_for(300)
            assert at() > 1 and not page.locator("#proof .holdNote").count()
            play_to(249)
            assert at() == 249 and waiting() and page.is_visible("#proof .holdNote")
            assert bottom("#proof .holdNote") <= height and top("#pause") >= bar()
            # Not named while it waits for the fix: the name is the answer (V2, V3, V4).
            assert "書き間違い" not in page.text_content("#jump") and "1つ目の立ち止まる所" in page.text_content("#jump")
            page.click("#pause")
            assert top("#gridBox") >= 0
            # Once the reading goes past it, the exception is named.
            page.clock.run_for(300)
            assert at() > 249 and "書き間違い" in page.text_content("#jump") and "区画" in page.text_content("#jump")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        page.close()
    print("PASS: narrow screens show the held notes and Play, return to the paper, and wait where a note cannot fit")


def case_return(browser):
    """Sent to practice from the end of the case files: Practice 4 (the telegram) goes on to the finale, without the
    key note."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(6000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.goto(URL)
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                  {**FINALE_READY, "done": [{"id": 4, "date": "2026-12-19"}], "stage": 5})
    page.reload()
    page.click("#quiet")
    page.click('[data-p="17"]')
    # Z408's guess is done (FINALE_READY, caseProgress 8): homophonic substitution has been met, so the telegram's letters
    # show at once, without the ? tiles and the guess on the second P (3.3, the owner's decision 4).
    assert not page.locator("[data-decode]").count() and not page.locator("#decodePair").count()
    assert page.locator("#reading .signalRow b").all_inner_texts() == list("PEOPLEON")
    for sel in ('[data-p="9"]', '[data-choice="9"]', '[data-choice="17"]', "#skip"):
        page.click(sel)
    # Back from the case files, Practice 4 leads to the finale; Practices 2 and 3 stay open from their envelopes.
    assert page.locator("#after .afterNote").count() == 1 and "練習2・3（記号を英字に戻す練習）は、封筒からいつでも開けます。" in page.inner_text("#after .afterNote")
    assert "最終章" in page.inner_text("#nextLetter")
    page.click("#nextLetter")
    assert page.is_visible("#deck") and "Z340" in page.inner_text("#paperTitle")
    assert not errors, errors
    page.close()
    print("PASS: back from the case files, Practice 4 leads on to the finale")


def found_marks(browser):
    """Three screens mark things as found. Each keeps its own look: the symbols of the guessed KILLs, centered stamps."""
    for width, height, touch in ((1280, 900, False), (390, 844, True)):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce", has_touch=touch)
        page.set_default_timeout(6000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(URL)
        for sel in ("#quiet", "#beginCase", "#caseEnter", "#caseNext", '[data-paper="0"]', '[data-paper="1"]',
                    '[data-paper="2"]', "#caseNext", "#writeI"):
            page.click(sel)
        page.locator("#killDial").fill("6")
        page.click("#placeKill")
        # Rows 1 and 17 now read KILL. Their symbols stay as large as every other symbol on the page.
        cells = page.locator(".z408 .zc").evaluate_all("""cs => cs.map(c => [+c.dataset.i, c.classList.contains('found'),
            Math.round(c.querySelector('svg').getBoundingClientRect().width)])""")
        found = {i: w for i, f, w in cells if f}
        usual = {w for i, f, w in cells if not f}
        assert sorted(found) == [5, 6, 7, 8, 278, 279, 280, 281] and len(usual) == 1, (width, found, usual)
        assert set(found.values()) == usual, (width, "symbol widths in the found KILLs", found, "elsewhere", usual)
        assert not errors, errors
        page.close()
    # Practice 1: the letters of the EE stamps sit in the middle of each stamp.
    page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page.set_default_timeout(6000)
    page.goto(URL)
    for sel in ("#quiet", "#begin", "#teach", '.cell[data-index="0"]', '.cell[data-index="40"]',
                '.cell[data-index="39"]', '.cell[data-index="2"]'):
        page.click(sel)
    assert page.locator(".stamps .found span").all_text_contents() == ["EEE", "EE"]
    offsets = page.locator(".stamps .found span").evaluate_all("""ss => ss.map(s => {
        const range = document.createRange();
        range.selectNodeContents(s);
        const text = range.getBoundingClientRect(), box = s.getBoundingClientRect();
        return Math.round((text.left + text.right - box.left - box.right) / 2);
    })""")
    assert all(abs(d) <= 2 for d in offsets), ("stamp letters off center by px", offsets)
    page.close()
    print("PASS: the found KILLs keep their symbols, and the practice stamps stay centered")


def crib_gate(browser):
    """Before the full Z408 letter: the finale's warning and "summary only" box. One setting serves both."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(6000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    click = page.click
    state = lambda: page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'))")
    page.goto(URL)
    for sel in ("#quiet", "#beginCase", "#caseEnter", "#caseNext", '[data-paper="0"]', '[data-paper="1"]', '[data-paper="2"]', "#caseNext", "#writeI"):
        click(sel)
    page.locator("#killDial").fill("6")
    click("#placeKill")
    assert page.is_hidden("#cribGate")
    click('[data-pick="LIKE"]')
    gate = page.inner_text("#cribGate")
    assert "死や暴力に触れる文があります" in gate and "最終章にも使われます" in gate and not page.is_checked("#cribBrief")
    assert page.get_attribute("#cribBrief", "aria-describedby") == "cribBriefNote"
    page.evaluate("document.querySelector('#cribGate').scrollIntoView({block:'center'})")
    y = page.evaluate("scrollY")
    click("#cribBrief")
    # The scene is drawn again: same place, same box, the setting saved.
    assert state()["brief"] is True and page.is_checked("#cribBrief")
    assert page.evaluate("document.activeElement.id") == "cribBrief" and page.evaluate("scrollY") == y
    click("#caseNext")
    assert page.get_attribute("#story", "data-scene") == "hardens" and page.locator(".z408Text").count() == 0
    gist = page.inner_text(".z408Letter p")
    assert not any(word in gist for word in ("殺", "死")), gist
    click("#lang")
    gist = page.inner_text(".z408Letter p")
    assert not re.search(r"kill|death|dead|\bdie", gist, re.I), gist
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    print("PASS: the guess ends with the finale's warning and summary box, and the summary avoids words of killing and death")
    page.close()


PRACTICE_READY = {"lang": "ja", "posts": [], "hiddenRuns": {}, "latest": {}, "trials": {}, "hits": {"4": 0, "5": 0, "6": 0},
                  "done": [], "stage": 4, "calm": False, "showGuide": True, "caseProgress": 0, "stamps": 0,
                  "intro": True, "taught": True, "telegramOpened": True}


def practice_waits(browser, fast=False):
    """Motion on. Practice replays wait for Play at their long notes and at the question, and read one letter at a time."""
    for stage, target, waits in ((4, 14, {8: "読み終えたら", 81: "読み終えたら"}), (5, 17, {18: "見つけたら", 38: "読み終えたら"})):
        page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="no-preference")
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.clock.install()
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**PRACTICE_READY, "stage": stage})
        page.reload()
        page.click("#quiet")
        page.clock.run_for(2000)
        page.click(f'[data-p="{target}"]')
        if stage == 5:
            page.click("#decodePair")
        page.click('[data-p="9"]')
        page.click(f'[data-choice="{target}"]')
        at = lambda: int(page.inner_text("#counter").split(" /")[0])
        if fast:
            page.click("#settings")
            page.click('[data-pace="fast"]')
            page.click("#close")
            for slow in (True, False):
                page.click("#slow")
                assert page.get_attribute("#slow", "aria-pressed") == str(slow).lower()
                assert "はやい" in page.get_attribute("#slow", "aria-description")
                assert key_saved(page)["basePace"] == "fast" and key_saved(page)["slow"] == slow
            page.click("#settings")
            assert page.is_visible('[data-pace="fast"][aria-pressed=true]')
            page.click("#close")
        # H1: the first replay a player meets (Practice 1, and the telegram before Practice 1) waits at letter 0 for Play,
        # framed, with its line, however long the clock runs.
        assert at() == 0 and "awaiting" in page.get_attribute("#pause", "class") and "始まります" in page.inner_text("#playCue")
        page.clock.run_for(15000)
        assert at() == 0, (stage, at())
        page.click("#pause")
        seen = []
        for stop, needle in waits.items():
            for _ in range(2000):
                page.clock.run_for(50)
                seen.append((page.evaluate("Date.now()"), at()))
                if at() >= stop:
                    break
            assert at() == stop and "再生" in page.inner_text("#pause"), (stage, stop, at())
            assert needle in page.inner_text("#proof .holdNote"), (stage, stop)
            page.clock.run_for(15000)
            assert at() == stop, (stage, stop)
            page.click("#pause")
        # Even at Fast the middle goes one letter at a time.
        steps = [(t, n) for t, n in seen if 20 <= n <= 37]
        assert all(b - a in (0, 1) for (_, a), (_, b) in zip(steps, steps[1:])), stage
        firsts = {}
        for t, n in steps:
            firsts.setdefault(n, t)
        # Polling at 50 ms. Fast halves the 190 ms letter gap, not the stops.
        gaps = [firsts[n+1] - firsts[n] for n in range(20, 37)]
        # Practice 4 also has a 1,180 ms reading break here at both speeds.
        rests = [gap for gap in gaps if gap > 500]
        assert len(rests) == int(stage == 5) and all(1100 <= gap <= 1260 for gap in rests), (stage, rests)
        mean = (sum(gaps) - sum(rests)) / (len(gaps) - len(rests))
        lo, hi = (85, 115) if fast else (170, 215)
        assert lo <= mean <= hi, (stage, mean)
        # Single steps still pass through a wait point.
        page.select_option("#jump", str(list(waits)[0]))
        page.click("#step")
        assert at() == list(waits)[0] + 1
        assert not errors, errors
        page.close()
    print("PASS: practice replays wait at letters 8 and 81, and 18 and 38, and read one letter at a time", "fast" if fast else "normal")


def practice_round2(browser):
    """The practice notes of round 2: purpose, counting, the edge rule, splits on one line, the guess before the
    second P, shortcut buttons after the first bar, the magnifier, the walk through the pairs, the other letters."""
    for width, height, touch in ((390, 844, True), (1280, 800, False)):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce", has_touch=touch)
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        click = page.click
        page.goto(URL)
        click("#quiet")
        click("#begin")
        page.wait_for_selector("#senderMemo")
        memo = page.inner_text("#lesson")
        assert "同じ動きをくり返し" in memo and "いちばん多くそろう離し方" in memo and "THEのTHやHE" in memo
        click("#teach")
        for i in (0, 40, 39, 2):
            click(f'.cell[data-index="{i}"]')
        click("#teach")
        tiles = page.locator("#eePad button")
        for a, b in ((0, 1), (1, 2)):
            tiles.nth(a).click()
            tiles.nth(b).click()
        assert "もう一度" in page.inner_text(".eeTotal")
        click("#teach")
        click('.cell[data-index="27"]')
        click("#teach")
        assert page.inner_text("#teach") == "次は2マス先と組にする（間隔2）"
        # One pair at a time, with a running total that ends at the bar height.
        page.locator("#lessonDetail").scroll_into_view_if_needed()
        click("#lessonDetail")
        assert "1 / 13" in page.inner_text("#pairStepNote") and "EE" in page.inner_text("#pairStepNote")
        assert page.is_disabled("#pairBack") and page.locator(".repeatTable tr.now").count() == 1
        for _ in range(12):
            click("#pairOn")
        assert "16回" in page.inner_text("#pairStepNote") and "棒の高さ" in page.inner_text("#pairStepNote")
        assert page.evaluate("document.activeElement.id") == "pairBack"
        click("#close")
        # The heading of the next step stays in view even from the bottom of the page.
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        click("#teach")
        assert page.evaluate("document.getElementById('teachTitle').getBoundingClientRect().top") >= 0
        assert "偶然だけでもそろう目安" in page.inner_text("#lesson")
        click("#teach")
        click("#teach")
        page.wait_for_selector("#graph .bar")
        # The magnifier counts in plain words.
        click("#zoom")
        assert "転写" not in page.inner_text("#lens") and "同じ文字は紙面に10個" in page.inner_text("#lens")
        click("#unmark")
        # Counting explains the pairs at the edges with this letter's own numbers.
        click("#inspect")
        box = page.inner_text("#boxBody")
        assert "紙の端の組" in box and "26回から31回" in box
        click("#close")
        # Practice: the shortcut buttons wait for the first bar, then stay while the slider moves.
        if touch:
            assert page.is_hidden("#peaks")
            click('[data-p="9"]')
            assert page.is_visible("#peaks")
            page.locator("#range").fill("12")
            assert page.is_visible("#peaks")
        click('[data-p="14"]')
        click('[data-p="9"]')
        click('[data-choice="14"]')
        page.select_option("#jump", "1")
        # The note also keeps each number with its unit (keepUnits), so the split is picked out by its ＝.
        assert page.locator("#proof .unbroken").filter(has_text="＝").evaluate("e => e.getClientRects().length") == 1
        assert page.locator("#proof .unbroken").filter(has_text="＝").inner_text() == "（14＝13＋1）"
        page.select_option("#jump", "8")
        assert "反対側の端" in page.inner_text("#proof") and "数え" not in page.inner_text("#proof")
        click("#skip")
        click("#nextLetter")
        click('[data-doc="5"]')
        page.wait_for_selector("#senderMemo")
        # H7, 3.3: the telegram's note names no method before the guesses (homophonic substitution is named at the second P).
        assert "ふつうの換字なら" not in page.inner_text(".memoGuide") and "同音換字" not in page.inner_text("#senderMemo")
        click("#teach")
        page.wait_for_selector("#graph .bar")
        premise = page.inner_text("#premise")
        assert "形と読みは関係ありません" in premise and "記号" in page.inner_text(".clueKey") and "英字" in page.inner_text(".clueKey")
        # The one-tap guess before the second P. No verdict, and the reveal answers it.
        click('[data-p="17"]')
        click('[data-decode="0"]')
        assert page.is_visible("#twinGuess") and "4文字目" in page.inner_text("#decodeNote") and "思いますか" in page.inner_text("#decodeNote")
        assert page.get_attribute("#twinGuess", "role") == "group" and page.get_attribute("#twinNote", "role") == "status"
        click('[data-twin="diff"]')
        assert page.get_attribute('[data-twin="diff"]', "aria-pressed") == "true" and "確かめよう" in page.inner_text("#twinNote")
        assert not re.search("正解|不正解|まちが", page.inner_text("#response"))
        click("#lang")
        click("#lang")
        assert page.get_attribute('[data-twin="diff"]', "aria-pressed") == "true"
        click('[data-decode="3"]')
        note = page.inner_text("#decodeNote")
        assert "予想とは違って" in note and "これが同音換字です" in note and page.is_hidden("#twinGuess")
        click("#decodePair")
        click('[data-p="13"]')
        click('[data-choice="17"]')
        page.click("#step")
        assert page.locator("#proof .unbroken").filter(has_text="＝").evaluate("e => e.getClientRects().length") == 1
        click("#skip")
        # H23 (E9): the next step in words, for a player before Z408's guess who has not done Practice 3.
        assert "文に出てきそうな語を当てはめて読みます" in page.inner_text("#after .afterNote") and "最初の数手" not in page.inner_text("#after")
        # 3.3: a player who met homophonic substitution only here gets its purpose in the note, and the two steps below it.
        assert "記号を数えてもEが見つからないようにする工夫" in page.inner_text("#conclusion") and "Dの形" not in page.inner_text("#conclusion")
        assert page.locator("#conclusion .methodExample h3").all_text_contents() == ["同音換字", "転置"]
        # The other letters: one way of counting, a different way the ends join, shortcuts after the first bar.
        click("#after [data-post]")
        page.wait_for_selector(".postLead")
        lead = page.inner_text(".postLead")
        assert "1本の帯" in lead and "端のつなぎ方が違います" in lead and "間隔とは関係" not in lead
        assert page.is_hidden("#highBars")
        click("#postHelp")
        assert page.is_visible("#highBars")
        click("#postHelp")
        assert page.is_hidden("#highBars")
        click('[data-step="7"]')
        assert page.is_visible("#highBars")
        click("#postPairs summary")
        assert "どの手紙でも同じ数え方" in page.inner_text("#postPairs div")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        page.close()
    print("PASS: practice notes of round 2, counting at the edges, one-line splits, the guess before the second P, shortcuts, magnifier, pair walk, other letters")


def finale_round2(browser):
    """The finale of round 2 at 390 (touch, JA), 1280 (EN) and 320 (touch, JA): the old assumption tested,
    the edges on the fold page, going down to AAU, the named sections with their border and other heights,
    letter 17, the three fixes made by hand with hints, LIFE IS, the summary without death, the path card."""
    for width, height, touch, lang in ((390, 844, True, "ja"), (1280, 900, False, "en"), (320, 640, True, "ja")):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce", has_touch=touch)
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(URL)
        # Practices 2, 3 and 4 not done, so the finale also notes that letter-like symbols mean nothing by their shape.
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                      {**FINALE_READY, "lang": lang, "done": [{"id": 4, "date": "2026-12-19"}]})
        page.reload()
        ja = lang == "ja"
        fits = lambda: page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.click("#quiet")
        page.wait_for_selector("#premise")
        # E12: the row reading tests the old assumption. N16: the shape note.
        # H28 (b): the logic comes with the answer to the opening question, once a choice is made.
        assert ("横に読めば英語になるはずです" if ja else "reading across would give English") not in page.inner_text("#premise")
        page.click('[data-row="yes"]')
        assert ("横に読めば英語になるはずです" if ja else "reading across would give English") in page.inner_text("#premise")
        assert page.locator("#premise .clueShape").count() == 1
        # N30: the three tallest bars wait for the first bar.
        assert page.is_hidden("#peaks")
        page.click('[data-p="5"]')
        if touch:
            assert page.is_visible('[data-peak="19"]')
        page.click('[data-p="19"]')
        page.click('[data-choice="5"]')
        # C4: the second tallest bar was chance, without calling 37 and 30 close.
        note = page.inner_text("#response .observation")
        assert ("高い棒でも偶然" if ja else "Even a tall bar") in note and "近い" not in note and "close" not in note
        page.click('[data-choice="19"]')
        page.wait_for_selector("#foldTitle")
        # E4, B5, C1 on the fold page.
        assert ("端のつなぎ方は手紙ごとに違う" if ja else "join its edges in its own way") in page.inner_text("#fold")
        assert ("読む順番の手がかり" if ja else "clue to the reading order") in page.text_content("#straight")
        # The split 19 = 17 + 2 stays on one line (the page now also keeps 2文字 and 死や暴力 whole).
        assert page.locator("#fold .unbroken").filter(has_text=re.compile("[＝=]")).evaluate("e => e.getClientRects().length") == 1
        page.click('[data-fold="10"]')
        # E1: down the whole paper, row 11 column 4: AAU. N20: the next button is not named.
        outcome = page.inner_text("#foldOutcome")
        assert page.inner_text("#foldOutcome .type") == "I HOPE YOU AAU…" and ("11行4列" if ja else "row 11, col 4") in outcome
        assert not re.search("「|“", page.inner_text("#foldTask"))
        page.click('[data-fold="9"]')
        page.click("#readTen")
        assert "AAU" in page.inner_text("#fold .foldTip") and "AAN" not in page.inner_text("#fold")
        assert fits()
        page.click("#readNine")
        # E11: the naming says where the border is. Other heights can be tried: only 9 rows read on.
        page.select_option("#jump", "1")
        assert ("9行目の次で英語が崩れ" if ja else "broke after row 9") in page.inner_text("#proof")
        assert page.get_attribute("#heightOpen", "aria-expanded") == "false" and page.is_hidden("#heightBox")
        page.click("#heightOpen")
        assert page.get_attribute("#heightOpen", "aria-expanded") == "true"
        assert "153" in page.inner_text("#heightStatus") and "I HOPE YOU ARE HAVING" in page.inner_text("#heightLive")
        page.locator("#heightRange").fill("8")
        assert ("9文字目" if ja else "letter 9") in page.inner_text("#heightStatus") and page.locator(".traces .fixCut").count() == 1
        page.focus("#heightRange")
        page.keyboard.press("ArrowRight")
        page.keyboard.press("ArrowRight")
        assert page.get_attribute("#heightRange", "aria-valuetext") == ("10行" if ja else "10 rows")
        assert ("10文字目" if ja else "letter 10") in page.inner_text("#heightStatus")
        assert page.get_attribute("#heightStatus", "role") == "status" and fits()
        # N23 and E2: letter 17 names the numbering and waits for the other pair to be found on the paper.
        page.select_option("#jump", "17")
        assert ("左上から数えて97番と116番" if ja else "cells 97 and 116, counting from the top left") in page.inner_text("#proof")
        assert ("紙面の赤い点線の組" if ja else "dotted red pair on the paper") in page.inner_text("#proof")
        # H20: a press on the dotted pair's symbol counts it, as at the telegram's letter 18.
        assert ("紙面で、点線の組の記号を押してみよう" if ja else "Select a symbol of the dotted pair on the paper") in page.inner_text("#proof .holdNote")
        # One pair here: singular in English (V3-8). The count is heard as a line of its own after the note (V3-9).
        assert page.inner_text("#huntTally") == ("点線の組　見つけた数 0 / 1" if ja else "Dotted pair · Found 0 / 1")
        # E10, 249: the slider. Every column but 4 breaks the English. Two hints, then the fix and its finder.
        page.select_option("#jump", "249")
        assert page.inner_text("#beat") == ("15行目で英語が崩れる" if ja else "The English breaks in row 15")
        assert "17" in page.get_attribute("#fixCol", "aria-valuetext") and page.get_attribute("#fixStatus", "role") == "status"
        for col in (16, 10, 5, 3):
            page.locator("#fixCol").fill(str(col))
            assert "TREY" in page.inner_text("#fixLive") and not page.locator("#proof .fixPair").count(), col
            assert not re.search("正解|不正解|まちが|wrong", page.inner_text("#fixStatus"))
        page.click("#fixHint")
        assert page.get_attribute("#fixHint", "aria-expanded") == "true"
        assert ("14行2列" if ja else "row 14, column 2") in page.inner_text("#fixHintText")
        page.click("#fixHint")
        assert ("4列目" if ja else "Column 4") in page.inner_text("#fixHintText")
        page.focus("#fixCol")
        page.keyboard.press("ArrowRight")
        assert page.locator("#proof .fixPair").count() == 1 and page.evaluate("document.activeElement.id") == "fixCol"
        assert page.inner_text("#beat") == ("15行目の書き間違い" if ja else "A slip in row 15")
        assert ("ヤール・ファン・エイク" if ja else "Jarl Van Eycke") in page.inner_text("#proof .fixSource")
        assert page.is_hidden(".fixHelp") and page.is_hidden("#fixLive") and page.locator(".traces .shift rect").count() == 1
        # After the fix the slider still moves. An arrow that reaches the end hands the focus to the slider.
        for _ in range(3):
            page.click("#fixLess")
        assert page.is_disabled("#fixLess") and page.evaluate("document.activeElement.id") == "fixCol"
        assert ("1列目" if ja else "column 1") in page.inner_text("#fixStatus") and page.locator("#proof .fixPair").count() == 1
        # E10, 301: the switch. On the path, an extra letter every nine. Off the path, English.
        page.select_option("#jump", "301")
        assert page.get_attribute('[data-saved="on"]', "aria-pressed") == "true"
        assert "I FAM NOT AFREAID BECAUISE" in page.inner_text("#fixLive") and page.locator(".traces .fixMark rect").count() == 1
        page.click('[data-saved="off"]')
        assert "I AM NOT AFRAID BECAUSE" in page.inner_text("#proof .fixPair")
        assert page.get_attribute('[data-saved="off"]', "aria-pressed") == "true"
        # H21: letter 306 says only where this desk reads LIFE IS; the other place is told at dawn and in the window.
        page.select_option("#jump", "306")
        assert ("この机の読み順では、ここで読みます" if ja else "In this desk’s reading order, they are read here") in page.inner_text("#proof")
        assert ("案" not in page.inner_text("#proof")) if ja else ("just before the final" not in page.inner_text("#proof"))
        # E10, 307: two switches. Straight across, then each word from the right.
        page.select_option("#jump", "307")
        # Keyboard: the switches are buttons with a pressed state.
        page.focus('[data-way="across"]')
        page.keyboard.press("Enter")
        assert page.get_attribute('[data-way="across"]', "aria-pressed") == "true" and page.get_attribute('[data-way="diag"]', "aria-pressed") == "false"
        assert "EFIL WILL EB NA EASY ENO" in page.inner_text("#fixLive") and not page.locator("#proof .fixPair").count()
        page.focus("#fixBack")
        page.keyboard.press("Space")
        assert page.get_attribute("#fixBack", "aria-pressed") == "true" and "LIFE WILL BE AN EASY ONE" in page.inner_text("#proof .fixPair")
        assert ("わかっていません" if ja else "still unknown") in page.inner_text("#proof .fixSource")
        assert fits()
        page.click("#skip")
        # C5: no afterlife line next to the letter. N22: the translation says why it reads LIFE IS there.
        conclusion = page.inner_text("#conclusion")
        assert "死後" not in conclusion and "afterlife" not in conclusion
        if ja:
            page.click(".translation summary")
            assert "論文と同じく" in page.inner_text(".translation small")
        page.click("#exception")
        assert ("解く人の判断" if ja else "matter of judgment") in page.inner_text("#boxBody")
        page.keyboard.press("Escape")
        page.wait_for_selector("#box", state="hidden")
        # A1: the summary has no words of killing or death.
        page.click("#hideLetter")
        digest = page.locator("#conclusion p").nth(1).inner_text()
        assert not re.search("殺|死|kill|death|afterlife", digest, re.I) and ("楽園" if ja else "paradise") in digest
        page.click("#showLetter")
        page.click("#nextLetter")
        page.wait_for_selector("#recapTitle")
        assert ("直すと英語になった" if ja else "reading direction was changed") in page.locator(".pathCard").last.inner_text()
        assert not re.search("1969|2020", page.inner_text(".endnote")) and fits()
        assert not errors, errors
        page.close()
    print("PASS: finale round 2: old assumption, edges, AAU, the border and other heights, letter 17, the three fixes by hand, LIFE IS, summary, path card")


def finale_brief_fixes(browser):
    """Summary mode: the three fixes work with the same short stretches as the full text, which hold no word of death
    or violence (WHERE EVERYONE ELSE HAS … SO THEY ARE, I AM NOT AFRAID BECAUSE, LIFE WILL BE AN EASY ONE), so
    the status lines name English the player can see (V1, V2). The full text itself stays hidden."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(URL)
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**FINALE_READY, "brief": True})
    page.reload()
    page.click("#quiet")
    for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
        page.click(sel)
    # G2: the stretch at 307 now runs to IN PARADICE (all six backward words), in the summary setting too.
    violent = re.compile(r"DEATH|DIE|KILL|SLAVE|GAS|CHAMBER")
    page.select_option("#jump", "249")
    assert page.is_hidden("#translated") and "SO TREY ARE" in page.inner_text("#fixLive") and "崩れ" in page.inner_text("#fixStatus")
    page.locator("#fixCol").fill("4")
    assert "WHERE EVERYONE ELSE HAS" in page.inner_text("#proof .fixPair") and "SO THEY ARE" in page.inner_text("#proof .fixPair")
    assert not violent.search(page.inner_text("#proof"))
    page.select_option("#jump", "301")
    assert "I FAM NOT AFREAID BECAUISE" in page.inner_text("#fixLive")
    page.click('[data-saved="off"]')
    assert "I AM NOT AFRAID BECAUSE" in page.inner_text("#proof .fixPair") and re.sub("[^A-Z]", "", page.inner_text("#proof .fixLetters")) == "LIFEIS"
    assert not violent.search(page.inner_text("#proof"))
    page.select_option("#jump", "307")
    page.click('[data-way="across"]')
    # Reading across: WILL and EASY are there to see, as the status line says.
    assert "EFIL WILL EB NA EASY ENO" in page.inner_text("#fixLive") and "WILL" in page.inner_text("#fixStatus")
    page.click("#fixBack")
    assert "英語になりました" in page.inner_text("#fixStatus") and "LIFE WILL BE AN EASY ONE IN PARADICE" in page.inner_text("#proof .fixPair")
    assert not violent.search(page.inner_text("#proof"))
    assert page.is_hidden("#translated")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()
    print("PASS: summary mode: the three fixes with the same short stretches, no word of death or violence, the full text hidden")


def finale_fix_autoplay(browser):
    """Motion on. Playing into an exception stops there; the fix works the same as after a jump, and Play goes on.
    Play also goes on without the fix (the hints are the way out)."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="no-preference")
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.clock.install()
    page.goto(URL)
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", FINALE_READY)
    page.reload()
    page.click("#quiet")
    page.clock.run_for(2000)
    for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
        page.click(sel)
    at = lambda: int(page.inner_text("#counter").split(" /")[0])

    # The clock also runs on its own, so read Play first: while it shows, the reading stands still.
    def play_to(stop):
        for _ in range(3000):
            if page.inner_text("#pause").strip() == "再生":
                if at() >= stop:
                    return
                page.click("#pause")
            elif at() >= stop:
                return
            page.clock.run_for(100)
    play_to(249)
    state = (at(), page.inner_text("#pause").strip(), page.locator("#proof .holdNote").all_inner_texts())
    assert state[0] == 249 and state[1] == "再生" and "英語になる読み方" in "".join(state[2]), state
    page.locator("#fixCol").fill("4")
    assert page.locator("#proof .fixPair").count() == 1 and "読み終えたら" in page.inner_text("#proof .holdNote")
    page.click("#pause")
    page.clock.run_for(3000)
    assert at() > 249
    play_to(301)
    assert at() == 301 and not page.locator("#proof .fixPair").count()
    page.click("#pause")
    page.clock.run_for(2000)
    assert at() > 301
    assert not errors, errors
    page.close()
    print("PASS: playing into an exception: the fix by hand, then Play; Play also goes on without it")


def english_symbols(browser):
    """English screens say symbol(s), never sign(s), in text, labels and value texts (owner's decision A3).
    Also the round-2 wording: the cover note, letter 81, the case-file clock, Z13, and the path cards."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    sign = re.compile(r"\bsigns?\b", re.I)
    store = lambda v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)

    def clean(where):
        text = page.evaluate("""() => [document.body.innerText, ...[...document.querySelectorAll('[aria-label],[aria-valuetext],[title]')]
            .flatMap(e => ['aria-label', 'aria-valuetext', 'title'].map(a => e.getAttribute(a) || ''))].join('\\n')""")
        found = sign.search(text)
        assert not found, (where, text[max(0, found.start() - 60):found.end() + 20])

    page.goto(URL)
    page.click("#lang")
    # E5, N27: the cover does not name Z408 before the case files explain the number.
    cover = page.inner_text(".disclaimer")
    assert "first case letter and for the finale" in cover and "Z408" not in cover
    # Practice 4 (the telegram) from its note.
    store({**PRACTICE_READY, "lang": "en", "stage": 5, "telegramOpened": False, "done": [{"id": 4, "date": "2026-12-19"}]})
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#senderMemo")
    # 3.3: the note names no method; the notebook asks whether the telegram reads across with the key.
    assert "replaced the letters with symbols" in page.inner_text(".seaSlip") and "homophonic" not in page.inner_text("#senderMemo")
    assert page.inner_text("#teachTitle") == "Will it read across?" and not page.locator("#lesson .methodExample").count()
    assert page.locator('[data-across]').all_inner_texts() == ["I think it will", "I don’t think so"]
    clean("practice 4 note")
    page.click("#teach")
    page.wait_for_selector("#graph .bar")
    assert "symbols picked up" in page.inner_text("#prompt")
    page.click('[data-p="17"]')
    assert page.get_attribute('[data-decode="0"]', "aria-label") == "Show letter 1"
    assert page.inner_text("#reading .pairSign").startswith("Symbol pair") and "under a symbol" in page.inner_text("#prompt")
    clean("practice 4 before the key")
    page.click('[data-decode="0"]')
    page.click('[data-decode="3"]')
    page.click("#decodePair")
    assert page.inner_text("#reading .twoSigns").startswith("Different symbols")
    assert page.get_attribute("#reading .signalRow", "aria-label") == "The first 8 symbols in reading order → PEOPLEON"
    clean("practice 4 with the key")
    page.click('[data-p="13"]')
    page.click('[data-choice="17"]')
    page.select_option("#jump", "38")
    assert page.inner_text("#beat") == "Same CE, different symbols" and "different symbol from the E in ONCE" in page.inner_text("#proof")
    clean("practice 4 letter 38")
    # Practice 1, letter 81: the distance has its unit.
    store({**PRACTICE_READY, "lang": "en"})
    page.reload()
    page.click("#quiet")
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]'):
        page.click(sel)
    page.select_option("#jump", "81")
    assert "Another pair 14 cells apart became the TH of THE" in page.inner_text("#proof")
    # The case files: the desk clock as on the practice desk, and Z13 checked against nothing more.
    store({**PRACTICE_READY, "lang": "en", "caseProgress": 5, "resumeCase": True, "caseView": {"at": "nameNote", "parts": 0}})
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#caseLead")
    assert page.inner_text("#story .nightClock") == "Desk clock · 22:00" and "\u3000" not in page.inner_text("#story .caseHeading")
    assert "nothing more to check it against" in page.inner_text("#story .caseNotes") and "no rest" not in page.inner_text("#story .caseNotes")
    clean("Z13 notes")
    # The archive's Z340 and Z32 notes.
    page.click("#caseArchive")
    # H19: the list first. Z340's notes are behind its warning until the scans are shown.
    page.click('[data-archive="1"]')
    if page.is_visible("#showScans"):
        page.click("#showScans")
    assert "redraws the original symbols" in page.inner_text("#boxBody")
    page.click('[data-archive="3"]')
    assert "how few of its symbols repeat" in page.inner_text("#boxBody")
    clean("archive")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    # The path cards follow round 2: the third word at Z408 (E8) and the answers fitted to Z13 (E14).
    store({**PRACTICE_READY, "lang": "en", "stage": 6, "caseProgress": 8, "stamps": 15, "posts": [0, 1, 2],
           "done": [{"id": 4, "date": "2026-12-19"}, {"id": 5, "date": "2026-12-19"}, {"id": 6, "date": "2026-12-19"}]})
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#range")
    page.click("#settings")
    page.click("#review")
    page.wait_for_selector("#recapTitle")
    cards = page.locator(".pathCard")
    assert "agreed with the letters already written" in cards.nth(3).inner_text() and "Many answers" in cards.nth(4).inner_text()
    path = page.inner_text(".pathway")
    assert not re.search(r"kill|death|violence|bomb", path, re.I)
    clean("record")
    page.click("#lang")
    assert "ぶつからない語だけが残った" in cards.nth(3).inner_text() and "いくつも作れても" in cards.nth(4).inner_text()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()
    print("PASS: English says symbol(s), never sign(s); cover note, letter 81, case clock, Z13, archive notes, path cards")


def finale_fixes_by_hand(browser):
    """Round 2 at 1280 (JA), reduced motion. Going down the whole paper reaches row 11, column 4 (AAU). Of the
    section heights 6-12 only 9 keeps the English going. Of the 17 columns for the end symbol of row 15 only
    column 4 reads as English, and the frame on the paper follows the slider. The hints at 301 and 307 end with
    the move. An exception reached by a single step, a step back or a jump keeps the fix once it is found."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.goto(URL)
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", FINALE_READY)
    page.reload()
    page.click("#quiet")
    for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]'):
        page.click(sel)
    # E1: down the whole paper, as in practice. Row 10 column 2, then row 11 column 4, whose symbol reads U.
    page.click('[data-fold="10"]')
    outcome = page.inner_text("#foldOutcome")
    assert "9行17列 → 10行2列 → 11行4列" in outcome and "→ 1行4列" not in outcome, outcome
    assert [v[-1] for v in page.locator("#foldOutcome .foldKey span").all_text_contents()] == list("AAU")
    assert "A の次も A、その次は U" in outcome
    page.click('[data-fold="9"]')
    assert "9行17列 → 1行2列 → 2行4列" in page.inner_text("#foldOutcome")
    assert page.locator("[data-fold]").evaluate_all("bs => bs.map(b => b.getAttribute('aria-pressed'))") == ["false", "true"]
    page.click("#readNine")
    at = lambda: int(page.inner_text("#counter").split(" /")[0])
    # E11: the border is where the English broke. Heights 6 to 12 can be tried. Only 9 reads I HOPE YOU ARE
    # and all 153 letters; the others break after min(h, 9) letters. The trial border moves down with h.
    page.select_option("#jump", "1")
    assert "9行目の次で英語が崩れ" in page.inner_text("#proof") and "境目" in page.inner_text("#proof")
    page.click("#heightOpen")
    border = {}
    for h in range(6, 13):
        page.locator("#heightRange").fill(str(h))
        status, live = page.inner_text("#heightStatus"), page.inner_text("#heightLive")
        assert page.get_attribute("#heightRange", "aria-valuetext") == f"{h}行", h
        if h == 9:
            assert "153文字が最後まで英語" in status and "I HOPE YOU ARE HAVING" in live
        else:
            assert f"{min(h, 9) + 1}文字目から英語が崩れます" in status and "I HOPE YOU ARE" not in live, (h, status, live)
        border[h] = float(re.findall(r"-?[\d.]+", page.locator(".traces .fixCut").get_attribute("d"))[1])
    assert all(border[h] < border[h + 1] for h in range(6, 12)), border
    assert page.is_disabled("#heightMore") and page.is_enabled("#heightLess")
    page.click("#heightOpen")
    assert page.is_hidden("#heightBox") and not page.locator(".traces .fixCut").count()
    # E10, letter 249 reached by a single step from 248. The end symbol starts where it was written.
    page.select_option("#jump", "249")
    page.click("#prev")
    assert at() == 248 and not page.locator("#fixTask").count()
    page.click("#step")
    assert at() == 249 and page.locator("#fixTask").count() == 1
    assert page.get_attribute("#fixCol", "aria-valuetext") == "17列目（書かれた位置）" and page.is_disabled("#fixMore")
    assert "書かれたままの位置" in page.inner_text("#fixStatus") and "英語になる読み方が見つかったら" in page.inner_text("#proof .holdNote")
    # Every column but 4 leaves THEY broken. The frame on the paper follows the slider, one column at a time.
    frame = {}
    for col in [c for c in range(1, 18) if c != 4]:
        page.locator("#fixCol").fill(str(col))
        assert not page.locator("#proof .fixPair").count() and "SO TREY ARE" in page.inner_text("#fixLive"), col
        assert page.get_attribute("#fixCol", "aria-valuetext") == ("17列目（書かれた位置）" if col == 17 else f"{col}列目")
        assert ("英語が崩れています" if col == 17 else f"{col}列目に戻しても、まだ英語が崩れます") in page.inner_text("#fixStatus"), col
        assert page.is_disabled("#fixLess") == (col == 1) and page.is_disabled("#fixMore") == (col == 17), col
        frame[col] = float(page.locator(".traces .shift rect").get_attribute("x"))
    assert list(frame.values()) == sorted(set(frame.values())) and len(frame) == 16, frame
    page.locator("#fixCol").fill("4")
    assert page.locator("#proof .fixPair").count() == 1 and page.inner_text("#beat") == "15行目の書き間違い"
    assert "4列目に戻すと、英語が続きました" in page.inner_text("#fixStatus") and "読み終えたら" in page.inner_text("#proof .holdNote")
    # Reached again by a step back from 250, or by a jump, the fix stays found.
    page.click("#step")
    assert at() == 250 and not page.locator("#fixTask").count()
    page.click("#prev")
    assert at() == 249 and page.locator("#proof .fixPair").count() == 1 and page.input_value("#fixCol") == "4"
    page.select_option("#jump", "84")
    page.select_option("#jump", "249")
    assert page.locator("#proof .fixPair").count() == 1 and page.input_value("#fixCol") == "4"
    # Letter 301 by a single step from 300. Two hints, the second names the move; a third press closes them.
    page.select_option("#jump", "301")
    page.click("#prev")
    assert at() == 300 and not page.locator("#fixTask").count()
    page.click("#step")
    assert at() == 301 and page.get_attribute('[data-saved="on"]', "aria-pressed") == "true"
    assert "9文字ごとに余分な文字" in page.inner_text("#fixStatus")
    hints = []
    for _ in range(3):
        page.click("#fixHint")
        hints.append((page.get_attribute("#fixHint", "aria-expanded"), page.inner_text("#fixHintText") if page.is_visible("#fixHintText") else ""))
    assert hints[0][0] == hints[1][0] == "true" and hints[2] == ("false", ""), hints
    assert "ヒント 1 / 2" in hints[0][1] and "枠の中の6字" in hints[0][1]
    assert "ヒント 2 / 2" in hints[1][1] and "道からはずす" in hints[1][1]
    page.click('[data-saved="off"]')
    assert page.locator("#proof .fixPair").count() == 1 and page.is_hidden(".fixHelp") and page.inner_text("#beat") == "並べ替えなしの6字"
    # Back on the path, the status line follows the switch, and the found fix stays.
    page.click('[data-saved="on"]')
    assert page.locator("#proof .fixPair").count() == 1 and "9文字ごと" in page.inner_text("#fixStatus")
    assert page.get_attribute('[data-saved="on"]', "aria-pressed") == "true"
    # Letter 307: diagonal at first. Reading from the right alone does not help. The hints end with the move.
    page.select_option("#jump", "307")
    assert page.get_attribute('[data-way="diag"]', "aria-pressed") == "true" and page.get_attribute("#fixBack", "aria-pressed") == "false"
    assert "斜めに読むと、英語になりません" in page.inner_text("#fixStatus")
    # G7: flipping the backward words is offered only while the rows are read across.
    assert page.is_hidden("#fixBack")
    page.click("#fixHint")
    assert "ヒント 1 / 2" in page.inner_text("#fixHintText") and "横に読んでみよう" in page.inner_text("#fixHintText")
    page.click("#fixHint")
    assert "ヒント 2 / 2" in page.inner_text("#fixHintText") and "EFIL は、LIFE を右から書いた形" in page.inner_text("#fixHintText")
    page.click('[data-way="across"]')
    assert page.is_visible("#fixBack") and not page.locator("#proof .fixPair").count() and page.inner_text("#fixLive").startswith("横に読むと")
    page.click("#fixBack")
    assert "横に読み、逆向きの語を右から読むと" in page.inner_text("#fixStatus")
    assert page.locator("#proof .fixPair").count() == 1 and page.inner_text("#beat") == "最後の2行は横から"
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()
    print("PASS: finale by hand: AAU at row 11, heights 6-12, all 17 columns for row 15, hints at 301 and 307, an exception reached by step, step back or jump")


def twin_guess_keys(browser):
    """E15 by keyboard at 320 (touch), in English and Japanese. The guess before the second P is a pair of
    toggle buttons with aria-pressed, says no verdict, and opening the second symbol answers it."""
    for lang, guess, answer in (("en", "same", "Just as you guessed"), ("ja", "diff", "予想とは違って")):
        page = browser.new_page(locale="ja-JP", viewport={"width": 320, "height": 640}, reduced_motion="reduce", has_touch=True)
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                      {**PRACTICE_READY, "lang": lang, "stage": 5, "done": [{"id": 4, "date": "2026-12-19"}]})
        page.reload()
        page.click("#quiet")
        page.click('[data-p="17"]')
        pressed = lambda: page.locator("[data-twin]").evaluate_all("bs => bs.map(b => b.getAttribute('aria-pressed'))")
        page.focus('[data-decode="0"]')
        page.keyboard.press("Enter")
        assert page.is_visible("#twinGuess") and pressed() == ["false", "false"]
        assert page.get_attribute("#twinGuess", "role") == "group" and page.get_attribute("#twinGuess", "aria-labelledby") == "decodeNote"
        assert page.get_attribute("#decodeNote", "role") == "status" and page.get_attribute("#twinNote", "role") == "status"
        assert re.search("4文字目も同じPだと思いますか|Do you think letter 4 is also P", page.inner_text("#decodeNote"))
        page.focus('[data-twin="same"]')
        page.keyboard.press("Space")
        assert pressed() == ["true", "false"]
        page.keyboard.press("Tab")
        assert page.evaluate("document.activeElement.dataset.twin") == "diff"
        if guess == "diff":
            page.keyboard.press("Enter")
            assert pressed() == ["false", "true"]
        assert re.search("4文字目の記号を押して、確かめよう|Select the symbol for letter 4 to check", page.inner_text("#twinNote"))
        assert not re.search(r"正解|不正解|まちが|\bcorrect\b|\bwrong\b", page.inner_text("#response"), re.I)
        page.focus('[data-decode="3"]')
        page.keyboard.press("Enter")
        note = page.inner_text("#decodeNote")
        assert answer in note and re.search("これが同音換字です|This is homophonic substitution", note) and page.is_hidden("#twinGuess"), note
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        page.close()
    print("PASS: the guess before the second P by keyboard at 320: toggle buttons, a status line, no verdict, the answer")


def z13_fit_keys(browser):
    """E14 at 320 (touch, JA). One box per kind of symbol, so every square of that symbol shows the same letter.
    The line of squares speaks its reading. The proposal disables the boxes, marks squares 3 and 11, and gives
    the typed letters back when it is turned off."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 320, "height": 640}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.goto(URL)
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                  {**PRACTICE_READY, "caseProgress": 4, "resumeCase": True, "caseView": {"at": "name", "parts": 0}})
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#nameTry")
    assert page.get_attribute("#story", "data-scene") == "name"
    page.focus("#nameTry summary")
    page.keyboard.press("Enter")
    assert page.evaluate("document.getElementById('nameTry').open")
    boxes = page.locator(".nk input")
    cells = lambda: page.locator(".nameLine b").all_text_contents()
    assert boxes.count() == 8 and "5・7・9文字目" in boxes.nth(4).get_attribute("aria-label")
    # A full-width letter counts. The circled 8 stands at squares 5, 7 and 9.
    boxes.nth(4).focus()
    page.keyboard.type("ｘ")
    assert [i + 1 for i, c in enumerate(cells()) if c] == [5, 7, 9] and set(filter(None, cells())) == {"X"}
    assert page.get_attribute(".nameLine", "aria-label") == "13マスの読み　? ? ? ? X ? X ? X ? ? ? ?"
    assert page.get_attribute("#nameStatus", "role") == "status"
    boxes.nth(0).fill("b")
    assert cells()[0] == cells()[11] == "B" and page.inner_text("#nameStatus") == ""
    page.click("#tryNeuman")
    clash = page.locator(".nameLine .nc").evaluate_all("cs => cs.flatMap((c, i) => c.classList.contains('clash') ? [i + 1] : [])")
    assert clash == [3, 11] and page.locator(".nk input:disabled").count() == 8 and "FとMの2つ" in page.inner_text("#nameStatus")
    page.click("#tryNeuman")
    assert page.inner_text("#tryNeuman") == "よく知られた案を当てはめる" and page.is_hidden("#nameKeep") and not page.locator(".nk input:disabled").count()
    assert cells()[0] == "B" and cells()[4] == "X" and page.inner_text("#nameStatus") == ""
    page.click("#clearName")
    assert not any(cells()) and page.evaluate("document.activeElement === document.querySelector('.nk input')")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()
    print("PASS: Z13 by keyboard at 320: one box per symbol, the spoken line, the proposal's clash at 3 and 11, letters kept")


def brief_from_gate(browser):
    """E5 at 390 (touch). The warning and the summary box come before the full Z408 letter, which is not on the
    page yet. Checked there, it is the desk's setting: the finale opens with its box checked, and so does the
    box on the fold page before the full Z340 letter."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    click = page.click
    scene = lambda: page.get_attribute("#story", "data-scene")
    page.goto(URL)
    for sel in ("#quiet", "#beginCase", "#caseEnter", "#caseNext", '[data-paper="0"]', '[data-paper="1"]', '[data-paper="2"]', "#caseNext", "#writeI"):
        click(sel)
    page.locator("#killDial").fill("6")
    click("#placeKill")
    click('[data-pick="LIKE"]')
    assert page.is_visible("#cribGate") and not page.locator(".z408Text").count() and not page.is_checked("#cribBrief")
    click("#cribBrief")
    click("#caseNext")
    assert scene() == "hardens" and not page.locator(".z408Text").count()
    for name in ("hold", "name", "nameNote", "letter", "map", "return"):
        if page.is_visible("#caseSeal"):
            page.locator("#caseSeal").press("Enter")
        click("#caseNext")
        assert scene() == name, scene()
    click("#caseNext")
    assert page.is_visible("#deck") and page.is_checked("#brief")
    for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]'):
        click(sel)
    assert page.is_visible("#briefFold") and page.is_checked("#briefFold")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()
    print("PASS: the summary box before the full Z408 letter is the desk's setting: the finale and its fold page open checked")


SIGN_WORD = re.compile(r"\bsigns?\b", re.I)
# Text the player can see or hear: rendered text (screen-reader text included), option labels, labels,
# value texts, titles and alt texts, outside anything marked Japanese, plus every live announcement.
SCREEN_WORDS = """() => {
  const texts = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const p = n.parentElement;
    if (!p || p.closest('[lang="ja"],script,style') || !n.data.trim()) continue;
    if (p.tagName === 'OPTION' || p.checkVisibility({checkVisibilityCSS: true})) texts.push(n.data.trim());
  }
  for (const el of document.querySelectorAll('[aria-label],[aria-valuetext],[title],[alt]')) {
    if (el.closest('[lang="ja"]')) continue;
    for (const a of ['aria-label', 'aria-valuetext', 'title', 'alt']) if (el.getAttribute(a)) texts.push(el.getAttribute(a));
  }
  return texts.concat(window.heard || []);
}"""
HEAR = """(() => {
  window.heard = [];
  document.addEventListener('DOMContentLoaded', () => {
    for (const el of document.querySelectorAll('[role=status],[aria-live]'))
      new MutationObserver(() => { if (el.textContent.trim()) window.heard.push(el.textContent) })
        .observe(el, {childList: true, characterData: true, subtree: true});
  });
})();"""


def english_walk(browser):
    """Owner's decision A3 on every main screen in English at 390 (touch): the cover, Practice 1 and Practice 4 (the
    telegram) with their lessons, hints, guess and replays, the other letters, Practices 2 and 3 on the key desk (note,
    counts, hints, guesses, slips, decoy, key, the desk's fill, the read letter), the finale with its heights and three fixes,
    the case files with the guess and Z13, the record and the dialogs. What is shown or spoken says symbol(s),
    never sign(s). Nothing runs off the side of the screen."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.add_init_script(HEAR)
    click = page.click
    store = lambda v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**v, "lang": "en"})
    looked = []

    def look(where):
        for line in page.evaluate(SCREEN_WORDS):
            found = SIGN_WORD.search(line)
            assert not found, (where, line[max(0, found.start() - 60):found.end() + 30])
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), where
        looked.append(where)

    page.goto(URL)
    click("#lang")
    look("cover")
    click("#quiet")
    page.wait_for_selector("#begin")
    look("first")
    # Practice 1: the note, the five lessons, the breakdown, the hints, the counting dialog, the magnifier, replays.
    click("#begin")
    page.wait_for_selector("#senderMemo")
    look("p1 note")
    click("#teach")
    for i in (0, 40, 39, 2):
        click(f'.cell[data-index="{i}"]')
    look("p1 lesson 1")
    click("#teach")
    tiles = page.locator("#eePad button")
    for a, b in ((0, 1), (1, 2)):
        tiles.nth(a).click()
        tiles.nth(b).click()
    look("p1 lesson 2")
    click("#teach")
    click('.cell[data-index="13"]')
    click('.cell[data-index="27"]')
    click('[data-guess="more"]')
    look("p1 lesson 3")
    click("#teach")
    look("p1 lesson 4")
    click("#lessonDetail")
    click("#pairOn")
    look("p1 pair walk")
    click("#close")
    click("#teach")
    look("p1 lesson 5")
    click("#teach")
    click("#teach")
    page.wait_for_selector("#graph .bar")
    click("#helper")
    for _ in range(2):
        click("#nextHint")
        look("p1 hint")
    click("#nextHint")
    click("#inspect")
    look("p1 counting")
    click("#close")
    click("#zoom")
    look("p1 magnifier")
    click("#unmark")
    for sel in ('[data-p="2"]', '[data-p="14"]', '[data-p="9"]', '[data-choice="14"]'):
        click(sel)
    for jump in ("1", "8", "81"):
        page.select_option("#jump", jump)
        look("p1 letter " + jump)
    click("#skip")
    look("p1 done")
    # Practice 4, the telegram (before homophonic substitution is met): the note, the symbols, the guess, the key, the
    # replays, the counting.
    store({**PRACTICE_READY, "stage": 5, "telegramOpened": False, "done": [{"id": 4, "date": "2026-12-19"}]})
    page.reload()
    click("#quiet")
    page.wait_for_selector("#senderMemo")
    look("p4 note")
    click("#teach")
    page.wait_for_selector("#graph .bar")
    click("#helper")
    look("p4 hint")
    click("#helper")
    click('[data-p="17"]')
    look("p4 symbols")
    click('[data-decode="0"]')
    click('[data-twin="same"]')
    look("p4 guess")
    click('[data-decode="3"]')
    click("#decodePair")
    look("p4 key")
    click('[data-p="13"]')
    click('[data-choice="17"]')
    for jump in ("10", "14", "18", "38", "132"):
        page.select_option("#jump", jump)
        look("p4 letter " + jump)
    click("#skip")
    look("p4 done")
    click("#inspect")
    look("p4 counting")
    click("#close")
    # The other letters, with their hints.
    click("#after [data-post]")
    page.wait_for_selector(".postLead")
    click("#postHelp")
    look("post hint")
    click('[data-step="7"]')
    click('[data-step="13"]')
    click("#postPairs summary")
    look("post pairs")
    # Practices 2 and 3 on the key desk (design 5.6: symbol(s), never sign(s)).
    store({**PRACTICE_READY, "stage": 1, "done": [{"id": 4, "date": "2026-12-19"}]})
    page.reload()
    click("#quiet")
    page.wait_for_selector("#senderMemo")
    look("p2 note")
    click("#teach")
    look("p2 count")
    click("#keyHelp")
    for _ in range(2):
        click("#keyMoreHint")
    look("p2 count hints")
    click('[data-guess="T"]')
    look("p2 guess")
    click("#keyGo")
    for at in (1, 6, 8, 13):
        ramp_dial(page, at)
        look(f"p2 slip {at}")
    ramp_dial(page, 6)
    click("#keyPlace")
    look("p2 decoy")
    click("#keyHelp")
    for _ in range(2):
        click("#keyMoreHint")
    look("p2 slip hints")
    ramp_dial(page, 13)
    click("#keyPlace")
    look("p2 settled")
    click("#inspect")
    look("p2 key")
    click("#close")
    click("#keyGo")
    look("p2 fill")
    click("#keyGo")
    look("p2 read")
    click("#keyGo")
    page.wait_for_selector("#senderMemo")
    look("p3 note")
    click("#teach")
    look("p3 count")
    click('[data-guess="no"]')
    click("#keyGo")
    for at in (1, 3, 4):
        ramp_dial(page, at)
        look(f"p3 slip {at}")
    click("#keyPlace")
    look("p3 settled")
    click("#keyGo")
    look("p3 th")
    click('[data-th="yes"]')
    click("#keyTry")
    look("p3 tried")
    click("#keyGo")
    look("p3 fill")
    click("#keyGo")
    look("p3 read")
    click("#inspect")
    look("p3 key")
    click("#close")
    # The finale: the opening, the fold, the named sections and their heights, letter 17, the three fixes.
    store({**FINALE_READY})
    page.reload()
    click("#quiet")
    page.wait_for_selector("#premise")
    look("finale opening")
    for sel in ('[data-p="1"]', '[data-p="5"]', '[data-p="19"]', '[data-choice="5"]'):
        click(sel)
    look("finale gap 5")
    click('[data-choice="19"]')
    page.wait_for_selector("#foldTitle")
    click("#straight summary")
    look("finale straight")
    click('[data-fold="10"]')
    click('[data-fold="9"]')
    click("#readTen")
    look("finale fold")
    click("#readNine")
    page.select_option("#jump", "1")
    click("#heightOpen")
    for h in ("8", "10"):
        page.locator("#heightRange").fill(h)
        look("finale height " + h)
    for jump in ("17", "84", "154", "249"):
        page.select_option("#jump", jump)
        look("finale letter " + jump)
    page.locator("#fixCol").fill("10")
    click("#fixHint")
    click("#fixHint")
    look("finale 249 hints")
    page.locator("#fixCol").fill("4")
    look("finale 249 fixed")
    page.select_option("#jump", "301")
    click("#fixHint")
    look("finale 301")
    click('[data-saved="off"]')
    look("finale 301 fixed")
    page.select_option("#jump", "306")
    look("finale 306")
    page.select_option("#jump", "307")
    click('[data-way="across"]')
    click("#fixHint")
    look("finale 307 across")
    click("#fixBack")
    look("finale 307 fixed")
    click("#skip")
    click(".translation summary")
    look("finale done")
    click("#exception")
    look("finale notes")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    click("#hideLetter")
    look("finale summary")
    # The case files: the guess with its hints, the letter, Z13 fitted by hand, the map.
    store({**PRACTICE_READY, "stage": 4, "caseProgress": 0, "done": []})
    page.reload()
    click("#quiet")
    click("#dossiers")
    page.wait_for_selector("#caseEnter")
    look("case threshold")
    click("#caseEnter")
    click("#caseNext")
    for i in range(3):
        click(f'[data-paper="{i}"]')
    look("case papers")
    click("#caseNext")
    look("case guess")
    click("#writeI")
    page.locator("#killDial").fill("3")
    click("#cribHelp")
    for _ in range(2):
        click("#cribMore")
        look("case KILL hint")
    click("#cribMore")
    page.locator("#killDial").fill("2")
    click("#placeKill")
    look("case KILL misplaced")
    page.locator("#killDial").fill("6")
    click("#placeKill")
    click("#cribHelp")
    click("#cribMore")
    look("case word hint")
    click("#cribMore")
    click('[data-pick="HIKE"]')
    look("case HIKE")
    click('[data-pick="LIKE"]')
    look("case LIKE")
    click("#caseNext")
    look("case letter")
    click("#caseIndex")
    look("case press")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    for name in ("hold", "name", "nameNote", "letter", "map", "return"):
        if page.is_visible("#caseSeal"):
            page.locator("#caseSeal").press("Enter")
        click("#caseNext")
        if name == "name":
            click("#nameTry summary")
            for k, ch in enumerate("ABCDEFGH"):
                page.locator(".nk input").nth(k).fill(ch)
            look("case Z13 filled")
            click("#tryNeuman")
        look("case " + name)
    # The record, then the dialogs: how to play, the archive with its scans, the timeline.
    store({**FINALE_READY, "caseProgress": 8, "stamps": 13, "posts": [0, 1, 2], "latest": {"4": [9, 14], "5": [13, 17], "6": [5, 19]},
           "trials": {"4": [9, 14], "5": [13, 17], "6": [5, 19]},
           "done": [{"id": 4, "date": "2026-12-19"}, {"id": 5, "date": "2026-12-19"}, {"id": 6, "date": "2026-12-19"}]})
    page.reload()
    click("#quiet")
    page.wait_for_selector("#range")
    click("#settings")
    look("settings")
    click("#review")
    page.wait_for_selector("#recapTitle")
    look("record")
    click("#toTable")
    click("#how")
    look("how to play")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    click("#archive")
    # H19: the list first, then each item with its scan.
    look("archive list")
    click('[data-archive="0"]')
    if page.is_visible("#showScans"):
        click("#showScans")
    for a in range(6):
        click(f'[data-archive="{a}"]')
        look(f"archive {a}")
    # The keys of the two solved letters (key archive design): added from their cards, then every tab, and the list.
    for a in (0, 1):
        click(f'[data-archive="{a}"]')
        click("#boxBody .bookFile")
        for tab in range(3):
            click(f'#boxBody [data-tab="{tab}"]')
            look(f"key {a} tab {tab}")
        click("#catalogTop")
    look("archive list with keys")
    click("#timeline")
    look("timeline")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    assert len(looked) >= 70, len(looked)
    assert not errors, errors
    page.close()
    print(f"PASS: English says symbol(s), never sign(s), on {len(looked)} screens and in what they announce; nothing runs off the side at 390")


def counting_edges(browser):
    """E3 at 390 (touch). Practice 1's counting dialog explains the pairs at the edges with this paper's own
    numbers, computed here from the page's sheet: joining the edges takes gap 14 from 26 to 31, still the
    tallest. While the peaks are hidden for a review, the same note gives no numbers."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    store = lambda v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    page.goto(URL)
    store(PRACTICE_READY)
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#graph .bar")
    data = page.evaluate("({sheet: PAPERS[4].sheet, rows: PAPERS[4].rows, cols: PAPERS[4].cols})")
    sheet, rows, cols = data["sheet"], data["rows"], data["cols"]
    n = len(sheet)
    inside = [n - p - len(set(zip(sheet, sheet[p:]))) for p in range(1, 31)]
    joined = [n - len({(sheet[i], sheet[((i // cols + p // cols) % rows) * cols + (i % cols + p % cols) % cols]) for i in range(n)})
              for p in range(1, 31)]
    assert inside.index(max(inside)) == joined.index(max(joined)) == 13 and inside.count(26) == 1 and joined.count(31) == 1
    page.click("#inspect")
    box = page.inner_text("#boxBody")
    assert f"間隔14は{inside[13]}回から{joined[13]}回に増えますが、いちばん高い棒であることは変わりません" in box
    # V1-1: the joined count is told apart from the line above it (counting goes on at the next row's left end): the
    # edges are joined as in reading, the right edge leading back to the left edge of the same row (joined, above).
    assert "次の行の左端から続けて数えます" in box and "読むときと同じように、右の端の次を同じ行の左の端、下の端の次を上の端として数え直すと" in box, box
    assert "左右の端をつないで" not in box, box
    page.click("#close")
    page.click("#lang")
    page.click("#inspect")
    box = page.inner_text("#boxBody")
    assert f"gap 14 goes from {inside[13]} to {joined[13]} repeats, but it is still the tallest bar" in box
    assert "counting goes on from the left end of the next row" in box and "If you count again the way the letters are read, where the right edge leads back to the left edge of the same row and the bottom edge leads back to the top" in box, box
    page.click("#close")
    # The review with the peaks hidden: the note stays, its numbers do not.
    store({**PRACTICE_READY, "done": [{"id": 4, "date": "2026-12-19"}]})
    page.reload()
    page.click("#quiet")
    page.click("#hunt")
    page.wait_for_selector("#graph.masked")
    page.click("#inspect")
    box = page.inner_text("#boxBody")
    assert "右の端の次を同じ行の左の端、下の端の次を上の端として数えても" in box and not re.search("14|26|31", box), box
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()
    print("PASS: the pairs at the edges: 26 to 31 at gap 14 from the page's own sheet, still the tallest; no numbers while the peaks are hidden")


def fixes_as_they_stand(browser):
    """V1, V2, V3, V4 (the fixed reading shown early) at 1280 (JA), reduced motion. Before 249 is fixed, the running
    text already shows row 15 as written (the English breaks as it is read). Going past 249 with a single step, the
    fixed row takes over and the note says so. The slider at 249 judges where it is let go: dragging past column 4
    does not count. The scene list moves with the arrow keys. Other heights mark every letter from the break on.
    The verdict says only three places were read differently."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.goto(URL)
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", FINALE_READY)
    page.reload()
    page.click("#quiet")
    for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
        page.click(sel)
    at = lambda: int(page.inner_text("#counter").split(" /")[0])
    running = lambda: re.sub(r"\s+", " ", page.evaluate(
        "[...document.querySelectorAll('#translated .word')].map(w => [...w.querySelectorAll('.character.shown')].map(c => c.textContent).join('')).filter(Boolean).join(' ')"))
    # The scene list: a closed list moves to the next scene with the arrow keys (V4).
    page.focus("#jump")
    page.keyboard.press("ArrowDown")
    assert at() == 1 and page.input_value("#jump") == "1"
    page.focus("#jump")
    page.keyboard.press("ArrowDown")
    assert at() == 9 and page.input_value("#jump") == "9"
    # Heights: every letter from the first break on is marked (V1).
    page.select_option("#jump", "1")
    page.click("#heightOpen")
    page.locator("#heightRange").fill("10")
    marked = page.evaluate("[...document.querySelectorAll('#heightLive mark')].map(m => m.textContent.replace(/\\s/g, '')).join('')")
    assert "10文字目から" in page.inner_text("#heightStatus") and len(marked) == 17 - 9, marked
    page.click("#heightOpen")
    # Letter 248, one before the exception: row 15 as written, so the English already breaks (ESERYONE, ELHE).
    page.select_option("#jump", "249")
    page.click("#prev")
    assert at() == 248 and running().endswith("WHERE ESERYONE ELHE HAS NOTHING WHEN THEY REACH PARADICE SO T"), running()[-80:]
    # The way out: on to 250 without the fix. The fixed row takes over, and the note says so.
    page.click("#step")
    page.click("#step")
    assert at() == 250 and "WHERE EVERYONE ELSE HAS NOTHING WHEN THEY REACH PARADICE SO THE" in running()
    assert "すでに読んだ15行目の文字も" in page.inner_text("#proof")
    # The slider: dragged from column 17 to column 1 past column 4, then let go. Only letting go is judged (V4).
    page.select_option("#jump", "249")
    assert page.input_value("#fixCol") == "17" and not page.locator("#proof .fixPair").count()
    page.evaluate("window.dragged = []; document.getElementById('fixCol').addEventListener('input', e => window.dragged.push(+e.target.value))")
    box = page.locator("#fixCol").bounding_box()
    y = box["y"] + box["height"] / 2
    page.mouse.move(box["x"] + box["width"] - 6, y)
    page.mouse.down()
    steps = int(box["width"] // 3)
    for k in range(steps):
        page.mouse.move(box["x"] + box["width"] - 6 - (box["width"] - 12) * (k + 1) / steps, y)
        if k % 10 == 0:
            assert not page.locator("#proof .fixPair").count(), k
    page.mouse.up()
    seen = page.evaluate("window.dragged")
    assert 4 in seen and page.input_value("#fixCol") == "1" and not page.locator("#proof .fixPair").count(), seen
    assert "1列目に戻しても" in page.inner_text("#fixStatus")
    # Let go at column 4: found, with the focus still on the slider.
    page.focus("#fixCol")
    for _ in range(3):
        page.keyboard.press("ArrowRight")
    assert page.locator("#proof .fixPair").count() == 1 and page.evaluate("document.activeElement.id") == "fixCol"
    page.click("#skip")
    assert "3か所だけ" in page.inner_text("#conclusion .verdict")
    assert not errors, errors
    page.close()
    print("PASS: the reading as it stands before each fix, the way out at 249, the slider judged where it is let go, the scene list by arrow keys, heights marked, the verdict")


def narrow_waits(browser):
    """V1, V4 at 375x667 and 320x568 (touch, reduced motion). At the questions about the dotted pairs (Practice 4,
    letter 18; the finale, letter 17), the note and Play stay in view, and a button brings the paper up with every
    dotted pair under the bookmark bar, then goes back. At 249, the note waiting for the fix is in view too."""
    for width, height, lang, stage, stop in ((375, 667, "ja", 5, 18), (375, 667, "en", 6, 17), (320, 568, "en", 6, 249)):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce", has_touch=True)
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.clock.install()
        page.goto(URL)
        ready = FINALE_READY if stage == 6 else {**PRACTICE_READY, "stage": 5, "done": [{"id": 4, "date": "2026-12-19"}]}
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**ready, "lang": lang})
        page.reload()
        page.click("#quiet")
        sels = ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine") if stage == 6 else \
            ('[data-p="17"]', "#decodePair", '[data-p="13"]', '[data-choice="17"]')
        for sel in sels:
            page.click(sel)
        at = lambda: int(page.inner_text("#counter").split(" /")[0])
        waiting = lambda: page.inner_text("#pause").strip() in ("再生", "Play")
        for _ in range(3000):
            if waiting():
                if at() >= stop:
                    break
                page.click("#pause")
            elif at() >= stop:
                break
            page.clock.run_for(100)
        rect = lambda sel: page.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.top, r.bottom] }", sel)
        assert at() == stop and waiting(), (width, stop, at())
        assert rect("#proof .holdNote")[1] <= height and rect("#pause")[0] >= 44, (width, stop, rect("#proof .holdNote"), rect("#pause"))
        if stop != 249:
            assert page.is_visible("#seePaper")
            page.click("#seePaper")
            dots = page.evaluate("[...document.querySelectorAll('.traces .future')].map(p => { const r = p.getBoundingClientRect(); return [r.top, r.bottom] })")
            assert dots and all(top >= 44 and bottom <= height for top, bottom in dots), (width, stop, dots)
            page.click("#seePaper")
            assert rect("#proof .holdNote")[1] <= height
        else:
            assert not page.locator("#seePaper").count()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        page.close()
    # Wide screens show the paper beside the notes: no such button.
    page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page.goto(URL)
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", FINALE_READY)
    page.reload()
    page.click("#quiet")
    for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
        page.click(sel)
    page.select_option("#jump", "17")
    page.click("#prev")
    page.click("#pause")
    page.wait_for_timeout(400)
    assert int(page.inner_text("#counter").split(" /")[0]) == 17 and page.is_hidden("#seePaper")
    page.close()
    print("PASS: narrow screens keep the waiting note and Play in view; the dotted pairs are one button away; 249 waits in view at 320x568")


def practice_round2_fixes(browser):
    """V1, V2, V3, V4 in the practice letters at 320 (touch). The ? tiles are one Tab stop (a toolbar): the guess is
    one Tab away and one Shift+Tab leads back to the tile it asks about. The goal line stays empty while the tiles
    ask. The one-pair walk keeps its marked row in view under its buttons. The first chapter lands without a tilt
    that would run past the edge. The other letters leave gap 1 out of the tall bars and hint 2."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 320, "height": 640}, reduced_motion="no-preference", has_touch=True)
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.goto(URL)
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                  {**PRACTICE_READY, "stage": 5, "done": [{"id": 4, "date": "2026-12-19"}]})
    page.reload()
    # The deck lands without a tilt on a narrow screen: nothing runs off the side while it moves (V4).
    page.click("#quiet")
    widths = []
    for _ in range(45):
        widths.append(page.evaluate("document.documentElement.scrollWidth"))
        page.wait_for_timeout(40)
    assert page.locator("#graph .bar").count() and max(widths) <= 320, widths
    page.emulate_media(reduced_motion="reduce")
    page.click('[data-p="17"]')
    assert page.get_attribute(".letterKeys", "role") == "toolbar" and page.is_hidden("#goal")
    tabbable = page.locator(".letterKeys [data-decode]").evaluate_all("bs => bs.map(b => b.tabIndex)")
    assert tabbable.count(0) == 1, tabbable
    page.focus('[data-decode="0"]')
    page.keyboard.press("Enter")
    assert page.is_visible("#twinGuess")
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.dataset.twin") == "same"
    page.keyboard.press("Space")
    page.keyboard.press("Shift+Tab")
    assert page.evaluate("document.activeElement.dataset.decode") == "3"
    page.keyboard.press("ArrowLeft")
    assert page.evaluate("document.activeElement.dataset.decode") == "2"
    page.keyboard.press("ArrowRight")
    page.keyboard.press("Enter")
    assert "予想どおり" in page.inner_text("#decodeNote") and page.is_hidden("#twinGuess")
    # The one-pair walk at 320: the marked row stays in view under the buttons (V4).
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**PRACTICE_READY, "taught": False})
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#senderMemo")
    page.click("#teach")
    for i in (0, 40, 39, 2):
        page.click(f'.cell[data-index="{i}"]')
    page.click("#teach")
    tiles = page.locator("#eePad button")
    for a, b in ((0, 1), (1, 2)):
        tiles.nth(a).click()
        tiles.nth(b).click()
    page.click("#teach")
    page.click('.cell[data-index="27"]')
    page.click("#teach")
    # The gap stays whole in the button (V4).
    assert page.locator("#teach .unbroken").evaluate("e => e.getClientRects().length") == 1
    page.click("#lessonDetail")
    for _ in range(12):
        page.click("#pairOn")
        row = page.evaluate("""() => { const r = document.querySelector('.repeatTable tr.now').getBoundingClientRect(),
            p = document.querySelector('.pairStep').getBoundingClientRect(), b = document.getElementById('box').getBoundingClientRect();
            return [r.top, r.bottom, p.bottom, b.bottom] }""")
        assert row[0] >= row[2] - 1 and row[1] <= row[3] + 1, row
    page.click("#close")
    # The other letters: the tall bars and hint 2 leave gap 1 out (it reads the paper as it lies).
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**PRACTICE_READY, "done": [{"id": 4, "date": "2026-12-19"}, {"id": 5, "date": "2026-12-19"}]})
    page.reload()
    page.click("#quiet")
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]', "#skip"):
        page.click(sel)
    page.click("#after [data-post]")
    page.wait_for_selector(".postLead")
    for i, tall in ((0, ["6", "7", "13"]), (1, ["2", "3", "8"]), (2, ["3", "8", "15"])):
        page.click(f'[data-note="{i}"]')
        page.click("#postHelp")
        page.click("#morePostHint")
        assert page.locator("[data-high]").evaluate_all("bs => bs.map(b => b.dataset.high)") == tall, i
        assert "間隔1と" not in page.inner_text("#postHint"), i
        page.click("#morePostHint")
        page.click("#morePostHint")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()
    print("PASS: the ? tiles as one Tab stop, no goal line beside them, the pair walk in view, no tilt at 320, gap 1 out of the tall bars")


def case_round2_fixes(browser):
    """V1, V2, V3, V4 in the case files at 390 (touch, JA), reduced motion. Without Practice 4 (the telegram), Z408 names
    homophonic substitution and Z32 does not point to the practice; with it, both refer to Practice 4. After LIKE, a button
    leads to the notes below the page. The map's notes are two paragraphs; the bomb is in the timeline. Erasing
    the record also clears Z13's letters. A screen of 770x640 does not pin the taller notes."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    click = page.click
    store = lambda v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    page.goto(URL)
    for done, practiced in (([], False), ([4, 5], True)):
        store({**PRACTICE_READY, "done": [{"id": n, "date": "2026-12-19"} for n in done], "caseProgress": 1, "resumeCase": True,
               "caseView": {"at": "crib", "parts": 0}})
        page.reload()
        click("#quiet")
        page.wait_for_selector("#writeI")
        preface = page.inner_text(".casePreface")
        assert ("練習4と同じ同音換字" in preface) == practiced and ("この方法を、同音換字と呼びます" in preface) != practiced, preface
        store({**PRACTICE_READY, "done": [{"id": n, "date": "2026-12-19"} for n in done], "caseProgress": 7, "resumeCase": True,
               "caseView": {"at": "map", "parts": 0}})
        page.reload()
        click("#quiet")
        page.wait_for_selector(".bayMap")
        check_map_card(page)
        notes = page.locator(".caseNotes > p").all_inner_texts()
        body = page.inner_text(".caseNotes")
        assert "（練習4の同音換字）" in body if practiced else ("（同音換字）" in body and "練習" not in body.split("地図があっても")[0]), body
        assert "爆弾" not in body and page.locator(".caseNotes #caseLead ~ p").count() >= 2
    click("#how")
    assert "爆弾も見つかっていません" in page.text_content("#boxBody")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    # After LIKE on a narrow screen: the result, then a button to the notes, which takes the focus (V4).
    store({**PRACTICE_READY, "caseProgress": 1, "resumeCase": True, "caseView": {"at": "crib", "parts": 0}})
    page.reload()
    click("#quiet")
    click("#writeI")
    page.locator("#killDial").fill("6")
    click("#placeKill")
    assert page.is_hidden("#toNotes")
    click('[data-pick="LIKE"]')
    assert page.is_visible("#toNotes") and page.evaluate("document.activeElement.id") == "toNotes"
    click("#toNotes")
    lead = page.evaluate("(() => { const r = document.getElementById('caseLead').getBoundingClientRect(); return [r.top, r.bottom] })()")
    assert page.evaluate("document.activeElement.id") == "caseLead" and 0 <= lead[0] and lead[1] <= 844, lead
    # Erase the record: Z13's letters and its open box go too (V4).
    store({**PRACTICE_READY, "caseProgress": 4, "resumeCase": True, "caseView": {"at": "name", "parts": 0}})
    page.reload()
    click("#quiet")
    click("#nameTry summary")
    for k, ch in enumerate("ABCDEFGH"):
        page.locator(".nk input").nth(k).fill(ch)
    click("#settings")
    click("#reset")
    click("#eraseRecord")
    click("#quiet")
    click("#beginCase")
    page.wait_for_selector("#caseEnter")
    click("#caseEnter")
    click("#caseNext")
    for i in range(3):
        click(f'[data-paper="{i}"]')
    click("#caseNext")
    click("#writeI")
    page.locator("#killDial").fill("6")
    click("#placeKill")
    click('[data-pick="LIKE"]')
    for name in ("hardens", "hold", "name"):
        if page.is_visible("#caseSeal"):
            page.locator("#caseSeal").press("Enter")
        click("#caseNext")
    assert page.get_attribute("#story", "data-scene") == "name"
    assert not page.evaluate("document.getElementById('nameTry').open") and not any(page.locator(".nameLine b").all_text_contents())
    page.close()
    # 770x640: the notes at the end of the guess would reach past the bottom, so they scroll with the page (V4).
    for width, height, pinned in ((770, 640, False), (1280, 900, True)):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce")
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                      {**PRACTICE_READY, "lang": "en", "caseProgress": 1, "resumeCase": True, "caseView": {"at": "crib", "parts": 0}})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector("#writeI")
        assert (page.locator(".caseNotes").evaluate("e => getComputedStyle(e).position") == "sticky") == pinned, (width, height)
        page.close()
    assert not errors, errors
    print("PASS: homophonic substitution named or referred to, the map in two paragraphs and the bomb in the timeline, the way to the notes after LIKE, Z13 erased with the record, no pinned notes at 770x640")


def spoken_and_english(browser):
    """V3 in English at 390 (touch). A held note is read with a space before it. The Hardens' strip says no cheer.
    The magnifier names rows and columns in words. The finale's fold page spells out rows and columns too."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="no-preference", has_touch=True)
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.clock.install()
    page.goto(URL)
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**PRACTICE_READY, "lang": "en"})
    page.reload()
    page.click("#quiet")
    page.clock.run_for(2000)
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]'):
        page.click(sel)
    # H1: Practice 1 is the first replay, which waits at letter 0 for Play.
    page.click("#pause")
    for _ in range(400):
        page.clock.run_for(100)
        if int(page.inner_text("#counter").split(" /")[0]) >= 8:
            break
    heard = page.inner_text("#announce")
    assert "left. When you are ready" in heard and "left.When" not in heard, heard
    page.click("#pause")
    page.click("#pause")
    page.select_option("#jump", "1")
    page.click("#zoom")
    assert re.search(r"Cell \d+ · row \d+, column \d+", page.inner_text("#lens")) and not re.search(r"\bR\d+ C\d+", page.inner_text("#lens"))
    assert re.search(r"This letter appears (once|\d+ times) on the paper", page.inner_text("#lens"))
    page.close()
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
    page.goto(URL)
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                  {**PRACTICE_READY, "lang": "en", "caseProgress": 2, "resumeCase": True, "caseView": {"at": "hardens", "parts": 0}})
    page.reload()
    page.click("#quiet")
    page.wait_for_selector(".newsDays")
    assert "Eight days later" in page.inner_text("#caseLead + p")
    page.click(".newsDays .timeTurn")
    finding = page.inner_text(".newsDays .timeFinding")
    assert "two days shorter" in finding and "!" not in finding and "less" not in finding, finding
    page.close()
    assert not errors, errors
    print("PASS: a held note read with a space before it, no cheer on the Hardens' strip, rows and columns in words")


def other_engines(pw):
    """V4 in Firefox and WebKit, when the system Playwright has them. Firefox at 320: the KILL controls stay inside
    the screen. WebKit with motion on: after I is written, rows 1-4 of the page come into view (N17)."""
    for name in ("firefox", "webkit"):
        try:
            browser = getattr(pw, name).launch()
        except Exception as exc:
            print(f"SKIP: {name} is not installed ({str(exc).splitlines()[0][:80]})")
            continue
        try:
            for width, height, lang in ((320, 640, "ja"), (1280, 800, "en"), (390, 844, "ja")):
                page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height},
                                        reduced_motion="no-preference" if name == "webkit" else "reduce")
                page.set_default_timeout(8000)
                errors = []
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                page.goto(URL)
                page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                              {**PRACTICE_READY, "lang": lang, "caseProgress": 1, "resumeCase": True, "caseView": {"at": "crib", "parts": 0}})
                page.reload()
                page.click("#quiet")
                page.click("#writeI")
                page.wait_for_timeout(1300)
                if name == "firefox":
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (name, width)
                    page.click("#cribHelp")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (name, width, "hint")
                else:
                    bottom = page.evaluate("document.querySelector('.z408 .zc[data-i=\"67\"]').getBoundingClientRect().bottom")
                    assert bottom <= height, (name, width, bottom)
                assert not errors, errors
                page.close()
        finally:
            browser.close()
        print(f"PASS: {name}: the KILL controls fit at 320, and the rows with I come into view after writing it")


def practice_round3(browser):
    """Round 3, the practice letters and the replay (T1). G1 the reading pace in Settings (saved, kept through a language
    switch and a reload, 1.6 times the pauses); G4 Play framed and a line over it while the reading waits (reduced
    motion keeps the frame); G10 letter 18 of Practice 4 (the telegram) tells ahead and letter 132 waits with the answer; M9 the
    focus on the TH guess; M10 arrow keys preview only; M11 a review with hidden peaks keeps the counts back; M16 the
    clock after the case files; M14 touch wording; M17, M18, M24, M25, G13, G14, G17, G20, G23 wording; rA-R3 no
    duplicate goal line; rA-R9 the paper button; rB-R3 the pair walk under the title bar; rB-R4 why gap 1 is left out;
    G11 the strip; G22 the row note; V2-7 one way to write the sums; "1 cell"; no "?." in what is read aloud."""
    store = lambda page, v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    saved = lambda page: page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'))")
    at = lambda page: int(page.inner_text("#counter").split(" /")[0])

    def fresh(width, height, touch=False, motion="reduce", clock=False):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion=motion, has_touch=touch)
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        if clock:
            page.clock.install()
        page.goto(URL)
        return page, errors

    def tutorial(page, upto):
        store(page, {**PRACTICE_READY, "taught": False})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector("#senderMemo")
        if upto == 0:
            return
        page.click("#teach")
        for i in (0, 40, 39, 2):
            page.click(f'.cell[data-index="{i}"]')
        page.click("#teach")
        tiles = page.locator("#eePad button")
        for a, b in ((0, 1), (1, 2)):
            tiles.nth(a).click()
            tiles.nth(b).click()
        page.click("#teach")
        if upto == 3:
            return
        page.click('.cell[data-index="27"]')
        page.click("#teach")

    # G17, G13, M9, G23, M24, G20, G14, V2-7, rB-R3 and M14 in the tutorial at 390 (touch).
    page, errors = fresh(390, 844, touch=True)
    tutorial(page, 0)
    goal = page.locator("#lesson .noteGoal")
    assert goal.count() == 1 and "いちばん多くそろう離し方" in goal.inner_text()
    assert page.locator("#lesson .noteTask").first.get_attribute("class") == "noteTask noteGoal"
    tutorial(page, 3)
    page.click('.cell[data-index="27"]')
    assert page.inner_text(".guess .guessCall") == "予想しよう"
    assert page.evaluate("document.activeElement.dataset.guess") == "more"
    assert page.inner_text("#teach") == "残りの組は机に数えてもらう" and "自動" not in page.inner_text("#lesson")
    page.keyboard.press("Enter")
    assert page.get_attribute('[data-guess="more"]', "aria-pressed") == "true" and page.evaluate("document.activeElement.id") == "teach"
    page.keyboard.press("Enter")
    lesson4 = page.inner_text("#lesson")
    assert "EEとTHは、自分で数えました" in lesson4 and "机がまとめて数えました" in lesson4 and "組ごとの計算を見る" in lesson4
    assert "選ぶ人によって数が変わってしまう" in lesson4 and "91文字の紙には、隣どうしの組が90組" in lesson4
    # H28 (a): the level of chance answers the one-tap question right above the total (no verdict on the player).
    assert "偶然だけでもそろう回数の目安" not in lesson4 and "今の紙で隣どうしの組は、もとの英文でも隣だったと思う？" in lesson4
    assert "間隔" not in lesson4.replace(page.inner_text("#teach"), "")
    page.click('[data-pairs="near"]')
    answer = page.inner_text("#pairNote")
    # R: the other choice hears where it was said (lesson 1), with no verdict.
    assert answer.startswith("手順1で見たとおり、今の紙で隣どうしの2文字は") and "偶然だけでもそろう回数の目安" in answer and not re.search("正解|まちが|予想", answer)
    page.locator("#lessonDetail").scroll_into_view_if_needed()
    page.click("#lessonDetail")
    page.wait_for_timeout(120)
    # The pair walk sticks right under the title bar before any press (rB-R3), and writes its sums as the table does.
    page.evaluate("document.getElementById('box').scrollTop = 400")
    title, panel = page.evaluate("""() => [document.querySelector('#box .dialog-title').getBoundingClientRect().bottom,
        document.querySelector('.pairStep').getBoundingClientRect().top]""")
    assert abs(title - panel) <= 1, (title, panel)
    assert "3 − 1 ＝ 2回" in page.inner_text("#pairStepNote") and page.locator(".repeatTable tbody td").nth(1).inner_text() == "3 − 1 ＝ 2"
    page.click("#close")
    page.click("#teach")
    page.click("#teach")
    assert "棒にふれてみよう" in page.inner_text("#prompt") and "マウス" not in page.inner_text("#prompt")
    assert "英文が読める見込みが高いのは" not in page.inner_text("#lesson")
    page.click("#bypass")
    assert "英文が読める見込みが高いのは" in page.inner_text("#lesson") and "でなければ" not in page.inner_text("#lesson")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()

    # M10 and M11 on the desk at 1280. Arrow keys preview, a rest, Enter or leaving the slider chooses.
    page, errors = fresh(1280, 800, clock=True)
    store(page, PRACTICE_READY)
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#graph .bar")
    # Stop the clock so a slow machine cannot let the short rest pass between two key presses.
    page.clock.pause_at(page.evaluate("Date.now()") + 50)
    page.focus("#range")
    for _ in range(3):
        page.keyboard.press("ArrowRight")
    assert page.input_value("#range") == "4" and not saved(page)["trials"].get("4")
    page.clock.run_for(700)
    assert saved(page)["trials"]["4"] == [4]
    for _ in range(10):
        page.keyboard.press("ArrowRight")
    page.keyboard.press("Enter")
    assert saved(page)["trials"]["4"] == [4, 14]
    page.keyboard.press("ArrowLeft")
    page.keyboard.press("Tab")
    assert saved(page)["trials"]["4"] == [4, 14, 13]
    # The paused clock survives reloads. Let the cover's entry timer run in both scenarios below.
    page.clock.resume()

    # M17: before the cards appear, the note does not name them.
    store(page, PRACTICE_READY)
    page.reload()
    page.click("#quiet")
    page.click('[data-p="14"]')
    assert "2本の棒の書き出しを並べて" in page.inner_text("#response .observation") and "カード" not in page.inner_text("#response .observation")
    assert page.is_hidden("#goal")
    # M11: the review with hidden peaks keeps the counts back until "Read on".
    store(page, {**PRACTICE_READY, "done": [{"id": 4, "date": "2026-12-19"}]})
    page.reload()
    page.click("#quiet")
    page.click("#hunt")
    page.click('[data-p="13"]')
    page.click('[data-p="14"]')
    assert page.locator("#response .slip small").all_text_contents() == ["間隔13", "間隔14"]
    assert "くり返し合計" not in page.inner_text("#reading") and "26" not in page.inner_text("#experiment")
    assert page.get_attribute('[data-p="14"]', "aria-label") == "間隔14" and page.get_attribute("#range", "aria-valuetext") == "間隔 14"
    page.click('[data-choice="13"]')
    assert page.locator("#response .slip small").all_text_contents() == ["間隔13 ・ 13回", "間隔14"]
    assert page.evaluate("document.activeElement.id") == "commit" and re.search("次は|紙の端", page.inner_text("#response .observation"))
    page.click('[data-choice="14"]')
    assert page.is_visible("#pause") and "26" in page.inner_text("#where")
    assert not errors, errors
    page.close()

    # G1: the reading pace in Settings, saved and kept through a language switch and a reload, at 320.
    page, errors = fresh(320, 640, touch=True)
    store(page, PRACTICE_READY)
    page.reload()
    page.click("#quiet")
    page.click("#settings")
    pace = page.locator("[data-pace]")
    assert page.get_attribute(".paceRow", "role") == "group" and "再生の速さ" in page.inner_text(".paceRow")
    assert pace.evaluate_all("bs => bs.map(b => [b.dataset.pace,b.getAttribute('aria-pressed')])") == [
        ["slow", "false"], ["normal", "true"], ["fast", "false"]]
    page.click('[data-pace="slow"]')
    assert pace.evaluate_all("bs => bs.map(b => b.getAttribute('aria-pressed'))") == ["true", "false", "false"] and saved(page)["slow"] is True
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    # Each label stays on one line (a range over the text gives one box per line).
    assert pace.evaluate_all("bs => bs.map(b => { const r = document.createRange(); r.selectNodeContents(b); return r.getClientRects().length })") == [1, 1, 1]
    page.keyboard.press("Escape")
    page.click("#lang")
    page.reload()
    page.click("#quiet")
    page.click("#settings")
    assert "Playback speed" in page.inner_text(".paceRow") and pace.evaluate_all("bs => bs.map(b => b.getAttribute('aria-pressed'))") == ["true", "false", "false"]
    page.close()
    # Slow: the middle of practice 1 takes twice as long (190 ms a letter becomes 380 ms).
    page, errors = fresh(1280, 900, motion="no-preference", clock=True)
    store(page, {**PRACTICE_READY, "slow": True})
    page.reload()
    page.click("#quiet")
    page.clock.run_for(2000)
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]'):
        page.click(sel)
    # H1: the first replay waits at letter 0 for Play; with Slow already on, its note does not point to Slow.
    assert at(page) == 0 and "ゆっくり" not in page.inner_text("#proof") and page.get_attribute("#slow", "aria-pressed") == "true"
    page.click("#pause")
    seen = []
    for _ in range(3000):
        page.clock.run_for(50)
        seen.append((page.evaluate("Date.now()"), at(page)))
        if at(page) >= 8:
            break
    # G4: Play wears a frame and a line stands over it, in place of the gap.
    assert at(page) == 8 and "awaiting" in page.get_attribute("#pause", "class")
    assert page.is_visible("#playCue") and "「再生」を押すと続きます" in page.inner_text("#playCue") and page.is_hidden("#where")
    assert page.get_attribute("#pause", "aria-describedby") == "playCue"
    page.click("#pause")
    for _ in range(3000):
        page.clock.run_for(50)
        seen.append((page.evaluate("Date.now()"), at(page)))
        if at(page) >= 40:
            break
    assert page.is_hidden("#playCue") and page.is_visible("#where") and "awaiting" not in (page.get_attribute("#pause", "class") or "")
    firsts = {}
    for t, n in seen:
        firsts.setdefault(n, t)
    mean = (firsts[37] - firsts[20]) / 17
    # H1: slow is about twice the normal pause (190 ms a letter becomes about 380 ms).
    assert 330 <= mean <= 460, mean
    assert not errors, errors
    page.close()
    # G4 with reduced motion: the reading starts still, and the frame stays without its pulse.
    page, errors = fresh(390, 844, touch=True)
    store(page, PRACTICE_READY)
    page.reload()
    page.click("#quiet")
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]'):
        page.click(sel)
    assert at(page) == 0 and "「再生」を押すと始まります" in page.inner_text("#playCue")
    assert page.evaluate("getComputedStyle(document.getElementById('pause')).boxShadow") != "none"
    assert page.evaluate("getComputedStyle(document.getElementById('pause')).animationName") == "none"
    assert not errors, errors
    page.close()

    # G10, M25, rA-R3, G23 and M18 in Practice 4, the telegram (motion on, 1280).
    page, errors = fresh(1280, 900, motion="no-preference", clock=True)
    store(page, {**PRACTICE_READY, "stage": 5, "telegramOpened": False, "done": [{"id": 4, "date": "2026-12-19"}]})
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#senderMemo")
    bubbles = page.locator("#senderMemo .memoGuide .speech")
    # 3.3, H7: one bubble, on where the key comes from; the method is named where the second P opens, not here.
    assert bubbles.count() == 1 and "机が用意してくれた" in bubbles.nth(0).inner_text()
    assert "同音" not in page.inner_text("#senderMemo") and "ふつうの換字なら" not in page.inner_text("#senderMemo")
    page.click("#teach")
    page.clock.run_for(2000)
    page.click('[data-p="17"]')
    page.click('[data-decode="0"]')
    assert page.inner_text("#twinGuess .guessCall") == "予想しよう"
    page.click("#decodePair")
    assert page.is_hidden("#goal") and "もう1本" in page.inner_text("#response .observation")
    page.click('[data-p="13"]')
    page.click('[data-choice="17"]')
    for stop in (18, 38, 132):
        for _ in range(3000):
            page.clock.run_for(50)
            if at(page) >= stop:
                break
        assert at(page) == stop and page.inner_text("#pause").strip() == "再生" and page.is_visible("#playCue"), stop
        if stop == 18:
            note = page.inner_text("#proof")
            # H20: a press on a dotted pair's symbol counts it; the note says so, with the count under it.
            assert "このあと別の単語の中で CE になります" in note and "どの単語" not in note and "点線の組の記号を押してみよう" in note
            assert page.inner_text("#huntTally") == "点線の組　見つけた数 0 / 2" and page.inner_text("#beat") == "赤い点線の2組を探そう"
            assert page.locator("#jump option").nth(3).inner_text().endswith("点線の2組を探す")
        if stop == 132:
            assert "SPACE の CE でした" in page.inner_text("#proof") and page.is_visible("#proof .holdNote")
        page.clock.run_for(15000)
        assert at(page) == stop
        page.click("#pause")
    page.click("#skip")
    assert "事件編の1通目" in page.inner_text("#after .afterNote") and "Z408" not in page.inner_text("#after .afterNote")
    assert not errors, errors
    page.close()

    # rA-R9: where the dotted pairs and the button both fit, the paper button keeps its label (390x844).
    page, errors = fresh(390, 844, touch=True, clock=True)
    store(page, {**PRACTICE_READY, "stage": 5, "done": [{"id": 4, "date": "2026-12-19"}]})
    page.reload()
    page.click("#quiet")
    for sel in ('[data-p="17"]', "#decodePair", '[data-p="13"]', '[data-choice="17"]'):
        page.click(sel)
    # Only the fake clock moves the reading to 18 (with real time running, the reading could reach 18 between the two
    # looks below, and the Play pressed for an earlier stop would pass it).
    page.clock.pause_at(page.evaluate("Date.now()") + 50)
    for _ in range(3000):
        if at(page) >= 18:
            break
        if page.inner_text("#pause").strip() == "再生":
            page.click("#pause")
        page.clock.run_for(100)
    assert at(page) == 18 and "awaiting" in (page.get_attribute("#pause", "class") or "")
    page.clock.resume()
    page.click("#seePaper")
    dots = page.evaluate("[...document.querySelectorAll('.traces .future')].map(p => { const r = p.getBoundingClientRect(); return [r.top, r.bottom] })")
    button = page.evaluate("(() => { const r = document.getElementById('seePaper').getBoundingClientRect(); return [r.top, r.bottom] })()")
    assert dots and all(top >= 44 and bottom <= 844 for top, bottom in dots) and button[1] <= 844
    assert page.inner_text("#seePaper") == "紙面を見る ↑"
    assert not errors, errors
    page.close()

    # M16: practice after the case files keeps the latest clock (03:00), not 18:30.
    page, errors = fresh(390, 844, touch=True)
    store(page, {**PRACTICE_READY, "caseProgress": 8, "stamps": 15})
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#graph .bar")
    assert page.inner_text("#caseClock") == "机の時計　03:00" and page.evaluate("document.body.dataset.hour") == "03:00"
    page.click('[data-doc="5"]')
    assert page.inner_text("#caseClock").startswith("机の時計　03:00")
    page.close()

    # The other letters: G11 the strip, rB-R4 gap 1 in hint 2, G22 the row note, M10 the dial, "1 cell".
    page, errors = fresh(320, 640, touch=True, clock=True)
    store(page, {**PRACTICE_READY, "done": [{"id": 4, "date": "2026-12-19"}, {"id": 5, "date": "2026-12-19"}]})
    page.reload()
    page.click("#quiet")
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]', "#skip"):
        page.click(sel)
    page.click("#after [data-post]")
    page.wait_for_selector(".postLead")
    assert page.get_attribute(".postStrip", "role") == "img" and "12番から次の行の13番" in page.get_attribute(".postStrip", "aria-label")
    for i, skip in ((0, True), (1, True), (2, False)):
        page.click(f'[data-note="{i}"]')
        page.click("#postHelp")
        page.click("#morePostHint")
        assert ("並べ替えた紙をそのまま読む間隔なので外して" in page.inner_text("#postHint")) == skip, i
        page.click("#morePostHint")
        page.click("#morePostHint")
    page.click('[data-note="1"]')
    page.clock.pause_at(page.evaluate("Date.now()") + 50)
    page.focus("#postDial")
    for _ in range(7):
        page.keyboard.press("ArrowRight")
    assert page.get_attribute("#postDial", "aria-valuetext").startswith("間隔8") and not page.locator("#postChoices small").count()
    page.clock.run_for(700)
    assert page.locator("#postChoices small").all_text_contents() == ["間隔8・21回"]
    page.click('[data-high="3"]')
    page.locator('[data-try="8"]').click()
    assert "1行は12マスで、間隔は8でした" in page.inner_text("#postWork")
    page.click("#lang")
    page.click('[data-note="0"]')
    page.click('[data-step="1"]')
    page.click("#postPairs summary")
    assert "the one 1 cell ahead" in page.inner_text("#postPairs div")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()

    # A heading that asks a question is not read with a second stop ("?.").
    page, errors = fresh(1280, 900, motion="no-preference", clock=True)
    store(page, {**FINALE_READY, "lang": "en"})
    page.reload()
    page.click("#quiet")
    page.clock.run_for(2000)
    for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
        page.click(sel)
    # H31: only the fake clock moves the reading from here. With real time running too, a full run once looked at the
    # page on the wrong side of a stop (12/20); the same steps alone always passed.
    page.clock.pause_at(page.evaluate("Date.now()") + 50)
    for _ in range(6000):
        if at(page) >= 307:
            break
        if page.inner_text("#pause").strip() == "Play":
            page.click("#pause")
        page.clock.run_for(100)
    # It waits at 307 (an exception still to fix), however long the clock runs.
    assert at(page) == 307 and "awaiting" in (page.get_attribute("#pause", "class") or ""), at(page)
    page.clock.run_for(15000)
    # The heading here asks a question (T2 may reword it): what is read aloud has no stop right after the question mark.
    assert at(page) == 307 and not re.search(r"[?？][.。]", page.inner_text("#announce")), page.inner_text("#announce")
    assert not errors, errors
    page.close()
    print("PASS: round 3 practice: pace setting, waiting frame and line, letters 18 and 132, the TH guess focus, arrow keys, hidden counts in review, clock, strip, gap 1, row note, wording")


def finale_round3(browser):
    """Round 3, the finale, the record, the background and Settings (T2). G1 one letter at a time, with waits at 84 and
    154; G10 letter 17 tells ahead and 84 answers; G19 going down first on the fold page, and the row-15 status naming
    the words; G2 the last rows to IN PARADICE with six marked words; G7 flipping words only across; G8 passing an
    exception unfixed; G3 the summary setting: letters 1-91 as in the full text, then a line and the counts per
    section, nothing later on the page, aloud or on the paper, through a step back, a jump, the language and the
    setting itself; G12 the setting in Settings; G16 the LIFE IS note in one place; G18 how the key was found;
    M12-M14, M26 the background window; G6 the timeline; M22 every hint in the record; M23 the finale prompt."""
    store = lambda page, v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    saved = lambda page: page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'))")
    at = lambda page: int(page.inner_text("#counter").split(" /")[0])
    fits = lambda page: page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    # Text on the page outside drawings (hidden text included), labels and values, and what was announced.
    page_text = """() => {
      const out = [];
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let n = walker.nextNode(); n; n = walker.nextNode()) if (!n.parentElement.closest('svg,script,style')) out.push(n.data);
      for (const el of document.querySelectorAll('[aria-label],[aria-valuetext],[title]'))
        for (const a of ['aria-label','aria-valuetext','title']) if (el.getAttribute(a)) out.push(el.getAttribute(a));
      return out.join(' ').replace(/\\s+/g, '') + ' ' + (window.heard || []).join(' ').replace(/\\s+/g, '');
    }"""
    later = re.compile("AFRAIDOFTHEGAS|GASCHAMBER|SLAVES|PARADLCE|SOOHER|WORV|ENOUGH|BECAASE|AFRAIDOFDEATH|NOTHINGWHEN|DEATH")
    paper_letters = "[...document.querySelectorAll('#gridBox .plain')].filter(t => getComputedStyle(t).visibility === 'visible').length"
    hear = """(() => { window.heard = []; document.addEventListener('DOMContentLoaded', () => {
      for (const el of document.querySelectorAll('[role=status],[aria-live]'))
        new MutationObserver(() => { if (el.textContent.trim()) window.heard.push(el.textContent) }).observe(el, {childList: true, characterData: true, subtree: true});
    }); })();"""

    def fresh(width, height, touch=False, motion="reduce", clock=False, state=None, lang="ja"):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion=motion, has_touch=touch)
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.add_init_script(hear)
        if clock:
            page.clock.install()
        page.goto(URL)
        store(page, {**(state or FINALE_READY), "lang": lang})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        return page, errors

    def to_fold(page):
        for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]'):
            page.click(sel)
        page.wait_for_selector("#foldTitle")

    def read(page):
        to_fold(page)
        for sel in ('[data-fold="10"]', '[data-fold="9"]', "#readNine"):
            page.click(sel)

    # M23, G18, #goal; G19 (a) and V1-9 on the fold page without practice; G10, G19 (b), G8, G7, G2 at 390 (touch).
    page, errors = fresh(390, 844, touch=True, state={**FINALE_READY, "done": []})
    assert "ほかに高めの棒を1本" in page.inner_text("#prompt") and "2番目に高い" not in page.inner_text("#prompt")
    # H9: the program is described, not named.
    key = page.inner_text("#premise .keyRole")
    # R, H28 (b): the solvers' candidate orders say the order was changed, the first question's answer. They wait until
    # the question is answered or a bar is tried.
    assert "65万通り以上" not in key and page.locator("#premise .keyRole .solvers[hidden]").count() == 1, key
    page.click('[data-p="5"]')
    key = page.inner_text("#premise .keyRole")
    assert "65万通り以上" in key and "AZdecrypt" not in key and "記号と英字の対応を割り出すコンピューターのプログラム" in key
    assert page.is_hidden("#goal") and "2本の棒の書き出しを並べて" in page.inner_text("#response .observation")
    page.click('[data-p="19"]')
    page.click('[data-choice="19"]')
    page.wait_for_selector("#foldTitle")
    assert page.is_hidden('[data-fold="9"]') and page.is_hidden('.foldMap [data-dest="9"]')
    assert page.inner_text('[data-fold="10"] b') == "下の端まで進む" and "練習と同じく" not in page.inner_text("#fold")
    assert not re.search("「|“", page.inner_text("#foldTask")) and page.get_attribute("#foldTask", "aria-live") == "polite"
    page.click('[data-fold="10"]')
    assert page.is_visible('[data-fold="9"]') and "9行目の次で、英語が崩れました" in page.inner_text("#foldTask")
    page.click('[data-fold="9"]')
    page.click("#readNine")
    page.select_option("#jump", "17")
    note = page.inner_text("#proof")
    assert "このあと別の単語の中で IN になります" in note and "どの単語" not in note
    assert "紙面で、点線の組の記号を押してみよう" in page.inner_text("#proof .holdNote")
    page.select_option("#jump", "84")
    assert page.inner_text("#beat") == "今度は POINT の中に" and "POINT の IN でした" in page.inner_text("#proof")
    page.select_option("#jump", "249")
    statuses = {}
    for col in (17, 16, 15, 5, 1):
        page.locator("#fixCol").fill(str(col))
        statuses[col] = page.inner_text("#fixStatus")
    assert "ESERYONE、ELHE、TREY" in statuses[17] and "ELSE は英語になりましたが、EHERYONE と TREY は崩れたまま" in statuses[16], statuses
    assert all("EVERYONE と ELSE は英語になりましたが、TREY は崩れたまま" in statuses[c] for c in (15, 5, 1)), statuses
    # G8: on to 250 without the fix: how it was fixed, the pair and who found it.
    page.locator("#fixCol").fill("17")
    page.click("#step")
    assert at(page) == 250 and "右端の記号を4列目に戻した並び" in page.inner_text("#proof")
    assert page.locator("#proof .fixPair").count() == 1 and "ヤール・ファン・エイク" in page.inner_text("#proof .fixSource")
    page.select_option("#jump", "306")
    assert "I AM NOT AFRAID BECAUSE" in page.inner_text("#proof .fixPair")
    # G7, G2: flipping only across; the stretch runs to IN PARADICE with all six backward words marked.
    page.select_option("#jump", "307")
    assert page.is_hidden("#fixBack") and "斜めに読むと" in page.inner_text("#fixLive")
    page.click('[data-way="across"]')
    assert page.is_visible("#fixBack") and "EFIL WILL EB NA EASY ENO NI ECIDARAP" in page.inner_text("#fixLive")
    page.click("#fixBack")
    marks = page.locator("#proof .fixPair > div:nth-child(2) mark").all_text_contents()
    assert marks == ["LIFE", "BE", "AN", "ONE", "IN", "PARADICE"], marks
    assert "6つ" in page.inner_text("#proof") and "DEATH" not in page.inner_text("#proof .fixPair")
    page.click('[data-way="diag"]')
    assert page.is_hidden("#fixBack") and page.locator("#proof .fixPair").count() == 1
    assert fits(page)
    assert not errors, errors
    page.close()

    # G1: one letter at a time, with Play awaited at 84 and 154 (motion on, 1280).
    page, errors = fresh(1280, 900, motion="no-preference", clock=True)
    page.clock.run_for(2000)
    read(page)
    # H31 (V2-20): only the fake clock moves the reading from here, as in round3_more: a busy machine taking 0.3 s per
    # look cannot let real time pass two letters between two looks.
    page.clock.pause_at(page.evaluate("Date.now()") + 50)
    # H5: from the wrap page the reading waits at letter 0; H2: letter 10 waits at every width.
    assert at(page) == 0 and "awaiting" in page.get_attribute("#pause", "class")
    page.click("#pause")
    seen = []
    for stop in (1, 10, 17, 84, 154):
        for _ in range(4000):
            page.clock.run_for(50)
            seen.append((page.evaluate("Date.now()"), at(page)))
            if page.inner_text("#pause").strip() == "再生" and at(page) >= stop:
                break
        assert at(page) == stop and "awaiting" in page.get_attribute("#pause", "class") and page.is_visible("#playCue"), stop
        page.clock.run_for(15000)
        assert at(page) == stop
        page.click("#pause")
    steps = [n for _, n in seen]
    assert all(b - a <= 1 for a, b in zip(steps, steps[1:])), "one letter at a time"
    firsts = {}
    for t, n in seen:
        firsts.setdefault(n, t)
    mean = (firsts[60] - firsts[40]) / 20
    assert 170 <= mean <= 260, mean
    assert not errors, errors
    page.close()

    # G3 at 390 (touch) in English: the summary setting reads letters 1-91, then a line and the counts per section.
    page, errors = fresh(390, 844, touch=True, state={**FINALE_READY, "brief": True}, lang="en")
    read(page)
    pt = page.evaluate("(() => { const {order, sheet, key}=PAPERS[6]; return order.map(x=>key[sheet[x]]).join('') })()")
    assert pt[:91].endswith("APOINTABOUTME") and pt[91:].startswith("IAMNOTAFRAIDOFTHEGASCHAMBER")
    shown = lambda: page.evaluate("[...document.querySelectorAll('#translated .character.shown')].map(c => c.textContent).join('')")
    page.select_option("#jump", "84")
    for _ in range(7):
        page.click("#step")
    assert at(page) == 91 and shown() == pt[:91] and page.is_visible("#translated") and page.locator("#translated .character").count() == 91
    assert "91/153" in page.inner_text("#briefTally") and not page.locator(".briefSwitch").count()
    assert page.evaluate(paper_letters) == 91
    page.click("#step")
    assert at(page) == 92 and page.is_hidden("#translated") and "instead of the English text" in page.inner_text(".briefSwitch")
    assert "instead of the English text" in page.inner_text("#announce") and not re.search("DEATH|death and|violence|kill", page.inner_text(".briefSwitch"), re.I)
    assert page.evaluate(paper_letters) == 91
    page.click("#prev")
    assert page.is_visible("#translated") and not page.locator(".briefSwitch").count()
    tally = {}
    for jump in ("154", "249", "301", "306", "307"):
        page.select_option("#jump", jump)
        assert not later.search(page.evaluate(page_text)), jump
        tally[jump] = page.locator("#briefTally .tallyItem b").all_text_contents()
    assert tally["154"] == ["153/153", "1/153", "0/34"] and tally["249"][1] == "88/153" and tally["301"][1] == "147/153"
    assert tally["306"][1] == "153/153", tally
    page.select_option("#jump", "249")
    page.locator("#fixCol").fill("4")
    assert page.locator("#briefTally .tallyItem b").nth(1).inner_text() == "96/153"
    page.click("#lang")
    assert not later.search(page.evaluate(page_text)) and page.is_hidden("#translated")
    page.click("#lang")
    page.click("#skip")
    assert page.locator("#briefTally .tallyItem b").all_text_contents() == ["153/153", "153/153", "34/34"]
    assert page.is_hidden("#translated") and not page.locator(".briefSwitch").count() and not later.search(page.evaluate(page_text))
    # The dawn's key button (key archive design 2.2, 7.2) is on the page this text was read from, and the window's
    # status line is empty.
    assert page.locator("#finaleKey").count() == 1 and page.text_content("#boxStatus") == ""
    assert fits(page)
    assert not errors, errors
    page.close()

    # G12: the setting in Settings, while reading at 200 in the full text, at 320 (touch). The page under the sheet
    # follows at once; the cover's record sheet does not show it.
    page, errors = fresh(320, 640, touch=True)
    read(page)
    page.select_option("#jump", "154")
    for _ in range(46):
        page.click("#step")
    assert at(page) == 200 and page.is_visible("#translated")
    page.click("#settings")
    option = page.locator("#optionBrief")
    assert option.get_attribute("aria-pressed") == "false" and option.get_attribute("aria-describedby") == "briefPrefNote"
    note = page.inner_text("#briefPrefNote")
    assert "KILL（殺す）" in note and "原紙の写真" in note and "Z408" not in note
    option.click()
    assert option.get_attribute("aria-pressed") == "true" and saved(page)["brief"] is True
    assert page.evaluate("document.activeElement.id") == "optionBrief" and not later.search(page.evaluate(page_text))
    assert fits(page)
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    assert at(page) == 200 and page.is_hidden("#translated") and page.is_visible(".briefSwitch")
    page.click("#backCover")
    page.click("#topSettings")
    assert page.is_hidden("#optionBrief")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    assert not errors, errors
    page.close()

    # G16, the background window (M12, M13, M14, M26, G6) and the record (M22) at 1280 (JA), mouse and keys.
    page, errors = fresh(1280, 900)
    read(page)
    page.select_option("#jump", "249")
    page.click("#fixHint")
    page.select_option("#jump", "307")
    page.click("#fixHint")
    page.click("#fixHint")
    page.click("#skip")
    assert saved(page)["fixHints"] == {"249": 1, "307": 2}
    page.click(".translation summary")
    small = page.inner_text(".translation small")
    # The dawn note points to the window on the two pairs (no word of death or violence there), not into the translation.
    assert "この机の読み順どおり" in small and "論文と同じく" in small and "「2組の位置・例外と LIFE IS の別の読み方」" in page.inner_text("#spellNote")
    page.click("#how")
    body = page.inner_text("#boxBody")
    assert page.locator("#boxBody > p").first.inner_text().startswith("練習と事件編は、どちらから始めてもかまいません")
    assert body.index("記号の数です") < body.index("Z340") and "投函した順（ポストに入れた順）" in body
    assert "事件は今も未解決です" in body and "左右キー" in body and "ふれる" not in body
    page.locator("#boxBody .casefile details").first.locator("summary").click()
    assert "1週間ほどで解いたと伝えられています" in page.inner_text("#boxBody") and "1週間ほどで解きました" not in page.inner_text("#boxBody")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    page.click("#nextLetter")
    page.wait_for_selector("#recapTitle")
    finale = page.locator(".pathCard").last.inner_text()
    assert "番号付きヒント　15行目 1/2、最後の2行 2/2" in finale and "3段階ヒント" not in finale
    assert "番号付きヒント　なし" in page.locator(".pathCard").nth(0).inner_text()
    assert "KILL" not in page.inner_text(".pathway")
    assert not errors, errors
    page.close()
    # The case files' guess reports its hints through the desk (ctx.noteHint): kept, checked, named on the Z408 card.
    page, errors = fresh(390, 844, touch=True, state={**FINALE_READY, "done": [{"id": n, "date": "2026-12-19"} for n in (4, 5, 6)],
                                                     "caseHints": {"i": 1, "kill": 2, "word": 9}})
    page.click("#how")
    assert "棒にふれる" in page.inner_text("#boxBody") and "左右キー" not in page.inner_text("#boxBody")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    page.click("#settings")
    page.click("#review")
    page.wait_for_selector("#recapTitle")
    card = page.locator(".pathCard").filter(has_text="Z408").inner_text()
    assert "番号付きヒント　Iを書く記号 1/1、札の位置 2/3" in card and "2〜5番目" not in card, card
    assert "KILL" not in page.inner_text(".pathway") and fits(page)
    assert not errors, errors
    page.close()
    print("PASS: round 3 finale: one letter at a time with waits at 84 and 154, letters 17 and 84, going down first, the row-15 words, IN PARADICE with six words, flipping across only, an exception passed unfixed, the summary setting to letter 91 with the counts, Settings, LIFE IS in one note, the key's origin, the background window, every hint in the record")


def case_round3_s1(browser):
    """Round 3, case files (S1). The summary choice before the first real letter (G12), where I goes (G15), the
    KILL hints in their new order (G5, G9), what the dates say (G6), the E figure (M8), the narrow note after KILL
    (V1-4), the reminder's direction (M7), Z13's record and proposal (M15, M19, M20), the scans with the summary
    on (M21), Z32's repeats by hand (G21), the ledger (M26) and the sketch's rights in words (G25)."""
    for width, height, touch in ((390, 844, True), (1280, 900, False)):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce", has_touch=touch)
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        click = page.click
        active = lambda: page.evaluate("document.activeElement.id")
        fits = lambda: page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        state = lambda: page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'))")
        page.goto(URL)
        click("#quiet")
        click("#beginCase")
        page.wait_for_selector("#caseEnter")
        # G12: the summary choice on the page before the real letters. Off by default; it says what it leaves.
        assert not page.is_checked("#startBrief") and page.get_attribute("#startBrief", "aria-describedby") == "startBriefNote"
        note = page.inner_text("#startBriefNote")
        # H13: first what the full text shows in letter 1 (may say 殺す: it is not a summary), then the summary's note,
        # which uses 殺す only as KILL（殺す）; the scans' line says は (K14).
        full, summary = note.split("この設定にすると")
        assert full == "全文にすると、1通目では、人を殺すのが楽しいと書いた英文をそのまま読みます。", full
        assert "KILL（殺す）" in summary and "原紙の写真は、この設定でもそのまま表示します" in summary and "殺す" not in summary.replace("KILL（殺す）", "")
        y = page.evaluate("scrollY")
        click("#startBrief")
        assert state()["brief"] is True and page.is_checked("#startBrief") and active() == "startBrief" and page.evaluate("scrollY") == y
        click("#startBrief")
        assert state()["brief"] is False and fits()
        click("#caseEnter")
        # G6: the first 投函 says what it is.
        assert "（ポストに入れた日）" in page.inner_text(".caseChrono")
        click("#caseNext")
        # M7: one column points up, two columns point left.
        reminder = page.inner_text("#openReminder")
        assert (reminder.startswith("←") and "左の" in reminder) if width >= 770 else (reminder.endswith("↑") and "左" not in reminder), reminder
        for i in range(3):
            click(f'[data-paper="{i}"]')
        # G6: how long it took is what is reported.
        assert "1週間ほどで解いたと伝えられています" in page.inner_text("#caseLead + p")
        click("#caseNext")
        # M8: E's seven symbols beside M's one, in a figure; one sentence about the counts.
        assert page.locator(".eSplit .eCol").count() == 8
        assert page.get_attribute(".eBars", "aria-label") == "Eを表す7種類の記号の回数：9回、9回、8回、8回、8回、6回、6回。Mを表す記号の回数：16回。"
        assert "どの記号も9回までしか出てきません" in page.inner_text(".casePreface") and fits()
        # G15: where I goes is a choice. Another symbol is answered without blame and writes nothing.
        assert page.locator("[data-ipick]").all_text_contents() == ["いちばん多い記号（16回）", "書き出しの記号", "Iの形をした記号"]
        assert page.get_attribute("[data-ipick='first']", "id") == "writeI"
        for wrong, reason in (("most", "Mを表していました"), ("shape", "Iを表すとは限りません")):
            click(f'[data-ipick="{wrong}"]')
            status = page.inner_text("#killStatus")
            assert reason in status and "最初の語" in status and "warn" not in page.get_attribute("#killStatus", "class")
            assert page.get_attribute(f'[data-ipick="{wrong}"]', "aria-pressed") == "true"
            assert not page.locator(".z408 .zc b:not(:empty)").count() and page.is_hidden(".zSlipRow")
        click("#cribHelp")
        assert "ヒント 1 / 1" in page.inner_text("#cribHint") and "文の始まり" in page.inner_text("#cribHint")
        click("#cribMore")
        click("#writeI")
        assert page.locator('.z408 [data-sign="9"] b').all_text_contents() == ["I"] * 14 and active() == "killDial"
        # G5: first why LL need not share a symbol, then the way to search, then the answer.
        click("#cribHelp")
        hints = []
        for level in (1, 2, 3):
            hints.append(page.inner_text("#cribHint"))
            click("#cribMore")
        assert "同じ記号とは限らない" in hints[0] and "6番目" in hints[2]
        assert "2番目と9番目、4番目と6番目が同じ記号" in hints[1] and "左から順に" not in hints[1] and "6番目から" not in hints[1]
        # M22: the hints opened are kept by move for the record (ctx.noteHint), the most opened of each.
        assert state()["caseHints"] == {"i": 1, "kill": 3}
        page.locator("#killDial").fill("6")
        click("#placeKill")
        # V1-4: one column carries the gist of the notes under the strips; two columns show the notes beside.
        assert page.is_visible(".proofNote") == (width < 770)
        assert "Lを表す3つ目の記号" in page.inner_text(".proofNote")
        click('[data-pick="LIKE"]')
        # M21: the gate says the scans of Z13 and Z32 stay as they are.
        assert "Z13とZ32の原紙の写真" in page.inner_text("#cribBriefNote")
        click("#caseNext")
        # G6: the strip is introduced, and its note says what the dates show.
        assert "下の帯で数えておきましょう。あとでZ340と比べます。" in page.inner_text("#caseLead + p")
        assert "暗号が載ってから6日後でした" in page.inner_text(".stripAnswer") and "食い違いません" in page.inner_text(".stripAnswer")
        assert "回答が届いた日まで" in page.locator(".newsDays .timeNote").nth(1).inner_text()
        for name in ("hold", "name"):
            if page.is_visible("#caseSeal"):
                click("#caseSeal")
            click("#caseNext")
        # M21: with the summary off, no line before the scan.
        assert not page.locator(".scanAhead").count()
        # M19, M20: who transcribed the symbols; the proposal's button says what it will do; the boxes keep yours.
        click("#nameTry summary")
        assert "転写" in page.inner_text(".nameSource") and "Z340を解いたチーム" in page.inner_text(".nameSource")
        page.locator(".nk input").nth(0).fill("K")
        click("#tryNeuman")
        assert page.inner_text("#tryNeuman") == "よく知られた案を外す" and page.is_visible("#nameKeep")
        assert "実在の人ではありません" in page.inner_text("#nameStatus") and page.input_value(".nk input >> nth=0") == "K"
        click("#tryNeuman")
        assert page.inner_text("#tryNeuman") == "よく知られた案を当てはめる" and page.is_hidden("#nameKeep")
        click("#caseNext")
        # M15: without the practice, Z13's record says how an answer is checked and where to try it.
        assert "練習1で体験できます" in page.inner_text("#caseLead + p")
        for name in ("letter", "map"):
            if page.is_visible("#caseSeal"):
                click("#caseSeal")
            click("#caseNext")
        # G21: Z32's 32 symbols, one Tab stop, arrow keys; C, the triangle and O are the only ones that appear twice.
        click("#signHunt summary")
        cells = page.locator(".hc")
        assert cells.count() == 32 and page.locator(".hc[tabindex='0']").count() == 1 and page.get_attribute(".huntLine", "role") == "toolbar"
        click(".hc[data-k='0']")
        assert page.inner_text("#huntStatus") == "この記号は2回出てきます（1番目と26番目）。" and page.locator(".hc.same").count() == 2
        page.keyboard.press("ArrowRight")
        assert page.evaluate("document.activeElement.dataset.k") == "1"
        page.keyboard.press("Enter")
        click(".hc[data-k='2']")
        assert page.inner_text("#huntStatus") == "この記号は1回だけです。"
        click(".hc[data-k='13']")
        assert "この3つだけでした" in page.inner_text("#huntStatus") and "3 / 3" in page.inner_text("#mapHuntTally")
        click("#huntAll")
        assert page.locator(".hc.pair").count() == 6 and "Cの形の記号、三角の記号、Oの形の記号" in page.inner_text("#huntStatus") and fits()
        # M26: the record's ledger ends the story of the case without naming anyone.
        ledger = page.evaluate("(()=>{const d=document.createElement('div');d.innerHTML=CaseNight.ledger(CaseNight.register(s=>s,8,true),s=>s,0,false);return d.querySelector('.ledgerNote').textContent})()")
        assert "事件は今も未解決です" in ledger
        # The Ω-like symbol of Z32 is drawn, not a mirrored question mark.
        assert page.evaluate("!Ink.icon('?').includes('<text')")
        # G25: the sketch's rights, in words.
        click("#archive")
        if page.is_visible("#showScans"):
            click("#showScans")
        click('[data-archive="4"]')
        rights = page.inner_text("#boxBody .sources")
        assert "カリフォルニア州の公的機関が作った公文書" in rights and "PD-California" not in rights
        page.keyboard.press("Escape")
        assert not errors, errors
        page.close()
    # M21 and M15 with the summary on and Practices 1 and 4 done: a plain line before the Z13 and Z32 scans.
    page = browser.new_page(locale="ja-JP", viewport={"width": 320, "height": 640}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(7000)
    store = lambda v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    page.goto(URL)
    for at, line in (("name", True), ("nameNote", False), ("letter", True), ("map", False)):
        store({**PRACTICE_READY, "brief": True, "done": [{"id": 4, "date": "2026-12-20"}, {"id": 5, "date": "2026-12-20"}],
               "caseProgress": 7, "resumeCase": True, "caseView": {"at": at, "parts": 0}})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector("#caseLead")
        assert page.locator(".scanAhead").count() == int(line), at
        if at == "nameNote":
            assert "練習では、続きも英語になるかで答えを確かめました" in page.inner_text("#caseLead + p")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), at
    page.close()
    print("PASS: round 3 case files: summary choice at the start, where I goes, KILL hints, dates, E figure, narrow note, reminder direction, Z13, scans in summary, Z32 repeats, ledger, sketch rights")


def finish_round3(browser):
    """Round 3, finishing (R). The record follows round 3: Z408's card begins with the most common symbol (M, not E,
    as the E figure and the first move's wrong choice say), the Z13 & Z32 card counts Z32's repeats (G21), and the
    Z340 card says going down was compared with wrapping inside a section (G19); still no word of death or
    violence. The hints of the guess on Z408 reach the record from story.js through ctx.noteHint (M22), on the page
    and in the saved image, and English writes each count in brackets ("row 15 (1/2)"). The words line up across
    the lanes: a bar is ふれる in kana and tapped in English, the fold page says "Z340では" (the practice letters
    were not compared), and English wraps to the top as the button says."""
    store = lambda page, v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    saved = lambda page: page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'))")

    def fresh(width, height, touch=False, state=None):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce", has_touch=touch)
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(URL)
        if state is not None:
            store(page, state)
            page.reload()
        return page, errors

    # M22 from the real guess: the hints opened at each move are kept, and survive a reload.
    page, errors = fresh(390, 844, touch=True, state={**PRACTICE_READY, "done": [{"id": 4, "date": "2026-12-20"}, {"id": 5, "date": "2026-12-20"}],
                                                     "caseProgress": 1, "resumeCase": True, "caseView": {"at": "crib", "parts": 0}})
    page.click("#quiet")
    page.wait_for_selector("[data-ipick]")
    page.click("#cribHelp")
    assert saved(page)["caseHints"] == {"i": 1}
    page.click("#cribMore")
    page.click("#writeI")
    page.click("#cribHelp")
    page.click("#cribMore")
    assert saved(page)["caseHints"] == {"i": 1, "kill": 2}
    page.locator("#killDial").fill("6")
    page.click("#placeKill")
    page.click("#cribHelp")
    assert saved(page)["caseHints"] == {"i": 1, "kill": 2, "word": 1}
    # The English of the guess's first move and the E figure (R).
    page.click("#lang")
    assert "These counts use the key found later" in page.inner_text(".eSplit figcaption")
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#caseLead")
    assert saved(page)["caseHints"] == {"i": 1, "kill": 2, "word": 1}
    assert not errors, errors
    page.close()
    page, errors = fresh(390, 844, touch=True, state={**PRACTICE_READY, "lang": "en", "caseProgress": 1, "resumeCase": True, "caseView": {"at": "crib", "parts": 0}})
    page.click("#quiet")
    page.wait_for_selector("[data-ipick]")
    assert page.locator("[data-ipick]").all_text_contents()[0] == "The most common symbol (16 times)"
    page.click('[data-ipick="most"]')
    assert page.inner_text("#killStatus").startswith("The most common symbol stood for M.")
    assert not errors, errors
    page.close()

    # The record after the whole night: the cards and the hint log, in Japanese and English, at 320 and 1280.
    night = {**PRACTICE_READY, "stage": 6, "caseProgress": 8, "stamps": 15, "posts": [0, 1, 2],
             "done": [{"id": 4, "date": "2026-12-20"}, {"id": 5, "date": "2026-12-20"}, {"id": 6, "date": "2026-12-20"}],
             "hits": {"4": 1, "5": 0, "6": 0}, "fixHints": {"249": 1, "307": 2}, "caseHints": {"i": 1, "kill": 2, "word": 1}}
    for width, height in ((320, 640), (1280, 900)):
        page, errors = fresh(width, height, state=night)
        page.click("#quiet")
        page.wait_for_selector("#range")
        page.click("#settings")
        page.click("#review")
        page.wait_for_selector("#recapTitle")
        cards = page.locator(".pathCard")
        z408, z13, z340 = cards.nth(3).inner_text(), cards.nth(4).inner_text(), cards.nth(5).inner_text()
        # V1-4: Z408's and the finale's cards name their methods, as the practices' cards do.
        assert "いちばん多い記号は、EではなくMを表していた（同音換字）。" in z408 and "ぶつからない語だけが残った" in z408
        assert "番号付きヒント　Iを書く記号 1/1、札の位置 2/3、2〜5番目の語 1/2" in z408
        assert "Z32は、2回出てくる記号が3つだけだった" in z13 and "いくつも作れても" in z13
        assert "下へ進む読み方と読み比べると、区画の中で上に戻るほうが読めた（転置）。" in z340 and "直すと英語になった" in z340
        assert "番号付きヒント　章のヒント 1/3" in cards.nth(0).inner_text()
        assert "番号付きヒント　15行目 1/2、最後の2行 2/2" in z340
        path = page.inner_text(".pathway")
        for word in ("死", "殺", "暴力", "爆弾", "KILL", "DEATH", "ガス室"):
            assert word not in path, word
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        # The saved image draws the same cards: collect the text drawn on its canvas, in order, without spaces
        # (a long line wraps), and look for the new lines there.
        page.evaluate("""() => { window.drawn = []; const fill = CanvasRenderingContext2D.prototype.fillText;
            CanvasRenderingContext2D.prototype.fillText = function (text, ...rest) { window.drawn.push(String(text)); return fill.call(this, text, ...rest) } }""")
        with page.expect_download():
            page.click("#savePNG")
        drawn = re.sub(r"\s+", "", "".join(page.evaluate("window.drawn")))
        for line in ("番号付きヒントIを書く記号1/1、札の位置2/3、2〜5番目の語1/2", "いちばん多い記号は、EではなくMを表していた（同音換字）",
                     "Z32は、2回出てくる記号が3つだけだった", "下へ進む読み方と読み比べると、区画の中で上に戻るほうが読めた（転置）"):
            assert line in drawn, line
        page.click("#lang")
        cards = page.locator(".pathCard")
        z408, z13, z340 = cards.nth(3).inner_text(), cards.nth(4).inner_text(), cards.nth(5).inner_text()
        assert "The most common symbol stood for M, not E (homophonic substitution)." in z408 and "agreed with the letters already written" in z408
        assert "Numbered hints: where to write I (1/1), where the slip goes (2/3), the word for symbols 2–5 (1/2)" in z408
        assert "In Z32, only three symbols appear twice." in z13 and "Many answers" in z13
        assert "When compared with going on down, only wrapping to the top inside each section read as English (transposition)." in z340 and "reading direction was changed" in z340
        assert "Numbered hints: row 15 (1/2), the last two rows (2/2)" in z340 and "chapter hint (1/3)" in cards.nth(0).inner_text()
        assert not re.search(r"kill|death|violence|bomb", page.inner_text(".pathway"), re.I)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        page.close()

    # Words across the lanes. Practice 1, 5 / 5 at 390 (touch): the bar is ふれる in kana; English taps it.
    page, errors = fresh(390, 844, touch=True, state={**PRACTICE_READY, "taught": False})
    page.click("#quiet")
    page.wait_for_selector("#senderMemo")
    page.click("#teach")
    for i in (0, 40, 39, 2):
        page.click(f'.cell[data-index="{i}"]')
    page.click("#teach")
    tiles = page.locator("#eePad button")
    for a, b in ((0, 1), (1, 2)):
        tiles.nth(a).click()
        tiles.nth(b).click()
    page.click("#teach")
    page.click('.cell[data-index="27"]')
    page.click('[data-guess="more"]')
    page.click("#teach")
    assert "got there by chance" not in page.inner_text("#lesson")
    page.click("#lang")
    # H28 (a): the English answer comes under the one-tap question once a choice is made, and stays through a language switch.
    assert "Do you think the pairs side by side on this paper were neighbors in the original English too?" in page.inner_text("#lesson")
    assert "got there by chance" not in page.inner_text("#lesson")
    page.click('[data-pairs="chance"]')
    page.click("#lang")
    page.click("#lang")
    assert page.inner_text("#pairNote").startswith("That’s right. Letters side by side on this paper got there by chance when the letters were rearranged")
    assert "roughly how many pairs" in page.inner_text("#lesson")
    page.click("#lang")
    page.click("#teach")
    assert "棒にふれると" in page.inner_text("#lesson .barGuide") and "触れ" not in page.inner_text("#lesson")
    page.click("#teach")
    assert "棒にふれると" in page.inner_text("#lesson .barGuide") and "棒にふれてみよう" in page.inner_text("#prompt")
    # The guide window is named as the button under the desk that opens it.
    page.click("#how")
    assert page.inner_text("#boxTitle") == page.inner_text("#foot #how") == "事件の背景と遊び方"
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    page.click("#lang")
    assert page.inner_text("#prompt").endswith("Tap a bar.") and "Touch" not in page.inner_text("#prompt")
    page.click("#how")
    tools = page.inner_text("#boxBody")
    assert page.inner_text("#boxTitle") == "Background & guide"
    assert "Tap a bar, or use the slider or the − and + buttons, to try a reading at that gap." in tools and "Touch a bar" not in tools
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    assert not errors, errors
    page.close()

    # The timeline in the background window: "in about a week", as in the case files (G6).
    page, errors = fresh(1280, 900, state={**PRACTICE_READY, "lang": "en"})
    page.click("#quiet")
    page.wait_for_selector("#graph .bar")
    page.click("#how")
    page.locator("#boxBody .casefile details").first.locator("summary").click()
    assert "They are said to have solved it in about a week." in page.inner_text("#boxBody")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    assert not errors, errors
    page.close()

    # The fold page, and the reading's scene names spaced as the notes beside them (ONCE の CE, SPACE の中に).
    for lang in ("ja", "en"):
        page, errors = fresh(1280, 900, state={**FINALE_READY, "lang": lang})
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        # R, H28 (b): the solvers' sentences come once the first question is answered.
        page.click('[data-row="no"]')
        # H9: the program is described, not named. E10: after Practice 4 (done 5), the solvers had no key at first.
        assert ("65万通り以上" in page.inner_text("#premise .keyRole")) if lang == "ja" else \
            ("Then, with a computer program that works out which symbol stands for which letter, they looked for a key" in page.inner_text("#premise .keyRole"))
        assert "AZdecrypt" not in page.inner_text("#premise .keyRole")
        assert ("練習4と違って、解読チームには、はじめは対応表がありませんでした。" if lang == "ja" else "Unlike in Practice 4, the solvers had no key to start with.") in page.inner_text("#premise .keyRole")
        for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]'):
            page.click(sel)
        page.wait_for_selector("#foldTitle")
        fold = page.inner_text("#fold")
        if lang == "ja":
            assert "Z340では続きを読んで" in fold and "Z340でも" not in fold
        page.click('[data-fold="10"]')
        if lang == "en":
            assert page.inner_text("#foldTask") == "The English broke after row 9. Also try wrapping to the top after row 9, and compare the next two letters."
        assert not errors, errors
        page.close()
    page, errors = fresh(1280, 900, state={**PRACTICE_READY, "stage": 5, "done": [{"id": 4, "date": "2026-12-20"}, {"id": 5, "date": "2026-12-20"}]})
    page.click("#quiet")
    page.wait_for_selector("#graph .bar")
    page.click('[data-p="17"]')
    page.click('[data-p="13"]')
    page.click('[data-choice="17"]')
    page.click("#skip")
    names = page.locator("#jump option").all_text_contents()
    assert "132　最初の SPACE" in names and "169　次の SPACE" in names and "38　もう1つの CE" in names, names
    page.click('[data-doc="4"]')
    page.wait_for_selector("#graph .bar")
    page.click('[data-p="14"]')
    page.click('[data-p="9"]')
    page.click('[data-choice="14"]')
    page.click("#skip")
    assert "81　もう1つの THE" in page.locator("#jump option").all_text_contents()
    assert not errors, errors
    page.close()
    print("PASS: round 3 finishing: the record follows round 3 (M, Z32's repeats, going down compared), the guess's hints reach the record and the image, counts in brackets in English, tapping a bar, wrapping to the top, Z340では, spaced scene names")


def later_runs(size=6):
    """Runs of `size` letters from letters 92-340 of the finale (z340.json) that the summary setting never shows:
    every run that is not also part of letters 1-91 or of the short stretches the three exceptions show in the
    summary setting too (WHERE EVERYONE ELSE HAS … SO THEY ARE, I AM NOT AFRAID BECAUSE with LIFE IS, and LIFE WILL
    BE AN EASY ONE IN PARADICE). Returns the solved letters and the runs."""
    pt = json.loads((ROOT / "tests/fixtures" / "z340.json").read_text(encoding="utf-8"))["pt"]
    shown = [pt[:91], "WHEREEVERYONEELSEHAS", "SOTHEYARE", "IAMNOTAFRAIDBECAUSE", "LIFEIS", "LIFEWILLBEANEASYONEINPARADICE"]
    allowed = {s[k:k+size] for s in shown for k in range(len(s)-size+1)}
    return pt, sorted({pt[k:k+size] for k in range(91, len(pt)-size+1)} - allowed)


# Everything a page holds as text, without spaces: text nodes outside drawings (hidden ones too), labels, value
# texts, titles and alt texts, and what was announced (window.heard, from HEAR).
PAGE_LETTERS = """() => {
  const out = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) if (!n.parentElement.closest('svg,script,style')) out.push(n.data);
  for (const el of document.querySelectorAll('[aria-label],[aria-valuetext],[title],[alt]'))
    for (const a of ['aria-label', 'aria-valuetext', 'title', 'alt']) if (el.getAttribute(a)) out.push(el.getAttribute(a));
  return out.concat(window.heard || []).join(' ').replace(/\\s+/g, '');
}"""


def round3_more(browser):
    """Round 3, what the lanes' checks leave open (TEST). G3, the summary setting of the finale: letter by letter
    across 91 and 92 (the running text, the paper, the counts and the spoken step), at every scene, past each
    exception left as it is, at dawn and in its notes, with the setting switched off and on again on both sides of
    letter 92, in the other language, after a reload and in the saved image, no run of letters 92-340 is anywhere in
    the page's text, hidden text, labels or announcements, except the three exceptions' short stretches. G8: in the
    summary setting, letter 250 leaves out the line about the row-15 letters already read. G2: the six marked words
    there too. G1: the slow pace stretches the finale's letters as well, one at a time, the waits still wait, and
    the other letters' path on the sheet slows alike. G4: Play is framed at the three exceptions, and with reduced
    motion at the finale's start and its first wait. G12: the start of the case files, Settings and the gate before
    the full Z408 letter are one setting, and Settings turns the full letter into its summary and back at once.
    G5: the KILL hints in English, in their order. G19 (b): the row-15 status in English. G25: the sketch's rights
    in English."""
    pt, later = later_runs()
    assert len(later) > 150 and {"GASCHA", "SLAVES", "REACHP"} <= set(later) and "PARADI" not in later
    store = lambda page, v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    saved = lambda page: page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'))")
    at = lambda page: int(page.inner_text("#counter").split(" /")[0])
    fits = lambda page: page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    leaks = lambda page: [w for w in later if w in page.evaluate(PAGE_LETTERS)]
    shown = lambda page: page.evaluate("[...document.querySelectorAll('#translated .character.shown')].map(c => c.textContent).join('')")
    # Letters drawn on the paper (each cell's letter is SVG text, hidden until its cell is read).
    paper = "[...document.querySelectorAll('#gridBox .plain')].filter(t => getComputedStyle(t).visibility === 'visible').length"
    tally = lambda page: [b.replace("／", "/") for b in page.locator("#briefTally .tallyItem b").all_text_contents()]

    def fresh(width, height, touch=False, motion="reduce", clock=False, state=None, lang="ja"):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion=motion, has_touch=touch)
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.add_init_script(HEAR)
        if clock:
            page.clock.install()
        page.goto(URL)
        store(page, {**(state or FINALE_READY), "lang": lang})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        return page, errors

    def read(page):
        for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
            page.click(sel)

    def setting(page):
        page.click("#settings")
        page.click("#optionBrief")
        page.keyboard.press("Escape")
        page.wait_for_selector("#box", state="hidden")

    # G3 and G8 at 390 (touch), in Japanese and then in English.
    for lang, ja in (("ja", True), ("en", False)):
        page, errors = fresh(390, 844, touch=True, state={**FINALE_READY, "brief": True}, lang=lang)
        # rA-R3 (H21): the second sentence no longer tells that there are places to fix ahead.
        switch = ("要旨だけ読む設定なので、ここから先は英文の代わりに、英語として読めた文字の数を区画ごとに出します。途中で、短い英文だけを出す所もあります。" if ja else
                  "From here on, because the summary setting is on, the number of letters read as English in each section is shown instead of the English text. At a few places along the way, a short line of English is shown.")
        read(page)
        page.select_option("#jump", "84")
        assert shown(page) == pt[:84] and page.evaluate(paper) == 84
        # One letter at a time across the border: letters 1-91 as in the full text, then the line and the counts.
        for n in range(85, 94):
            page.click("#step")
            assert at(page) == n and page.locator("#translated .character").count() == 91, n
            assert page.evaluate(paper) == min(n, 91), n
            spoken = page.text_content("#announce")
            if n <= 91:
                assert page.is_visible("#translated") and shown(page) == pt[:n] and not page.locator(".briefSwitch").count(), n
                assert spoken == f"{n} / 340 {pt[n-1]}", spoken
            else:
                assert page.is_hidden("#translated") and page.inner_text(".briefSwitch") == switch, n
                assert spoken == f"{n} / 340" + (" " + switch if n == 92 else ""), spoken
            assert not leaks(page), (n, leaks(page))
        # Every scene, and each exception passed without its fix (G8: no line about letters already read).
        for jump in ("154", "249", "301", "306", "307"):
            page.select_option("#jump", jump)
            assert page.is_hidden("#translated") and page.evaluate(paper) == 91 and not leaks(page), jump
        page.select_option("#jump", "249")
        page.click("#step")
        proof = page.inner_text("#proof")
        assert at(page) == 250 and page.locator("#proof .fixPair").count() == 1 and tally(page)[1] == "97/153"
        assert ("右端の記号を4列目に戻した並び" if ja else "put back in column 4") in proof
        assert ("すでに読んだ" if ja else "already read") not in proof and not leaks(page)
        page.select_option("#jump", "301")
        page.click("#step")
        assert at(page) == 302 and "I AM NOT AFRAID BECAUSE" in page.inner_text("#proof .fixPair") and not leaks(page)
        page.select_option("#jump", "306")
        # 306 in the summary setting: what it says is checked in brief_306_round4 (G3: past letter 91, English only at the
        # three exceptions 249, 301 and 307; the owner kept 306 to that on 12/21). The exception's pair is still shown.
        assert page.locator("#proof .fixPair").count() == 1
        # G2 in the summary setting: all six backward words marked, and DEATH left out.
        page.select_option("#jump", "307")
        page.click('[data-way="across"]')
        page.click("#fixBack")
        assert page.locator("#proof .fixPair > div:nth-child(2) mark").all_text_contents() == ["LIFE", "BE", "AN", "ONE", "IN", "PARADICE"]
        assert page.locator("#proof .fixPair > div:nth-child(1) mark").all_text_contents() == ["EFIL", "EB", "NA", "ENO", "NI", "ECIDARAP"]
        assert "DEATH" not in page.inner_text("#proof") and not leaks(page)
        page.click("#step")
        assert at(page) == 308 and not leaks(page)
        # Off and on again with the setting while reading: on the full text the page reads on as usual; back on, the
        # same letter keeps nothing past letter 91.
        setting(page)
        assert saved(page)["brief"] is False and at(page) == 308 and page.is_visible("#translated") and len(shown(page)) == 308
        page.click("#step")
        page.evaluate("window.heard.length = 0")
        setting(page)
        assert saved(page)["brief"] is True and at(page) == 309 and page.is_hidden("#translated")
        assert page.locator("#translated .character").count() == 91 and page.evaluate(paper) == 91 and not leaks(page)
        # On both sides of the border: 91 in the summary, 92 in the full text, then the summary again.
        page.select_option("#jump", "84")
        for _ in range(7):
            page.click("#step")
        setting(page)
        page.click("#step")
        assert at(page) == 92 and shown(page) == pt[:92]
        page.evaluate("window.heard.length = 0")
        setting(page)
        assert at(page) == 92 and page.is_hidden("#translated") and page.is_visible(".briefSwitch") and not leaks(page)
        page.click("#prev")
        assert at(page) == 91 and page.is_visible("#translated") and shown(page) == pt[:91] and not page.locator(".briefSwitch").count()
        page.click("#step")
        assert page.is_hidden("#translated") and not leaks(page)
        # The other language, a reload, and dawn.
        page.click("#lang")
        assert page.is_hidden("#translated") and not leaks(page)
        page.click("#lang")
        page.reload()
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        assert page.is_checked("#brief") and not leaks(page)
        read(page)
        page.select_option("#jump", "306")
        assert not leaks(page)
        page.click("#skip")
        assert tally(page) == ["153/153", "153/153", "34/34"] and page.is_hidden("#translated") and page.evaluate(paper) == 91
        assert not leaks(page) and fits(page)
        # The notes on the two pairs, the exceptions and LIFE IS, opened at dawn, keep the summary too.
        page.click("#exception")
        assert "DEATH" not in page.inner_text("#boxBody") and not leaks(page)
        page.keyboard.press("Escape")
        page.wait_for_selector("#box", state="hidden")
        # The record and its saved image (text drawn on the canvas, in order).
        page.click("#nextLetter")
        page.wait_for_selector("#recapTitle")
        page.evaluate("""() => { window.drawn = []; const fill = CanvasRenderingContext2D.prototype.fillText;
            CanvasRenderingContext2D.prototype.fillText = function (text, ...rest) { window.drawn.push(String(text)); return fill.call(this, text, ...rest) } }""")
        with page.expect_download():
            page.click("#savePNG")
        drawn = re.sub(r"\s+", "", "".join(page.evaluate("window.drawn")))
        assert drawn and not [w for w in later if w in drawn] and not leaks(page)
        assert not errors, errors
        page.close()

    # G8 in the full text, for comparison: letter 250 also says that the row-15 letters already read changed.
    page, errors = fresh(390, 844, touch=True)
    read(page)
    page.select_option("#jump", "249")
    page.click("#step")
    assert "すでに読んだ15行目の文字も、直した読みに変わりました" in page.inner_text("#proof")
    assert not errors, errors
    page.close()

    # G1: the slow pace stretches the finale too (190 ms a letter becomes about 304 ms), one letter at a time, and
    # Play is still awaited at 1, 17 and 84 (G4: framed, with its line). Motion on, 1280.
    page, errors = fresh(1280, 900, motion="no-preference", clock=True, state={**FINALE_READY, "slow": True})
    page.clock.run_for(2000)
    read(page)
    # Only the fake clock moves the reading from here (V2): a busy machine taking 0.3 s per look cannot let real time
    # pass two letters between two looks.
    page.clock.pause_at(page.evaluate("Date.now()") + 50)
    # H5: from the wrap page the reading waits at letter 0; H2: letter 10 waits at every width.
    assert at(page) == 0 and "awaiting" in page.get_attribute("#pause", "class")
    page.click("#pause")
    seen = []
    for stop in (1, 10, 17, 84):
        for _ in range(6000):
            page.clock.run_for(50)
            seen.append((page.evaluate("Date.now()"), at(page)))
            if page.inner_text("#pause").strip() == "再生" and at(page) >= stop:
                break
        assert at(page) == stop and "awaiting" in page.get_attribute("#pause", "class") and page.is_visible("#playCue"), stop
        page.clock.run_for(20000)
        assert at(page) == stop
        page.click("#pause")
    steps = [n for _, n in seen]
    assert all(b - a <= 1 for a, b in zip(steps, steps[1:])), "one letter at a time"
    firsts = {}
    for t, n in seen:
        firsts.setdefault(n, t)
    mean = (firsts[60] - firsts[40]) / 20
    # H1: slow is about twice the normal pause (190 ms a letter becomes about 380 ms).
    assert 330 <= mean <= 460, mean
    # G4 at the three exceptions: each waits with Play framed and the line over it (Play past each, unfixed).
    page.select_option("#jump", "154")
    page.click("#pause")
    for stop in (249, 301, 306, 307):
        for _ in range(8000):
            page.clock.run_for(100)
            if page.inner_text("#pause").strip() == "再生" and at(page) >= stop:
                break
        assert at(page) == stop and "awaiting" in page.get_attribute("#pause", "class"), stop
        if stop == 306:
            # H2: LIFE IS waits for Play too, as a note to read (no fix there).
            assert page.inner_text("#playCue").endswith("「再生」を押すと続きます") and "fixFirst" not in page.get_attribute("#pause", "class")
            page.click("#pause")
            page.clock.run_for(400)
            continue
        # V4: an exception still to fix asks for the fix first, and its frame does not pulse (motion on here).
        assert page.inner_text("#playCue").endswith("直してから「再生」で続きます") and page.get_attribute("#pause", "aria-describedby") == "playCue"
        assert "fixFirst" in page.get_attribute("#pause", "class") and page.evaluate("getComputedStyle(document.getElementById('pause')).animationName") == "none"
        page.click("#pause")
        page.clock.run_for(400)
        assert "awaiting" not in (page.get_attribute("#pause", "class") or "") and page.is_hidden("#playCue"), stop
    assert not errors, errors
    page.close()
    # G1, H1 in the other letters: the path drawn on the sheet takes twice as long when slow (each letter 210 ms, one
    # every 58 ms, becomes 420 ms, one every 116 ms). Motion on, 1280.
    for slow, base, duration, gap in ((False, "normal", 210, 58), (True, "normal", 420, 116), (False, "fast", 210, 29)):
        page, errors = fresh(1280, 900, motion="no-preference", state={**PRACTICE_READY, "slow": slow, "basePace": base,
                             "done": [{"id": 4, "date": "2026-12-19"}, {"id": 5, "date": "2026-12-19"}]})
        for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]', "#skip", "#after [data-post]", '[data-note="0"]', '[data-step="1"]'):
            page.click(sel)
        timing = page.evaluate("""document.getAnimations().filter(a => a.effect?.target?.closest?.('.postGrid'))
            .map(a => [a.effect.getTiming().duration, a.effect.getTiming().delay])""")
        assert len(timing) >= 7 and all(d == duration for d, _ in timing), timing
        assert sorted(round(w / gap, 3) for _, w in timing)[:4] == [0, 1, 2, 3], timing
        assert not errors, errors
        page.close()
    # G4 with reduced motion: the finale's reading starts still and framed, and its first wait is framed too, without
    # the pulse.
    page, errors = fresh(390, 844, touch=True)
    read(page)
    frame = lambda: page.evaluate("(() => { const s = getComputedStyle(document.getElementById('pause')); return [s.boxShadow, s.animationName] })()")
    assert at(page) == 0 and "「再生」を押すと始まります" in page.inner_text("#playCue") and frame()[0] != "none" and frame()[1] == "none"
    page.click("#pause")
    for _ in range(100):
        if at(page) == 1 and "awaiting" in (page.get_attribute("#pause", "class") or ""):
            break
        page.wait_for_timeout(100)
    assert at(page) == 1 and "「再生」を押すと続きます" in page.inner_text("#playCue") and frame()[0] != "none" and frame()[1] == "none"
    assert not errors, errors
    page.close()

    # G19 (b) in English: the row-15 status names the words mended and the words still broken, by column.
    page, errors = fresh(1280, 900, lang="en")
    read(page)
    page.select_option("#jump", "249")
    statuses = {}
    for col in (17, 16, 15, 5, 1, 4):
        page.locator("#fixCol").fill(str(col))
        statuses[col] = page.inner_text("#fixStatus")
    assert statuses[17] == "This is where it was written. The English breaks at ESERYONE, ELHE and TREY.", statuses
    assert statuses[16] == "Back in column 16, the English still breaks. ELSE now reads as English, but EHERYONE and TREY are still broken."
    assert all(statuses[c] == f"Back in column {c}, the English still breaks. EVERYONE and ELSE now read as English, but TREY is still broken."
               " The R of TREY is read from the circled cell in row 15." for c in (15, 5, 1)), statuses
    assert statuses[4] == "Back in column 4, the English continues."
    assert not errors, errors
    page.close()

    # G12: the box at the start of the case files, the button in Settings and the box at the gate before the full
    # Z408 letter are one setting, whichever is used (390, touch).
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(8000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.goto(URL)
    page.click("#quiet")
    page.click("#beginCase")
    page.wait_for_selector("#caseEnter")
    pressed = lambda: page.get_attribute("#optionBrief", "aria-pressed")
    page.click("#settings")
    assert pressed() == "false"
    page.click("#optionBrief")
    assert pressed() == "true" and saved(page)["brief"] is True and page.evaluate("document.activeElement.id") == "optionBrief"
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    assert page.is_checked("#startBrief")
    page.click("#startBrief")
    page.click("#settings")
    assert pressed() == "false" and saved(page)["brief"] is False
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    for sel in ("#caseEnter", "#caseNext", '[data-paper="0"]', '[data-paper="1"]', '[data-paper="2"]', "#caseNext", "#writeI"):
        page.click(sel)
    page.locator("#killDial").fill("6")
    page.click("#placeKill")
    page.click('[data-pick="LIKE"]')
    assert not page.is_checked("#cribBrief")
    page.click("#settings")
    page.click("#optionBrief")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    assert page.is_checked("#cribBrief") and not page.locator(".z408Text").count()
    page.click("#cribBrief")
    page.click("#settings")
    assert pressed() == "false" and saved(page)["brief"] is False
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    # On the page with the full Z408 letter, the setting changed in Settings takes effect at once, both ways.
    page.click("#caseNext")
    assert page.get_attribute("#story", "data-scene") == "hardens" and page.locator(".z408Text").count() == 1
    page.click("#settings")
    page.click("#optionBrief")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    assert not page.locator(".z408Text").count() and page.locator("#z408Head").count() and "KILL" not in page.inner_text(".z408Letter")
    page.click("#settings")
    page.click("#optionBrief")
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    assert page.locator(".z408Text").count() == 1
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()

    # G5 in English: the KILL hints say first why the two L's need not share a symbol, then how to search, then where.
    page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page.set_default_timeout(8000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.goto(URL)
    store(page, {**PRACTICE_READY, "lang": "en", "caseProgress": 1, "resumeCase": True, "caseView": {"at": "crib", "parts": 0}})
    page.reload()
    page.click("#quiet")
    page.click("#writeI")
    page.click("#cribHelp")
    hints = []
    for _ in range(3):
        hints.append(page.inner_text("#cribHint"))
        page.click("#cribMore")
    # H22: the second hint is a clue to reason from (the pairs in row 1), not a search from the left.
    assert "need not share a symbol" in hints[0] and "Start KILL at symbol 6 in row 1" in hints[2], hints
    assert "symbols 2 and 9 are the same, and so are symbols 4 and 6" in hints[1] and "From left to right" not in hints[1], hints
    assert saved(page)["caseHints"] == {"kill": 3}
    assert not errors, errors
    page.close()

    # G25 in English: the sketch's rights in words, without the tag's name.
    page, errors = fresh(1280, 900, state={**PRACTICE_READY, "caseProgress": 8, "stamps": 15}, lang="en")
    page.click("#archive")
    if page.is_visible("#showScans"):
        page.click("#showScans")
    page.click('[data-archive="4"]')
    rights = page.inner_text("#boxBody .sources")
    assert "Rights shown on Commons: Public domain in the US (a public record made by a California government agency)" in rights
    assert "PD-California" not in rights
    page.keyboard.press("Escape")
    assert not errors, errors
    page.close()
    print("PASS: round 3, the rest: the summary setting keeps letters 92-340 off the page, out of speech and out of the saved image (letter by letter, scenes, unfixed exceptions, switching, language, reload, dawn); 250 without the line about letters already read; six marked words; the slow pace in the finale and on the other letters' sheets; Play framed at the exceptions and with reduced motion; one summary setting in three places; row-15 status in English; the sketch's rights in English")


def fix_round3(browser):
    """Round 3, FIX (the four reviews V1-V4). The row-15 status points to the ringed cell once only TREY is left, and
    hint 1 starts from TREY's T. An exception still to fix asks for the fix in the line over Play, without the pulse;
    a window opened while playing leaves Play framed when it closes. Practice 4: showing all the letters answers a
    guess still open and names homophonic substitution. Speech names no transcription ID (the ? tiles, the reading
    row, the magnifier, the symbol pair). The desk slider: a bar pressed right after the arrow keys keeps its own
    choice, and a change with no key or pointer (assistive technology) waits for the rest. The other letters: a card's
    Read on pressed right after the arrow keys still reads on; the dial's change from assistive technology waits too.
    Wording: practice 1's steps, lesson 4 (ten sentences, the level of chance above the tally), the first replay's
    pace note, the fold page's 19, the dawn note, the background window, Settings, Z32, Aug 8, the record's card."""
    store = lambda page, v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    saved = lambda page: page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'))")
    at = lambda page: int(page.inner_text("#counter").split(" /")[0])
    fits = lambda page: page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    def fresh(width, height, touch=False, motion="reduce", clock=False, state=None, lang="ja", wait="#graph .bar"):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion=motion, has_touch=touch)
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        if clock:
            page.clock.install()
        page.goto(URL)
        store(page, {**(state or FINALE_READY), "lang": lang})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector(wait)
        return page, errors

    def read(page):
        for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
            page.click(sel)

    # V1: row 15. Only TREY left: the status says where its R is read (the ringed cell, cell 241 = row 15, column 4).
    for lang, ja in (("ja", True), ("en", False)):
        page, errors = fresh(1280, 900, motion="no-preference", lang=lang)
        read(page)
        page.select_option("#jump", "249")
        cue = page.inner_text("#playCue")
        assert cue.endswith("直してから「再生」で続きます" if ja else "Fix it, then press Play"), cue
        assert "fixFirst" in page.get_attribute("#pause", "class")
        assert page.evaluate("getComputedStyle(document.getElementById('pause')).animationName") == "none"
        ring = "TREY の R は、15行目で丸を付けたマスから読んでいます。" if ja else "The R of TREY is read from the circled cell in row 15."
        for col in (17, 16, 15, 9, 5, 3, 1):
            page.locator("#fixCol").fill(str(col))
            status = page.inner_text("#fixStatus")
            assert (ring in status) == (col not in (16, 17)), (col, status)
            assert page.locator(".cell.active").get_attribute("data-index") == "241", col
        page.click("#fixHint")
        hint = page.inner_text("#fixHintText")
        assert ("TREY の T は、14行2列の記号です" if ja else "The T of TREY is the symbol in row 14, column 2") in hint, hint
        assert page.text_content("#announce").startswith("ヒント 1 / 2　" if ja else "Hint 1 / 2: "), page.text_content("#announce")
        page.locator("#fixCol").fill("4")
        # Found: the line asks for Play again, and the frame pulses.
        assert page.inner_text("#playCue").endswith("「再生」を押すと続きます" if ja else "Press Play to read on")
        assert "fixFirst" not in page.get_attribute("#pause", "class")
        assert page.evaluate("getComputedStyle(document.getElementById('pause')).animationName") == "awaitPlay"
        # The step announced from the scene list reads the heading and the note as two sentences (said).
        page.select_option("#jump", "84")
        assert page.text_content("#announce").startswith("84 / 340 " + ("今度は POINT の中に。" if ja else "This time in POINT. ")), page.text_content("#announce")
        # The finale's 307: the flip names what to do with the marked words, not that they are backward.
        page.select_option("#jump", "307")
        page.click('[data-way="across"]')
        # H27: nor the way to read them (V2-5): the hint says it.
        assert page.inner_text("#fixBack") == ("印の付いた語を読み直す" if ja else "Read the marked words again")
        assert not errors, errors
        page.close()

    # V4: a window opened while the reading plays leaves Play framed, with its line, when it closes.
    page, errors = fresh(1280, 900, motion="no-preference", clock=True)
    read(page)
    page.select_option("#jump", "17")
    page.click("#pause")
    page.clock.run_for(2500)
    page.click("#settings")
    page.click('#box [data-pace="slow"]')
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    assert "awaiting" in page.get_attribute("#pause", "class") and page.inner_text("#playCue").endswith("「再生」を押すと続きます")
    page.click("#pause")
    page.clock.run_for(600)
    assert "awaiting" not in (page.get_attribute("#pause", "class") or "") and page.is_hidden("#playCue")
    assert "  ·  " in page.text_content("#where") and "/" not in page.text_content("#where")
    assert not errors, errors
    page.close()

    # V1: Practice 4 (the telegram), a guess left open and then all the letters shown: the guess is answered, the
    # method named.
    for lang, ja in (("ja", True), ("en", False)):
        page, errors = fresh(1280, 900, state={**PRACTICE_READY, "stage": 5, "done": [{"id": 4, "date": "2026-12-19"}]}, lang=lang)
        page.click('[data-p="17"]')
        # V3: speech names no transcription ID.
        assert page.get_attribute('[data-decode="1"]', "aria-label") == ("2文字目の英字を見る" if ja else "Show letter 2")
        page.click('[data-decode="0"]')
        page.click('[data-twin="same"]')
        page.click("#decodePair")
        shown = page.evaluate("document.querySelector('.twoSigns [aria-hidden=true]').textContent")
        heard = page.inner_text(".twoSigns .sr")
        if ja:
            assert shown.startswith("予想どおり、違う記号") and shown.endswith("でした。これが同音換字です。"), shown
            assert heard == "予想どおり、1文字目と4文字目の違う記号は、どちらもPでした。これが同音換字です。", heard
        else:
            assert shown.startswith("Just as you guessed, the different symbols") and shown.endswith(". This is homophonic substitution."), shown
            assert heard == "Just as you guessed, the different symbols at letters 1 and 4 both give P. This is homophonic substitution.", heard
        assert page.get_attribute("#reading .signalRow", "aria-label") == ("読む順で最初の8個の記号 → PEOPLEON" if ja else "The first 8 symbols in reading order → PEOPLEON")
        said = page.text_content("#announce")
        assert ("記号の組が3つ" if ja else "Symbol pair, seen 3 times") in said and not re.search(r"記号 [^\s]|symbol [^\s]+ for", said), said
        page.click("#zoom")
        lens = page.text_content("#announce")
        assert re.fullmatch(r"1番（1行1列）　同じ記号は紙面に\d+個" if ja else r"Cell 1, row 1, column 1\. This symbol appears (once|\d+ times) on the paper", lens), lens
        assert page.get_attribute('#lens [data-i="1"]', "aria-label") == ("2番" if ja else "Cell 2")
        assert not errors, errors
        page.close()
    # Shown without any guess: the method is named all the same.
    page, errors = fresh(390, 844, touch=True, state={**PRACTICE_READY, "stage": 5, "done": [{"id": 4, "date": "2026-12-19"}]})
    page.click('[data-p="17"]')
    page.click("#decodePair")
    assert page.inner_text(".twoSigns .sr") == "1文字目と4文字目の違う記号は、どちらもPでした。これが同音換字です。"
    assert fits(page) and not errors, errors
    page.close()

    # V4: the desk's slider. A bar pressed right after an arrow key keeps its own choice; the gap only passed on the
    # slider is not tried. A change with no key and no pointer (assistive technology) is tried after the rest.
    page, errors = fresh(1280, 800, clock=True, state=PRACTICE_READY)
    page.clock.pause_at(page.evaluate("Date.now()") + 50)
    page.click('[data-p="8"]')
    page.click('[data-p="13"]')
    page.focus("#range")
    page.keyboard.press("ArrowLeft")
    page.click('[data-p="14"]')
    page.clock.run_for(1000)
    assert saved(page)["trials"]["4"] == [8, 13, 14]
    page.evaluate("""() => { const r = document.getElementById('range'); r.value = '20';
        r.dispatchEvent(new Event('input', {bubbles: true})); r.dispatchEvent(new Event('change', {bubbles: true})) }""")
    assert saved(page)["trials"]["4"] == [8, 13, 14] and page.input_value("#range") == "20"
    page.clock.run_for(700)
    assert saved(page)["trials"]["4"] == [8, 13, 14, 20]
    assert not errors, errors
    page.close()

    # V4: the other letters. A card's Read on pressed right after an arrow key on the dial reads on; the dial's change
    # from assistive technology waits for the rest. Speech gives the gap with a comma.
    state = {**PRACTICE_READY, "done": [{"id": 4, "date": "2026-12-19"}, {"id": 5, "date": "2026-12-19"}]}
    page, errors = fresh(1280, 900, clock=True, state=state)
    page.clock.pause_at(page.evaluate("Date.now()") + 50)
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]', "#skip", "#after [data-post]", '[data-note="1"]', '[data-step="3"]', '[data-step="8"]'):
        page.click(sel)
    page.focus("#postDial")
    page.keyboard.press("ArrowRight")
    assert page.get_attribute("#postDial", "aria-valuetext") == "間隔9、13回"
    page.click('[data-try="8"]')
    page.clock.run_for(800)
    assert page.inner_text("#postWork h2") == "手紙が読めました" and saved(page)["posts"] == [1]
    page.click('[data-note="0"]')
    page.evaluate("""() => { const r = document.getElementById('postDial'); r.value = '5';
        r.dispatchEvent(new Event('input', {bubbles: true})); r.dispatchEvent(new Event('change', {bubbles: true})) }""")
    assert not page.locator("#postChoices small").count()
    page.clock.run_for(700)
    assert page.locator("#postChoices small").all_text_contents() == ["間隔5・" + page.get_attribute("#postDial", "aria-valuetext").split("、")[1]]
    # H11 (4.5): with Practices 1 and 4 solved (done 4 and 5), the lead names both.
    assert "練習1・4の「下の端の次は上の端」" in page.inner_text(".postLead")
    assert not errors, errors
    page.close()

    # Wording in Japanese at 390: practice 1's steps and lesson 4, the first replay, the fold page, dawn, Settings,
    # the background window and the archive's button for it.
    page, errors = fresh(390, 844, touch=True, state={**PRACTICE_READY, "taught": False}, wait="#senderMemo")
    page.click("#teach")
    assert page.inner_text("#lesson .fine") == "手順　1 / 5"
    for i in (0, 40, 39, 2):
        page.click(f'.cell[data-index="{i}"]')
    assert page.inner_text("#prompt") == "2か所発見！　「EEEの中のEEを数える」を押そう。"
    page.click("#teach")
    for a, b in ((0, 1), (1, 2)):
        page.locator("#eePad button").nth(a).click()
        page.locator("#eePad button").nth(b).click()
    page.click("#teach")
    second_th = page.evaluate("[...PAPERS[4].sheet.matchAll(/TH/g)].map(m => m.index)[1]")
    page.click(f'.cell[data-index="{second_th}"]')
    page.click('[data-guess="more"]')
    page.click("#teach")
    paras = page.locator("#lesson > p").all_inner_texts()
    sentences = sum(len(re.findall("。", x)) for x in paras)
    # H28 (a): no note was added. The level of chance (two sentences) is now the answer of the one-tap question.
    assert sentences == 8, (sentences, paras)
    assert page.inner_text("#pairNote") == ""
    page.click('[data-pairs="chance"]')
    goal = page.inner_text("#pairNote")
    assert goal.startswith("そのとおり、今の紙で隣どうしの2文字は") and "下の合計16回" in goal
    # The level of chance stands right above the tally, in the question's box.
    assert page.evaluate("document.querySelector('#lesson .guess').nextElementSibling.classList.contains('tally')")
    # A1 (the owner, 12/21): what is counted, in the owner's words, instead of the totals that never differ.
    assert "ここでは、同じ組がくり返した回数だけを数えることにします。このとき、組ごとに出た回数から最初の1回を引いた数が、くり返しの回数になります。" in page.inner_text("#lesson")
    assert "並べ方の違いが出ません" not in page.inner_text("#lesson") and "EEは3回出たので" not in page.inner_text("#lesson")
    page.close()
    page, errors = fresh(390, 844, touch=True, state=PRACTICE_READY)
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]'):
        page.click(sel)
    # H1: the first replay waits at letter 0 and points to Slow beside Play, not to Settings.
    assert "速いと感じたら、「ゆっくり」を押してから始めよう。" in page.inner_text("#proof") and "設定と記録" not in page.inner_text("#proof")
    assert page.inner_text("#slow") == "ゆっくり" and page.get_attribute("#slow", "aria-pressed") == "false"
    page.close()
    page, errors = fresh(390, 844, touch=True)
    for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]'):
        page.click(sel)
    # H10: where 19 came from first, then how it splits (no "not from the width of a row"); the step right in words.
    assert "19は、グラフの山で見つけた数です。この紙は横17マスなので、19＝17＋2。" in page.inner_text("#fold")
    assert "決めたものではありません" not in page.inner_text("#fold") and page.inner_text(".foldMap .foldWrap") == "17列の右は、同じ行の1列に戻ります。"
    for sel in ('[data-fold="10"]', '[data-fold="9"]', "#readNine"):
        page.click(sel)
    assert "設定と記録" not in page.inner_text("#proof")
    page.click("#skip")
    assert "下の「2組の位置・例外と LIFE IS の別の読み方」で説明しています" in page.inner_text("#spellNote")
    page.click("#settings")
    note = page.inner_text("#briefPrefNote")
    # H13: first what the full text shows in the first case letter (not a summary, so it may say 殺す); the scans' line
    # says は (K14).
    assert note.startswith("全文にすると、事件編の1通目では、人を殺すのが楽しいと書いた英文をそのまま読みます。この設定にすると、1通目と最終章で、") and "KILL（殺す）" in note
    assert "3通目と4通目の原紙の写真は、この設定でもそのまま表示します。" in note
    assert page.locator("#briefPrefNote .unbroken").count() == 5
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    page.click("#how")
    window = page.inner_text("#boxBody")
    assert "投函した順（ポストに入れた順）" in window and "送った暗号文を、順に見てみましょう" in window
    assert "記号は340個です。2020年に、3人のチームが読みました。" in window and "読む順番を突き止めました。" not in page.inner_text("#boxBody article:nth-of-type(2) > p")
    assert "13個しかないので" not in window and "くり返しがほとんどないので" not in window
    assert "つまみや「−」「＋」で間隔を選ぶと" in window and "虫眼鏡は、矢印のボタンで1マスずつ動かせます" in window
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    page.click("#archive")
    if page.is_visible("#showScans"):
        page.click("#showScans")
    assert page.inner_text("#event") == "事件の背景と遊び方"
    page.click("#event")
    assert page.inner_text("#boxTitle") == "事件の背景と遊び方"
    assert fits(page) and not errors, errors
    page.close()

    # The case files: Aug 8, Z32's box and note, the guess's first move tagged as a guess, the return.
    for lang, ja in (("ja", True), ("en", False)):
        page, errors = fresh(1280, 900, lang=lang, state={**PRACTICE_READY, "caseProgress": 8, "stamps": 15, "resumeCase": True,
                                                        "caseView": {"at": "papers", "parts": 7}}, wait="#caseTitle")
        page.click("#caseNext")
        assert page.inner_text("#iAsk").startswith("予想しよう" if ja else "Make a guess")
        page.goto(URL)
        store(page, {**PRACTICE_READY, "lang": lang, "caseProgress": 8, "stamps": 15, "resumeCase": True, "caseView": {"at": "hardens", "parts": 0}})
        page.reload()
        page.click("#quiet")
        body = page.inner_text("#caseLead + p")
        assert ("届くまでの日数を、下の帯で数えておきましょう。あとでZ340と比べます。" if ja else "count the days until the solution arrived. Later, you’ll compare that with how long Z340 took.") in body, body
        assert ("解読結果" not in body) if ja else True, body
        answer = page.inner_text(".stripAnswer")
        assert ("6日後" in answer and "「1週間ほどで解いた」という話と、日付は食い違いません" in answer) if ja else ("six days after the Chronicle printed the cipher" in answer and "about a week" in answer), answer
        if not ja:
            assert "Counting from the July 31 postmark:" in page.inner_text(".timeReadout")
        page.goto(URL)
        store(page, {**PRACTICE_READY, "lang": lang, "caseProgress": 8, "stamps": 15, "resumeCase": True, "caseView": {"at": "map", "parts": 0}})
        page.reload()
        page.click("#quiet")
        page.click("#signHunt summary")
        hunt = page.inner_text("#signHunt")
        assert ("本当に3つだけか確かめよう" if ja else "check whether there really are only three") in hunt
        assert ("2020年にZ340を解いたチームの1人、デビッド・オランチャク" if ja else "by David Oranchak, one of the team that solved Z340 in 2020") in hunt
        page.goto(URL)
        store(page, {**PRACTICE_READY, "lang": lang, "caseProgress": 8, "stamps": 15, "resumeCase": True, "caseView": {"at": "return", "parts": 0}})
        page.reload()
        page.click("#quiet")
        ret = page.inner_text("#caseLead + p")
        assert ("さっき数えたとおり、ハーデン夫妻の回答は、Z408の投函から8日後に届きました" if ja else "As you counted earlier, the Hardens’ solution reached the Chronicle eight days after Z408 was mailed") in ret, ret
        assert ("Z408は8日" not in ret) and ("Eight days for" not in ret) and ("after it was mailed" not in ret)
        assert not errors, errors
        page.close()
    print("PASS: FIX round 3: the ringed cell named for TREY, hint 1 from its T, the fix asked for over Play without the pulse, "
          "Play framed after a window, the guess answered when all the letters are shown, no transcription IDs read aloud, "
          "a press after the arrow keys keeps its own action (desk and other letters), assistive changes wait for the rest, "
          "practice 1's steps and lesson 4, the pace note, 19 from the peak, dawn, Settings, the background window, the case files")


def fix_round3_engines(pw):
    """Round 3, FIX, in Chromium, Firefox and WebKit: the two pace buttons fit their words in Settings at 320 and 390,
    in English and Japanese; a card's Read on pressed right after an arrow key on the other letters' dial still reads
    on; at 320 in Japanese a number keeps its unit on one line (Settings, letter 250, the fold page, Z32's status)."""
    store = lambda page, v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    split = """sel => [...document.querySelectorAll(sel + ' .unbroken')].filter(e => e.getClientRects().length > 1).map(e => e.textContent)"""
    for name in ("chromium", "firefox", "webkit"):
        browser = getattr(pw, name).launch()
        for lang in ("en", "ja"):
            for width in (320, 390):
                page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": 800})
                errors = []
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                page.goto(URL)
                store(page, {**PRACTICE_READY, "lang": lang})
                page.reload()
                page.click("#quiet")
                page.click("#settings")
                widths = page.evaluate("[...document.querySelectorAll('#box [data-pace]')].map(b => [b.clientWidth, b.scrollWidth])")
                assert len(widths) == 3 and all(s <= c for c, s in widths), (name, lang, width, widths)
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth") and not errors, errors
                if lang == "ja" and width == 320:
                    assert not page.evaluate(split, "#briefPrefNote"), name
                page.close()
        page = browser.new_page(locale="ja-JP", viewport={"width": 320, "height": 640})
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(URL)
        store(page, {**FINALE_READY, "lang": "ja"})
        page.reload()
        page.click("#quiet")
        for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]'):
            page.click(sel)
        assert not page.evaluate(split, "#fold"), name
        for sel in ('[data-fold="9"]', "#readNine"):
            page.click(sel)
        page.select_option("#jump", "249")
        # The line over Play asks for the fix on one line, and the letter counter stays whole beside it.
        lines = page.evaluate("['playCue', 'counter'].map(id => document.getElementById(id).getBoundingClientRect().height)")
        assert all(h < 24 for h in lines), (name, lines)
        page.click("#step")
        assert page.locator("#proof .unbroken").filter(has_text="15行目").count() >= 1 and not page.evaluate(split, "#proof"), name
        assert not errors, errors
        page.close()
        page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900})
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.clock.install()
        page.goto(URL)
        store(page, {**PRACTICE_READY, "done": [{"id": 4, "date": "2026-12-19"}, {"id": 5, "date": "2026-12-19"}]})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        page.clock.pause_at(page.evaluate("Date.now()") + 50)
        for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]', "#skip", "#after [data-post]", '[data-note="1"]', '[data-step="3"]', '[data-step="8"]'):
            page.click(sel)
        page.focus("#postDial")
        page.keyboard.press("ArrowRight")
        page.click('[data-try="8"]')
        page.clock.run_for(800)
        assert page.inner_text("#postWork h2") == "手紙が読めました", name
        assert not errors, errors
        page.close()
        browser.close()
        print(f"PASS: {name}: the pace buttons fit at 320 and 390 in both languages; Read on after an arrow key; numbers kept with their units at 320")


def engines_round3(pw, shots=None):
    """Round 3 in Firefox and WebKit, once in Japanese (320, the summary setting on) and once in English (390, the full
    text; WebKit by touch): the cover, the summary box at the start of the case files, practice 1 waiting for Play at
    letter 8 (framed, with its line), the finale's fold page (going down first), letter 84 waiting with POINT's IN,
    letter 307 (flipping offered only across, six marked words) and the record at dawn. No page errors, no console
    errors and nothing wider than the screen at any of these. `shots` names a folder for screenshots."""
    store = lambda page, v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    saved = lambda page: page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'))")
    at = lambda page: int(page.inner_text("#counter").split(" /")[0])
    for name in ("firefox", "webkit"):
        try:
            browser = getattr(pw, name).launch()
        except Exception as exc:
            print(f"SKIP: {name} is not installed ({str(exc).splitlines()[0][:80]})")
            continue
        try:
            for lang, width, height, brief in (("ja", 320, 640, True), ("en", 390, 844, False)):
                ja = lang == "ja"
                page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce",
                                        has_touch=name == "webkit" and not ja)
                page.set_default_timeout(10000)
                errors = []
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
                page.clock.install()
                where = []

                def look(label):
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (name, lang, label)
                    where.append(label)
                    if shots:
                        page.screenshot(path=f"{shots}/{name}_{lang}{width}_{len(where):02d}_{label}.png")

                page.goto(URL)
                look("cover")
                if not ja:
                    page.click("#lang")
                page.click("#quiet")
                page.click("#beginCase")
                page.wait_for_selector("#caseEnter")
                page.click("#startBrief")
                assert page.is_checked("#startBrief") and saved(page)["brief"] is True
                if not brief:
                    page.click("#startBrief")
                    assert saved(page)["brief"] is False
                assert ("KILL（殺す）" if ja else "KILL") in page.inner_text("#startBriefNote")
                look("case_start")
                # Practice 1: the reading waits at letter 8 with Play framed and the line over it.
                store(page, {**PRACTICE_READY, "lang": lang, "brief": brief})
                page.reload()
                page.click("#quiet")
                page.wait_for_selector("#graph .bar")
                for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]'):
                    page.click(sel)
                play = lambda target: next((True for _ in range(800) if wait_for(target)), False)

                def wait_for(target):
                    # Play whenever the reading stops short of the target (a narrow screen also stops at long notes).
                    if page.inner_text("#pause").strip() == ("再生" if ja else "Play"):
                        if at(page) >= target:
                            return True
                        page.click("#pause")
                    page.clock.run_for(100)
                    return False
                assert play(8)
                assert at(page) == 8 and "awaiting" in page.get_attribute("#pause", "class") and page.is_visible("#playCue")
                assert page.inner_text("#playCue").endswith("「再生」を押すと続きます" if ja else "Press Play to read on")
                look("practice1_wait8")
                # The finale: going down first, then the way back up; 84 waits on POINT's IN; 307 by hand.
                store(page, {**FINALE_READY, "lang": lang, "brief": brief})
                page.reload()
                page.click("#quiet")
                page.wait_for_selector("#graph .bar")
                for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]'):
                    page.click(sel)
                page.wait_for_selector("#foldTitle")
                assert page.is_hidden('[data-fold="9"]')
                page.click('[data-fold="10"]')
                assert page.is_visible('[data-fold="9"]')
                look("fold")
                page.click('[data-fold="9"]')
                page.click("#readNine")
                page.select_option("#jump", "17")
                assert play(84)
                assert at(page) == 84 and "awaiting" in page.get_attribute("#pause", "class") and page.is_visible("#playCue")
                assert ("POINT の IN でした" if ja else "the IN in POINT") in page.inner_text("#proof")
                if brief:
                    assert page.is_visible("#translated") and "POINT" in page.inner_text("#translated")
                look("finale_wait84")
                page.select_option("#jump", "307")
                assert page.is_hidden("#fixBack")
                page.click('[data-way="across"]')
                page.click("#fixBack")
                assert page.locator("#proof .fixPair > div:nth-child(2) mark").all_text_contents() == ["LIFE", "BE", "AN", "ONE", "IN", "PARADICE"]
                assert "DEATH" not in page.inner_text("#proof")
                look("finale_307")
                page.click("#skip")
                if brief:
                    assert page.is_hidden("#translated") and len(page.locator("#briefTally .tallyItem").all_text_contents()) == 3
                page.click("#nextLetter")
                page.wait_for_selector("#recapTitle")
                # Practice 1, Practice 4, Z408, Z13 and Z32, Z340 (no other letters were opened).
                assert page.locator(".pathCard").count() == 5
                look("record")
                assert not errors, (name, lang, errors)
                page.close()
        finally:
            browser.close()
        print(f"PASS: {name}: cover, the summary box at the start of the case files, practice 1 waiting at 8, the fold page, 84, 307 and the record, in Japanese (320, summary) and English (390), without errors or overflow")


def ramp_p4_paths(browser):
    """Round 4, design 5.7 ramp_p4_paths (T4a; design 3.3, H7, H23, E1, E9, E22, R4-1): the four ways into Practice 4,
    the telegram. Its note never
    names the method nor says the symbols were moved; one guess before it opens (will it read across with the key?),
    answered with row 1 in letters. A player who has met homophonic substitution (Practice 3, or Z408's guess) gets the
    letters at once, no ? tiles, and the key window lists all 50 (from Practice 3: the key the player built); one who has
    not gets the ? tiles, the guess on the second P, and a key window sealed until the ? are opened. The solved letter's
    note, its figure and the line above Next follow the same paths."""
    def open_p4(state, lang="ja"):
        page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                      {**PRACTICE_READY, "telegramOpened": False, "lang": lang, **state})
        page.reload()
        page.click("#quiet")
        page.click('[data-doc="5"]')
        page.wait_for_selector("#senderMemo")
        return page, errors
    day = lambda *ids: [{"id": n, "date": "2026-12-20"} for n in ids]
    key_window = lambda page: (page.click("#inspect"), [page.inner_text("#boxBody"), page.locator("#boxBody .keys > span").count(),
                                                        page.locator("#boxBody p.sr").all_text_contents()], page.click("#close"))[1]
    # Not met (Practice 1 only): no method named, a key the desk prepared, the guess, then the ? tiles and the sealed key.
    page, errors = open_p4({"done": day(4)})
    memo = page.inner_text("#senderMemo")
    assert "英字を記号に置き換えました。" in memo and "同音換字" not in memo and "順番" not in memo and "違う記号" not in memo, memo
    assert "この電信の対応表は、机が用意してくれたよ。作り方は、練習2と練習3で体験できるんだ。" in memo
    assert page.inner_text("#teachTitle") == "横に読めると思う？" and not page.locator("#lesson .methodExample").count()
    assert "対応表で英字にすると、この電信は横に読めると思う？" in page.inner_text("#acrossAsk") and page.inner_text("#acrossAsk .guessCall") == "予想しよう"
    assert not page.locator(".acrossStrip").count() and page.inner_text("#acrossNote") == ""
    page.click('[data-across="yes"]')
    assert page.inner_text("#acrossNote") == "予想とは違って、1行目を英字にするとPEABNCFL…となり、英語になりません。記号の順番も、入れ替えてあるようです。"
    assert page.get_attribute(".acrossStrip", "aria-label") == "1行目の最初の8個の記号 → PEABNCFL" and page.locator(".acrossStrip b").all_inner_texts() == list("PEABNCFL")
    assert page.get_attribute('[data-across="yes"]', "aria-pressed") == "true" and page.evaluate("document.activeElement.id") == "teach"
    page.click('[data-across="no"]')
    assert page.inner_text("#acrossNote").startswith("予想どおり、1行目を英字にすると") and page.locator(".acrossStrip").count() == 1
    page.click("#teach")
    page.wait_for_selector("#graph .bar")
    premise = page.inner_text("#premise")
    # E22: the question only, once the guess was answered; the shape note for a player without Practices 2 and 3.
    assert "読む順番は？" in premise and "PEABNCFL" not in premise and "形と読みは関係ありません" in premise
    text, n, how = key_window(page)
    assert "この電信の対応表は、試し読みの「？」を押すと、開けた記号の分だけここに出ます。" in text and n == 0 and not how, text
    assert "Eを表します" not in text
    page.click('[data-p="17"]')
    page.click('[data-decode="0"]')
    text, n, how = key_window(page)
    assert n == 1 and how == ["記号は、書き写しに使う英字や数字で読みます（画面の形と違うこともあります）。"], (n, how)
    page.click('[data-twin="same"]')
    page.click('[data-decode="3"]')
    note = page.inner_text("#decodeNote")
    assert "予想どおり、" in note and "これが同音換字です" in note
    assert page.locator("#decodeNote .unbroken").filter(has_text="同音換字").count() == 1
    page.click("#decodePair")
    text, n, how = key_window(page)
    assert n == 50 and text.startswith("この電信の対応表です。たとえば、") and how, text
    for sel in ('[data-p="13"]', '[data-choice="17"]', "#skip"):
        page.click(sel)
    done = page.inner_text("#conclusion")
    assert "同音換字は、記号を数えてもEが見つからないようにする工夫です。" in done and page.locator("#conclusion .methodExample h3").all_text_contents() == ["同音換字", "転置"]
    # H23: the next step, not the building of a key the player has not met.
    assert page.locator("#after .afterNote").all_inner_texts() == ["事件編の1通目では、対応表のない暗号に、文に出てきそうな語を当てはめて読みます。"]
    assert not errors, errors
    page.close()
    # Practice 3 solved: the same key, its own words; the letters at once; the key built there; the solved note names both.
    for lang in ("ja", "en"):
        page, errors = open_p4({"done": day(4, 1, 2), "stage": 2}, lang)
        ja = lang == "ja"
        memo = page.inner_text("#senderMemo")
        assert (("前の手紙と同じ対応表で、英字を記号に置き換えました。" in memo and "練習3の『灯台の夜』と同じ対応表だね。" in memo) if ja else
                ("using the same key as my last letter." in memo and "It’s the same key as in Practice 3, “Night at the lighthouse.”" in memo)), memo
        assert ("練習3の対応表で英字にすると、この電信も横に読めると思う？" if ja else "With the key from Practice 3, do you think this telegram will read across?") in page.inner_text("#acrossAsk")
        page.click("#teach")
        page.wait_for_selector("#graph .bar")
        # Without an answer, the graph page says what the guess would have shown (E22); no shape note after Practices 2 and 3.
        premise = page.inner_text("#premise")
        assert "PEABNCFL" in premise and ("形と読みは関係ありません" if ja else "shape tells you nothing") not in premise, premise
        page.click('[data-p="17"]')
        assert not page.locator("[data-decode]").count() and page.locator("#reading .signalRow b").all_inner_texts() == list("PEOPLEON")
        text, n, how = key_window(page)
        assert n == 50 and text.startswith("練習3で作った対応表です。" if ja else "The key you built in Practice 3."), text
        assert how == (["記号は、書き写しに使う英字や数字で読みます（画面の形と違うこともあります）。"] if ja else
                       ["Symbols are read by the letters and numbers used to copy them out (these may differ from the shapes on screen)."])
        for sel in ('[data-p="13"]', '[data-choice="17"]', "#skip"):
            page.click(sel)
        done = page.inner_text("#conclusion")
        assert ("練習3の同音換字に、練習1の転置を重ねた暗号です。対応表があっても、順番を戻すまでは読めませんでした。" if ja else
                "This telegram adds Practice 1’s transposition on top of Practice 3’s homophonic substitution.") in done, done
        after = page.inner_text("#after .afterNote")
        assert after == ("事件編の1通目でも、練習3と同じように、語を当てはめて読みます。" if ja else "In the first case letter, too, you’ll place words to read it, as in Practice 3."), after
        assert not errors, errors
        page.close()
    # Z408's guess done (caseProgress 2), Practice 3 not: letters at once, the desk's key, the note of the two E symbols.
    page, errors = open_p4({"done": day(4), "caseProgress": 2, "stamps": 1})
    assert "机が用意してくれた" in page.inner_text(".memoGuide")
    page.click("#teach")
    page.click('[data-p="17"]')
    assert not page.locator("[data-decode]").count()
    text, n, how = key_window(page)
    assert n == 50 and text.startswith("この電信の対応表です。たとえば、") and how
    for sel in ('[data-p="13"]', '[data-choice="17"]', "#skip"):
        page.click(sel)
    assert "上半分をぬった丸の記号" in page.inner_text("#conclusion") and not page.locator("#after .afterNote").count()
    assert not errors, errors
    page.close()
    # Past the case files with Practice 3 done (E9): what the finale's solvers had to do, then the line on Practices 2
    # and 3.
    page, errors = open_p4({"done": day(4, 2), "caseProgress": 8, "stamps": 15})
    page.click("#teach")
    for sel in ('[data-p="17"]', '[data-p="13"]', '[data-choice="17"]', "#skip"):
        page.click(sel)
    notes = page.locator("#after .afterNote").all_inner_texts()
    assert notes == ["対応表がないときは、並べ方の候補ごとに、練習3のように対応表を作ることになります。最終章の本物の暗号を解いたチームは、それをプログラムでくり返しました。",
                     "練習2・3（記号を英字に戻す練習）は、封筒からいつでも開けます。"], notes
    assert page.inner_text("#nextLetter").strip() == "最終章へ　Z340をもう一度開く"
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth") and not errors, errors
    page.close()
    print("PASS: Practice 4 by four paths: no method in the note, the guess on reading across, the ? and a sealed key only before homophonic substitution is met, the key from Practice 3, three solved notes, the line after it")


def replay_round4(browser):
    """Round 4, T4a, the replay (H1, H2, H12, H16, H18, H20, H28 (a), V3-20). The first replay waits at letter 0 for Play
    and points to Slow beside Play; Slow is the setting of Settings, about twice the pause; a later replay starts by
    itself. Leaving the tab or turning Motion off stops the reading with Play framed. Practice 4 at 18: a press on a
    dotted pair's symbol counts it (also from the magnifier), the heading asks only there. Practice 1: letter 81 answers
    the TH guess with its tag and reason; the lessons' notes (keyboard way, chance pairs, why the first goes, the bars).
    A narrow screen can enlarge the paper of symbols."""
    def fresh(width, height, state, touch=False, motion="reduce", clock=False):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion=motion, has_touch=touch)
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        if clock:
            page.clock.install()
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**PRACTICE_READY, **state})
        page.reload()
        page.click("#quiet")
        return page, errors
    at = lambda page: int(page.inner_text("#counter").split(" /")[0])
    saved = lambda page: page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'))")
    # H1: Practice 1 waits at 0 (motion on), its note points to Slow, Slow is one setting with Settings.
    page, errors = fresh(1280, 900, {}, motion="no-preference", clock=True)
    page.clock.run_for(2000)
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]'):
        page.click(sel)
    page.clock.run_for(20000)
    assert at(page) == 0 and "awaiting" in page.get_attribute("#pause", "class") and page.inner_text("#playCue").endswith("「再生」を押すと始まります")
    assert page.inner_text("#proof").endswith("速いと感じたら、「ゆっくり」を押してから始めよう。")
    assert [b.strip() for b in page.locator(".transport button").all_inner_texts()] == ["再生", "1文字", "最後へ", "ゆっくり"]
    assert page.get_attribute("#slow", "aria-pressed") == "false"
    page.click("#slow")
    assert page.get_attribute("#slow", "aria-pressed") == "true" and saved(page)["slow"] is True and "ゆっくり" not in page.inner_text("#proof")
    page.click("#settings")
    assert page.get_attribute('#box [data-pace="slow"]', "aria-pressed") == "true"
    page.click('#box [data-pace="normal"]')
    page.click("#close")
    assert page.get_attribute("#slow", "aria-pressed") == "false" and "「ゆっくり」を押して" in page.inner_text("#proof")
    page.click("#slow")
    page.click("#pause")
    seen = []

    def sample():
        # The time and the letter in one reading (A1): the installed clock also runs on its own, so a second look at the
        # counter could already show the next letter, and 30 was then missed now and then (KeyError 30, before A1 too).
        seen.append(tuple(page.evaluate("[Date.now(), parseInt(document.getElementById('counter').textContent)]")))
        return seen[-1][1]
    for _ in range(3000):
        page.clock.run_for(50)
        if sample() >= 8:
            break
    page.click("#pause")
    for _ in range(3000):
        page.clock.run_for(50)
        if sample() >= 30:
            break
    firsts = {}
    for t_, n in seen:
        firsts.setdefault(n, t_)
    mean = (firsts[30] - firsts[20]) / 10
    assert 330 <= mean <= 460, mean
    # H2: leaving the tab stops the reading, and Play waits framed with its line.
    page.evaluate("Object.defineProperty(document, 'hidden', {configurable: true, get: () => true}); document.dispatchEvent(new Event('visibilitychange'))")
    page.evaluate("Object.defineProperty(document, 'hidden', {configurable: true, get: () => false}); document.dispatchEvent(new Event('visibilitychange'))")
    stopped = at(page)
    page.clock.run_for(5000)
    assert at(page) == stopped and "awaiting" in page.get_attribute("#pause", "class") and page.inner_text("#playCue").endswith("「再生」を押すと続きます")
    page.click("#pause")
    page.clock.run_for(800)
    assert at(page) > stopped
    # H2: Motion off at the top stops it the same way.
    page.click("#motion")
    stopped = at(page)
    page.clock.run_for(5000)
    assert at(page) == stopped and "awaiting" in page.get_attribute("#pause", "class") and page.is_visible("#playCue")
    page.click("#motion")
    # H12, K22: letter 81 answers the TH guess (no guess made here: no tag, the reason all the same).
    page.select_option("#jump", "81")
    proof = page.inner_text("#proof")
    assert "間隔14では7組そろっていました。もとの英文で隣どうしだった2文字の多くが、この紙では14マス離れて並んでいたからです。" in proof
    assert not page.locator("#proof .guessCall").count()
    assert not errors, errors
    page.close()
    # A later replay (Practice 4 after Practice 1) starts by itself, with no pointer to Slow.
    page, errors = fresh(1280, 900, {"stage": 5, "done": [{"id": 4, "date": "2026-12-20"}]}, motion="no-preference", clock=True)
    page.clock.run_for(2000)
    for sel in ('[data-p="17"]', "#decodePair", '[data-p="13"]', '[data-choice="17"]'):
        page.click(sel)
    assert "ゆっくり" not in page.inner_text("#proof")
    page.clock.run_for(3000)
    assert at(page) >= 1
    # H20 at 18: the heading asks only there; a press on a dotted pair's symbol counts it, once.
    page.select_option("#jump", "18")
    assert page.inner_text("#beat") == "赤い点線の2組を探そう" and page.inner_text("#huntTally") == "点線の組　見つけた数 0 / 2"
    page.click('.cell[data-index="22"]')
    assert page.inner_text("#huntTally") == "点線の組　見つけた数 1 / 2" and page.inner_text("#announce") == "点線の組　見つけた数 1 / 2"
    page.click('.cell[data-index="5"]')
    assert page.inner_text("#huntTally") == "点線の組　見つけた数 1 / 2" and page.inner_text("#announce").startswith("この組は、もう見つけました。")
    assert page.locator(".traces path.future.found").count() == 1 and page.locator(".cell.hunted").count() == 2
    # The magnifier reaches the other pair (keyboard): move to cell 170, press it.
    page.click('.cell[data-index="168"]')
    page.click('#lens button[data-i="169"]')
    assert page.inner_text("#huntTally") == "点線の組　見つけた数 2 / 2" and page.locator(".traces path.future.found").count() == 2
    # Not required: Play reads on, and past 18 the heading no longer asks.
    page.click("#pause")
    page.clock.run_for(1500)
    assert at(page) > 18 and page.inner_text("#beat") == "点線の2組も、あとで CE に"
    page.select_option("#jump", "38")
    assert "赤い線の3組（ONCE の組と、点線の2組）に入りません" in page.inner_text("#proof")
    assert not errors, errors
    page.close()
    # H16, V3-20, H12 in Practice 1's lessons, with a mouse (1280) and in English.
    page, errors = fresh(1280, 900, {"taught": False})
    page.wait_for_selector("#senderMemo")
    memo = page.inner_text("#lesson")
    assert "英語ではこうした組が何度も出るので" not in memo and "THEのTHやHE" in memo and page.inner_text("#bypass") == "手順を飛ばしてグラフへ進む"
    page.click("#teach")
    assert page.inner_text("#prompt").endswith("キーボードでは「虫眼鏡」で1マスずつ動かして選べます。")
    # R: the third sentence does not repeat the second's words (こうした組).
    assert "並べ替えでたまたま隣に来た組です。こうした組の数を、あとで目安に使います。" in page.inner_text("#lesson")
    page.click("#inspect")
    box = page.inner_text("#boxBody")
    # A1 (the owner, 12/21): the same two sentences as lesson 4, not the total that never differs.
    assert "ここでは、同じ組がくり返した回数だけを数えることにします。このとき、組ごとに出た回数から最初の1回を引いた数が、くり返しの回数になります。" in box, box
    assert "どう並べ替えても" not in box and "90回" not in box, box
    page.click("#close")
    for i in (0, 40, 39, 2):
        page.click(f'.cell[data-index="{i}"]')
    page.click("#teach")
    for a, b in ((0, 1), (1, 2)):
        page.locator("#eePad button").nth(a).click()
        page.locator("#eePad button").nth(b).click()
    # A1 (the owner, 12/21): the two sentences before it say enough.
    assert page.inner_text("#lesson .eeTotal") == "数えるのは、同じ組がもう一度出た回数（くり返し）です。3組のうち1組目は初めて出ただけなので、2組目から数えて2回です。"
    page.click("#teach")
    page.click("#lang")
    assert page.inner_text("#prompt") == "TH in row 2 is the example. Find another TH and select its T or H. With a keyboard, open Magnify to move one cell at a time and select one."
    page.click("#lang")
    second_th = page.evaluate("[...PAPERS[4].sheet.matchAll(/TH/g)].map(m => m.index)[1]")
    page.click(f'.cell[data-index="{second_th}"]')
    page.click('[data-guess="more"]')
    page.click("#teach")
    page.click('[data-pairs="near"]')
    assert page.inner_text("#pairNote").startswith("手順1で見たとおり、") and page.evaluate("document.activeElement.dataset.pairs") == "near"
    page.click("#teach")
    assert page.inner_text("#lesson .barGuide") == "棒にふれると、紙面に丸が付きます。上で選んだ組の最初の文字が、間隔1と間隔2でそれぞれどの文字と組になるか、比べよう。"
    page.click("#teach")
    page.click("#teach")
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]'):
        page.click(sel)
    page.select_option("#jump", "81")
    assert page.inner_text("#proof .guessAnswer .guessCall") == "予想しよう" and page.inner_text("#proof .guessAnswer").endswith("14マス離れて並んでいたからです。")
    assert "予想どおり、並べ替えた紙では2組だった TH が" in page.inner_text("#proof .guessAnswer")
    assert not errors, errors
    page.close()
    # H16: a touch screen is not told about the keyboard. H18: a narrow screen can enlarge the paper of symbols.
    page, errors = fresh(375, 667, {"taught": False}, touch=True)
    page.wait_for_selector("#senderMemo")
    page.click("#teach")
    assert "キーボード" not in page.inner_text("#prompt")
    page.close()
    page, errors = fresh(320, 640, {"stage": 5, "done": [{"id": 4, "date": "2026-12-20"}]}, touch=True)
    page.wait_for_selector("#graph .bar")
    assert page.is_visible("#paperZoom") and page.get_attribute("#paperZoom", "aria-pressed") == "false"
    width = lambda: page.evaluate("document.querySelector('#gridBox svg').getBoundingClientRect().width")
    narrow = width()
    page.click("#paperZoom")
    assert page.get_attribute("#paperZoom", "aria-pressed") == "true" and width() > narrow * 1.3
    assert page.evaluate("(() => { const b = document.getElementById('gridBox'); return b.scrollWidth > b.clientWidth })()")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator('.cell[data-index="20"]').scroll_into_view_if_needed()
    page.click('.cell[data-index="20"]')
    assert page.is_visible("#lens") and "21番" in page.inner_text("#lens")
    page.click("#lang")
    assert page.get_attribute("#paperZoom", "aria-pressed") == "true" and page.inner_text("#paperZoom") == "Enlarge"
    page.set_viewport_size({"width": 1280, "height": 900})
    assert page.is_hidden("#paperZoom") and page.evaluate("getComputedStyle(document.getElementById('gridBox')).overflowX") != "auto"
    assert not errors, errors
    page.close()
    print("PASS: round 4 replay: Practice 1 waits at 0 with Slow beside Play (one setting, twice the pause), a later replay starts by itself, the tab and Motion stop it framed, the dotted pairs counted at 18, 38's three pairs, 81's answer with its tag and reason, the lessons' notes, the keyboard line, the enlarged paper")


def post_and_dials_round4(browser):
    """Round 4, T4a: the other letters name only the practices solved (H11, 4.5) and their sums; the heading names the two
    places (K20). − and + step from the gap on the dial (rB-R2), and assistive changes start the rest again (V4-6), on
    the other letters and on the desk."""
    def fresh(state):
        page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.clock.install()
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**PRACTICE_READY, **state})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        page.clock.pause_at(page.evaluate("Date.now()") + 50)
        return page, errors
    day = lambda *ids: [{"id": n, "date": "2026-12-20"} for n in ids]
    for done, stage, gap, name, plus in (((4,), 4, 14, "練習1の", "＋1になる"), ((5,), 5, 17, "練習4の", "＋2になる"), ((4, 5), 4, 14, "練習1・4の", "＋1や＋2になる")):
        page, errors = fresh({"done": day(*done), "stage": stage, "posts": [1]})
        for sel in (f'[data-p="{gap}"]', "#commit", "#skip", "#after [data-post]"):
            page.click(sel)
        page.wait_for_selector(".postLead")
        assert name + "「下の端の次は上の端」とは、端のつなぎ方が違います。" in page.inner_text(".postLead"), (done, page.inner_text(".postLead"))
        assert page.inner_text("#postWork h2") == "同じ間隔で、書き出しと文の途中を読もう"
        page.click('[data-note="1"]')
        assert "間隔は、1行のマス数" + plus + "とは限りません。" in page.inner_text("#postWork"), done
        assert not errors, errors
        page.close()
    page, errors = fresh({"done": day(4), "posts": [], "lang": "en"})
    for sel in ('[data-p="14"]', "#commit", "#skip", "#after [data-post]"):
        page.click(sel)
    assert "Its ends join differently from Practice 1, where the bottom edge leads back to the top." in page.inner_text(".postLead")
    assert page.inner_text("#postWork h2") == "Read the opening and the middle at the same gap"
    # rB-R2: the arrow keys move the dial ahead of the last choice; + then steps from the gap shown.
    page.click('[data-step="8"]')
    page.focus("#postDial")
    page.keyboard.press("ArrowRight")
    page.keyboard.press("ArrowRight")
    page.click("#postMore")
    assert page.input_value("#postDial") == "11" and page.locator("#postChoices small").all_text_contents()[-1].startswith("Gap 11")
    # V4-6: changes from assistive technology, one after another, start the rest again: only the last is chosen.
    dial = """v => { const r = document.getElementById('postDial'); r.value = String(v);
        r.dispatchEvent(new Event('input', {bubbles: true})); r.dispatchEvent(new Event('change', {bubbles: true})) }"""
    for v in (12, 13, 14):
        page.evaluate(dial, v)
        page.clock.run_for(400)
    page.clock.run_for(700)
    assert [s.split(" ·")[0] for s in page.locator("#postChoices small").all_text_contents()] == ["Gap 11", "Gap 14"]
    page.close()
    # The desk's slider: the same (V4-6).
    page, errors = fresh({})
    rng = """v => { const r = document.getElementById('range'); r.value = String(v);
        r.dispatchEvent(new Event('input', {bubbles: true})); r.dispatchEvent(new Event('change', {bubbles: true})) }"""
    for v in (9, 10, 11, 12, 13):
        page.evaluate(rng, v)
        page.clock.run_for(250)
    page.clock.run_for(700)
    trials = page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1')).trials['4']")
    assert trials == [13], trials
    assert not errors, errors
    page.close()
    print("PASS: round 4 other letters: the practices solved and their sums only, the two places named; − and + from the gap shown; assistive changes start the rest again, there and on the desk")


def engines_round4(pw):
    """Round 4, T4a in Firefox and WebKit: − and + keep their place on screen (H3, WebKit has no scroll anchoring); the
    line over Play stays on one line beside a three-digit counter at 320 (H2); the transport's four buttons keep one
    line; the enlarged paper scrolls inside its box; nothing runs off the side."""
    for name in ("webkit", "firefox"):
        browser = getattr(pw, name).launch()
        touch = name == "webkit"
        for state in ({}, {**FINALE_READY}, {"done": [{"id": 4, "date": "2026-12-20"}]}):
            page = browser.new_page(locale="ja-JP", viewport={"width": 375, "height": 667}, reduced_motion="reduce", has_touch=touch)
            page.set_default_timeout(8000)
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.goto(URL)
            page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**PRACTICE_READY, **state})
            page.reload()
            page.click("#quiet")
            page.wait_for_selector("#graph .bar")
            if state.get("done") and not state.get("caseProgress"):
                page.click("#hunt")
            page.locator("#more").scroll_into_view_if_needed()
            # H3: + three times, then − three times. Each keeps its place on screen, and once a bar is chosen (from the
            # second press) the goal line above keeps its height (table.css #goal min-height).
            goal = []
            for button in ("more",) * 3 + ("less",) * 3:
                before = page.evaluate(f"document.getElementById('{button}').getBoundingClientRect().top")
                box = page.locator("#" + button).bounding_box()
                if touch:
                    page.touchscreen.tap(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
                else:
                    page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
                after = page.evaluate(f"document.getElementById('{button}').getBoundingClientRect().top")
                assert abs(after - before) <= 2, (name, state.get("stage"), button, before, after)
                goal.append(round(page.evaluate("document.getElementById('goal').getBoundingClientRect().height")))
            assert len(set(goal[1:])) == 1 and goal[-1] > 0, (name, state.get("stage"), goal)
            assert not errors, errors
            page.close()
        for lang in ("ja", "en"):
            page = browser.new_page(locale="ja-JP", viewport={"width": 320, "height": 640}, reduced_motion="reduce", has_touch=touch)
            page.goto(URL)
            page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**FINALE_READY, "lang": lang})
            page.reload()
            page.click("#quiet")
            for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
                page.click(sel)
            for stop in ("17", "249"):
                page.select_option("#jump", stop)
                heights = page.evaluate("['playCue', 'counter'].map(id => document.getElementById(id).getBoundingClientRect().height)")
                assert all(h < 24 for h in heights), (name, lang, stop, heights)
                assert page.evaluate("getComputedStyle(document.getElementById('playCue')).fontSize") == "14px"
                assert max(page.evaluate("[...document.querySelectorAll('.transport button')].map(b => b.getBoundingClientRect().height)")) <= 44.5
            page.click("#paperZoom")
            assert page.evaluate("(() => { const b = document.getElementById('gridBox'); return b.scrollWidth > b.clientWidth && document.documentElement.scrollWidth <= innerWidth })()"), (name, lang)
            page.close()
        browser.close()
    print("PASS: round 4 in Firefox and WebKit: − and + stay put, the line over Play on one line at 320, four transport buttons on one line, the enlarged paper scrolls in its box")


def finale_round4(browser):
    """Round 4, T4b, the finale (Chromium). The opening asks first whether Z408's way, reading across, will give English
    (H28 (b)): IRONCAOOI and what an unchanged order would give are its answer, with row 1 beside its symbols, after a
    choice only; the key's origin names no program (H9) and, after Practice 4, says the solvers had no key at first
    (E10); the shape note only for a player who has seen none (4.2). The fold page: where 19 came from, the step right
    in words (H10), the practices solved named (4.2), the solvers' blocks once the way back up is offered (H27). From
    there the reading starts again at letter 0 and says so (H5). Letter 17 counts the dotted pair pressed (H20); FAN's
    note names BRINGO and stays to letter 91 (H21); TRYING at 10 rows is said to be out of place (H6); 301 says why
    every nine letters, 306 names this desk's place only (H21); at 249 a narrow screen goes up to the ringed cell
    (H18, rA-R1); 307 marks the backward words whole and its button names no way (H27); the last letter stays a moment
    before dawn (H4); the window at dawn is named as its button (rA-R10)."""
    store = lambda page, v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    at = lambda page: int(page.inner_text("#counter").split(" /")[0])
    fits = lambda page: page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    day = lambda *ids: [{"id": n, "date": "2026-12-20"} for n in ids]

    def fresh(width, height, state=None, lang="ja", touch=False, motion="reduce", clock=False):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion=motion, has_touch=touch)
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        if clock:
            page.clock.install()
        page.goto(URL)
        store(page, {**(state or FINALE_READY), "lang": lang})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        return page, errors

    def to_fold(page):
        for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]'):
            page.click(sel)
        page.wait_for_selector("#foldTitle")

    def read(page):
        to_fold(page)
        for sel in ('[data-fold="10"]', '[data-fold="9"]', "#readNine"):
            page.click(sel)

    # H28 (b), H9, E10: the opening after Practices 1 and 4 (FINALE_READY, done 4 and 5).
    page, errors = fresh(1280, 900)
    premise = page.inner_text("#premise")
    assert "IRONCAOOI" not in premise and "英語の文になっているでしょうか" not in premise, premise
    # Nor under the graph: the trial reading at gap 1 (reading across) waits for the answer or a bar.
    assert "IRONCAOOI" not in page.inner_text("#experiment") and "棒を選んで試し読み" in page.inner_text("#reading")
    assert page.inner_text("#rowAsk .guessCall") == "予想しよう" and "Z408と同じく、横に読むと英語になると思う？" in page.inner_text("#rowAsk")
    assert page.locator("[data-row]").all_inner_texts() == ["なると思う", "ならないと思う"]
    assert page.get_attribute("#rowNote", "role") == "status" and page.inner_text("#rowNote") == "" and not page.locator("#premise .acrossStrip").count()
    # R: the solvers' candidate orders (the question's answer, the order was changed) wait for the answer.
    key = page.inner_text("#premise .keyRole")
    assert "65万通り以上" not in key and "練習4と違って" not in key and not page.locator("#premise .clueShape").count(), key
    page.click('[data-row="yes"]')
    key = page.inner_text("#premise .keyRole")
    assert "AZdecrypt" not in key and "記号と英字の対応を割り出すコンピューターのプログラムで、英語になる対応表を探しました。" in key, key
    assert "練習4と違って、解読チームには、はじめは対応表がありませんでした。" in key
    reply = page.inner_text("#rowNote")
    assert reply.startswith("予想とは違って、解読チームから借りた対応表で英字に戻して横に読むと、IRONCAOOI…となり、英語の文になりません。"), reply
    # V1-9: the old assumption follows the answer (it used to open the chapter, before the question).
    assert "Z408のように順番がそのままなら、横に読めば英語になるはずです。長いあいだ、多くの人は、Z340もZ408と同じく、順番の入れ替えはないと考えていました。" in reply, reply
    assert reply.endswith("順番の入れ替えはないと考えていました。"), reply
    assert page.get_attribute("#premise .acrossStrip", "aria-label") == "1行目の最初の9個の記号 → IRONCAOOI"
    assert page.locator("#premise .acrossStrip b").all_inner_texts() == list("IRONCAOOI")
    assert page.evaluate("document.activeElement.dataset.row") == "yes" and "左上から試し読み IRONCAOOI" in page.inner_text("#reading")
    page.click('[data-row="no"]')
    assert page.inner_text("#rowNote").startswith("予想どおり、") and page.locator("#premise .acrossStrip").count() == 1
    assert page.get_attribute('[data-row="no"]', "aria-pressed") == "true" and page.get_attribute('[data-row="yes"]', "aria-pressed") == "false"
    page.click("#lang")
    assert page.inner_text("#rowNote").startswith("Just as you guessed, with the key borrowed from the solvers, the rows read IRONCAOOI…, which isn’t an English sentence.")
    assert page.inner_text("#rowNote").endswith("If the order were unchanged, as in Z408, reading across would give English. For a long time, many people assumed that Z340, like Z408, had not been rearranged.")
    assert "Unlike in Practice 4, the solvers had no key to start with." in page.inner_text("#premise .keyRole")
    assert "AZdecrypt" not in page.inner_text("#premise .keyRole")
    page.click("#lang")
    # The question is not required: the bars read as before.
    page.click('[data-p="19"]')
    assert "IHOPEYOUA" in page.inner_text("#reading") and fits(page)
    assert not errors, errors
    page.close()
    # E10 only after Practice 4; the shape note only for a player who has done none of Practices 2, 3 and 4.
    for done, e10, shape in (((4,), False, True), ((4, 1), False, False), ((2,), False, False), ((5,), True, False)):
        page, errors = fresh(1280, 900, {**FINALE_READY, "done": day(*done)})
        page.click('[data-row="no"]')
        assert ("練習4と違って" in page.inner_text("#premise .keyRole")) == e10, done
        assert (page.locator("#premise .clueShape").count() == 1) == shape, done
        assert not errors, errors
        page.close()

    # H10, 4.2, H27: the fold page, by the practices solved.
    for done, line, button in (((4, 5), "練習1・4では、紙の下の端まで下りてから上に戻りました。", "Go down, as in Practices 1 and 4"),
                               ((4,), "練習1では、紙の下の端まで下りてから上に戻りました。", "Go down, as in Practice 1"),
                               ((5,), "練習4では、紙の下の端まで下りてから上に戻りました。", "Go down, as in Practice 4"),
                               ((), "練習1・4の手紙は、紙の下の端まで下りてから上に戻る読み方でした。", "Go down to the bottom edge")):
        page, errors = fresh(1280, 900, {**FINALE_READY, "done": day(*done)})
        to_fold(page)
        fold = page.inner_text("#fold")
        assert line in fold and "練習1・2" not in fold, (done, fold)
        assert "19は、グラフの山で見つけた数です。この紙は横17マスなので、19＝17＋2。今度は下へ1行、右へ2列と分けて動かします。" in fold
        assert "決めたものではありません" not in fold and page.inner_text(".foldMap .foldWrap") == "17列の右は、同じ行の1列に戻ります。"
        assert page.is_hidden("#foldSource")
        page.click('[data-fold="10"]')
        # V1-2: the solvers' candidate that wrapped inside blocks waits until the way back up has been read too (D7).
        assert page.is_hidden("#foldSource")
        page.click('[data-fold="9"]')
        assert page.inner_text("#foldSource") == "解読チームが試した並べ方の候補にも、紙を上下のかたまりに分け、かたまりの中で上に戻って読むものが入っていました。"
        assert "区画" not in page.inner_text("#foldSource")
        page.click("#lang")
        assert page.inner_text('[data-fold="10"] b') == button and "Practice 1 and 2" not in page.inner_text("#fold"), done
        assert "You found 19 at the peak in the graph." in page.inner_text("#fold") and "not from the width of a row" not in page.inner_text("#fold")
        assert page.inner_text(".foldMap .foldWrap") == "Past column 17, the path comes back to column 1 of the same row."
        assert not errors, errors
        page.close()

    # H5: from the wrap page, letter 0 says the reading starts again from letter 1, and waits (motion on).
    page, errors = fresh(1280, 900, motion="no-preference", clock=True)
    page.clock.run_for(2000)
    read(page)
    page.clock.run_for(10000)
    assert at(page) == 0 and "awaiting" in page.get_attribute("#pause", "class") and page.inner_text("#playCue").endswith("「再生」を押すと始まります")
    assert page.inner_text("#proof").startswith("さっき読んだ I HOPE YOU ARE を、1文字目からたどり直します。間隔5では合計30回。間隔19では合計37回。"), page.inner_text("#proof")
    page.click("#lang")
    assert page.inner_text("#proof").startswith("The replay starts again from letter 1, retracing the I HOPE YOU ARE you just read.")
    page.click("#lang")
    # H20: letter 17 counts the dotted pair pressed (POINT's IN, cells 10 and 29), once.
    page.select_option("#jump", "17")
    assert page.inner_text("#huntTally") == "点線の組　見つけた数 0 / 1" and "紙面で、点線の組の記号を押してみよう。" in page.inner_text("#proof .holdNote")
    page.click('#gridBox .cell[data-index="28"]')
    assert page.inner_text("#huntTally") == "点線の組　見つけた数 1 / 1" and page.locator(".cell.hunted").count() == 2
    assert page.locator(".traces path.future.found").count() == 1
    # H21: FAN's note names BRINGO and stays to letter 91 (the summary's border too).
    for _ in range(9):
        page.click("#step")
    # V3-3: BRINGO is placed after FAN, so the note holds at every letter it is shown at (26–91; BRINGO is 71–76).
    assert at(page) == 26 and page.inner_text("#proof .spellAside") == "FAN は FUN（楽しみ）のつづりの誤りです。FAN のあとの BRINGO なども、書き手が書いたとおりに読みます。"
    page.click("#lang")
    assert page.inner_text("#proof .spellAside") == "FAN is a misspelling of FUN. BRINGO and the other misspellings after it are also kept as the writer wrote them."
    page.click("#lang")
    page.select_option("#jump", "84")
    for _ in range(7):
        page.click("#step")
    assert at(page) == 91 and page.locator("#proof .spellAside").count() == 1
    page.click("#step")
    assert at(page) == 92 and not page.locator("#proof .spellAside").count()
    # H6: TRYING at 10 rows.
    page.select_option("#jump", "1")
    page.click("#heightOpen")
    page.locator("#heightRange").fill("10")
    assert page.inner_text("#heightStatus") == "高さ10行では、10文字目から英語が崩れます。TRYING は英単語ですが、その前の AAN で英語が崩れているので、ここに入る語ではありません。"
    page.locator("#heightRange").fill("8")
    assert page.inner_text("#heightStatus") == "高さ8行では、9文字目から英語が崩れます。"
    # H21: 301 says why every nine letters; 306 says this desk's place only.
    page.select_option("#jump", "301")
    assert "斜めの道は1字ごとに1行ずつ下がり、18行目の次は10行目に戻ります。そのため、9文字ごとに10行目を通ります。" in page.inner_text("#proof")
    page.select_option("#jump", "306")
    assert page.inner_text("#beat") == "LIFE IS を読む位置" and "案" not in page.inner_text("#proof")
    assert "10行目の右端の6字は、対応表で読むと LIFE IS です。この机の読み順では、ここで読みます。" in page.inner_text("#proof")
    # H27: across, the six backward words are marked whole (ENO's N too); the button names no way; hint 2 does.
    page.select_option("#jump", "307")
    page.click('[data-way="across"]')
    assert page.locator("#fixLive mark").all_inner_texts() == ["EFIL", "EB", "NA", "ENO", "NI", "ECIDARAP"]
    assert page.inner_text("#fixBack") == "印の付いた語を読み直す"
    page.click("#fixHint")
    page.click("#fixHint")
    assert "「印の付いた語を読み直す」を押すと、印の付いた語を右から読めます。" in page.inner_text("#fixHintText")
    page.click("#fixBack")
    assert page.locator("#proof .fixPair").count() == 1
    # H4: the last letter stays in view a moment before dawn. Only the fake clock runs while it is timed.
    page.clock.pause_at(page.evaluate("Date.now()") + 50)
    page.click("#pause")
    for _ in range(600):
        page.clock.run_for(100)
        if at(page) >= 340:
            break
    dawn = lambda: page.evaluate("document.body.classList.contains('dawn')")
    assert at(page) == 340 and not dawn() and page.locator("#translated .character.shown").count() == 340
    page.clock.run_for(900)
    assert not dawn()
    page.clock.run_for(1200)
    assert dawn() and page.inner_text("#caseClock") == "夜明け"
    page.clock.resume()
    # rA-R10: the window at dawn is named as its button.
    page.click("#exception")
    assert page.inner_text("#boxTitle") == "2組の位置・例外と LIFE IS の別の読み方" == page.inner_text("#exception")
    box = page.inner_text("#boxBody")
    # V2-05, V2-03: one は, and 2つ in numerals. The full text names the six symbols LIFE IS, with their letters.
    assert "斜めの道からはずし、" in box and "からははずし" not in box and "対応表で読むと LIFE IS です。" in box, box
    assert "LIFE IS を読む位置には2つの案があり" in box and page.locator("#boxBody .clueSaved b").count() == 6, box
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    # V1-3, V2-01: in the summary setting the button, the window's name and its text keep G3 as letter 306 does: the six
    # symbols by their place, no LIFE IS, no letters under them.
    page.click("#hideLetter")
    assert page.inner_text("#exception") == "2組の位置・例外と6字を読む位置"
    page.click("#exception")
    box = page.inner_text("#boxBody")
    assert page.inner_text("#boxTitle") == "2組の位置・例外と6字を読む位置" and "LIFE" not in box and "DEATH" not in box, box
    assert "10行目の右端の6字を読む位置には2つの案があり、どちらでも340個の記号がすべて英文になります。" in box and "斜めの道からはずし、" in box, box
    assert page.locator("#boxBody .clueSaved svg").count() == 6 and not page.locator("#boxBody .clueSaved b").count()
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    page.click("#lang")
    assert page.inner_text("#exception") == "The two pairs, the exceptions, and where the six symbols go"
    page.click("#exception")
    box = page.inner_text("#boxBody")
    assert page.inner_text("#boxTitle") == "The two pairs, the exceptions, and where the six symbols go" and "LIFE" not in box, box
    assert "There are two places to read the six symbols at the right end of row 10" in box, box
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    page.click("#lang")
    assert not errors, errors
    page.close()

    # H18, rA-R1 at 390 (touch): while only TREY is broken, a way up to the ringed cell and back.
    page, errors = fresh(390, 844, touch=True)
    read(page)
    page.select_option("#jump", "249")
    assert page.is_hidden("#fixSee")
    page.locator("#fixCol").fill("5")
    assert "丸を付けたマス" in page.inner_text("#fixStatus") and page.is_visible("#fixSee")
    page.click("#fixSee")
    page.wait_for_timeout(400)
    ring = page.evaluate("(() => { const r = document.querySelector('#gridBox .cell.active').getBoundingClientRect(); return [r.top, r.bottom] })()")
    assert ring[0] >= 44 and ring[1] <= 844, ring
    if page.inner_text("#fixSee") == "説明に戻る ↓":
        page.click("#fixSee")
        page.wait_for_timeout(400)
        note = page.evaluate("(() => { const r = document.querySelector('#proof .holdNote').getBoundingClientRect(); return [r.top, r.bottom] })()")
        assert note[1] <= 844 and page.inner_text("#fixSee") == "紙面を見る ↑", note
    page.locator("#fixCol").fill("4")
    assert page.is_hidden("#fixSee") and fits(page)
    assert not errors, errors
    page.close()
    # Wide screens show the paper beside the notes: no such button.
    page, errors = fresh(1280, 900)
    read(page)
    page.select_option("#jump", "249")
    page.locator("#fixCol").fill("5")
    assert "丸を付けたマス" in page.inner_text("#fixStatus") and page.is_hidden("#fixSee")
    assert not errors, errors
    page.close()
    print("PASS: round 4 finale: the opening question and its answer, the key's origin, the fold page by the practices solved, letter 0 from the wrap page, the dotted pair counted at 17, FAN and BRINGO, TRYING, 301 and 306, 307 marked whole, the last letter before dawn, the window's name, the way up to row 15's ring")


def recap_round4(browser):
    """Round 4, T4b, the record and the retry (Chromium). The steps name a common symbol too (4.3); Practice 4's card
    says the key from Practice 3 gave English after Practice 3 (4.3); the saved image draws both. A retry with cards
    names its cell by row and column and the green ring, and a narrow screen goes up to the ring and back (H18, K19);
    neither a retry nor a review replaces the gaps compared on the first solve (H15, K16)."""
    store = lambda page, v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    saved = lambda page: page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'))")
    day = lambda *ids: [{"id": n, "date": "2026-12-20"} for n in ids]

    def fresh(width, height, state, lang="ja", touch=False):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce", has_touch=touch)
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(URL)
        store(page, {**state, "lang": lang})
        page.reload()
        return page, errors

    def record(page):
        page.click("#topSettings" if page.is_visible("#topSettings") else "#settings")
        page.click("#review")
        page.wait_for_selector("#recapTitle")

    # 4.3: the steps and Practice 4's card, after all four practices and the finale; in the saved image too.
    for lang, ja in (("ja", True), ("en", False)):
        page, errors = fresh(1280, 900, {**FINALE_READY, "done": day(4, 1, 2, 5, 6), "latest": {"4": [9, 14], "5": [13, 17], "6": [5, 19]}}, lang)
        record(page)
        steps = page.locator(".pathType li").all_inner_texts()
        assert steps[0] == ("予想する（高い棒・多い記号・出てきそうな語）" if ja else "Guess (a tall bar, a common symbol, a likely word)"), steps
        tags = [t.split()[0] for t in page.locator(".pathCard .pathTag").all_inner_texts()]
        assert tags == (["練習1", "練習2", "練習3", "練習4", "Z408", "Z13・Z32", "最終章"] if ja else ["Practice", "Practice", "Practice", "Practice", "Z408", "Z13", "Finale"]), tags
        card = page.locator(".pathCard").nth(3).inner_text()
        assert ("順番を戻すと、練習3の対応表で英語になった（同音換字）" if ja else "Once the order was restored, the key from Practice 3 gave English (homophonic substitution).") in card, card
        assert ("記号は50種類で、英字の26種類より多かった" if ja else "There were 50 kinds of symbols, more than the 26 letters of English.") in page.locator(".pathCard").nth(2).inner_text()
        page.evaluate("""() => { window.drawn = []; const fill = CanvasRenderingContext2D.prototype.fillText;
            CanvasRenderingContext2D.prototype.fillText = function (text, ...rest) { window.drawn.push(String(text)); return fill.call(this, text, ...rest) } }""")
        with page.expect_download() as download:
            page.click("#savePNG")
        assert download.value.path().read_bytes().startswith(b"\x89PNG")
        drawn = re.sub(r"\s+", "", "".join(page.evaluate("window.drawn")))
        assert re.sub(r"\s+", "", steps[0]) in drawn
        assert re.sub(r"\s+", "", "順番を戻すと、練習3の対応表で英語になった" if ja else "Once the order was restored, the key from Practice 3 gave English") in drawn
        assert not errors, errors
        page.close()
    # Without Practice 3, the card says what the second P showed.
    page, errors = fresh(1280, 900, {**FINALE_READY, "done": day(4, 5, 6)})
    record(page)
    assert "違う記号が、同じ英字を表していた（同音換字）" in page.locator(".pathCard").nth(1).inner_text()
    assert not errors, errors
    page.close()

    # H18, K19: the retry's cell by row and column and the green ring; at 390 a way up to it and back to the cards.
    for width, height in ((390, 844), (1280, 900)):
        page, errors = fresh(width, height, {**FINALE_READY, "done": day(4, 5, 6), "latest": {"6": [5, 19]}}, touch=width < 770)
        record(page)
        page.click('[data-retry="6"]')
        page.wait_for_selector("#scraps")
        assert page.inner_text("#scraps p") == "紙の23番（2行6列、紙面の緑の丸）から違う間隔で拾った6文字です。"
        assert page.locator("#gridBox .cell.point").evaluate("c => c.dataset.index") == "22"
        if width < 770:
            assert page.is_visible("#scrapSee")
            page.click("#scrapSee")
            page.wait_for_timeout(400)
            ring = page.evaluate("(() => { const r = document.querySelector('#gridBox .cell.point').getBoundingClientRect(); return [r.top, r.bottom] })()")
            assert ring[0] >= 44 and ring[1] <= height, ring
            if page.inner_text("#scrapSee") == "カードに戻る ↓":
                page.click("#scrapSee")
                page.wait_for_timeout(400)
                assert 0 <= page.evaluate("document.getElementById('scraps').getBoundingClientRect().top") <= 120
        else:
            assert page.is_hidden("#scrapSee")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth") and not errors, errors
        page.close()

    # H15, K16: Practice 1 first solved comparing 9 and 14. A retry with cards (5 and 14) and a review with the peaks
    # hidden (13 and 14) are solved again, and the record still compares 9 with 14.
    page, errors = fresh(1280, 900, {**FINALE_READY, "done": day(4, 5, 6), "latest": {"4": [9, 14], "6": [5, 19]}})
    record(page)
    page.click('[data-retry="4"]')
    page.wait_for_selector("#scraps")
    for k in (0, 1, 1):
        page.locator("#scraps .slip").nth(k).click()
    page.click("#commit")
    page.click("#skip")
    page.wait_for_selector("#nextLetter")
    assert saved(page)["latest"]["4"] == [9, 14]
    record(page)
    page.click('[data-again-graph="4"]')
    page.wait_for_selector("#graph.masked")
    for g in (13, 14):
        page.click(f'[data-p="{g}"]')
    page.click('[data-choice="14"]')
    page.click("#skip")
    page.wait_for_selector("#nextLetter")
    assert saved(page)["latest"]["4"] == [9, 14]
    record(page)
    trail = page.locator(".pathCard").first.locator(".pathNote").inner_text()
    assert "採用　間隔14で26回" in trail and "比較　間隔9で18回" in trail and "間隔5で" not in trail and "間隔13で" not in trail, trail
    assert not errors, errors
    page.close()
    print("PASS: round 4 record: the steps with a common symbol, Practice 4's card after Practice 3, the saved image, the retry's cell and green ring with the way up, the first solve's comparison kept")


def windows_round4(browser):
    """Round 4, T4b, the windows (Chromium). Where to start: the practice letters named without a number, both ways of
    hiding a message seen through one at a time (4.4, E11), the familiar's greeting kept. The background window: the
    practice letters before the finale, the tools of Practices 1 and 4 and of Practices 2 and 3 (4.4), Z13 and Z32
    without their count said twice (rA-R9), the Hardens' 回答 (rA-R8), numbers kept with their units (V4-5). Settings:
    the summary's note says first what the full text shows in the first case letter, and that the scans stay (H13)."""
    for lang, ja in (("ja", True), ("en", False)):
        page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(URL)
        if not ja:
            page.click("#lang")
        page.click("#quiet")
        page.wait_for_selector("#box[open]")
        begin = page.inner_text("#begin small")
        assert begin == ("創作の手紙で、文字の並べ方と、記号への置き換え方を、1つずつ見抜く練習をします。ここで身につけた見方で、最終章の本物の暗号を読みます。" if ja else
                         "Made-up letters let you practice, one step at a time, spotting how a message was rearranged and how its letters were replaced with symbols. In the finale, you use the same skills on the real cipher."), begin
        assert ("召喚してくれてありがとう！" if ja else "Thanks for summoning me!") in page.inner_text("#boxBody")
        page.click("#begin")
        page.wait_for_selector("#senderMemo")
        page.click("#how")
        body = page.inner_text("#boxBody")
        assert ("最終章の前に練習をすませると、迷わずに進めます。" if ja else "If you finish the practice letters before the finale, it will be easier to follow.") in body
        assert ("練習1・4と最終章では、くり返しの回数を表す棒グラフを使います。" if ja else "In Practices 1 and 4 and in the finale, a bar graph shows the repeats.") in body
        assert ("練習2・3では、記号ごとの回数を見て、語の札をつまみと左右キーで動かします。" if ja else
                "In Practices 2 and 3, you look at how often each symbol appears and move a word slip with the slider and the arrow keys.") in body
        lines = page.locator("#boxBody .casefile article > p").all_inner_texts()
        assert lines[2] == lines[3] == ("広く認められた解読結果は、今もありません。" if ja else "No solution has been generally accepted."), lines
        if ja:
            assert "回答が新聞社に届きました" in lines[0] and "解読結果が" not in page.text_content("#boxBody .casefile")
            kept = page.locator("#boxBody .casefile .unbroken").all_text_contents()
            assert "8日後" in kept and "17列" in kept, kept
        page.keyboard.press("Escape")
        page.wait_for_selector("#box", state="hidden")
        page.click("#settings")
        note = page.inner_text("#briefPrefNote")
        if ja:
            assert note.startswith("全文にすると、事件編の1通目では、人を殺すのが楽しいと書いた英文をそのまま読みます。この設定にすると、") and note.endswith("3通目と4通目の原紙の写真は、この設定でもそのまま表示します。"), note
            assert page.locator("#briefPrefNote .unbroken").count() == 5
        else:
            assert note.startswith("With the full text, you read the first case letter as written, including where the writer says that killing people is fun.") and note.endswith("Even with this setting, the scans of the third and fourth letters appear unchanged."), note
        page.keyboard.press("Escape")
        assert not errors, errors
        page.close()
    print("PASS: round 4 windows: where to start (no number, both ways, the greeting), the background window (order, tools, Z13 and Z32, 回答, units), the summary's note in Settings")


def finale_round4_engines(pw):
    """Round 4, T4b, in Firefox and WebKit at 320 (Japanese, touch for WebKit): the opening question, its answer and
    row 1 fit; the fold page with its words and the solvers' blocks fits; letter 0 from the wrap page says it starts
    again; at 249 the way up to the ringed cell works; a retry's way up to the green ring works; the background
    window keeps 8日後 and 17列 on one line."""
    split = "s => [...document.querySelectorAll(s)].filter(e => e.getClientRects().length > 1).map(e => e.textContent)"
    for name in ("firefox", "webkit"):
        browser = getattr(pw, name).launch()
        touch = name == "webkit"

        def fresh(state=None):
            page = browser.new_page(locale="ja-JP", viewport={"width": 320, "height": 640}, reduced_motion="reduce", has_touch=touch)
            page.set_default_timeout(8000)
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.goto(URL)
            page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", state or FINALE_READY)
            page.reload()
            page.click("#quiet")
            return page, errors
        fits = lambda page: page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page, errors = fresh()
        page.wait_for_selector("#graph .bar")
        page.click('[data-row="no"]')
        assert page.inner_text("#rowNote").startswith("予想どおり、") and fits(page), name
        strip = page.evaluate("(() => { const s = document.querySelector('#premise .acrossStrip').getBoundingClientRect(), p = document.getElementById('premise').getBoundingClientRect(); return s.left >= p.left - 1 && s.right <= p.right + 1 })()")
        assert strip, name
        for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]'):
            page.click(sel)
        # V1-2: the solvers' candidate waits until both ways have been read.
        assert page.is_hidden("#foldSource") and page.is_visible(".foldMap .foldWrap") and fits(page), name
        page.click('[data-fold="9"]')
        assert page.is_visible("#foldSource") and fits(page), name
        assert not page.evaluate(split, "#fold .unbroken"), (name, page.evaluate(split, "#fold .unbroken"))
        page.click("#readNine")
        assert page.inner_text("#proof").startswith("さっき読んだ I HOPE YOU ARE を、1文字目からたどり直します。") and fits(page), name
        page.click("#pause")
        page.select_option("#jump", "249")
        page.locator("#fixCol").fill("5")
        assert page.is_visible("#fixSee"), name
        page.click("#fixSee")
        page.wait_for_timeout(500)
        ring = page.evaluate("(() => { const r = document.querySelector('#gridBox .cell.active').getBoundingClientRect(); return [r.top, r.bottom] })()")
        assert ring[0] >= 44 and ring[1] <= 640, (name, ring)
        assert fits(page) and not errors, (name, errors)
        page.close()
        page, errors = fresh({**FINALE_READY, "done": [{"id": n, "date": "2026-12-20"} for n in (4, 5, 6)], "latest": {"6": [5, 19]}})
        page.click("#settings")
        page.click("#review")
        page.wait_for_selector("#recapTitle")
        page.click('[data-retry="6"]')
        page.wait_for_selector("#scraps")
        assert page.is_visible("#scrapSee") and fits(page), name
        page.click("#scrapSee")
        page.wait_for_timeout(500)
        ring = page.evaluate("(() => { const r = document.querySelector('#gridBox .cell.point').getBoundingClientRect(); return [r.top, r.bottom] })()")
        assert ring[0] >= 44 and ring[1] <= 640, (name, ring)
        page.click("#how")
        kept = [e for e in page.locator("#boxBody .casefile .unbroken").all_text_contents() if e in ("8日後", "17列")]
        assert sorted(set(kept)) == ["17列", "8日後"] and not page.evaluate(split, "#boxBody .casefile .unbroken"), (name, kept)
        page.keyboard.press("Escape")
        assert not errors, (name, errors)
        page.close()
        browser.close()
    print("PASS: round 4 finale in Firefox and WebKit at 320: the opening question and row 1, the fold page, letter 0, the way up to the ring at 249 and on a card, units in the background window")


def ending_return(pw):
    """Round 4 (the owner's check): with all four practices and the finale solved, the record opens the ending; its
    copies are the four case letters; Skip, then Your record, comes back to the record with the focus on the ending's
    button. Chromium and WebKit, at 320 and 1280, motion on."""
    for name in ("chromium", "webkit"):
        browser = getattr(pw, name).launch()
        for width, height in ((320, 640), (1280, 900)):
            page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="no-preference", has_touch=name == "webkit" and width < 770)
            page.set_default_timeout(8000)
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
            page.goto(URL)
            page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                          {**FINALE_READY, "done": [{"id": n, "date": "2026-12-20"} for n in (4, 1, 2, 5, 6)], "memoRead": [1, 2], "latest": {"6": [5, 19]}})
            page.reload()
            page.click("#topSettings")
            page.click("#review")
            page.wait_for_selector("#recapTitle")
            assert page.locator(".pathCard").count() == 7 and page.get_attribute("#watchEnding", "class") == "primary"
            assert "primary" not in (page.get_attribute("#savePNG", "class") or "")
            page.click("#watchEnding")
            page.wait_for_selector("#deskEnding[open]")
            assert page.locator("#deskEnding .endCopy").count() == 4, (name, width)
            page.click("#endSkip")
            page.wait_for_selector("#deskEnding .endActions:not([hidden])")
            page.click("#endRecord")
            page.wait_for_selector("#deskEnding", state="detached")
            assert page.is_visible("#recapTitle") and page.evaluate("document.activeElement.id") == "watchEnding", (name, width, page.evaluate("document.activeElement.id"))
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth") and not errors, (name, width, errors)
            page.close()
        browser.close()
    print("PASS: the ending from the record: four case copies with every practice solved, Skip and Your record back to the record, focus on the ending's button (Chromium, WebKit, 320 and 1280)")


def finishing_round4(browser):
    """Round 4, R (Chromium). H14: from 770px to 1023px a page of answers takes one column, the paper above the notes:
    Z408's full message (hardens, with its link down to the notes), a read practice letter (1 by Skip, 2 on the key
    desk) and the finale's dawn, whose heading is brought into view when the replay ends; Trace again puts the paper
    beside the replay again, the desk at the top; 1024px keeps two columns. R4-2: the replay's notes space English words
    as the rest of the replay (赤い線で結んだ TH の2組). V3-23: the extra letters at 301 are read with commas, the timeline's
    links name their new tab with commas. The crib's way on (8月8日、…) stays one line of text in its button. rB-R4: American
    punctuation inside quotation marks. The strip of days calls what arrived a solution, as the notes do."""
    cols = lambda page, sel: page.evaluate("s => getComputedStyle(document.querySelector(s)).gridTemplateColumns.split(' ').length", sel)
    top = lambda page, sel: page.evaluate("s => document.querySelector(s).getBoundingClientRect().top", sel)
    def fresh(width, height, state, touch=False, motion="reduce", clock=False, enter=True):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion=motion, has_touch=touch)
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        if clock:
            page.clock.install()
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", state)
        page.reload()
        if enter:
            page.click("#quiet")
        return page, errors
    day = lambda *ids: [{"id": n, "date": "2026-12-20"} for n in ids]
    for width, height, one in ((800, 1280, True), (1023, 768, True), (1024, 768, False)):
        # Z408's full message.
        page, errors = fresh(width, height, {**PRACTICE_READY, "caseProgress": 3, "resumeCase": True, "caseView": {"at": "hardens", "parts": 0}}, touch=width == 800)
        page.wait_for_selector(".z408Text")
        assert (cols(page, "#story") == 1) == one, width
        assert page.is_visible("#readNotes") == one, width
        if one:
            page.click("#readNotes")
            assert page.evaluate("document.activeElement.id") == "caseLead" and 0 <= top(page, "#caseLead") < height / 2
        # Practice 1 read with Skip: the page follows the heading of the notes.
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**PRACTICE_READY, "done": day(4)})
        page.reload()
        page.click("#quiet")
        for sel in ('[data-p="14"]', "#commit", "#skip"):
            page.click(sel)
        assert (cols(page, "#deck") == 1) == one and page.locator("#deck.answer").count() == 1, width
        assert 0 <= top(page, "#beat") < height, (width, top(page, "#beat"))
        # Trace again: two columns, the desk at the top.
        page.click("#replay")
        assert cols(page, "#deck") == 2 and not page.locator("#deck.answer").count()
        assert -2 <= top(page, "#deck") < height / 2, (width, top(page, "#deck"))
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth") and not errors, (width, errors)
        page.close()
        # Practice 2 on the key desk: the fill in two columns, the read letter in one, its heading in view.
        page, errors = fresh(width, height, {**PRACTICE_READY, "done": day(4), "stage": 1, "memoRead": [1]})
        page.click('[data-guess="E"]')
        page.click("#keyGo")
        page.evaluate("() => {const d = document.getElementById('keyDial'); d.value = 13; d.dispatchEvent(new Event('input'))}")
        page.click("#keyPlace")
        page.click("#keyGo")
        assert cols(page, "#deck") == 2
        page.click("#keyGo")
        assert (cols(page, "#deck") == 1) == one and page.inner_text("#teachTitle") == "手紙が読めました"
        assert 0 <= top(page, "#teachTitle") < height and page.evaluate("document.activeElement.id") == "teachTitle"
        page.click("#pageBack")
        assert cols(page, "#deck") == 2 and page.inner_text("#teachTitle") == "残りを机が埋める"
        assert not errors, errors
        page.close()
    # The finale played to its end at 800 (motion on): one column at dawn, its heading in view.
    page, errors = fresh(800, 1280, {**FINALE_READY, "done": day(4, 5, 6)}, touch=True, motion="no-preference", clock=True)
    page.clock.run_for(2000)
    for sel in ('[data-p="19"]', "#commit"):
        page.click(sel)
    page.select_option("#jump", "307")
    page.click('[data-way="across"]')
    page.click("#fixBack")
    page.click("#pause")
    for _ in range(400):
        page.clock.run_for(250)
        if page.evaluate("document.body.classList.contains('dawn')"):
            break
    page.clock.run_for(1500)
    assert page.evaluate("document.body.classList.contains('dawn')") and cols(page, "#deck") == 1
    assert 0 <= top(page, "#beat") < 1280 / 2 and page.inner_text("#beat") == "51年の夜が明ける", top(page, "#beat")
    assert not errors, errors
    page.close()
    # R4-2: the first replay's note spaces TH as the other notes of the replay do.
    page, errors = fresh(1280, 900, {**PRACTICE_READY})
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]'):
        page.click(sel)
    assert "赤い線で結んだ TH の2組を追います。" in page.inner_text("#proof"), page.inner_text("#proof")
    page.close()
    # V3-23: 301's extra letters, seen with dots, read with commas; the timeline's links with commas and their new tab.
    page, errors = fresh(1280, 900, {**FINALE_READY, "done": day(4, 5, 6)})
    for sel in ('[data-p="19"]', "#commit"):
        page.click(sel)
    page.select_option("#jump", "301")
    page.click('[data-saved="off"]')
    assert page.get_attribute("#proof .fixLetters", "aria-hidden") == "true" and page.inner_text("#proof .fixLetters") == "L・I・F・E・I・S"
    assert page.text_content("#proof .fixLetters + .sr") == "L、I、F、E、I、S"
    page.click("#lang")
    assert page.text_content("#proof .fixLetters + .sr") == "L, I, F, E, I, S" and page.inner_text("#proof .fixLetters") == "L · I · F · E · I · S"
    page.click("#how")
    labels = page.locator("#boxBody .pressTrail a").evaluate_all("as => as.map(a => [a.getAttribute('aria-label'), a.title])")
    assert labels and all("·" not in l and l.endswith(", Opens in a new tab") and t == "Opens in a new tab" for l, t in labels), labels
    assert labels[0][0] == "1969.07.31, HISTORY, postmark, Opens in a new tab", labels[0]
    # rB-R4: American punctuation inside quotation marks.
    assert not re.search("”[.,]", page.inner_text("#boxBody")), "quotes"
    page.keyboard.press("Escape")
    page.close()
    # The crib's way on keeps its words in one line of text: no number cut out of the button (a flex box).
    page, errors = fresh(1280, 900, {**PRACTICE_READY, "caseProgress": 1, "resumeCase": True, "caseView": {"at": "crib", "parts": 0}})
    page.click("#writeI")
    page.locator("#killDial").fill("6")
    page.click("#placeKill")
    page.click('[data-pick="LIKE"]')
    assert page.inner_text("#caseNext").strip() == "8月8日、夫妻の答えが届く" and not page.locator("#caseNext .unbroken").count()
    # The strip of days names what arrived as the notes do (English): a solution.
    page.click("#caseNext")
    page.click("#lang")
    strip = page.inner_text(".newsDays")
    assert "reply" not in strip.lower() and "the days until the solution reached the newspaper" in strip and "only when the solution arrived" in strip, strip
    assert not errors, errors
    page.close()
    print("PASS: round 4, R: one column for the pages of answers from 770 to 1023px (and their moves), TH spaced in the replay, 301's letters and the timeline read with commas, the crib's button whole, American quotes, one name for the solution")


def finishing_round4_engines(pw):
    """Round 4, R in WebKit and Firefox. R4-2: at 320px each hint in a record keeps its name with its count on one line
    (Practices 2 and 3, Z408, the finale's exceptions). H14 at 1023 (WebKit, an iPad held across) and 900 (Firefox):
    the finale's dawn and a read practice in one column, without overflow."""
    for name in ("webkit", "firefox"):
        browser = getattr(pw, name).launch()
        page = browser.new_page(locale="ja-JP", viewport={"width": 320, "height": 640}, reduced_motion="reduce", has_touch=name == "webkit")
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                      {**FINALE_READY, "done": [{"id": n, "date": "2026-12-20"} for n in (4, 1, 2, 5, 6)], "memoRead": [1, 2],
                       "keyHints": {"1": {"count": 2, "slip": 1}, "2": {"count": 1, "slip": 3, "th": 1}},
                       "caseHints": {"i": 1, "kill": 3, "word": 2}, "hits": {"4": 2, "5": 1, "6": 3}, "fixHints": {"249": 2, "301": 1, "307": 2}})
        page.reload()
        page.click("#topSettings")
        page.click("#review")
        page.wait_for_selector("#recapTitle")
        items = page.locator(".cardRecord small .unbroken, .cardHints .unbroken")
        assert items.count() == 14, (name, items.count())
        split = page.evaluate("() => [...document.querySelectorAll('.cardRecord small .unbroken, .cardHints .unbroken')].filter(e => e.getClientRects().length > 1).map(e => e.textContent)")
        assert not split, (name, split)
        assert "いちばん多い記号 2/3" in items.all_text_contents() and page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.close()
        width, height = (1023, 768) if name == "webkit" else (900, 700)
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce")
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**FINALE_READY, "done": [{"id": n, "date": "2026-12-20"} for n in (4, 2, 5, 6)], "stage": 2, "memoRead": [2]})
        page.reload()
        page.click("#quiet")
        assert page.inner_text("#teachTitle") in ("手紙が読めました", "You read the letter")
        cols = "s => getComputedStyle(document.querySelector(s)).gridTemplateColumns.split(' ').length"
        assert page.evaluate(cols, "#deck") == 1, name
        page.click('[data-doc="6"]')
        for sel in ('[data-p="19"]', "#commit", "#skip"):
            page.click(sel)
        assert page.evaluate("document.body.classList.contains('dawn')") and page.evaluate(cols, "#deck") == 1, name
        assert 0 <= page.evaluate("document.getElementById('beat').getBoundingClientRect().top") < height, name
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth") and not errors, (name, errors)
        page.close()
        browser.close()
    print("PASS: round 4, R in WebKit and Firefox: hint records keep each name with its count at 320, pages of answers in one column at 1023 and 900")


# Round 4: the new functions of the lanes T1 (ink_keyed), T2 (chapter_table, ending_copies), T3 (ramp_practice2,
# ramp_practice3, ramp_no_leak) and S1 (case_round4_s1, case_round4_s1_engines), then TEST's.


def ink_keyed(browser):
    """T1 (round 4): Practices 2 and 3 (stages 1 and 2) are papers read in place. Ink draws a symbol over an empty
    letter line in each cell; no cell holds a letter until letters() writes the ones found (no .plain). letters() and
    mark() work by symbol and by cell, Practice 2's 18 symbols are all drawn shapes and named by shape, and the
    papers of 4, 5 and 6 keep their pairs."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 320, "height": 640}, reduced_motion="reduce", has_touch=True)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(URL)
    info = page.evaluate("""() => {
      const box = document.createElement('div'); document.body.append(box);
      const out = {};
      for (const n of [1, 2]) {
        const b = Ink.create(box, n, () => {}), P = PAPERS[n];
        const empty = [...box.querySelectorAll('.found')].every(t => !t.textContent) && !box.querySelector('.plain');
        const e = Object.fromEntries(Object.keys(P.key).filter(s => P.key[s] === 'E').map(s => [s, 'E']));
        const fresh = b.letters(e).length, again = b.letters(e).length;
        const written = [...box.querySelectorAll('.cell')].every((c, i) => c.querySelector('.found').textContent === (P.key[P.sheet[i]] === 'E' ? 'E' : ''));
        b.mark('under', [0, 1, 2]); b.mark('under', new Set([3]));
        b.selected(P.sheet.indexOf(Object.keys(e)[0]));
        out['p' + n] = {kind: P.kind, cells: box.querySelectorAll('.cell').length, empty, fresh, again, written,
          keyed: box.querySelectorAll('.cell.keyed').length, under: [...box.querySelectorAll('.cell.under')].map(c => +c.dataset.index),
          selected: box.querySelectorAll('.cell.selected').length, evidence: Ink.evidence(n).length,
          height: box.querySelector('svg').viewBox.baseVal.height, cleared: b.letters({}).length + box.querySelectorAll('.cell.keyed').length};
      }
      box.remove();
      return {...out, star: Ink.name('☆'), hook: Ink.name('j'), none: Ink.name('#') === undefined,
              drawn: [...new Set(PAPERS[1].sheet)].every(s => !Ink.icon(s).includes('<text')),
              named: [...new Set(PAPERS[1].sheet)].every(s => Ink.name(s)?.length === 2),
              pairs: [4, 5, 6].map(n => Ink.evidence(n).length)};
    }""")
    assert info["p1"] == {"kind": "sub", "cells": 90, "empty": True, "fresh": 19, "again": 0, "written": True, "keyed": 19,
                          "under": [3], "selected": 19, "evidence": 0, "height": 226, "cleared": 0}, info["p1"]
    assert info["p2"] == {"kind": "homo", "cells": 135, "empty": True, "fresh": 19, "again": 0, "written": True, "keyed": 19,
                          "under": [3], "selected": 3, "evidence": 0, "height": 334, "cleared": 0}, info["p2"]
    assert info["star"] == ["星", "star"] and info["hook"] == ["かぎ", "hook"] and info["none"]
    assert info["drawn"] and info["named"] and info["pairs"] == [2, 3, 2]
    assert not errors, errors
    page.close()
    print("PASS: Practices 2 and 3 are drawn with an empty letter line, letters() and mark() write and mark by cell, the 18 shapes are drawn and named")


def chapter_table(browser):
    """T2 (round 4): the chapter table. Envelopes in play order (Practices 1-4, the case files, the finale), in two rows up
    to 1139px and one from 1140px, with no Japanese title broken inside a word; each practice's desk clock, window and
    stars (18:30 sea .33, 18:45 dusk .55, 19:00 evening .78, 19:15 telegram .86); opening Practices 2 and 3 saves the
    chapter, focuses its title and clears the dawn sky; an old record (stage 5, done [4, 5]) still loads; memoRead and
    keyHints are kept within bounds and erased with the record; H17, the finale's envelope in the case files; the history
    buttons' tooltip is their spoken name (rB-R1); Practice 1 leads to Practice 2, and after the case files Practice 4
    leads to the finale with a line about Practices 2 and 3."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    store = lambda v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    state = lambda: json.loads(page.evaluate("localStorage.getItem('hlo.solverstable.preview.1')"))
    def enter():
        page.click("#quiet")
        page.wait_for_function("() => !document.body.classList.contains('opening') && !document.body.classList.contains('ignite')")
    look = """() => ({clock: document.getElementById('caseClock').innerText, hour: document.body.dataset.hour,
      stars: getComputedStyle(document.querySelector('.stars')).opacity, dawn: document.body.classList.contains('dawn'),
      focus: document.activeElement.id, key: document.getElementById('lesson').dataset.key || '',
      shown: ['lesson','experiment','playback','helper','prompt'].filter(id => !document.getElementById(id).hidden)})"""
    ids = "() => [...document.querySelectorAll('#letters > *')].map(b => b.id || b.dataset.doc)"
    page.goto(URL)
    store({**PRACTICE_READY})
    page.reload()
    enter()
    assert page.evaluate(ids) == ["4", "1", "2", "5", "dossiers"], page.evaluate(ids)
    assert [re.sub(r"\s+", " ", t).strip() for t in page.locator("#letters > .letter").all_inner_texts()][:4] == \
        ["練習1 海からの便り", "練習2 灯台からの返事", "練習3 灯台の夜", "練習4 電信の記録"]
    for doc, clock, hour, stars in (("1", "18:45", "dusk", "0.55"), ("2", "19:00", "evening", "0.78"), ("5", "19:15", "telegram", "0.86"), ("4", "18:30", "sea", "0.33")):
        page.click(f'[data-doc="{doc}"]')
        v = page.evaluate(look)
        assert v["clock"].startswith("机の時計　" + clock) and v["hour"] == hour and v["stars"] == stars, (doc, v)
        assert v["focus"] == "paperTitle" and not v["dawn"] and state()["stage"] == int(doc), (doc, v)
        assert page.get_attribute(f'[data-doc="{doc}"]', "aria-current") == "step"
        if doc in "12":
            # The key desk works in the notebook: no gap question, graph, replay or hint beside the paper.
            assert v["key"] == doc and v["shown"] == ["lesson"], (doc, v)
        # rB-R1: one string for the tooltip and the spoken name.
        back = page.get_attribute("#pageBack", "title")
        assert back == page.get_attribute("#pageBack", "aria-label") and back.startswith("戻る、練習") and "·" not in back, back
    page.click('[data-doc="2"]')
    page.reload()
    assert "練習3" in page.inner_text("#resumePlace")
    enter()
    assert page.evaluate("document.body.dataset.stage") == "2" and page.inner_text("#paperTitle") == "灯台の夜"
    page.click("#lang")
    assert page.inner_text("#paperTitle") == "Night at the lighthouse" and page.inner_text("#caseClock").startswith("Desk clock · 19:00")
    assert [re.sub(r"\s+", " ", t).strip() for t in page.locator("#letters > .letter").all_inner_texts()][:4] == \
        ["Practice 1 A letter from the sea", "Practice 2 A reply from the lighthouse", "Practice 3 Night at the lighthouse", "Practice 4 The telegram"]
    back = page.get_attribute("#pageBack", "title")
    assert back == page.get_attribute("#pageBack", "aria-label") and back.startswith("Back, ") and "·" not in back, back
    page.click("#lang")
    # Two rows up to 1139px (the practices above), one row from 1140px; a Japanese title wraps only after its の.
    rows = """() => new Set([...document.querySelectorAll('#letters > *')].map(b => b.offsetTop)).size"""
    words = """() => [...document.querySelectorAll('#letters .envTitle')].filter(el => getComputedStyle(el).clipPath === 'none').every(el => {
        const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n, top = null, prev = '', ok = true;
        while ((n = w.nextNode())) for (let i = 0; i < n.length; i++) { const ch = n.data[i]; if (!ch.trim()) { prev = ch; continue }
          const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1); const rect = r.getClientRects()[0]; if (!rect) continue;
          if (top !== null && rect.top > top + 4 && !['の', ' '].includes(prev)) ok = false; top = rect.top; prev = ch; }
        return ok; })"""
    for width, expected in ((320, 2), (390, 2), (800, 2), (1139, 2), (1140, 1), (1280, 1)):
        page.set_viewport_size({"width": width, "height": 900})
        assert page.evaluate(rows) == expected and page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
        assert page.evaluate(words), width
    page.set_viewport_size({"width": 1280, "height": 900})
    # An old record: the telegram (stage 5) with Practices 1 and 4 (done 4 and 5) solved. Practices 2 and 3 are open.
    store({**PRACTICE_READY, "lang": "en", "stage": 5, "done": [{"id": 4, "date": "2026-12-19"}, {"id": 5, "date": "2026-12-19"}]})
    page.reload()
    assert "Practice 4" in page.inner_text("#resumePlace")
    enter()
    assert page.inner_text("#paperTitle") == "The telegram" and page.inner_text("#caseClock").startswith("Desk clock · 19:15")
    ticked = "() => [...document.querySelectorAll('#letters > .letter')].map(b => !!b.querySelector('.mail i svg'))"
    assert page.evaluate(ticked) == [True, False, False, True, False], page.evaluate(ticked)
    assert state()["lang"] == "en" and state()["memoRead"] == [] and state()["done"] == [{"id": 4, "date": "2026-12-19"}, {"id": 5, "date": "2026-12-19"}]
    # memoRead and keyHints: only Practices 2 and 3, only their moves, within each move's steps. Erased with the record.
    store({**PRACTICE_READY, "stage": 1, "memoRead": [1, 2, "2", 5], "keyHints": {"1": {"count": 2, "slip": 9, "th": 1}, "2": {"th": 1, "count": "1"}, "5": {"count": 1}}})
    page.reload()
    enter()
    assert state()["memoRead"] == [1, 2] and state()["keyHints"] == {"1": {"count": 2}, "2": {"th": 1}}, state()
    page.click("#settings")
    page.click("#reset")
    page.wait_for_timeout(800)
    page.click("#eraseRecord")
    page.wait_for_selector("#light")
    assert state()["memoRead"] == [] and state()["keyHints"] == {} and state()["stage"] == 4
    # H17: once the finale can be opened, its envelope stays in the row in the case files too (not current there).
    store({**FINALE_READY, "done": [{"id": 4, "date": "2026-12-19"}], "stage": 4, "resumeCase": True, "caseView": {"at": "intro", "parts": 0}})
    page.reload()
    enter()
    page.wait_for_selector("#story:not([hidden])")
    assert page.evaluate(ids) == ["4", "1", "2", "5", "dossiers", "6"] and page.get_attribute("#dossiers", "aria-current") == "step"
    assert page.get_attribute('[data-doc="6"]', "aria-current") is None
    # After the case files, Practice 4 leads to the finale, with the line on Practices 2 and 3 above the button.
    page.click('[data-doc="5"]')
    for sel in ('[data-p="17"]', '[data-decode="0"]', '[data-decode="3"]', "#decodePair", '[data-p="9"]', '[data-choice="9"]', '[data-choice="17"]', "#skip"):
        if page.locator(sel).count() and page.is_visible(sel):
            page.click(sel)
    page.wait_for_selector("#nextLetter")
    assert page.inner_text("#nextLetter").strip() == "最終章へ　Z340をもう一度開く"
    assert "練習2・3（記号を英字に戻す練習）は、封筒からいつでも開けます。" in page.inner_text("#after")
    page.click("#nextLetter")
    page.wait_for_selector('[data-p="19"]')
    assert page.evaluate("document.body.dataset.stage") == "6"
    # The finale read again to its dawn, then a practice from its envelope: no dawn sky, the latest case clock (03:00).
    store({**FINALE_READY, "done": [{"id": n, "date": "2026-12-19"} for n in (4, 5, 6)]})
    page.reload()
    enter()
    for sel in ('[data-p="19"]', "#commit", "#skip"):
        page.click(sel)
    assert page.evaluate("document.body.classList.contains('dawn')")
    page.click('[data-doc="1"]')
    v = page.evaluate(look)
    assert not v["dawn"] and v["clock"].startswith("机の時計　03:00") and v["hour"] == "03:00" and v["focus"] == "paperTitle", v
    # A fresh player: Practice 1 leads to Practice 2.
    store({**PRACTICE_READY})
    page.reload()
    enter()
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]', "#skip"):
        page.click(sel)
    assert page.inner_text("#nextLetter").strip() == "練習2　灯台からの返事" and not page.locator("#after .afterNote").count()
    assert not errors, errors
    page.close()
    print("PASS: the chapter table: envelopes in play order and in two rows up to 1139px, the four clocks, windows and stars, Practices 2 and 3 opened and saved, an old record, memoRead and keyHints kept and erased, H17, one name for the history buttons, where each practice leads")


def ending_copies(browser):
    """Round 4: the ending puts away the four case letters' copies (Z408, Z340, Z13, Z32 by their postmarks), however
    many practice letters were solved: here all four practices (done 4, 1, 2 and 5) and the finale. The record leads to
    it, and its last buttons still work (the other letters open the first one)."""
    for lang in ("ja", "en"):
        page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                      {**FINALE_READY, "lang": lang, "done": [{"id": n, "date": "2026-12-20"} for n in (4, 1, 2, 5, 6)],
                       "latest": {"4": [14], "5": [17], "6": [19]}, "memoRead": [1, 2]})
        page.reload()
        page.click("#topSettings")
        page.click("#review")
        page.wait_for_selector("#recapTitle")
        page.click("#watchEnding")
        page.wait_for_selector("#deskEnding[open]")
        assert page.locator("#deskEnding .endCopy").count() == 4
        marks = {d for d in page.locator("#deskEnding .endCopy text").all_text_contents() if d.startswith("19")}
        assert marks == {"1969.07.31", "1969.11.08", "1970.04.20", "1970.06.26"}, marks
        if page.is_visible("#endSkip"):
            page.click("#endSkip")
        page.click("#endOthers")
        page.wait_for_selector("#postTitle")
        assert page.inner_text("#postTitle") == ("浜辺から" if lang == "ja" else "From the shore") and not page.locator("#deskEnding").count()
        assert not errors, errors
        page.close()
    print("PASS: the ending puts away the four case copies with all four practices solved, and its buttons still lead on")


def ramp_open(page, stage, store=None):
    """Open a practice of the key desk from the cover. store: the record to start from (PRACTICE_READY by default)."""
    page.goto(URL)
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", store or PRACTICE_READY)
    page.reload()
    page.click("#quiet")
    page.wait_for_function("() => !document.body.classList.contains('opening') && !document.body.classList.contains('ignite')")
    if page.evaluate("document.body.dataset.stage") != str(stage):
        page.click(f'[data-doc="{stage}"]')


RAMP_LETTERS = "() => [...document.querySelectorAll('#gridBox .found')].map(t => t.textContent)"
RAMP_MARKED = "c => [...document.querySelectorAll('#gridBox .cell.' + c)].map(n => +n.dataset.index)"


def ramp_dial(page, at):
    page.evaluate("v => {const d = document.getElementById('keyDial'); d.value = v; d.dispatchEvent(new Event('input'))}", at)


def ramp_practice2(browser):
    """Round 4, the ramp (design 3.1): Practice 2, "A reply from the lighthouse" (stage 1, substitution), on the key
    desk. Its envelope opens the sender's note (a substitution cipher, the shape note, Practice 1 tagged beside it),
    then the first step: the desk's 18 bars, a guess of E, T or A that writes E under its 19 copies whatever is chosen
    (no answer yet), the THE slip with its status line and only the symbol it names marked at each of 13 places, Enter
    on the slider placing nothing, the decoy at 6 (THE once, in pencil, gone when the slip moves), the right place at 13
    (THE in five places, then the answer with the guess's tag), the desk's ten words and the read letter, saved with its
    hints by move and reopened after a reload. Hints open by the heading with as many steps as the move has and close
    when the move is made. Placed at 13 at once, the desk tells the decoy as it fills. The history names the steps."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    state = lambda: json.loads(page.evaluate("localStorage.getItem('hlo.solverstable.preview.1')"))
    # The hints kept, by practice and move (the record keeps an empty entry for a practice without any).
    hints = lambda: {k: v for k, v in state()["keyHints"].items() if v}
    letters = lambda: page.evaluate(RAMP_LETTERS)
    marked = lambda c: page.evaluate(RAMP_MARKED, c)
    ramp_open(page, 1)
    memo = page.inner_text("#senderMemo")
    assert "記号に置き換えました" in memo and "同じ英字には、いつも同じ記号を使っています。" in memo and "換字式暗号" in memo, memo
    assert "練習2" in page.inner_text("#issue") and "封筒の中" in page.inner_text("#issue") and page.inner_text("#caseClock").startswith("机の時計　18:45")
    assert page.inner_text("#lesson .otherLetter .thisTag") == "練習1" and page.inner_text("#lesson .thisLetter .thisTag") == "この手紙"
    assert "形と読みは関係ありません" in page.inner_text("#lesson") and page.is_hidden("#gridBox")
    page.click("#teach")
    assert state()["memoRead"] == [1] and page.evaluate("document.activeElement.id") == "teachTitle"
    # Step 1: counted by the desk, most common first. No letter yet on the paper, nor in the DOM (no .plain).
    assert page.inner_text("#lesson .fine") == "手順　1 / 2" and page.inner_text("#teachTitle") == "いちばん多い記号は？"
    assert page.locator(".kb small").all_inner_texts() == ["19", "10", "7", "7", "7", "6", "6", "5", "5", "3", "3", "3", "2", "2", "2", "1", "1", "1"]
    assert page.get_attribute(".keyBars", "aria-label") == "記号ごとの回数。いちばん多い記号は19回、2番目は10回、3番目から5番目は7回。ほかは6回以下です。"
    assert not "".join(letters()) and not page.locator("#gridBox .plain").count() and page.is_hidden("#keyGo")
    assert "いちばん多い記号（19回）は、どの英字だと思う？" in page.inner_text("#keyAsk") and "予想しよう" in page.inner_text("#keyAsk")
    assert page.locator('[data-guess][lang="en"]').all_inner_texts() == ["E", "T", "A"]
    # Hints beside the heading: three steps, the last one closes them. The record keeps the most opened, by move.
    page.click("#keyHelp")
    assert page.inner_text("#keyHint b") == "ヒント 1 / 3" and page.get_attribute("#keyHelp", "aria-expanded") == "true"
    page.click("#keyMoreHint")
    page.click("#keyMoreHint")
    assert page.inner_text("#keyHint b") == "ヒント 3 / 3" and page.inner_text("#keyMoreHint") == "閉じる" and "Eを選ぼう。" in page.inner_text("#keyHint")
    page.click("#keyMoreHint")
    assert page.is_hidden("#keyHint") and page.evaluate("document.activeElement.id") == "keyHelp"
    assert hints() == {"1": {"count": 3}}, hints()
    # Any choice writes E under all 19 copies of the most common symbol. The answer waits for THE (no 予想どおり yet).
    page.click('[data-guess="T"]')
    assert page.inner_text("#keyReply") == "英語でいちばん多く使われる英字は、Eです。この記号の19か所にEを書いて、確かめていきます。"
    assert letters().count("E") == 19 and set(letters()) == {"", "E"} and page.inner_text(".kb.top b") == "E"
    assert page.is_visible("#keyGo") and page.evaluate("document.activeElement.id") == "keyGo"
    page.click('[data-guess="A"]')
    assert letters().count("E") == 19 and page.get_attribute('[data-guess="A"]', "aria-pressed") == "true"
    assert page.get_attribute('[data-guess="T"]', "aria-pressed") == "false"
    page.click("#keyGo")
    # Step 2: the THE slip over row 1.
    assert page.inner_text("#lesson .fine") == "手順　2 / 2" and page.inner_text("#teachTitle") == "THEの札を当てはめよう"
    assert page.evaluate("document.activeElement.id") == "teachTitle" and page.is_hidden("#keyHint")
    assert "当てはめたら、ほかの場所でもTHEと読めるか確かめよう。" in page.inner_text("#lesson .keyGuide")
    assert page.inner_text("#lesson .keyShort") == "紙面の1行目の記号を押しても、札が動きます。"
    # The status line keeps three lines' height, and nothing above or beside the slider moves with it (H3).
    assert page.evaluate("(() => { const s = getComputedStyle(document.getElementById('keyStatus')); return parseFloat(s.minHeight) >= 3 * parseFloat(s.lineHeight) - 1 })()")
    tops = "() => ['keyLess', 'keyMore', 'keyPlace'].map(id => Math.round(document.getElementById(id).getBoundingClientRect().top + scrollY))"
    fixed = None
    third = "3文字目の記号は、Eの記号ではありません。この手紙では、Eはいつも同じ記号です。"
    for at in range(1, 14):
        ramp_dial(page, at)
        said, free = page.inner_text("#keyStatus"), at in (6, 13)
        assert page.is_disabled("#keyPlace") != free and page.get_attribute("#keyDial", "aria-valuetext") == f"1行目の{at}番目から", at
        if free:
            assert said == "ぶつかる記号はありません。ここに当てはめて、確かめてみましょう。" and marked("clash") == [], at
        elif at == 8:
            assert said == "Eの記号が、札のTかHの下に来ています。1つの記号は、1つの英字しか表しません。" and marked("clash") == [7], at
        else:
            # 7, 9 and 10 have both reasons: the line names the third symbol, and only it is marked (E20).
            assert said == third and marked("clash") == [at + 1], (at, said, marked("clash"))
        assert marked("under") == [at - 1, at, at + 1] and marked("pick") == list(range(15)), at
        fixed = fixed or page.evaluate(tops)
        assert page.evaluate(tops) == fixed, at
    # Enter on the slider places nothing (E18): only the button does. The arrow keys move the slip.
    ramp_dial(page, 6)
    page.focus("#keyDial")
    page.keyboard.press("Enter")
    assert not page.locator("#keyResult").count() and not marked("pencil")
    page.keyboard.press("ArrowRight")
    assert page.input_value("#keyDial") == "7" and page.get_attribute("#keyDial", "aria-valuetext") == "1行目の7番目から"
    # A symbol of row 1 on the paper moves the slip there.
    page.click('#gridBox .cell[data-index="5"]')
    assert page.input_value("#keyDial") == "6" and page.is_hidden("#lens")
    page.click("#keyPlace")
    assert page.inner_text("#keyStatus") == "THEと読めるのは、当てはめた所だけでした。正しい位置なら、ほかの場所でもTHEと読めるはずです。ほかの位置も試してみましょう。"
    assert len(marked("pencil")) == 10 and letters().count("T") == 5 and letters().count("H") == 5
    # The same step in English and back: the slip and its pencil letters stay.
    page.click("#lang")
    assert page.inner_text("#teachTitle") == "Place the THE slip" and page.inner_text("#keyStatus").startswith("THE appears only where you placed it.")
    assert len(marked("pencil")) == 10 and page.input_value("#keyDial") == "6"
    page.click("#lang")
    page.click("#keyHelp")
    page.click("#keyMoreHint")
    assert "1行目に2か所あります" in page.inner_text("#keyHint") and hints() == {"1": {"count": 3, "slip": 2}}
    ramp_dial(page, 13)
    assert not marked("pencil") and "T" not in letters()
    page.click("#keyPlace")
    result = page.inner_text("#keyResult")
    assert "ほかの4か所でも、英字の入った記号だけでTHEと読めました。" in result and "予想とは違って、いちばん多い記号はEでした。" in result, result
    assert "予想しよう" in page.inner_text("#keyResult .keyAnswer") and page.evaluate("document.activeElement.id") == "keyResult"
    assert len(marked("hit")) == 15 and len(marked("keyed")) == 36 and page.is_hidden("#keyHint") and not page.locator("#keyDial").count()
    # rB-R1, H29: the history buttons name the key desk's steps, one string for the tooltip and the spoken name.
    back = page.get_attribute("#pageBack", "aria-label")
    assert back == page.get_attribute("#pageBack", "title") and back.startswith("戻る、練習2") and back.endswith("THEの札"), back
    page.click("#keyGo")
    # The desk fills in the rest, a word at a time, and the letter is read (saved, its envelope ticked).
    assert page.inner_text("#teachTitle") == "残りを机が埋める" and page.evaluate("document.activeElement.id") == "teachTitle"
    assert page.locator(".keyWords li").all_inner_texts() == ["SHIPS", "ARE", "NEAR", "CAPE", "DEEP", "FOG", "LIGHT", "LAMP", "WELL", "MY"]
    assert "6番目も" not in page.inner_text("#lesson")
    assert "".join(letters()) == page.evaluate("PAPERS[1].text.toUpperCase().replace(/[^A-Z]/g, '')") and len(marked("keyed")) == 90
    page.wait_for_function("() => document.getElementById('announce').textContent === '残りの記号に英字が入りました。'")
    assert [d["id"] for d in state()["done"]] == [1] and page.locator('[data-doc="1"] .mail i svg').count() == 1
    page.click("#keyGo")
    done = page.inner_text("#lesson")
    assert page.inner_text("#teachTitle") == "手紙が読めました" and "いちばん多い記号はE、何度も出てくる3つの記号はTHEでした。" in done
    assert page.inner_text("#lesson .keyText") == page.evaluate("PAPERS[1].text") and "語のあいだの空白は補いました。" in done
    assert page.get_attribute("#lesson details.translation", "open") is not None and "灯台守から、船の友への返事でした。" in done
    assert page.inner_text("#keyGo").strip() == "練習3　灯台の夜" and not page.locator("#lesson [data-post]").count()
    # A reload opens the read letter; the hints and the note read stay.
    page.reload()
    assert "練習2" in page.inner_text("#resumePlace")
    page.click("#quiet")
    page.wait_for_function("() => !document.body.classList.contains('opening') && !document.body.classList.contains('ignite')")
    assert page.inner_text("#teachTitle") == "手紙が読めました" and hints() == {"1": {"count": 3, "slip": 2}} and state()["memoRead"] == [1]
    # Start over, and THE at 13 at once: the desk tells what 6 would have shown, as it fills in the rest (E21).
    page.click("#keyAgain")
    assert page.inner_text("#teachTitle") == "いちばん多い記号は？" and not "".join(letters())
    page.click('[data-guess="E"]')
    page.click("#keyGo")
    ramp_dial(page, 13)
    page.click("#keyPlace")
    assert "予想どおり、いちばん多い記号はEでした。" in page.inner_text("#keyResult")
    page.click("#keyGo")
    assert "6番目もぶつからない位置だけど、そこではTHEが1か所しか読めないんだ。" in page.inner_text("#lesson .keyGuide")
    # Back: the step before, its paper as it was.
    page.click("#pageBack")
    assert page.inner_text("#teachTitle") == "THEの札を当てはめよう" and page.locator("#keyResult").count() == 1 and len(marked("keyed")) == 36
    assert page.evaluate("document.activeElement.id") == "teachTitle"
    assert not errors, errors
    page.close()
    print("PASS: Practice 2 on the key desk: the note, 18 bars, E written for any guess, the THE slip at 13 places with one marked symbol, Enter places nothing, the decoy in pencil, THE in five places with the answer, the desk's words, the read letter saved and reopened, hints by move, the decoy told when skipped, history names")


def ramp_practice3(browser):
    """Round 4, the ramp (design 3.2, E7, E19): Practice 3, "Night at the lighthouse" (stage 2, homophonic). Its note
    and first step do not tell the twist (no 同音換字, different symbols, a trick; no 50 kinds; only the 20 most common
    bars). The guess may be skipped. The LIGHTHOUSE slip clashes at every place but 4, the status line naming the two
    places in row 1 and the two letters, both places marked; at 4 it fills 40 cells, row 2 reads THE and LIGHT reads in
    rows 4-5, and the answer comes without a lead when there was no guess. TH? keeps its ? until E is tried with the big
    button (43 cells, THE LIGHTHOUSE), then the method is named with its figure. The desk's 16 words, E's eight symbols
    (3 at most, Ink's symbols at 21px) beside H's 11, and the read letter; the key window lists all 50 once it is read.
    After Practice 4, the guide and both guesses recall the telegram. After the case files with Practices 1 and 4
    done, the read letter leads to the finale, with the line on Practices 2 and 3."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    letters = lambda: page.evaluate(RAMP_LETTERS)
    marked = lambda c: page.evaluate(RAMP_MARKED, c)
    ramp_open(page, 2)
    memo = page.inner_text("#senderMemo") + page.inner_text("#lesson")
    for word in ("同音換字", "違う記号", "工夫", "読みにくく", "いくつもの記号", "50"):
        assert word not in memo, word
    assert "記号ばかりの手紙だね。まずは、どの記号がいちばん多いかを数えてみよう。" in memo and "英字に似た形の記号が多くあります" in memo
    assert page.inner_text("#lesson .fine") == "記号の手紙" and page.inner_text("#caseClock").startswith("机の時計　19:00")
    page.click("#teach")
    assert page.inner_text("#lesson .fine") == "手順　1 / 3"
    assert page.locator(".kb small").all_inner_texts() == ["11", "6", "5", "4", "4", "4", "4", "4"] + ["3"] * 12 and page.locator(".kbMore").count() == 1
    assert page.get_attribute(".keyBars", "aria-label") == "記号ごとの回数。いちばん多い記号は11回、2番目は6回、3番目は5回。ほかは4回以下です。"
    assert "50" not in page.inner_text("#lesson") and "英語でいちばん多く使われる英字はEです。いちばん多い記号（11回）は、Eだと思う？" in page.inner_text("#keyAsk")
    page.click("#keyHelp")
    assert page.inner_text("#keyHint b") == "ヒント 1 / 1" and page.inner_text("#keyMoreHint") == "閉じる" and "undefined" not in page.inner_text("#keyHint")
    page.click("#keyMoreHint")
    assert page.is_hidden("#keyHint")
    # No guess: the step goes on all the same.
    page.click("#keyGo")
    pairs = {1: (2, 7, "I", "O"), 2: (2, 7, "L", "H"), 3: (7, 9, "T", "O"), 5: (7, 9, "G", "T"), 6: (7, 9, "I", "H")}
    for at in range(1, 7):
        ramp_dial(page, at)
        if at == 4:
            assert not page.is_disabled("#keyPlace") and marked("clash") == [] and page.inner_text("#keyStatus") == "ぶつかる記号はありません。ここに当てはめて、確かめてみましょう。"
            continue
        a, b, x, y = pairs[at]
        assert page.is_disabled("#keyPlace") and marked("clash") == [a - 1, b - 1], at
        assert page.inner_text("#keyStatus") == f"1行目の{a}番目と{b}番目の同じ記号に、{x}と{y}の2つが入ってしまいます。1つの記号は、いつも同じ英字です。", at
    ramp_dial(page, 4)
    page.click("#keyPlace")
    result = page.inner_text("#keyResult")
    # V2-09: the words that read outside the slip, as the paper frames them (THE in row 2, LIGHT in rows 4-5).
    assert len(marked("keyed")) == 40 and "2行目のTHEと、4〜5行目のLIGHTも、英字の入った記号だけで読めました。" in result, result
    # V1-8: the tag on the answer is for the eyes only.
    assert page.get_attribute("#keyResult .guessCall", "aria-hidden") == "true"
    assert "いちばん多い記号（11回）は、EではなくHでした。" in result and "予想どおり" not in result and "予想とは違って" not in result
    assert page.locator(".keyProof .signStrip").evaluate_all("els => els.map(e => e.getAttribute('aria-label'))") == \
        ["2行目の3つの記号：T、H、E", "4行目から5行目の5つの記号：L、I、G、H、T"]
    assert "じゃあ、Eの記号はどこだろう。" in result and marked("hit") == [21, 22, 23, 56, 57, 58, 59, 60]
    page.click("#keyGo")
    assert page.inner_text("#lesson .fine") == "手順　3 / 3" and page.inner_text("#teachTitle") == "TH?の?は？"
    row = letters()
    assert "".join(c or "." for c in row[:15]) == "TH?LIGHTHOUSE.." and row.count("?") == 1 and row[77] == row[133] == "", row[:15]
    assert page.get_attribute(".keyTwo", "aria-label") == "1行目の3番目の記号：まだわからない。1行目の13番目の記号：E。"
    assert page.get_attribute("#keyTry", "aria-label") == "1行目の3番目にEを入れて確かめる" and not page.locator("#lesson .keyNamed").count()
    assert page.evaluate("document.getElementById('keyTry').getBoundingClientRect().height") >= 44 and "?は、Eだと思う？" in page.inner_text("#keyAsk")
    # The same tag on a question is heard (V1-8 hides it on answers only).
    assert page.get_attribute("#keyAsk .guessCall", "aria-hidden") is None
    page.click('[data-th="no"]')
    assert page.inner_text("#keyReply") == "Eを入れて、1行目が読めるか確かめよう。" and page.evaluate("document.activeElement.id") == "keyTry"
    page.click("#keyTry")
    row = letters()
    assert len(marked("keyed")) == 43 and row[2] == row[77] == row[133] == "E"
    answer = page.inner_text("#keyResult .keyAnswer").replace("\xa0", " ")
    assert "予想とは違って、1行目は、THE LIGHTHOUSEと読めました。形の違う記号も、Eを表していました。" in answer, answer
    assert page.inner_text("#lesson .keyNamed figcaption") == "同音換字：1つの英字に、いくつもの記号を使う" and page.is_disabled('[data-th="no"]')
    page.click("#keyGo")
    assert page.locator(".keyWords li").all_inner_texts() == ["STANDS", "ON", "CAPE", "EVERY", "EVENING", "GO", "UP", "THE", "STAIRS", "TO", "LAMP", "TONIGHT", "FOG", "OVER", "WAVES", "BY"]
    assert page.get_attribute(".keySplit .eBars", "aria-label") == "Eを表す8種類の記号の回数：3回、3回、3回、2回、2回、2回、2回、2回。Hを表す記号の回数：11回。"
    assert page.inner_text(".keySplit figcaption") == "Eの19か所は、8種類の記号に分かれていました。"
    assert page.evaluate("getComputedStyle(document.querySelector('.keySplit .eCol .ideogram')).width") == "21px"
    assert "どの記号も3回までだから、数えるだけではEが見つからなかったんだね。" in page.inner_text("#lesson")
    page.click("#keyGo")
    done = page.inner_text("#lesson")
    assert "いちばん多い記号はEではなく、Hでした。" in done and "灯台守は、Eをいくつもの記号に分けていました。" in done and "前の手紙は" not in done
    assert page.inner_text("#keyGo").strip() == "練習4　電信の記録"
    # Read, the key window lists all 50 symbols, read by the characters used to copy them out (R4-1).
    page.click("#inspect")
    assert page.locator("#boxBody .keys > span").count() == 50
    assert page.text_content("#boxBody p.sr") == "記号は、書き写しに使う英字や数字で読みます（画面の形と違うこともあります）。"
    page.click("#close")
    page.click("#pageBack")
    page.set_viewport_size({"width": 360, "height": 800})
    assert page.evaluate("getComputedStyle(document.querySelector('.keySplit .eCol .ideogram')).width") == "18px"
    page.set_viewport_size({"width": 390, "height": 844})
    # After Practice 4: the guide and both guesses recall the telegram (E7).
    ramp_open(page, 2, {**PRACTICE_READY, "stage": 2, "done": [{"id": 5, "date": "2026-12-19"}]})
    assert "電信と同じ記号の手紙だね。練習4の対応表を思い出しながら、読んでいこう。" in page.inner_text("#senderMemo")
    page.click("#teach")
    assert "練習4の電信では、1つの英字に形の違う記号をいくつも使っていました。いちばん多い記号（11回）は、Eだと思う？" in page.inner_text("#keyAsk")
    page.click('[data-guess="yes"]')
    page.click("#keyGo")
    ramp_dial(page, 4)
    page.click("#keyPlace")
    assert "予想とは違って、いちばん多い記号（11回）は、EではなくHでした。" in page.inner_text("#keyResult")
    page.click("#keyGo")
    assert "練習4の電信にも、この記号がありました。?は、Eだと思う？" in page.inner_text("#keyAsk")
    page.click("#keyTry")
    answer = page.inner_text("#keyResult .keyAnswer").replace("\xa0", " ")
    assert "1行目は、THE LIGHTHOUSEと読めました。練習4と同じく、形の違う記号もEを表していました。" in answer and "予想" not in answer.replace("予想しよう", ""), answer
    # After the case files, with Practices 1 and 4 done: the read letter leads to the finale (E19), with the line on 2 and 3.
    ramp_open(page, 2, {**FINALE_READY, "stage": 2, "memoRead": [2]})
    page.click('[data-guess="no"]')
    page.click("#keyGo")
    ramp_dial(page, 4)
    page.click("#keyPlace")
    page.click("#keyGo")
    page.click("#keyTry")
    page.click("#keyGo")
    page.click("#keyGo")
    assert page.inner_text("#keyGo").strip() == "最終章へ　Z340をもう一度開く"
    assert page.inner_text("#lesson .afterNote") == "練習2・3（記号を英字に戻す練習）は、封筒からいつでも開けます。"
    page.click("#keyGo")
    page.wait_for_selector('[data-p="19"]')
    assert page.evaluate("document.body.dataset.stage") == "6"
    assert not errors, errors
    page.close()
    print("PASS: Practice 3 on the key desk: a note with no twist, 20 bars, a guess to skip, the LIGHTHOUSE slip with the places of each clash, 40 cells and row 2's THE, TH? tried with E and named, the desk's words and E's eight symbols, the read letter and its 50-symbol key, the telegram recalled after Practice 4, the finale after the case files")


def ramp_no_leak(browser):
    """Round 4, the ramp (design 3.4, 5.3, 5.7, E1, E4, E20): in Practices 2 and 3 no letter is on the page before it
    is found. The paper's letter lines, the key window, the magnifier (its line, its speech and its buttons) and the
    labels hold only the letters found so far: none before Practice 2's first choice (the key window says so), a pencil
    letter is not listed, Practice 3's TH? symbol has no E before E is tried, and no paper holds .plain. The magnifier
    names a cell's letter once found (英字 E, 鉛筆の英字 T) and says 英字はまだ until then. The words that would answer a
    guess are not on the page before it, in Japanese or in English (同音換字, several symbols, symbols for E,
    homophonic, different symbols, 50 kinds). Practice 2's key window reads its symbols by their shape names."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    letters = lambda: page.evaluate(RAMP_LETTERS)
    def key_window():
        page.click("#inspect")
        text = page.inner_text("#boxBody")
        names = page.locator("#boxBody .keys .sr").all_text_contents()
        how = page.locator("#boxBody p.sr").all_text_contents()
        page.click("#close")
        return text, names, how
    def lens(i):
        page.click(f'#gridBox .cell[data-index="{i}"]')
        said = (page.inner_text("#lens strong"), page.locator("#lens .loupe button").evaluate_all("bs => bs.map(b => b.getAttribute('aria-label'))"), page.inner_text("#announce"))
        page.click("#unmark")
        return said
    ramp_open(page, 1, {**PRACTICE_READY, "memoRead": []})
    page.click("#teach")
    assert not "".join(letters()) and not page.locator("#gridBox .plain").count()
    # Before the first choice the key window says no symbol has a letter yet.
    text, names, how = key_window()
    assert "まだ、英字がわかった記号はありません。" in text and not names and not how, text
    place, buttons, said = lens(7)
    assert "英字はまだ" in place and "英字はまだ" in said and all(b.endswith("英字はまだ") for b in buttons), (place, buttons, said)
    page.click('[data-guess="E"]')
    place, buttons, said = lens(7)
    assert "英字 E" in place and "英字 E" in said and "8番、英字 E" in buttons, (place, buttons)
    text, names, how = key_window()
    assert "英字がわかった記号だけを並べています。" in text and names == ["星"] and how == ["記号は、形の名前で読みます。"], (text, names, how)
    page.click("#keyGo")
    ramp_dial(page, 6)
    page.click("#keyPlace")
    # A pencil letter outside row 1 (a symbol of row 1 would move the slip instead).
    place, buttons, said = lens(16)
    assert "鉛筆の英字 T" in place and "鉛筆の英字 T" in said, (place, said)
    text, names, how = key_window()
    assert names == ["星"], names
    assert not page.locator("#gridBox .plain").count()
    # Practice 2 in English: shape names in the key window.
    page.click("#lang")
    text, names, how = key_window()
    assert names == ["star"] and how == ["Symbols are read by the names of their shapes."], (names, how)
    page.click("#lang")
    # Practice 3: no word for its answers before them, in either language; the TH? symbol has no E until tried.
    for lang in ("ja", "en"):
        ramp_open(page, 2, {**PRACTICE_READY, "lang": lang, "memoRead": []})
        seen = []
        seen.append(page.inner_text("#senderMemo") + page.inner_text("#lesson"))
        page.click("#teach")
        assert not "".join(letters())
        seen.append(page.inner_text("#lesson") + page.get_attribute(".keyBars", "aria-label") + page.get_attribute("#gridBox", "aria-label"))
        page.click("#keyHelp")
        seen.append(page.inner_text("#keyHint"))
        page.click('[data-guess="yes"]')
        seen.append(page.inner_text("#keyReply"))
        page.click("#keyGo")
        for at in range(1, 7):
            ramp_dial(page, at)
            seen.append(page.inner_text("#keyStatus"))
        page.click("#keyHelp")
        page.click("#keyMoreHint")
        page.click("#keyMoreHint")
        seen.append(page.inner_text("#keyHint"))
        ramp_dial(page, 4)
        page.click("#keyPlace")
        page.click("#keyGo")
        seen.append(page.inner_text("#lesson") + page.get_attribute(".keyTwo", "aria-label"))
        page.click("#keyHelp")
        seen.append(page.inner_text("#keyHint"))
        row = letters()
        assert row[2] == "?" and row[77] == row[133] == "", row[:15]
        text, names, how = key_window()
        assert len(names) == 9 and "2" not in names, names
        seen.append(text)
        place, buttons, said = lens(2)
        assert ("英字はまだ" if lang == "ja" else "no letter yet") in said, said
        before = " ".join(seen)
        for word in (("同音換字", "いくつもの記号", "形の違う記号もE", "50種類") if lang == "ja" else
                     ("homophonic", "Homophonic", "several symbols", "symbols for E", "different symbols", "50 symbols")):
            assert word not in before, (lang, word)
        assert " sign" not in before.lower(), lang
        page.click('[data-th="yes"]')
        page.click("#keyTry")
        named = page.inner_text("#keyResult")
        assert ("同音換字" if lang == "ja" else "Homophonic substitution") in named, named
    # E1 (design 3.3, the owner's decision 4): on Practice 4's way for a player who has not met homophonic substitution,
    # the key window cannot be opened from the sender's note, and once open it lists only the symbols opened with the
    # ?: none before the first, P after it, nothing for E and no second P while the guess on the second P is open.
    def opened():
        page.click("#inspect")
        out = [e.split("→")[-1].strip() for e in page.locator("#boxBody .keys > span").all_inner_texts()]
        page.click("#close")
        return out
    for lang in ("ja", "en"):
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                      {**PRACTICE_READY, "lang": lang, "telegramOpened": False, "done": [{"id": 4, "date": "2026-12-20"}]})
        page.reload()
        page.click("#quiet")
        page.click('[data-doc="5"]')
        page.wait_for_selector("#senderMemo")
        assert page.is_hidden("#inspect")
        page.click('[data-across="yes"]')
        assert page.is_hidden("#inspect")
        page.click("#teach")
        page.wait_for_selector("#graph .bar")
        assert opened() == []
        page.click('[data-p="17"]')
        assert opened() == []
        page.click('[data-decode="0"]')
        assert opened() == ["P"] and page.locator("[data-twin]").count() == 2
        assert "→ E" not in page.inner_text("#reading")
    assert not errors, errors
    page.close()
    print("PASS: Practices 2 and 3 keep every letter off the page until it is found: the paper, the key window (shape names in Practice 2), the magnifier, the labels; no word for an answer before its guess, in Japanese or English")


def case_round4_s1(browser):
    """Round 4, case files (S1). The words follow the four practices (ctx.lessons = [Practice 1, 2, 3, 4]): Z408 and
    Z32 refer to the practice where homophonic substitution was met (3, else 4) and counting to Practice 2; the KILL
    slip's line and hint 1 follow Practices 2 and 3; before the finale only Practices 1 and 4 are suggested (4.1, 4.6).
    Bettye's opening I comes after the choice (H7), KI?L says why (H8), the start note says what the full text shows and
    that the scans stay (H13), the archive opens at its list with the item seen last marked (H19), hint 2 is a clue in
    row 1 and the slip's line says the page moves it (H22), MAD is an American humor magazine (H24), Z13 answers after
    three kinds and Z32 says it is not a hunt on the map (H25), the strip of days is for Z340 and is answered (H26), and
    Z32's stamp and count (rA-R7, V3-19)."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=True)
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    fits = lambda: page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    def at(scene, progress, done=(), lang="ja", parts=0, **extra):
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                      {**PRACTICE_READY, "lang": lang, "done": [{"id": n, "date": "2026-12-20"} for n in done], "caseProgress": progress,
                       "resumeCase": True, "caseView": {"at": scene, "parts": parts}, **extra})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector("#caseTitle")

    # H13: before the real letters, the full text's first letter in one sentence, then the summary's note (は, not も).
    at("intro", 0)
    note = page.inner_text("#startBriefNote")
    assert note.startswith("全文にすると、1通目では、人を殺すのが楽しいと書いた英文をそのまま読みます。この設定にすると、") and "原紙の写真は、この設定でもそのまま表示します。" in note, note
    # Z408 by practice: which practice the method is referred to, the KILL slip's line, hint 1.
    for done, same, slip, e3 in (((), 0, False, False), ((1,), 0, True, False), ((2,), 3, True, True), ((5,), 4, False, False),
                                 ((4, 5), 4, False, False), ((4, 1, 2, 5), 3, True, True)):
        at("crib", 1, done)
        preface = page.inner_text(".casePreface")
        assert (f"これは、練習{same}と同じ同音換字です。" in preface) if same else ("この方法を、同音換字と呼びます" in preface and "練習" not in preface), (done, preface)
        # H7: the words Bettye guessed, not where I goes; that comes after the choice.
        assert "I（私は）とKILL（殺す）という語が出てくる" in preface and "始まり" not in preface and "始まる" not in preface, preface
        page.click("#writeI")
        status = page.inner_text("#killStatus")
        assert status.startswith("ベティも、手紙の文はIで始まると考えたと伝えられています。") and "14か所" in status, status
        say = page.inner_text("#cribSay")
        assert ("練習と同じように" in say) == slip and ("書き出しの1行目で" in say) != slip, (done, say)
        # H22: the line under the slider, for the eyes (the page is hidden from screen readers), and the shortcut works.
        assert page.inner_text(".slipTip") == "紙面の1行目の記号を押しても、札が動きます。" and page.get_attribute(".slipTip", "aria-hidden") == "true"
        assert page.evaluate("(() => { const d = document.querySelector('.killDial').getBoundingClientRect(), t = document.querySelector('.slipTip').getBoundingClientRect(), p = document.getElementById('placeKill').getBoundingClientRect(); return d.bottom <= t.top && t.bottom <= p.top })()")
        page.click('.z408 .zc.pick[data-i="6"]')
        assert page.input_value("#killDial") == "7" and page.get_attribute("#killDial", "aria-valuetext") == "1行目の7番目から"
        page.click("#cribHelp")
        hints = []
        for _ in range(3):
            hints.append(page.inner_text("#cribHint p"))
            page.click("#cribMore")
        assert ("練習3のEのように" in hints[0]) == e3 and "同じ記号とは限らない" in hints[0], hints[0]
        assert hints[1] == "1行目では、2番目と9番目、4番目と6番目が同じ記号だよ。片方にKILLの英字が入ると、もう片方にも同じ英字が入る。書き出しが英語らしく読める位置を探そう。", hints[1]
        assert hints[2] == "1行目の6番目の記号から当てはめてみよう。"
    # H22's clue holds: at 6, the pairs put L on symbol 2 and K on symbol 4, so row 1 opens I L?K? KILL.
    page.locator("#killDial").fill("6")
    page.click("#placeKill")
    row = page.evaluate("[...document.querySelectorAll('.z408 .zc')].slice(0, 9).map(c => c.lastElementChild.textContent || '?').join('')")
    assert row == "IL?K?KILL", row
    # H8: the narrow note gives the reason.
    assert page.inner_text(".proofNote") == "Kの記号はいつも同じですが、Lの記号はいくつもあります。4行目のKI?LもKILLと読めそうなので、?はLを表す3つ目の記号です。"
    assert fits()
    # H26: the strip is kept for Z340, and answered after it; the return names the count. One name, 回答 (rA-R8).
    at("hardens", 2)
    body = page.inner_text("#caseLead + p")
    assert "2人の回答は、8日後の1969年8月8日にクロニクル紙に届きました。届くまでの日数を、下の帯で数えておきましょう。あとでZ340と比べます。" in body and "解読結果" not in body, body
    assert page.evaluate("document.querySelector('.newsDays').compareDocumentPosition(document.querySelector('.stripAnswer')) & 4")
    assert page.inner_text(".stripAnswer") == "回答が届いたのは、クロニクル紙に暗号が載ってから6日後でした。「1週間ほどで解いた」という話と、日付は食い違いません。"
    assert not re.search("8月[45]日", page.inner_text("#story")), "no solving date"
    at("return", 8, stamps=15)
    assert page.inner_text("#caseLead + p").startswith("さっき数えたとおり、ハーデン夫妻の回答は、Z408の投函から8日後に届きました。")
    # 4.1, 4.6: before the finale, Practice 1 then Practice 4 are suggested; Practices 2 and 3 never are.
    for done, suggestion in (((), "練習1へ"), ((4,), "練習4へ"), ((1, 2), "練習1へ"), ((4, 1, 2), "練習4へ"), ((5,), "練習1へ"), ((4, 5), None)):
        at("return", 8, done, stamps=15)
        if suggestion:
            assert page.inner_text("#casePractice").strip() == suggestion, (done, page.inner_text("#casePractice"))
            assert page.inner_text("#caseAdvice") == "最終章では、練習1と練習4で学ぶ、読む順番の見つけ方を使います。先にすませると、迷わずに進めます。"
        else:
            assert not page.locator("#casePractice, #caseAdvice").count(), done
    at("return", 8, (4,), stamps=15)
    page.click("#casePractice")
    assert page.evaluate("document.body.dataset.stage") == "5" and page.is_hidden("#story")
    # H24, H25: MAD in words; Z13 answers once three kinds have letters.
    at("name", 4)
    page.click("#nameTry summary")
    for k, ch in enumerate("ABC"):
        page.locator(".nk input").nth(k).fill(ch)
        assert (page.inner_text("#nameStatus") != "") == (k == 2), k
    assert page.inner_text("#nameStatus").startswith("この13文字に合う名前は、いくらでも作れます。")
    page.click("#tryNeuman")
    assert "アメリカのユーモア雑誌『MAD』のマスコットの名前で、実在の人ではありません。" in page.inner_text("#nameStatus")
    # H25: before the map, it is not a hunt on the map. rA-R7, V3-19: the stamp by its name; the count "n / m".
    at("letter", 6)
    assert page.inner_text("#caseLead + p").endswith("この机では、地図で場所を探すのではなく、暗号の記号を調べます。")
    for done, method, counting in (((), "（同音換字）", "、数えても"), ((1,), "（同音換字）", "、練習2のように数えても"), ((2,), "（練習3の同音換字）", "、数えても"),
                                   ((4, 5), "（練習4の同音換字）", "、数えても"), ((4, 1, 2, 5), "（練習3の同音換字）", "、練習2のように数えても")):
        at("map", 7, done)
        notes = page.inner_text(".caseNotes")
        assert method in notes and counting in notes, (done, notes)
    assert "調べ終えたら「調査済」の印を押して、Z340に戻ろう。" in page.inner_text(".caseNotes .speech")
    at("map", 7, lang="en")
    page.click("#signHunt summary")
    page.click(".hc[data-k='0']")
    assert page.inner_text("#mapHuntTally") == "Symbols that appear twice · Found 1 / 3"
    # H19: the top bar's Archive opens the list. An item opens from it; its heading leads back to the list, where the
    # item seen last is marked and focused. The guide opened there leads back to the list. A scan in the case files
    # still opens its own item.
    at("intro", 1, parts=1)
    page.click("#archive")
    # Z408 is not read yet (caseProgress 1): the six items only, no shelf of keys (key archive design 7.2).
    assert page.inner_text("#boxTitle") == "資料箱" and page.locator("#boxBody .shelfList [data-archive]").count() == 6
    assert not page.locator("#boxBody .keyShelf, #boxBody .shelfHead").count()
    assert not page.locator("#showScans, #scan, .lastSeen, #catalogTop").count() and page.inner_text("#event") == "事件の背景と遊び方"
    page.click('[data-archive="0"]')
    page.click("#showScans")
    page.click('[data-part="1"]')
    assert page.inner_text("#catalogTop b") == "Z408・第2部"
    page.click("#catalogTop")
    assert page.locator("#boxBody .shelfList").count() == 1 and page.evaluate("document.activeElement.dataset.archive") == "0"
    assert page.locator('[data-archive="0"] .lastSeen').inner_text() == "前に見た" and page.locator(".lastSeen").count() == 1
    page.click('[data-archive="0"]')
    assert page.inner_text("#catalogTop b") == "Z408・第2部" and page.locator("#scan").count() == 1
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    page.click("#archive")
    assert page.locator("#boxBody .shelfList").count() == 1 and page.locator('[data-archive="0"] .lastSeen').count() == 1
    page.click("#event")
    page.click("#shelfBack")
    assert page.locator("#boxBody .shelfList").count() == 1 and page.evaluate("document.activeElement.id") == "event"
    page.keyboard.press("Escape")
    page.wait_for_selector("#box", state="hidden")
    at("map", 7)
    page.click("#parked")
    assert page.inner_text("#catalogTop b") == "Z340" and not page.locator("#boxBody .shelfList").count()
    page.keyboard.press("Escape")
    assert fits() and not errors, errors
    page.close()
    print("PASS: round 4 case files: practices 1-4 in the words, Practices 1 and 4 before the finale, Bettye's I after the choice, KI?L, the start note, the archive's list, KILL's hint 2 and the slip's line, MAD, Z13 after three kinds, Z32, the strip answered and kept for Z340")


def case_round4_s1_engines(pw):
    """Round 4, case files in Firefox and WebKit at 320 (Japanese): no number is parted from its unit (V4-5, the case
    files' share) in the scenes that had splits, and the archive's list fits with its mark."""
    split = """() => [...document.querySelectorAll('#story .unbroken, #box .unbroken')].filter(e => e.getClientRects().length > 1).map(e => e.textContent)"""
    for name in ("firefox", "webkit"):
        browser = getattr(pw, name).launch()
        page = browser.new_page(locale="ja-JP", viewport={"width": 320, "height": 640}, reduced_motion="reduce", has_touch=name == "webkit")
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        for scene, progress in (("crib", 1), ("hardens", 2), ("name", 4), ("nameNote", 5), ("letter", 6), ("map", 7), ("return", 8)):
            page.goto(URL)
            page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                          {**PRACTICE_READY, "caseProgress": progress, "stamps": 15, "resumeCase": True, "caseView": {"at": scene, "parts": 0}})
            page.reload()
            page.click("#quiet")
            page.wait_for_selector("#caseLead")
            if scene == "crib":
                page.click("#writeI")
                page.locator("#killDial").fill("6")
                page.click("#placeKill")
            if scene == "name":
                page.click("#nameTry summary")
                for k, ch in enumerate("ABC"):
                    page.locator(".nk input").nth(k).fill(ch)
                page.click("#tryNeuman")
            if scene == "map":
                page.click("#signHunt summary")
                check_map_card(page)
                page.click(".hc[data-k='0']")
            assert not page.evaluate(split), (name, scene, page.evaluate(split))
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (name, scene)
            # The units that split in round 4 (V4-5) are kept whole now.
            kept = page.locator("#story .unbroken").all_text_contents()
            want = {"crib": ["6か所", "2種類", "17行目"], "hardens": ["8日後", "4か所", "6日後"], "name": ["3文字目", "11文字目"], "nameNote": ["13個"], "letter": ["32個"], "map": ["26種類"], "return": ["8日後", "51年", "3人"]}[scene]
            assert all(any(w in k for k in kept) for w in want), (name, scene, want, kept)
        page.click("#archive")
        page.click('[data-archive="3"]')
        page.click("#catalogTop")
        box = page.evaluate("(() => { const b = document.getElementById('boxBody'), m = document.querySelector('.lastSeen').getBoundingClientRect(), d = document.querySelector('[data-archive=\"3\"]').getBoundingClientRect(); return [b.scrollWidth <= b.clientWidth, m.left >= d.left && m.right <= d.right] })()")
        assert box == [True, True], (name, box)
        assert not errors, errors
        page.close()
        browser.close()
    print("PASS: round 4 case files in Firefox and WebKit at 320: numbers keep their units, the archive's list fits with its mark")


def ramp_route(browser):
    """Round 4, design 5.7 ramp_route (5.1, 5.5, E5, E7, E19, D14). A fresh player goes Practice 1 → 2 → 3 → 4 → the case
    files by the button under each read letter (#nextLetter, #keyGo), each opened with its title focused, the envelope
    marked current, the desk clock (18:30, 18:45, 19:00, 19:15), the window's hour (sea, dusk, evening, telegram) and the
    stars growing brighter (.33, .55, .78, .86); the telegram after Practice 3 uses Practice 3's key, with no ? to open.
    After the case files with no practice solved, Practice 1 leads to Practice 4, then the finale, each with the line on
    Practices 2 and 3. Practice 3 opened from its envelope by a player past the case files with Practices 1 and 4 (done
    [4, 5]) recalls the telegram in both guesses and leads to the finale (E7, E19). Practice 2 opened from its envelope
    after the finale's dawn has no dawn sky, and a reload right after opening it reopens it (E5)."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    store = lambda v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    state = lambda: json.loads(page.evaluate("localStorage.getItem('hlo.solverstable.preview.1')"))
    look = """() => ({stage: document.body.dataset.stage, clock: document.getElementById('caseClock').innerText,
      hour: document.body.dataset.hour, stars: getComputedStyle(document.querySelector('.stars')).opacity,
      dawn: document.body.classList.contains('dawn'), focus: document.activeElement.id,
      title: document.getElementById('paperTitle').innerText,
      current: [...document.querySelectorAll('#letters [aria-current]')].map(b => b.id || b.dataset.doc)})"""

    def enter():
        page.click("#quiet")
        page.wait_for_function("() => !document.body.classList.contains('opening') && !document.body.classList.contains('ignite')")

    def at_chapter(doc, title, clock, hour, stars):
        v = page.evaluate(look)
        assert v == {"stage": doc, "clock": "机の時計　" + clock, "hour": hour, "stars": stars, "dawn": False,
                     "focus": "paperTitle", "title": title, "current": [doc]}, v
        assert state()["stage"] == int(doc)

    def p1(next_label):
        for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]', "#skip"):
            page.click(sel)
        assert page.inner_text("#nextLetter").strip() == next_label, page.inner_text("#nextLetter")

    def p2():
        page.click('[data-guess="E"]')
        page.click("#keyGo")
        ramp_dial(page, 13)
        page.click("#keyPlace")
        page.click("#keyGo")
        page.click("#keyGo")
        assert page.inner_text("#teachTitle") == "手紙が読めました"

    def p3(guess="yes"):
        page.click(f'[data-guess="{guess}"]')
        page.click("#keyGo")
        ramp_dial(page, 4)
        page.click("#keyPlace")
        page.click("#keyGo")
        page.click("#keyTry")
        page.click("#keyGo")
        page.click("#keyGo")
        assert page.inner_text("#teachTitle") == "手紙が読めました"

    page.goto(URL)
    store({**PRACTICE_READY, "telegramOpened": False})
    page.reload()
    enter()
    at_chapter("4", "海からの便り", "18:30", "sea", "0.33")
    p1("練習2　灯台からの返事")
    assert not page.locator("#after .afterNote").count()
    page.click("#nextLetter")
    at_chapter("1", "灯台からの返事", "18:45", "dusk", "0.55")
    assert page.is_visible("#senderMemo") and page.is_hidden("#playback")
    page.click("#teach")
    p2()
    assert page.inner_text("#keyGo").strip() == "練習3　灯台の夜" and not page.locator("#lesson .afterNote").count()
    page.click("#keyGo")
    at_chapter("2", "灯台の夜", "19:00", "evening", "0.78")
    page.click("#teach")
    assert "練習2では、いちばん多い記号がEでした。この手紙でも、いちばん多い記号（11回）はEだと思う？" in page.inner_text("#keyAsk")
    p3()
    assert page.inner_text("#keyGo").strip() == "練習4　電信の記録"
    page.click("#keyGo")
    at_chapter("5", "電信の記録", "19:15", "telegram", "0.86")
    # After Practice 3: the same key as Practice 3's, the guess on reading across, then no ? to open.
    assert "練習3の『灯台の夜』と同じ対応表だね。" in page.inner_text("#senderMemo")
    page.click('[data-across="no"]')
    page.click("#teach")
    page.wait_for_selector("#graph .bar")
    page.click('[data-p="17"]')
    assert not page.locator("[data-decode]").count() and "".join(page.locator("#reading .signalRow b").all_text_contents()) == "PEOPLEON"
    for sel in ('[data-p="13"]', '[data-choice="17"]', "#skip"):
        page.click(sel)
    assert page.inner_text("#nextLetter").strip() == "事件編　4通の暗号文へ"
    assert page.locator("#after .afterNote").all_inner_texts() == ["事件編の1通目でも、練習3と同じように、語を当てはめて読みます。"]
    assert [d["id"] for d in state()["done"]] == [4, 1, 2, 5] and state()["memoRead"] == [1, 2]
    page.click("#nextLetter")
    page.wait_for_selector("#caseTitle")
    assert page.inner_text("#caseTitle") == "ここからは、本当にあった事件です" and page.evaluate("document.activeElement.id") == "caseTitle"
    assert page.get_attribute("#dossiers", "aria-current") == "step"
    ticked = "() => [...document.querySelectorAll('#letters > .letter')].map(b => !!b.querySelector('.mail i svg'))"
    assert page.evaluate(ticked)[:4] == [True, True, True, True], page.evaluate(ticked)

    # D14, 5.1: after the case files with no practice solved, Practice 1 leads to Practice 4, then to the finale.
    store({**FINALE_READY, "done": [], "stage": 4})
    page.reload()
    enter()
    p1("練習4　電信の記録")
    line = "練習2・3（記号を英字に戻す練習）は、封筒からいつでも開けます。"
    assert page.locator("#after .afterNote").all_inner_texts() == [line]
    page.click("#nextLetter")
    assert page.evaluate("document.body.dataset.stage") == "5" and page.evaluate("document.activeElement.id") == "paperTitle"
    # The case files' furthest scene sets the desk clock for every practice opened after them (deskHour).
    assert page.inner_text("#caseClock").startswith("机の時計　03:00")
    for sel in ('[data-p="17"]', '[data-p="13"]', '[data-choice="17"]', "#skip"):
        page.click(sel)
    assert page.inner_text("#nextLetter").strip() == "最終章へ　Z340をもう一度開く" and line in page.inner_text("#after")

    # E7, E19: Practice 3 from its envelope, past the case files with Practices 1 and 4 done.
    store({**FINALE_READY, "stage": 4})
    page.reload()
    enter()
    page.click('[data-doc="2"]')
    assert page.evaluate("document.activeElement.id") == "paperTitle" and page.get_attribute('[data-doc="2"]', "aria-current") == "step"
    assert "電信と同じ記号の手紙だね。練習4の対応表を思い出しながら、読んでいこう。" in page.inner_text("#senderMemo")
    page.click("#teach")
    assert "練習4の電信では、1つの英字に形の違う記号をいくつも使っていました。いちばん多い記号（11回）は、Eだと思う？" in page.inner_text("#keyAsk")
    page.click('[data-guess="yes"]')
    page.click("#keyGo")
    ramp_dial(page, 4)
    page.click("#keyPlace")
    page.click("#keyGo")
    assert "練習4の電信にも、この記号がありました。?は、Eだと思う？" in page.inner_text("#keyAsk")
    page.click("#keyTry")
    page.click("#keyGo")
    page.click("#keyGo")
    assert page.inner_text("#keyGo").strip() == "最終章へ　Z340をもう一度開く"
    assert page.inner_text("#lesson .afterNote") == line
    page.click("#keyGo")
    page.wait_for_selector('[data-p="19"]')
    assert page.evaluate("document.body.dataset.stage") == "6"

    # E5: Practice 2 from its envelope after the finale's dawn: no dawn sky; a reload right after reopens it.
    store({**FINALE_READY, "done": [{"id": n, "date": "2026-12-20"} for n in (4, 5, 6)]})
    page.reload()
    enter()
    for sel in ('[data-p="19"]', "#commit", "#skip"):
        page.click(sel)
    assert page.evaluate("document.body.classList.contains('dawn')")
    page.click('[data-doc="1"]')
    v = page.evaluate(look)
    assert v["stage"] == "1" and not v["dawn"] and v["focus"] == "paperTitle" and v["title"] == "灯台からの返事", v
    assert page.is_visible("#senderMemo") and state()["stage"] == 1
    page.reload()
    assert "練習2" in page.inner_text("#resumePlace")
    enter()
    assert page.evaluate("document.body.dataset.stage") == "1" and page.inner_text("#paperTitle") == "灯台からの返事"
    assert page.is_visible("#senderMemo") and not page.evaluate("document.body.classList.contains('dawn')")
    assert not errors, errors
    page.close()
    print("PASS: the ramp's route: Practice 1 → 2 → 3 → 4 → the case files by the read letters' buttons, four clocks, windows and stars, Practice 3's key in the telegram; after the case files Practice 1 → 4 → the finale with the line on 2 and 3; Practice 3 recalls the telegram there and leads to the finale; Practice 2 after dawn, reloaded")


def ramp_save(browser):
    """Round 4, design 5.7 ramp_save (5.2, E2, E5, E18). An old record (the telegram open, Practices 1 and 4 done) loads
    with Practices 2 and 3 open and nothing lost. The steps of Practices 2 and 3 are not saved: a reload in the middle
    starts again from step 1 (the note read), a solved one from the read letter; the hints kept by move stay. The
    history goes back and forward through every scene of the key desk with its paper as it was (letters, ?, marks) and
    the heading focused. A language switch keeps the scene, the slip, the ? and the letters; the record is erased with
    memoRead and keyHints."""
    page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page.set_default_timeout(7000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    store = lambda v: page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", v)
    state = lambda: json.loads(page.evaluate("localStorage.getItem('hlo.solverstable.preview.1')"))
    letters = lambda: "".join(c or "." for c in page.evaluate(RAMP_LETTERS))

    def enter():
        page.click("#quiet")
        page.wait_for_function("() => !document.body.classList.contains('opening') && !document.body.classList.contains('ignite')")

    # An old record: no memoRead, no keyHints, the telegram open with Practices 1 and 4 done.
    old = {k: v for k, v in PRACTICE_READY.items()}
    old.update({"lang": "en", "stage": 5, "brief": True, "caseProgress": 3, "stamps": 1,
                "done": [{"id": 4, "date": "2026-12-19"}, {"id": 5, "date": "2026-12-19"}], "trials": {"5": [13, 17]}})
    page.goto(URL)
    store(old)
    page.reload()
    assert "Practice 4" in page.inner_text("#resumePlace")
    enter()
    s = state()
    assert s["stage"] == 5 and s["lang"] == "en" and s["brief"] is True and s["caseProgress"] == 3 and s["trials"]["5"] == [13, 17]
    assert [d["id"] for d in s["done"]] == [4, 5] and s["memoRead"] == [] and s["keyHints"] in ({}, {"1": {}, "2": {}}), s
    page.click('[data-doc="2"]')
    assert page.evaluate("document.body.dataset.stage") == "2" and page.is_visible("#senderMemo")

    # Practice 3: every scene, then back and forward through all of them.
    store({**PRACTICE_READY, "stage": 2, "memoRead": [2]})
    page.reload()
    enter()
    scenes = []

    def keep():
        scenes.append((page.inner_text("#teachTitle"), letters(), page.evaluate(RAMP_MARKED, "keyed")))

    keep()
    page.click('[data-guess="no"]')
    page.click("#keyGo")
    keep()
    ramp_dial(page, 4)
    page.click("#keyPlace")
    keep()
    page.click("#keyGo")
    keep()
    page.click("#keyTry")
    keep()
    page.click("#keyGo")
    keep()
    page.click("#keyGo")
    keep()
    titles = [x[0] for x in scenes]
    assert titles == ["いちばん多い記号は？", "LIGHTHOUSEの札を当てはめよう", "LIGHTHOUSEの札を当てはめよう", "TH?の?は？", "TH?の?は？",
                      "残りを机が埋める", "手紙が読めました"], titles
    assert [x[1].count(".") for x in scenes] == [135, 135, 95, 94, 92, 0, 0], [x[1].count(".") for x in scenes]
    assert scenes[3][1][2] == "?" and scenes[4][1][2] == "E"
    for k in range(len(scenes) - 2, -1, -1):
        page.click("#pageBack")
        assert (page.inner_text("#teachTitle"), letters(), page.evaluate(RAMP_MARKED, "keyed")) == scenes[k], k
        assert page.evaluate("document.activeElement.id") == "teachTitle"
    for k in range(1, len(scenes)):
        page.click("#pageForward")
        assert (page.inner_text("#teachTitle"), letters(), page.evaluate(RAMP_MARKED, "keyed")) == scenes[k], k
    assert page.is_disabled("#pageForward")
    # The solved letter is saved; a reload opens it.
    assert [d["id"] for d in state()["done"]] == [2]
    page.reload()
    enter()
    assert page.inner_text("#teachTitle") == "手紙が読めました" and letters().count(".") == 0

    # Practice 2 in the middle: the language keeps the scene; a reload starts again from step 1, the hints kept.
    store({**PRACTICE_READY, "stage": 1, "memoRead": [1]})
    page.reload()
    enter()
    page.click('[data-guess="E"]')
    page.click("#keyGo")
    page.click("#keyHelp")
    page.click("#keyMoreHint")
    ramp_dial(page, 6)
    page.click("#keyPlace")
    before = (letters(), page.evaluate(RAMP_MARKED, "pencil"), page.input_value("#keyDial"))
    page.click("#lang")
    assert page.inner_text("#teachTitle") == "Place the THE slip" and (letters(), page.evaluate(RAMP_MARKED, "pencil"), page.input_value("#keyDial")) == before
    page.click("#lang")
    assert page.inner_text("#teachTitle") == "THEの札を当てはめよう" and letters() == before[0]
    assert {k: v for k, v in state()["keyHints"].items() if v} == {"1": {"slip": 2}}
    page.reload()
    assert "練習2" in page.inner_text("#resumePlace")
    enter()
    assert page.inner_text("#teachTitle") == "いちばん多い記号は？" and letters().count(".") == 90
    assert {k: v for k, v in state()["keyHints"].items() if v} == {"1": {"slip": 2}} and state()["memoRead"] == [1]
    # Practice 3's ? in English and back: still ? on the paper, the guess not made.
    store({**PRACTICE_READY, "stage": 2, "memoRead": [2]})
    page.reload()
    enter()
    page.click("#keyGo")
    ramp_dial(page, 4)
    page.click("#keyPlace")
    page.click("#keyGo")
    page.click("#lang")
    assert page.inner_text("#teachTitle") == "What is the ? in TH?" and letters()[:15] == "TH?LIGHTHOUSE.."
    page.click("#lang")
    assert page.inner_text("#teachTitle") == "TH?の?は？" and letters()[:15] == "TH?LIGHTHOUSE.."
    # Erasing the record clears memoRead and keyHints.
    page.click("#settings")
    page.click("#reset")
    page.wait_for_timeout(800)
    page.click("#eraseRecord")
    page.wait_for_selector("#light")
    assert state()["memoRead"] == [] and state()["keyHints"] in ({}, {"1": {}, "2": {}}) and state()["done"] == []
    assert not errors, errors
    page.close()
    print("PASS: the ramp's record: an old record loads, a reload starts Practices 2 and 3 again from step 1 or the read letter with the hints kept, the history goes back and forward through every key-desk scene, a language switch keeps the scene, erasing clears memoRead and keyHints")


def ramp_narrow(pw):
    """Round 4, design 5.7 ramp_narrow (5.5, 5.6, H3). Practices 2 and 3 at 320, 375, 800, 1023, 1024, 1139 and 1140
    (Chromium, touch up to 800) and 320, 375 and 1024 (WebKit, touch up to 800), in Japanese and English: nothing runs
    off the side, the bars, the slip's strip, its status line and buttons and the read letter stay inside the notebook,
    the envelopes take two rows up to 1139px and one from 1140px, and the slip's ← → and Place stay put however the
    status line changes (WebKit has no scroll anchoring). One page per width (WebKit may keep the old width's media
    queries after a resize)."""
    inside = """() => { const out = []; const L = document.getElementById('lesson').getBoundingClientRect();
      for (const s of ['.keyStrip', '#keyStatus', '.keyBars', '#keyDial', '#keyLess', '#keyMore', '#keyPlace', '#keyAsk',
                       '#keyResult', '.keyWords', '.keySplit', '.keyTwo', '#keyTry', '#keyGo', '.keyText']) {
        const e = document.querySelector(s); if (!e || !e.getClientRects().length) continue; const r = e.getBoundingClientRect();
        if (r.left < L.left - 1 || r.right > L.right + 1) out.push(s);
        if (e.scrollWidth > e.clientWidth + 1 && !['auto', 'scroll'].includes(getComputedStyle(e).overflowX)) out.push(s + ' scrolls');
      }
      return out.concat(document.documentElement.scrollWidth > innerWidth ? ['page'] : []); }"""
    tops = "() => ['keyLess', 'keyMore', 'keyPlace'].map(id => Math.round(document.getElementById(id).getBoundingClientRect().top + scrollY))"
    rows = "() => new Set([...document.querySelectorAll('#letters > *')].map(b => b.offsetTop)).size"
    for name, widths in (("chromium", (320, 375, 800, 1023, 1024, 1139, 1140)), ("webkit", (320, 375, 1024))):
        browser = getattr(pw, name).launch()
        for width in widths:
            for lang in ("ja", "en"):
                page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": 800}, reduced_motion="reduce", has_touch=width <= 800)
                page.set_default_timeout(8000)
                errors = []
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                ramp_open(page, 1, {**PRACTICE_READY, "lang": lang, "memoRead": [1]})
                where = (name, width, lang)
                assert page.evaluate(rows) == (2 if width <= 1139 else 1), where
                assert not page.evaluate(inside), (where, "count", page.evaluate(inside))
                page.click('[data-guess="E"]')
                page.click("#keyGo")
                seen = set()
                for at in range(1, 14):
                    ramp_dial(page, at)
                    seen.add(tuple(page.evaluate(tops)))
                    assert not page.evaluate(inside), (where, at, page.evaluate(inside))
                assert len(seen) == 1, (where, seen)
                ramp_dial(page, 13)
                page.click("#keyPlace")
                assert not page.evaluate(inside), (where, "placed", page.evaluate(inside))
                page.click("#keyGo")
                page.click("#keyGo")
                assert not page.evaluate(inside), (where, "read", page.evaluate(inside))
                if width in (320, 375, 1023):
                    ramp_open(page, 2, {**PRACTICE_READY, "lang": lang, "memoRead": [2]})
                    assert not page.evaluate(inside), (where, "p3 count", page.evaluate(inside))
                    page.click("#keyGo")
                    seen = set()
                    for at in range(1, 7):
                        ramp_dial(page, at)
                        seen.add(tuple(page.evaluate(tops)))
                        assert not page.evaluate(inside), (where, "p3", at, page.evaluate(inside))
                    assert len(seen) == 1, (where, "p3", seen)
                    ramp_dial(page, 4)
                    page.click("#keyPlace")
                    page.click("#keyGo")
                    page.click("#keyTry")
                    assert not page.evaluate(inside), (where, "p3 tried", page.evaluate(inside))
                    page.click("#keyGo")
                    page.click("#keyGo")
                    assert not page.evaluate(inside), (where, "p3 read", page.evaluate(inside))
                assert not errors, (where, errors)
                page.close()
        browser.close()
    print("PASS: Practices 2 and 3 fit from 320 to 1140 (Chromium) and at 320, 375 and 1024 (WebKit), in two rows of envelopes up to 1139px, with the slip's buttons in place")


def ramp_engines(pw):
    """Round 4, design 5.7 ramp_engines. Practices 2 and 3 in Firefox and WebKit: the papers (ink_keyed), both practices
    through (ramp_practice2, ramp_practice3), no letter before it is found (ramp_no_leak), and their English screens
    and what they announce say symbol(s), never sign(s)."""
    for name in ("firefox", "webkit"):
        browser = getattr(pw, name).launch()
        try:
            ink_keyed(browser)
            ramp_practice2(browser)
            ramp_practice3(browser)
            ramp_no_leak(browser)
            page = browser.new_page(locale="ja-JP", viewport={"width": 390, "height": 844}, reduced_motion="reduce", has_touch=name == "webkit")
            page.set_default_timeout(8000)
            page.add_init_script(HEAR)
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))

            def look(where):
                for line in page.evaluate(SCREEN_WORDS):
                    found = SIGN_WORD.search(line)
                    assert not found, (name, where, line[max(0, found.start() - 60):found.end() + 30])
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (name, where)

            ramp_open(page, 1, {**PRACTICE_READY, "lang": "en", "memoRead": []})
            look("p2 note")
            page.click("#teach")
            page.click("#keyHelp")
            look("p2 count")
            page.click('[data-guess="T"]')
            page.click("#keyGo")
            for at in (6, 8, 13):
                ramp_dial(page, at)
                look(f"p2 slip {at}")
            page.click("#keyPlace")
            page.click("#inspect")
            look("p2 key")
            page.click("#close")
            page.click("#keyGo")
            page.click("#keyGo")
            look("p2 read")
            page.click("#keyGo")
            look("p3 note")
            page.click("#teach")
            look("p3 count")
            page.click("#keyGo")
            for at in (1, 4):
                ramp_dial(page, at)
                look(f"p3 slip {at}")
            page.click("#keyPlace")
            page.click("#keyGo")
            look("p3 th")
            page.click("#keyTry")
            look("p3 tried")
            page.click("#keyGo")
            page.click("#keyGo")
            look("p3 read")
            page.click("#inspect")
            look("p3 key")
            page.click("#close")
            assert not errors, (name, errors)
            page.close()
        finally:
            browser.close()
    print("PASS: Practices 2 and 3 in Firefox and WebKit: papers, both practices through, nothing found before its time, symbol(s) in English")


def post_leads_round4(browser):
    """Round 4, H11 (design 4.5) and K20, the fourth way: a player who has solved the finale but neither Practice 1 nor
    Practice 4 opens the other letters from the finale. Their lead names the practice letters in general, the
    telegram room's solved note (At the telegraph, solved before) names only +2 (met in the finale), and the heading
    names the two places. In Japanese and English. (post_and_dials_round4 has the other three: Practice 1, Practice 4,
    both.)"""
    for lang, ja in (("ja", True), ("en", False)):
        page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))",
                      {**FINALE_READY, "lang": lang, "done": [{"id": 6, "date": "2026-12-20"}], "posts": [1]})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        for sel in ('[data-p="19"]', "#commit", "#skip", "#after [data-post]"):
            page.click(sel)
        page.wait_for_selector(".postLead")
        lead = page.inner_text(".postLead")
        assert (("練習の手紙の「下の端の次は上の端」とは、端のつなぎ方が違います。" in lead and "練習1" not in lead and "練習4" not in lead) if ja else
                ("Its ends join differently from the practice letters, where the bottom edge leads back to the top." in lead and "Practice 1" not in lead)), lead
        assert page.inner_text("#postWork h2") == ("同じ間隔で、書き出しと文の途中を読もう" if ja else "Read the opening and the middle at the same gap")
        page.click('[data-note="1"]')
        work = page.inner_text("#postWork")
        assert (("間隔は、1行のマス数＋2になるとは限りません。" in work and "＋1" not in work) if ja else
                ("A gap is not always the number of cells in a row plus two." in work and "plus one" not in work)), work
        assert not errors, errors
        page.close()
    print("PASS: round 4 other letters after the finale alone: the practice letters in general, +2 only, the heading's two places")


def waits_round4(browser):
    """Round 4, H2 and H5 in the finale at every width (390 and 800 by touch, 1280 by mouse, motion on): from the wrap
    page the reading waits at 0, then Play is awaited at 10 (where the path wraps in its section) and at 306 (LIFE IS),
    framed with the line over it, however long the clock runs; 306 is a note to read, not a fix. Leaving the tab while
    the finale plays stops it the same way."""
    at = lambda page: int(page.inner_text("#counter").split(" /")[0])
    awaiting = lambda page: "awaiting" in (page.get_attribute("#pause", "class") or "")
    for width, height, touch in ((390, 844, True), (800, 1280, True), (1280, 900, False)):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="no-preference", has_touch=touch)
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.clock.install()
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**FINALE_READY})
        page.reload()
        page.click("#quiet")
        page.clock.run_for(2000)
        for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
            page.click(sel)
        page.clock.pause_at(page.evaluate("Date.now()") + 50)
        assert at(page) == 0 and awaiting(page), width
        stops = []
        page.click("#pause")
        for _ in range(3000):
            page.clock.run_for(50)
            if awaiting(page):
                stops.append(at(page))
                if at(page) >= 10:
                    break
                page.click("#pause")
        # A narrow screen also stops where a long note would not show under the paper (reading_waits); 10 is a stop
        # at every width now.
        assert stops[0] == 1 and stops[-1] == 10, (width, stops)
        assert page.is_visible("#playCue") and page.inner_text("#playCue").endswith("「再生」を押すと続きます"), width
        page.clock.run_for(15000)
        assert at(page) == 10 and awaiting(page), width
        # 306: from 301 (passed unfixed), the reading stops at LIFE IS and waits.
        page.select_option("#jump", "301")
        page.click("#pause")
        for _ in range(3000):
            page.clock.run_for(50)
            if awaiting(page):
                break
        assert at(page) == 306 and page.inner_text("#playCue").endswith("「再生」を押すと続きます"), (width, at(page))
        assert "fixFirst" not in page.get_attribute("#pause", "class")
        page.clock.run_for(15000)
        assert at(page) == 306 and awaiting(page), width
        # H2: leaving the tab while it plays stops it, framed, with the line over Play.
        page.select_option("#jump", "154")
        page.click("#pause")
        page.clock.run_for(1000)
        assert not awaiting(page) and at(page) > 154
        page.evaluate("Object.defineProperty(document, 'hidden', {configurable: true, get: () => true}); document.dispatchEvent(new Event('visibilitychange'))")
        page.evaluate("Object.defineProperty(document, 'hidden', {configurable: true, get: () => false}); document.dispatchEvent(new Event('visibilitychange'))")
        stopped = at(page)
        page.clock.run_for(5000)
        assert at(page) == stopped and awaiting(page) and page.inner_text("#playCue").endswith("「再生」を押すと続きます"), (width, stopped)
        assert not errors, errors
        page.close()
    print("PASS: round 4 finale waits: 0 from the wrap page, 10 and 306 at 390, 800 and 1280, and a hidden tab stops it framed")


def key_window_round4(browser):
    """Round 4, H30 (R4-1; the owner's decisions of 12/20 noon and evening 3): the key window reads its list aloud with
    one line before it, never shown on screen: in the finale the solvers' transcription, in Practices 3 and 4 the
    characters used to copy the symbols out, in Practice 2 the names of the shapes. Japanese and English. Practice
    1's window counts repeats and has no list."""
    day = lambda *ids: [{"id": n, "date": "2026-12-20"} for n in ids]
    lines = {
        "finale": ("記号は解読チームの転写の文字で読みます（画面の形とは違います）。",
                   "Symbols are read by the characters the solvers used to transcribe them (these differ from the shapes on screen)."),
        "copied": ("記号は、書き写しに使う英字や数字で読みます（画面の形と違うこともあります）。",
                   "Symbols are read by the letters and numbers used to copy them out (these may differ from the shapes on screen)."),
        "shapes": ("記号は、形の名前で読みます。", "Symbols are read by the names of their shapes."),
    }
    window = """() => { const b = document.getElementById('boxBody'), sr = [...b.querySelectorAll('p.sr')], keys = b.querySelector('.keys');
      return {lines: sr.map(p => p.textContent), entries: b.querySelectorAll('.keys > span').length,
              before: !!(sr.length && keys && (sr[0].compareDocumentPosition(keys) & 4)),
              hidden: sr.every(p => { const r = p.getBoundingClientRect(); return r.width <= 1 && r.height <= 1 }),
              first: b.querySelector('.keys > span .sr')?.textContent} }"""
    cases = (("finale", {**FINALE_READY}, "finale", 63), ("telegram", {**FINALE_READY, "stage": 5}, "copied", 50),
             ("practice 3", {**FINALE_READY, "stage": 2, "done": day(4, 1, 2, 5)}, "copied", 50),
             ("practice 2", {**FINALE_READY, "stage": 1, "done": day(4, 1, 5)}, "shapes", 18))
    for lang, k in (("ja", 0), ("en", 1)):
        page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        for name, state, kind, n in cases:
            page.goto(URL)
            page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**state, "lang": lang})
            page.reload()
            page.click("#quiet")
            page.wait_for_function("() => !document.body.classList.contains('opening') && !document.body.classList.contains('ignite')")
            page.click("#inspect")
            w = page.evaluate(window)
            assert w["lines"] == [lines[kind][k]] and w["entries"] == n and w["before"] and w["hidden"], (name, lang, w)
            if kind == "shapes":
                assert w["first"] == ("六角形" if lang == "ja" else "hexagon"), w
            page.click("#close")
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**FINALE_READY, "stage": 4, "lang": lang})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        page.click("#inspect")
        assert page.inner_text("#boxTitle") == ("くり返しを数える" if lang == "ja" else "Counting repeats") and not page.evaluate(window)["lines"]
        page.click("#close")
        assert not errors, errors
        page.close()
    print("PASS: round 4 key windows: one spoken line before each list (the solvers' transcription, the characters used to copy, the shapes' names), in Japanese and English")


def ending_round4(pw):
    """Round 4, the ending (Codex's "When the lamp goes out", ending.js; the owner asked whether it allows for the added
    letters). Without the finale solved, nothing leads to it: no record in the cover's or the desk's Settings. With all
    four practices and the finale solved (done 4, 1, 2, 5, 6), the record's Put the papers away is the main button
    (Save as PNG is not); it opens the ending (#deskEnding) with the four case letters' copies only, by their
    postmarks; Skip ends it on its last screen (no pause or skip buttons, the three exits, the closing line focused);
    Your record closes it and the focus returns to the button. With reduced motion, or Motion off in the desk, it
    opens still, already at its last screen, and says the last line. The title page button leads to the cover.
    Chromium; the still ending in Firefox and WebKit too."""
    day = lambda *ids: [{"id": n, "date": "2026-12-20"} for n in ids]
    marks = {"1969.07.31", "1969.11.08", "1970.04.20", "1970.06.26"}
    info = """() => { const d = document.getElementById('deskEnding'); return {open: d.open, complete: d.classList.contains('endComplete'),
      still: d.classList.contains('endStill'), controls: d.querySelector('.endCommands').hidden, exits: d.querySelector('.endActions').hidden,
      roll: d.querySelector('.endRoll').hidden, said: d.querySelector('[role=status]').textContent,
      focus: document.activeElement.classList.contains('endLine') ? 'endLine' : document.activeElement.id,
      copies: d.querySelectorAll('.endCopy').length,
      marks: [...d.querySelectorAll('.endCopy text')].map(t => t.textContent).filter(x => /^19/.test(x))} }"""

    def fresh(browser, state, motion="no-preference", width=1280, height=900, touch=False):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion=motion, has_touch=touch)
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", state)
        page.reload()
        return page, errors

    def record(page):
        page.click("#topSettings")
        page.click("#review")
        page.wait_for_selector("#recapTitle")

    browser = pw.chromium.launch()
    try:
        # Everything but the finale solved: no record, so no way to the ending.
        page, errors = fresh(browser, {**FINALE_READY, "done": day(4, 1, 2, 5), "memoRead": [1, 2]})
        page.click("#topSettings")
        assert not page.locator("#review").count() and not page.locator("#watchEnding").count()
        page.keyboard.press("Escape")
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        page.click("#settings")
        assert not page.locator("#review").count()
        page.keyboard.press("Escape")
        assert not errors, errors
        page.close()
        # Motion on: Skip, then Your record; the title page.
        for lang in ("ja", "en"):
            page, errors = fresh(browser, {**FINALE_READY, "lang": lang, "done": day(4, 1, 2, 5, 6), "memoRead": [1, 2]})
            record(page)
            assert page.get_attribute("#watchEnding", "class") == "primary" and "primary" not in (page.get_attribute("#savePNG", "class") or "")
            assert page.inner_text("#watchEnding").strip() == ("今夜の資料をしまう" if lang == "ja" else "Put the papers away")
            page.click("#watchEnding")
            page.wait_for_selector("#deskEnding[open]")
            v = page.evaluate(info)
            assert not v["complete"] and not v["controls"] and v["exits"] and v["focus"] == "endHold", v
            assert v["copies"] == 4 and set(v["marks"]) == marks and len(v["marks"]) == 8, v
            assert v["said"] == ("夜明けの机に4通の写しが並びます。" if lang == "ja" else "Four copies lie on the desk at dawn.")
            page.click("#endSkip")
            v = page.evaluate(info)
            assert v["complete"] and not v["still"] and v["controls"] and not v["exits"] and v["focus"] == "endLine", v
            page.click("#endRecord")
            page.wait_for_selector("#deskEnding", state="detached")
            assert page.is_visible("#recapTitle") and page.evaluate("document.activeElement.id") == "watchEnding"
            page.click("#watchEnding")
            page.wait_for_selector("#deskEnding[open]")
            page.click("#endSkip")
            page.click("#endHome")
            page.wait_for_selector("#deskEnding", state="detached")
            assert page.is_visible("#quiet") and page.evaluate("document.activeElement.id") == "light"
            assert not errors, errors
            page.close()
        # Motion off in the desk (saved.calm): the still ending at once.
        page, errors = fresh(browser, {**FINALE_READY, "calm": True, "done": day(4, 1, 2, 5, 6)})
        record(page)
        page.click("#watchEnding")
        page.wait_for_selector("#deskEnding[open]")
        v = page.evaluate(info)
        assert v["complete"] and v["still"] and v["controls"] and not v["exits"] and not v["roll"] and v["focus"] == "endLine", v
        assert v["copies"] == 4 and v["said"] == "ランプの火が消え、朝日が机を照らします。", v
        page.click("#endRecord")
        page.wait_for_selector("#deskEnding", state="detached")
        assert page.evaluate("document.activeElement.id") == "watchEnding"
        assert not errors, errors
        page.close()
    finally:
        browser.close()
    # Reduced motion, in the three engines (narrow and touch in WebKit).
    for name, width, height, touch in (("chromium", 1280, 900, False), ("firefox", 1280, 900, False), ("webkit", 390, 844, True)):
        browser = getattr(pw, name).launch()
        page, errors = fresh(browser, {**FINALE_READY, "lang": "en", "done": day(4, 1, 2, 5, 6)}, motion="reduce", width=width, height=height, touch=touch)
        record(page)
        page.click("#watchEnding")
        page.wait_for_selector("#deskEnding[open]")
        v = page.evaluate(info)
        assert v["complete"] and v["still"] and v["controls"] and not v["exits"] and not v["roll"] and v["focus"] == "endLine", (name, v)
        assert v["copies"] == 4 and set(v["marks"]) == marks and v["said"] == "The flame goes out. Morning light falls across the desk.", (name, v)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), name
        page.click("#endRecord")
        page.wait_for_selector("#deskEnding", state="detached")
        assert page.is_visible("#recapTitle") and page.evaluate("document.activeElement.id") == "watchEnding", name
        assert not errors, (name, errors)
        page.close()
        browser.close()
    print("PASS: round 4 ending: none before the finale is solved; with every practice and the finale, the main button opens four case copies, Skip, Your record back with the focus, the title page; still with reduced motion (three engines) or Motion off")


def brief_306_round4(pw):
    """G3 and the owner's decision (12/21 \"はい、決定どおり戻して\"): in the summary setting, past letter 91 the finale
    shows English only at the three exceptions (249, 301, 307). Letter 306 is not one of them: its heading and note
    say where the six symbols are read without the words LIFE IS (\"6字を読む位置\", \"10行目の右端の6字は、この机の
    読み順では、ここで読みます。\"), on the page and in what is read aloud, whether it is reached by the scene list, a
    step forward, a step back, the setting switched there, the other language or a reload. The scene list names it the
    same way (\"306　6字を読む位置\", A1: it said \"306　LIFE IS\" in both settings), and no name in the list says LIFE.
    The full text says LIFE IS there, in the note and the list (the control). Chromium, 1280 and 390 (touch)."""
    at = lambda page: int(page.inner_text("#counter").split(" /")[0])
    browser = pw.chromium.launch()
    try:
        for width, height, touch in ((1280, 900, False), (390, 844, True)):
            page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce", has_touch=touch)
            page.set_default_timeout(8000)
            page.add_init_script(HEAR)
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))

            def read(state):
                page.goto(URL)
                page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", state)
                page.reload()
                page.click("#quiet")
                page.wait_for_selector("#graph .bar")
                for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
                    page.click(sel)

            scene = lambda: page.locator('#jump option[value="306"]').text_content()

            def at306(how, ja=True):
                assert at(page) == 306, (how, at(page))
                beat, proof = page.inner_text("#beat"), page.inner_text("#proof")
                heard = " ".join(page.evaluate("window.heard"))
                if ja:
                    assert beat == "6字を読む位置" and "10行目の右端の6字は、この机の読み順では、ここで読みます。" in proof, (how, beat, proof)
                    assert scene() == "306　6字を読む位置", (how, scene())
                else:
                    assert beat == "Where the six symbols are read", (how, beat)
                    assert "The six symbols at the end of row 10 are read here, in this desk’s reading order." in proof, (how, proof)
                    assert scene() == "306 · Where the six symbols are read", (how, scene())
                assert "LIFE" not in beat and "LIFE IS" not in proof and "LIFE IS" not in heard, (how, beat, proof, heard)
                assert not [o for o in page.locator("#jump option").all_text_contents() if "LIFE" in o], how

            # The control: the full text names LIFE IS at 306.
            read({**FINALE_READY})
            page.select_option("#jump", "306")
            assert "LIFE IS" in page.inner_text("#beat") and "LIFE IS" in page.inner_text("#proof") and scene() == "306　LIFE IS"
            # The summary setting.
            read({**FINALE_READY, "brief": True})
            page.evaluate("window.heard.length = 0")
            page.select_option("#jump", "306")
            at306("the scene list")
            page.select_option("#jump", "301")
            for _ in range(4):
                page.click("#step")
            page.evaluate("window.heard.length = 0")
            page.click("#step")
            at306("a step forward")
            page.click("#step")
            page.evaluate("window.heard.length = 0")
            page.click("#prev")
            at306("a step back")
            page.click("#lang")
            page.evaluate("window.heard.length = 0")
            page.click("#lang")
            at306("the language")
            # The setting switched at 306: off shows LIFE IS, on again takes it away.
            page.click("#settings")
            page.click("#optionBrief")
            page.keyboard.press("Escape")
            page.wait_for_selector("#box", state="hidden")
            assert "LIFE IS" in page.inner_text("#proof") and scene() == "306　LIFE IS"
            page.evaluate("window.heard.length = 0")
            page.click("#settings")
            page.click("#optionBrief")
            page.keyboard.press("Escape")
            page.wait_for_selector("#box", state="hidden")
            at306("the setting switched on")
            # English, and after a reload.
            read({**FINALE_READY, "brief": True, "lang": "en"})
            page.evaluate("window.heard.length = 0")
            page.select_option("#jump", "306")
            at306("English", ja=False)
            assert not errors, errors
            page.close()
    finally:
        browser.close()
    print("PASS: G3 at 306 in the summary setting: where the six symbols are read, without LIFE IS, by every way there, and so in the scene list")


def a1_round4b(browser):
    """Round 4, second half, A1: the owner's instructions of 12/21 (Chromium, 1280 and 390 touch).
    (1) What is counted of the pairs, in the owner's words, the same two sentences in lesson 4 of Practice 1 and in the
    Counting window, Japanese and English; lesson 2 keeps its first two sentences (no reason about totals that never
    differ). A number keeps its unit in the tallies' totals (16｜回 split in a screenshot) and in the notes of the
    counting windows and of the line above the paper. (2) Lesson 5's bars name the pairs they count, the first five at
    their gap and "…", gap 2 too from the start (no "?"), spelled out letter by letter in the bars' names; once reading,
    a bar circles the seven letters read at its gap, as its guide says. (3) A part of a reading ends in "…" on screen,
    once, and what is read aloud has none: the trial reading, the cards, the gaps tried, the hints, the cards to retry,
    the rows of symbols (whose labels say "the first n"), the rows under the across questions, the letters after TEN and
    IRON, the next letters after a card read on, the fold, the heights. (4) In the summary setting, nothing drawn for the
    saved image says LIFE."""
    RULE_JA = "ここでは、同じ組がくり返した回数だけを数えることにします。このとき、組ごとに出た回数から最初の1回を引いた数が、くり返しの回数になります。"
    RULE_EN = "Here, we count only how many times the same pair repeats. For each pair, the number of times it appears, minus the first one, gives its repeats."
    day = lambda *ids: [{"id": n, "date": "2026-12-21"} for n in ids]
    heard = lambda page: page.evaluate("window.heard")
    no_double = lambda page, *sels: [s for s in sels if page.locator(s).count() and "……" in page.inner_text(s)]

    def fresh(width, height, state, lang="ja", touch=False, wait="#graph .bar"):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce", has_touch=touch)
        page.set_default_timeout(8000)
        page.add_init_script(HEAR)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**state, "lang": lang})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector(wait)
        return page, errors

    # (1) and (2): Practice 1's lessons, at 1280 with a mouse.
    page, errors = fresh(1280, 900, {**PRACTICE_READY, "taught": False}, wait="#senderMemo")
    page.click("#teach")
    page.click("#inspect")
    notes = page.locator("#boxBody > p")
    assert notes.last.inner_text() == RULE_JA, notes.all_inner_texts()
    assert "どう並べ替えても" not in page.inner_text("#boxBody") and notes.last.locator(".unbroken").all_text_contents() == ["1回"]
    page.click("#close")
    for i in (39, 2):
        page.click(f'.cell[data-index="{i}"]')
    page.click("#teach")
    for a, b in ((0, 1), (1, 2)):
        page.locator("#eePad button").nth(a).click()
        page.locator("#eePad button").nth(b).click()
    assert page.inner_text("#lesson .eeTotal") == "数えるのは、同じ組がもう一度出た回数（くり返し）です。3組のうち1組目は初めて出ただけなので、2組目から数えて2回です。"
    page.click("#lang")
    assert page.inner_text("#lesson .eeTotal") == "What we count is how often the same pair appears again: its repeats. Of the three pairs, the first is only its first appearance, so counting from the second gives two repeats."
    page.click("#lang")
    page.click("#teach")
    second_th = page.evaluate("[...PAPERS[4].sheet.matchAll(/TH/g)].map(m => m.index)[1]")
    page.click(f'.cell[data-index="{second_th}"]')
    page.click('[data-guess="more"]')
    page.click("#teach")
    # Lesson 4: the count of pairs, then the owner's two sentences, its rule in bold.
    assert page.locator("#lesson > p").nth(1).inner_text() == "91文字の紙には、隣どうしの組が90組あります。" + RULE_JA
    assert page.locator("#lesson > p b").all_inner_texts() == ["最初の1回を引いた数"]
    # The total keeps each number with 回.
    assert page.inner_text(".tallyTotal b") == "6回 ＋ 10回 ＝ 16回"
    assert page.locator(".tallyTotal b > .unbroken").all_text_contents() == ["6回", "10回", "16回"]
    assert page.evaluate("[...document.querySelectorAll('.tallyTotal b > .unbroken')].every(e => getComputedStyle(e).whiteSpace === 'nowrap')")
    # The window of each pair's math: its note keeps 1回, 1組 and 0回 whole.
    page.click("#lessonDetail")
    assert page.locator("#boxBody > p").first.locator(".unbroken").all_text_contents() == ["1回", "1回", "1組", "0回"]
    page.click("#close")
    page.click("#lang")
    assert page.locator("#lesson > p").nth(1).inner_text() == "A paper with 91 letters has 90 pairs of neighbors. " + RULE_EN
    assert page.locator("#lesson > p b").all_inner_texts() == ["minus the first one"]
    assert page.inner_text(".tallyTotal b") == "6 + 10 = 16" and page.get_attribute(".tallyTotal strong", "class") == "unbroken"
    page.click("#inspect")
    assert page.locator("#boxBody > p").last.inner_text() == RULE_EN
    page.click("#close")
    page.click("#lang")
    # Lesson 5: the bars name their pairs, read aloud letter by letter. Gap 2's pairs show from the start.
    page.click("#teach")
    sheet = page.evaluate("PAPERS[4].sheet")
    pairs = lambda gap: [sheet[i] + sheet[i + gap] for i in range(5)]
    names = re.findall(r'button "([^"]+)"', page.locator(".twoBars").aria_snapshot())
    assert len(names) == 2, names
    for gap, name, count in zip((1, 2), names, (16, 14)):
        spelled = "、".join(a + " " + b for a, b in pairs(gap))
        assert re.fullmatch(rf"間隔{gap}\s*、組は{spelled}など、\s*{count}回", name), name
    assert page.locator(".twoBars code").all_inner_texts() == [", ".join(pairs(g)) + ", …" for g in (1, 2)]
    # The line above the paper keeps 2マス whole, after a pair is chosen and after a bar is left.
    page.click('[data-start="1"]')
    assert "2マス" in page.locator("#prompt .unbroken").all_text_contents()
    page.locator(".twoBars button").first.hover()
    assert page.inner_text("#prompt") == "間隔1　「NE」　左から2、3番目の文字です。"
    page.mouse.move(0, 0)
    assert "2マス" in page.locator("#prompt .unbroken").all_text_contents()
    page.click("#teach")
    # V1-6: the guide says first that a bar's letters are its pairs, then what a touch circles (the reading).
    assert page.inner_text("#lesson .barGuide") == "棒の文字はその間隔の組で、右の回数は手紙全体で数えたくり返しです。棒にふれると、その間隔で左上から読んだ7文字に丸が付きます。"
    assert page.locator(".twoBars code").all_inner_texts() == [", ".join(pairs(g)) + ", …" for g in (1, 2)]
    page.locator(".twoBars button").last.hover()
    assert page.inner_text("#prompt") == "間隔2　「TENIOND」　左から1、3、5、7、9、11、13番目の文字です。"
    # The letters after TEN: on screen with "…", not in what is read.
    assert "「IOND…」" in page.inner_text("#lesson") and page.get_attribute("#lesson .more", "aria-hidden") == "true"
    page.click("#lang")
    assert "TEN is a word, but the letters after it (IOND…) are not English." in page.inner_text("#lesson")
    # V3-4: "message" for the letter as a whole, beside "letters" for the alphabet's.
    assert page.inner_text("#lesson .barGuide") == "The letters on a bar are pairs at its gap, and the number on the right counts the repeats in the whole message. Hover over or tap a bar to circle the first seven letters read at its gap, from the top left."
    assert not no_double(page, "#lesson") and not errors, errors
    page.close()

    # (3) Practice 1's graph: the trial reading, the cards, the gaps tried and hint 3.
    page, errors = fresh(1280, 900, PRACTICE_READY)
    page.click('[data-p="14"]')
    assert "左上から試し読み THESHIP…" in page.inner_text("#reading") and page.get_attribute("#reading .type .more", "aria-hidden") == "true"
    page.click('[data-p="9"]')
    assert sorted(page.locator("#response [data-choice] code").all_inner_texts()) == ["THESHIP…", "TIIHTER…"]
    page.click("#ledger summary")
    assert sorted(page.locator("#ledger code").all_inner_texts()) == ["THESHIP…", "TIIHTER…"]
    page.click("#helper")
    page.click("#nextHint")
    page.click("#nextHint")
    assert "間隔14は26回。「THESHIP…」の続きを読んでみよう。" in page.inner_text("#advice")
    said = [h for h in heard(page) if "続きを読んでみよう" in h][-1]
    assert "「THESHIP」の続きを読んでみよう" in said and "…" not in said, said
    assert not no_double(page, "#experiment", "#advice")
    # Read and retry with cards: the middle and the opening end in "…", and so does hint 3's opening.
    page.click("#nextHint")
    page.click('[data-choice="14"]')
    page.click("#skip")
    page.click("#retry")
    page.wait_for_selector("#scraps")
    assert all(c.endswith("…") and c.count("…") == 1 for c in page.locator("#scraps button>code").all_inner_texts())
    page.click("#helper")
    page.click("#nextHint")
    page.click("#nextHint")
    assert re.search(r"「[A-Z]{6}」のカードです。書き出しは THESHIP… と読めます。", page.inner_text("#advice")), page.inner_text("#advice")
    page.click("#lang")
    assert re.search(r"It’s the [A-Z]{6} card\. Its opening reads THESHIP…\s", page.inner_text("#advice") + " "), page.inner_text("#advice")
    assert not errors, errors
    page.close()

    # Practice 4 with the key from Practice 3: the trial reading and its row, read aloud as "the first 8".
    page, errors = fresh(1280, 900, {**PRACTICE_READY, "stage": 5, "done": day(4, 1, 2), "memoRead": [1, 2]})
    page.click('[data-p="17"]')
    assert "左上から試し読み PEOPLEON…" in page.inner_text("#reading")
    assert page.get_attribute("#reading .signalRow", "aria-label") == "読む順で最初の8個の記号 → PEOPLEON"
    assert page.evaluate("(() => { const r = document.querySelector('#reading .signalRow'); return r.lastElementChild.classList.contains('more') && r.lastElementChild.getAttribute('aria-hidden') === 'true' })()")
    page.close()
    # Before homophonic substitution is met: the row of ? ends in "…" too. The note's question: its row of symbols.
    page, errors = fresh(1280, 900, {**PRACTICE_READY, "stage": 5, "done": day(4), "telegramOpened": False}, wait="#senderMemo")
    page.click('[data-across="no"]')
    assert page.get_attribute(".acrossStrip", "aria-label") == "1行目の最初の8個の記号 → PEABNCFL"
    assert page.locator(".acrossStrip > .more[aria-hidden=true]").count() == 1 and "PEABNCFL…" in page.inner_text("#acrossNote")
    assert not no_double(page, "#lesson")
    page.click("#teach")
    page.wait_for_selector("#graph .bar")
    page.click('[data-p="17"]')
    assert page.locator(".letterKeys > .more[aria-hidden=true]").count() == 1 and page.locator(".letterKeys [data-decode]").count() == 8
    assert not errors, errors
    page.close()

    # The finale (390, touch): the row under the opening question, IRON and CAOOI…, the cards, the next letters, the fold
    # and the heights.
    page, errors = fresh(390, 844, FINALE_READY, touch=True)
    page.click('[data-row="no"]')
    assert page.get_attribute("#premise .acrossStrip", "aria-label") == "1行目の最初の9個の記号 → IRONCAOOI"
    assert page.locator("#premise .acrossStrip > .more").count() == 1
    # Gap 1 compared with another bar (one bar alone asks for a second first).
    page.click('[data-p="19"]')
    page.click('[data-p="1"]')
    assert "IRON は英単語ですが、次の CAOOI… は？" in page.inner_text("#response .observation")
    said = [h for h in heard(page) if "IRON は英単語" in h][-1]
    assert "次の CAOOI は？" in said and "CAOOI…" not in said, said
    page.click("#wordHint")
    assert "次の CAOOI… も読めるかな？" in page.inner_text("#wordNote")
    page.click('[data-p="19"]')
    page.click('[data-p="5"]')
    assert sorted(page.locator("#response [data-choice] code").all_inner_texts()) == ["IAEMENAIS…", "IHOPEYOUA…"]
    page.click('[data-choice="5"]')
    data = page.evaluate("(() => { const {sheet, key} = PAPERS[6]; return [9, 10, 11, 12, 13].map(i => key[sheet[i * 5]]).join('') })()")
    assert f"同じ間隔で続きを読むと、IAEMENAIS の次は {data}…。" in page.inner_text("#response .observation"), page.inner_text("#response .observation")
    assert not no_double(page, "#experiment")
    page.click('[data-choice="19"]')
    page.wait_for_selector("#foldTitle")
    page.click('[data-fold="10"]')
    page.click('[data-fold="9"]')
    assert page.locator("#fold button .type").all_inner_texts() == ["I HOPE YOU AAU…", "I HOPE YOU ARE…"]
    assert page.inner_text("#foldOutcome .type") == "I HOPE YOU ARE…" and page.get_attribute("#foldOutcome .more", "aria-hidden") == "true"
    assert not no_double(page, "#fold")
    page.click("#readNine")
    page.select_option("#jump", "1")
    page.click("#heightOpen")
    assert page.inner_text("#heightLive .type") == "I HOPE YOU ARE HAVING…" and page.locator("#heightLive .more[aria-hidden=true]").count() == 1
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth") and not errors, errors
    page.close()

    # (4) The summary setting with the finale solved: the saved image draws no LIFE.
    page = browser.new_page(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce", accept_downloads=True)
    page.set_default_timeout(8000)
    page.add_init_script("""(() => { window.drawn = []; const f = CanvasRenderingContext2D.prototype.fillText;
      CanvasRenderingContext2D.prototype.fillText = function (text, ...rest) { window.drawn.push(String(text)); return f.call(this, text, ...rest) } })();""")
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(URL)
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**FINALE_READY, "done": day(4, 5, 6), "brief": True})
    page.reload()
    page.click("#topSettings")
    page.click("#review")
    page.wait_for_selector("#recapTitle")
    with page.expect_download():
        page.click("#savePNG")
    drawn = " ".join(page.evaluate("window.drawn"))
    assert "Z340" in drawn and "LIFE" not in drawn, drawn[:400]
    assert not errors, errors
    page.close()
    print("PASS: round 4, second half, A1: what is counted in the owner's words (lessons 2 and 4, the Counting window, both languages), totals and notes keep their units, the bars name their pairs (spelled out aloud, gap 2 from the start) and circle the reading, \"…\" after every part of a reading but never read aloud, no LIFE in the summary's saved image")


def a1_round4b_engines(pw):
    """Round 4, second half, A1 in the other engines and widths: WebKit 320 and 375 (touch), Firefox 320 and 1280 (keys),
    Japanese and English. Lesson 5's bars: every pair and its comma on one line, "…" with the last pair, the bars inside
    the notebook. Lesson 4's total keeps 16回 on one line. The finale's cards keep "…" inside the card, the rows of
    symbols and the fold's buttons fit, and the page never runs off the side. Firefox at 1280 moves along the bars with
    the keys, and in the summary setting the scene list names 306 without LIFE IS."""
    PAIRS = """() => [...document.querySelectorAll('.twoBars code')].map(code => {
      const n = code.firstChild, top = i => { const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1); return Math.round(r.getClientRects()[0].top) };
      const split = [...n.data.matchAll(/[A-Z]{2},/g)].filter(m => top(m.index) !== top(m.index + 2)).map(m => m[0]);
      const b = code.closest('button').getBoundingClientRect(), l = document.getElementById('lesson').getBoundingClientRect();
      return {split, dots: top(n.data.length - 1) === top(n.data.lastIndexOf(',')), inside: b.left >= l.left - 1 && b.right <= l.right + 1}
    })"""
    ONE_LINE = "sel => [...document.querySelectorAll(sel)].map(e => e.getClientRects().length)"
    INSIDE = """sel => [...document.querySelectorAll(sel)].every(e => { const r = e.getBoundingClientRect(), b = e.closest('button,.signalRow,#premise').getBoundingClientRect();
      return r.left >= b.left - 1 && r.right <= b.right + 1 })"""
    fits = lambda page: page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    def fresh(browser, width, height, state, lang, touch, wait):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce", has_touch=touch)
        page.set_default_timeout(10000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**state, "lang": lang})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector(wait)
        return page, errors

    for engine, width, height, touch, langs in (("webkit", 320, 640, True, ("ja", "en")), ("webkit", 375, 667, True, ("ja",)),
                                                 ("firefox", 320, 640, False, ("ja",)), ("firefox", 1280, 900, False, ("en", "ja"))):
        browser = getattr(pw, engine).launch()
        try:
            for lang in langs:
                tag = (engine, width, lang)
                keys = engine == "firefox" and width >= 1024
                press = (lambda page, sel: (page.focus(sel), page.keyboard.press("Enter"))) if keys else (lambda page, sel: page.click(sel))
                page, errors = fresh(browser, width, height, {**PRACTICE_READY, "taught": False}, lang, touch, "#senderMemo")
                press(page, "#teach")
                for i in (39, 2):
                    page.click(f'.cell[data-index="{i}"]')
                press(page, "#teach")
                for a, b in ((0, 1), (1, 2)):
                    page.locator("#eePad button").nth(a).click()
                    page.locator("#eePad button").nth(b).click()
                press(page, "#teach")
                second_th = page.evaluate("[...PAPERS[4].sheet.matchAll(/TH/g)].map(m => m.index)[1]")
                page.click(f'.cell[data-index="{second_th}"]')
                press(page, '[data-guess="more"]')
                press(page, "#teach")
                # Japanese wraps each sum and the total (6回, 10回, 16回); English only the total.
                assert page.evaluate(ONE_LINE, ".tallyTotal b > .unbroken") == ([1, 1, 1] if lang == "ja" else [1]), tag
                assert fits(page), tag
                press(page, "#teach")
                for state in ("pairs", "reading"):
                    bars = page.evaluate(PAIRS)
                    assert len(bars) == 2 and all(not b["split"] and b["dots"] and b["inside"] for b in bars), (tag, state, bars)
                    assert fits(page), (tag, state)
                    if state == "pairs":
                        press(page, "#teach")
                if keys:
                    # The keys: the first bar, then Tab to the second, each circling the seven letters read at its gap.
                    page.focus(".twoBars button")
                    assert "TNEENSI" in page.inner_text("#prompt"), page.inner_text("#prompt")
                    page.keyboard.press("Tab")
                    assert "TENIOND" in page.inner_text("#prompt") and page.locator(".cell.sampled").count() == 7
                assert not errors, (tag, errors)
                page.close()
                # The finale's cards, row, fold: inside their boxes.
                page, errors = fresh(browser, width, height, FINALE_READY, lang, touch, "#graph .bar")
                press(page, '[data-row="no"]')
                assert page.evaluate(INSIDE, "#premise .acrossStrip > .more"), tag
                for sel in ('[data-p="19"]', '[data-p="5"]'):
                    page.click(sel)
                assert page.evaluate(INSIDE, "#response [data-choice] code .more") and page.evaluate(
                    "[...document.querySelectorAll('#response [data-choice] code')].every(c => c.scrollWidth <= c.clientWidth + 1)"), tag
                press(page, '[data-choice="19"]')
                page.wait_for_selector("#foldTitle")
                press(page, '[data-fold="10"]')
                press(page, '[data-fold="9"]')
                assert page.evaluate(INSIDE, "#fold button .type .more") and fits(page), tag
                assert not errors, (tag, errors)
                page.close()
            if engine == "firefox" and width >= 1024:
                page, errors = fresh(browser, width, height, {**FINALE_READY, "brief": True}, "en", touch, "#graph .bar")
                for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
                    page.click(sel)
                page.select_option("#jump", "306")
                assert page.locator('#jump option[value="306"]').text_content() == "306 · Where the six symbols are read"
                assert page.inner_text("#beat") == "Where the six symbols are read" and "LIFE" not in page.inner_text("#proof")
                assert not errors, errors
                page.close()
        finally:
            browser.close()
    print("PASS: round 4, second half, A1 in WebKit 320/375 and Firefox 320/1280: the bars' pairs whole with their \"…\", 16回 on one line, the cards, rows and fold buttons keep their \"…\" inside, the keys along the bars, 306 named without LIFE IS")


# Round 4, second half, A2: the pairs as counted on the paper (ink.js counted), checked from what is drawn. Each pair
# with data-pair: its form (an arc in one row; a slanted line one row down and one or two columns right, or two rows
# down and one right, passing between the cells; two lines for any other pair in a later row, where a pair far down to
# the right may keep its straight line when two lines would lie along others), each run of an arc or of two lines
# within one band (none goes across the paper), no two runs along each other in a band, none over a letter or into a
# ring that is not its own (letters reach 7.3 from their center, symbols 9, the stems of ( and z 11.1 and the tail of
# q 10.1), all inside the paper, the two heads of two lines of one shape.
# Returns {pairs: [[a, b, form, sides, fallback]], problems}.
PAIR_LINES = """(() => {
  const svg = document.querySelector('#gridBox svg'), vb = svg.viewBox.baseVal, cells = [...svg.querySelectorAll('.cell')];
  const cols = Math.round((vb.width - 10) / 26), letters = cols === 13;
  const center = i => cells[i].getAttribute('transform').match(/-?[\\d.]+/g).map(Number);
  const sampled = new Set(cells.filter(c => c.classList.contains('sampled')).map(c => +c.dataset.index));
  const ext = (i, dx) => { if (letters) return [7.3, 7.3];
    const ch = String.fromCharCode(+cells[i].querySelector('use').getAttribute('href').replace('#letter', ''));
    if (ch === '(' || ch === 'z') return Math.abs(dx) < 1.6 ? [11.1, 11.1] : [8.3, 8.3];
    if (ch === 'q') return dx < -6 ? [7.8, 10.1] : [8.3, 8.3];
    return [9, 9] };
  const tmp = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  svg.appendChild(tmp);
  const points = d => { tmp.setAttribute('d', d); const L = tmp.getTotalLength(); return Array.from({length: 61}, (_, k) => { const p = tmp.getPointAtLength(L * k / 60); return [p.x, p.y] }) };
  const pairs = [], problems = [], runs = [];
  for (const el of svg.querySelectorAll('.traces [data-pair]')) {
    const [a, b] = el.dataset.pair.split(' ').map(Number), [, ay] = center(a), [, by] = center(b);
    const down = Math.floor(b / cols) - Math.floor(a / cols), right = b % cols - a % cols;
    const want = !down ? 'arc' : (down === 1 && right > 0 && right < 3) || (down === 2 && right === 1) ? 'slant' : 'split';
    const got = el.matches('g.split') ? 'split' : el.classList.contains('arc') ? 'arc' : 'slant', fallback = got === 'slant' && want === 'split' && right > 0;
    pairs.push([a, b, got, el.dataset.side || '', fallback]);
    if (got !== want && !fallback) problems.push(['form', a, b, got, want]);
    if (el.dataset.form !== got) problems.push(['data-form', a, b, el.dataset.form]);
    const d = (el.matches('path') ? el : el.querySelector('path.sample')).getAttribute('d');
    if (got === 'slant') {
      if (!/^M[-\\d. ]+L[-\\d. ]+$/.test(d)) problems.push(['slant d', a, b, d]);
      // Between the letters: no cell's center within 11 of the line (one row down and one or two right: 18.4 and 11.6).
      const [ax, ay2] = center(a), [bx, by2] = center(b), len = Math.hypot(bx - ax, by2 - ay2);
      if (!fallback) for (let i = 0; i < cells.length; i++) { if (i === a || i === b) continue; const [cx, cy] = center(i);
        const t = Math.max(0, Math.min(1, ((cx - ax) * (bx - ax) + (cy - ay2) * (by2 - ay2)) / len / len));
        if (Math.hypot(ax + t * (bx - ax) - cx, ay2 + t * (by2 - ay2) - cy) < 11) problems.push(['slant over letter', a, b, i]) }
      continue;
    }
    const subs = d.split(/(?=M)/);
    if (subs.length !== (got === 'split' ? 2 : 1)) problems.push(['runs', a, b, subs.length]);
    subs.forEach((s, k) => {
      const pts = points(s), xs = pts.map(p => p[0]), ys = pts.map(p => p[1]), row = got === 'split' && k ? by : ay;
      if (Math.max(...ys) - Math.min(...ys) > 7.5) problems.push(['across rows', a, b, k]);
      if (Math.min(...ys.map(y => Math.abs(y - row))) < 8) problems.push(['through its row', a, b, k]);
      if (Math.min(...xs) < 0 || Math.max(...xs) > vb.width || Math.min(...ys) < 1.5 || Math.max(...ys) > vb.height - 1.5) problems.push(['outside', a, b, k]);
      const level = ys.reduce((m, y) => Math.abs(y - row) > Math.abs(m - row) ? y : m, ys[0]);
      runs.push({id: [a, b, k], level, lo: Math.min(...xs), hi: Math.max(...xs)});
      for (let i = 0; i < cells.length; i++) {
        if (i === a || i === b) continue;
        const [cx, cy] = center(i);
        for (const [x, y] of pts) {
          if (Math.abs(x - cx) < 8 && Math.abs(y - cy) < ext(i, x - cx)[y < cy ? 0 : 1] + 1.5) { problems.push(['over a letter', a, b, k, i]); break }
          if (sampled.has(i) && Math.hypot(x - cx, y - cy) < 13.5) { problems.push(['into a ring', a, b, k, i]); break }
        }
      }
    });
    if (got === 'split') {
      const heads = el.querySelector('path.head').getAttribute('d').split(/(?=M)/);
      const shape = h => { const n = h.match(/-?[\\d.]+/g).map(Number); return [n[2] - n[0], n[3] - n[1], n[4] - n[0], n[5] - n[1]].map(v => v.toFixed(2)).join() };
      if (heads.length !== 2 || shape(heads[0]) !== shape(heads[1])) problems.push(['heads', a, b, heads]);
    }
  }
  runs.forEach((r, i) => runs.slice(0, i).forEach(q => { if (Math.abs(r.level - q.level) < 6 && Math.min(r.hi, q.hi) - Math.max(r.lo, q.lo) > 1) problems.push(['along another', r.id, q.id]) }));
  tmp.remove();
  return {pairs, problems};
})()"""


def counted_groups(sheet, p):
    """Ink.count's groups at gap p, as table.js sees them: pairs of the same two letters (symbols) p apart, in the order
    first met, more than one each, the largest first (a stable sort, as Array.prototype.sort)."""
    groups = {}
    for i in range(len(sheet) - p):
        groups.setdefault(sheet[i] + sheet[i + p], []).append(i)
    return sorted((g for g in groups.values() if len(g) > 1), key=len, reverse=True)


def pair_lines_round4(browser):
    """Round 4, second half, A2: the pair lines on the paper (the owner, 12/21: "線が被ってしまう問題、行送りになっているときに
    違和感を感じる問題を解消したい"; "解説時は2本にわけてよいが、実際に文字をどんどん解読しているところは斜めに読んでいく様子の方が
    ダイナミック。"; a figure and a sentence in "その2か所"). Chromium, 1280 (mouse) and 390 and 320 (touch).
    Practice 1's graph, Count pairs. Gap 5: the N…I pairs of row 1 (N 2 → I 7, N 5 → I 10) are two arcs, one over the
    letters and one under, apart; N of row 6 → I of row 7 is two lines, out at the right edge and in at the left edge,
    with heads of one shape, and no line goes across the paper. Gap 6 (T…T): arcs and two lines alike. Gap 14: the seven
    pairs stay short slanted lines from letter to letter. Every gap of Practices 1 and 4 and of the finale passes the same
    checks (PAIR_LINES), with the pairs table.js counts. Trace reading keeps the straight lines (slanting from row to row)
    and the replay too. The note under the paper says that a line out at the right edge and one in at the left edge are
    one pair only while such a pair is on the paper; in one column its place is kept, so the dial does not move from gap
    to gap. The Counting window, under "Pairs at the edges": the two sentences, then the figure (two lines = one slanted
    line), read as one sentence, drawn as the paper draws its lines, heads and rings, inside the window at 320, in
    Japanese and English, and while the peaks are hidden. The lessons draw their pairs as arcs (lesson 5's reading in
    teal). Forced colors: the lines, heads and the figure take the system colors. Reduced motion, Motion off: no
    animation on the lines."""
    day = lambda *ids: [{"id": n, "date": "2026-12-21"} for n in ids]
    TEAL = "rgb(21, 86, 85)"
    NOTE_JA = "赤い線　同じ2文字の組を結びます。"
    # V1-7: "a row below": past a row's width, the line comes in two rows down.
    SPLIT_JA = "右端から出る線と、下の行の左端から入る線で1組です。"
    NOTE_EN = "Red · Lines join matching pairs."
    SPLIT_EN = "A line leaving the right edge and one entering at the left edge of a row below make one pair."
    EDGE_JA = "行の右端まで進んだら、次の行の左端から続けて数えます。2本で描いても斜めの1本で描いても、同じ組です。"
    EDGE_EN = "At the right end of a row, counting goes on from the left end of the next row. Drawn as two lines or as one slanted line, it is the same pair."
    FIG_JA = "行の右端から出る線と、次の行の左端から入る線の2本が、同じ2文字を結ぶ斜めの1本と等しいことを示す図。"
    FIG_EN = "Diagram: a pair drawn as two lines, one leaving the right edge of a row and one entering at the left edge of the next row, equals the same pair drawn as one slanted line."
    STRAIGHT = re.compile(r"^M[-\d. ]+L[-\d. ]+$")

    def fresh(width, height, state, lang="ja", touch=False, wait="#graph .bar", motion="reduce", forced=None):
        context = browser.new_context(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion=motion, has_touch=touch,
                                      **({"forced_colors": forced} if forced else {}))
        page = context.new_page()
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**state, "lang": lang})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector(wait)
        return page, errors

    def bar(page, gap, count=True):
        page.click(f'[data-p="{gap}"]')
        if page.is_visible("#traceTypes"):
            page.click("#traceTypes button:" + ("first-of-type" if count else "last-of-type"))
        return page.evaluate(PAIR_LINES)

    def drawn(page):
        return page.evaluate("[...document.querySelectorAll('#gridBox .traces [data-pair]')].map(e => [e.dataset.pair, e.dataset.form, e.dataset.side || ''])")

    def runs_of(page, pair):
        return page.evaluate("""p => { const el = document.querySelector(`#gridBox .traces [data-pair="${p}"]`);
          return (el.matches('path') ? el : el.querySelector('path.sample')).getAttribute('d').split(/(?=M)/).map(d => {
            const t = document.createElementNS('http://www.w3.org/2000/svg', 'path'); t.setAttribute('d', d); el.ownerSVGElement.appendChild(t);
            const L = t.getTotalLength(), a = t.getPointAtLength(0), b = t.getPointAtLength(L); t.remove(); return [a.x, a.y, b.x, b.y] }) }""", pair)

    # Practice 1 at 1280: the gaps the owner's words name, then every gap.
    page, errors = fresh(1280, 900, PRACTICE_READY)
    data = page.evaluate("({sheet: PAPERS[4].sheet, cols: PAPERS[4].cols, w: 26 * PAPERS[4].cols + 10})")
    sheet1, cols, w = data["sheet"], data["cols"], data["w"]
    xy = lambda i: (18 + 26 * (i % cols), 18 + 26 * (i // cols))
    five = bar(page, 5)
    assert not five["problems"], five["problems"]
    group = counted_groups(sheet1, 5)[0]
    assert [sheet1[a] + sheet1[a + 5] for a in group] == ["NI"] * 3 and group == [1, 4, 73], group
    assert drawn(page) == [["1 6", "arc", "over"], ["4 9", "arc", "under"], ["73 78", "split", "over over"]], drawn(page)
    # N 2 → I 7 and N 5 → I 10 of row 1 (columns from 1): one over the letters, one under, so each keeps its two ends.
    (over,), (under,) = runs_of(page, "1 6"), runs_of(page, "4 9")
    assert over[1] < xy(1)[1] - 8 and over[3] < xy(6)[1] - 8 and under[1] > xy(4)[1] + 8 and under[3] > xy(9)[1] + 8, (over, under)
    # N of row 6 → I of row 7: out at the right edge (the line stops at its head's base) and in at the left edge (from
    # inside its head, which covers the line's round end), each in its own row; the heads are at the edges, pointing right.
    out, back = runs_of(page, "73 78")
    assert abs(out[2] - (w - 10)) < .01 and abs(back[0] - 3.5) < .01 and out[1] < xy(73)[1] and back[3] < xy(78)[1], (out, back)
    assert abs(out[3] - (xy(73)[1] - 14.5)) < .01 and abs(back[1] - (xy(78)[1] - 14.5)) < .01, (out, back)
    heads = page.get_attribute('#gridBox .traces [data-pair="73 78"] path.head', "d")
    assert heads == f"M{w - 10} {xy(73)[1] - 18}L{w - 2} {xy(73)[1] - 14.5}L{w - 10} {xy(73)[1] - 11}ZM2 {xy(78)[1] - 18}L10 {xy(78)[1] - 14.5}L2 {xy(78)[1] - 11}Z", heads
    # No line across the paper: no straight line at all at this gap.
    assert not [d for d in page.locator("#gridBox .traces path").evaluate_all("es => es.map(e => e.getAttribute('d'))") if STRAIGHT.match(d)]
    assert page.inner_text("#traceTypes small") == NOTE_JA + SPLIT_JA
    assert page.locator("#traceTypes .splitNote .unbroken").all_text_contents() == ["1組"]
    # Gap 6, T…T: arcs and two lines, as the data has them.
    six = bar(page, 6)
    assert not six["problems"], six["problems"]
    group = counted_groups(sheet1, 6)[0]
    assert [sheet1[a] + sheet1[a + 6] for a in group] == ["TT"] * 4
    assert [(f[0], f[1]) for f in drawn(page)] == [(f"{a} {a + 6}", "arc" if a // cols == (a + 6) // cols else "split") for a in group], drawn(page)
    # Gap 14: the pairs of the peak stay short slanted lines, one row down and one right, from letter to letter.
    fourteen = bar(page, 14)
    assert not fourteen["problems"], fourteen["problems"]
    group = next(g for g in counted_groups(sheet1, 14) if 0 in g)
    assert len(group) == 7 and all(f == "slant" for _, f, _ in drawn(page))
    assert page.locator("#gridBox .traces path").evaluate_all("es => es.map(e => e.getAttribute('d'))") == [
        f"M{xy(a)[0]} {xy(a)[1]}L{xy(a)[0] + 26} {xy(a)[1] + 26}" for a in group]
    assert page.inner_text("#traceTypes small") == NOTE_JA and page.locator("#traceTypes .splitNote.off").count() == 1
    # Trace reading at gap 5: the reading as read, straight from letter to letter, slanting back to row 2 after 11.
    bar(page, 5, count=False)
    assert not page.locator("#gridBox .traces [data-pair]").count()
    reading = page.locator("#gridBox .traces path.sample").evaluate_all("es => es.map(e => e.getAttribute('d'))")
    assert reading == [f"M{xy(5 * k)[0]} {xy(5 * k)[1]}L{xy(5 * k + 5)[0]} {xy(5 * k + 5)[1]}" for k in range(6)], reading
    assert xy(15)[1] == xy(10)[1] + 26 and xy(15)[0] < xy(10)[0]
    assert page.inner_text("#traceTypes small") == "緑の線　1 → 6 → 11 → 16 → 21 → 26 → 31"
    page.click("#traceTypes button:first-of-type")
    assert page.inner_text("#traceTypes small") == NOTE_JA + SPLIT_JA
    # English: the same note.
    page.click("#lang")
    assert page.inner_text("#traceTypes small") == NOTE_EN + " " + SPLIT_EN
    bar(page, 14)
    assert page.inner_text("#traceTypes small") == NOTE_EN
    page.click("#lang")
    # The Counting window: under "Pairs at the edges", the two sentences, the figure, then the pairs off the paper.
    page.click("#inspect")
    edge = page.locator("#boxBody h3", has_text="紙の端の組")
    assert edge.count() == 1
    order = page.evaluate("""() => { const h = [...document.querySelectorAll('#boxBody h3')].find(e => e.textContent === '紙の端の組');
      return [h.nextElementSibling.tagName, h.nextElementSibling.nextElementSibling.className, h.nextElementSibling.nextElementSibling.nextElementSibling.tagName] }""")
    assert order == ["P", "edgeFigure", "P"], order
    assert page.locator("#boxBody .edgeFigure").evaluate("f => f.previousElementSibling.innerText") == EDGE_JA
    assert page.locator("#boxBody .edgeFigure").evaluate("f => f.previousElementSibling.querySelectorAll('.unbroken').length") == 2
    assert "いちばん高い棒であることは変わりません" in page.locator("#boxBody .edgeFigure").evaluate("f => f.nextElementSibling.innerText")
    figure = page.locator("#boxBody .edgeFigure")
    assert figure.get_attribute("role") == "img" and figure.get_attribute("aria-label") == FIG_JA
    assert page.get_attribute("#boxBody .edgeFigure svg", "aria-hidden") == "true"
    lines = page.evaluate("""() => { const f = document.querySelector('#boxBody .edgeFigure');
      return {two: f.querySelector('.twoLines .line').getAttribute('d').split(/(?=M)/).length, heads: f.querySelector('.twoLines .head').getAttribute('d').split(/(?=M)/).length,
        one: f.querySelector('.oneLine .line').getAttribute('d'), rings: f.querySelectorAll('.ring').length, sheets: f.querySelectorAll('.sheet').length, equals: !!f.querySelector('.equals')} }""")
    assert lines["two"] == 2 and lines["heads"] == 2 and STRAIGHT.match(lines["one"]) and lines["rings"] == 4 and lines["sheets"] == 2 and lines["equals"], lines
    # Drawn as the paper draws them: a line, its opacity, a head and a ring (two lines at gap 5 are on the paper now).
    page.click("#close")
    bar(page, 5)
    page.click("#inspect")
    look = page.evaluate("""() => { const s = e => getComputedStyle(e), f = document.querySelector('#boxBody .edgeFigure'), g = document.querySelector('#gridBox .traces .split');
      const ring = document.querySelector('#gridBox .cell.sampled .ink-ring');
      return [[s(f.querySelector('.line')).stroke, s(f.querySelector('.line')).strokeWidth, s(f.querySelector('.pair')).opacity, s(f.querySelector('.head')).fill, s(f.querySelector('.ring')).fill, s(f.querySelector('.ring')).stroke],
              [s(g.querySelector('path.sample')).stroke, s(g.querySelector('path.sample')).strokeWidth, s(g).opacity, s(g.querySelector('path.head')).fill, s(ring).fill, s(ring).stroke]] }""")
    assert look[0] == look[1], look
    page.click("#close")
    page.click("#lang")
    page.click("#inspect")
    assert page.locator("#boxBody .edgeFigure").evaluate("f => f.previousElementSibling.innerText") == EDGE_EN
    assert page.get_attribute("#boxBody .edgeFigure", "aria-label") == FIG_EN
    page.click("#close")
    page.click("#lang")
    # Every gap of Practice 1 here, then Practice 4 and the finale: the checks hold, with the pairs table.js counts.
    def sweep(page, stage, sheet, cols, target, first):
        fallback = []
        for gap in range(1, 31):
            result = bar(page, gap)
            assert not result["problems"], (stage, gap, result["problems"])
            groups = counted_groups(sheet, gap)
            group = next(g for g in groups if first in g) if gap == target else groups[0]
            assert [p[:2] for p in result["pairs"]] == [[a, a + gap] for a in group], (stage, gap, result["pairs"])
            fallback += [(gap, p[0]) for p in result["pairs"] if p[4]]
            # A pair far down to the right keeps its straight line only where two lines would lie along others: one at most.
            assert sum(1 for p in result["pairs"] if p[4]) <= 1, (stage, gap)
            split = any(p[2] == "split" for p in result["pairs"])
            assert (page.locator("#traceTypes .splitNote:not(.off)").count() == 1) == split, (stage, gap)
        return fallback
    assert len(sweep(page, 4, sheet1, cols, 14, 0)) <= 3
    assert not errors, errors
    page.context.close()
    for stage, state in ((5, {**PRACTICE_READY, "stage": 5, "done": day(4, 2)}), (6, {**FINALE_READY, "done": day(4, 5)})):
        page, errors = fresh(1280, 900, state)
        paper = page.evaluate(f"({{sheet: PAPERS[{stage}].sheet, cols: PAPERS[{stage}].cols, target: PAPERS[{stage}].target}})")
        first = {5: 121, 6: 96}[stage]
        assert not sweep(page, stage, paper["sheet"], paper["cols"], paper["target"], first), stage
        assert not errors, errors
        page.context.close()
    # The replay reads as before: at letter 0 the two pairs of the peak, slanted; then the reading, straight from letter
    # to letter (with short dashed ends where it goes on at an edge), no arcs and no two lines.
    page, errors = fresh(1280, 900, PRACTICE_READY)
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]'):
        page.click(sel)
    page.wait_for_selector("#playback:not([hidden])")
    assert all(f == "slant" for _, f, _ in drawn(page)) and len(drawn(page)) == 2
    for _ in range(9):
        page.click("#step")
    assert int(page.inner_text("#counter").split(" /")[0]) >= 8
    assert not page.locator("#gridBox .traces [data-pair], #gridBox .traces .arc, #gridBox .traces .split").count()
    ds = page.locator("#gridBox .traces path").evaluate_all("es => es.map(e => [e.getAttribute('class'), e.getAttribute('d')])")
    assert ds and all(STRAIGHT.match(d) or (c == "wrap" and re.fullmatch(r"M[-\d. ]+l11 10 M[-\d. ]+l-11 -10", d)) for c, d in ds), ds
    assert any(c == "wrap" for c, _ in ds) and any(STRAIGHT.match(d) and c in ("", "tracing") for c, d in ds), ds
    assert not errors, errors
    page.context.close()
    # One column (390, touch): the note keeps its place while it is not needed, so the dial stays put from gap to gap.
    for lang in ("ja", "en"):
        page, errors = fresh(390, 844, PRACTICE_READY, lang, touch=True)
        heights = {}
        for gap in (5, 14, 6, 13, 3):
            bar(page, gap)
            heights[gap] = page.evaluate("document.getElementById('traceTypes').getBoundingClientRect().height")
        assert len(set(heights.values())) == 1, heights
        assert page.locator("#traceTypes .splitNote:not(.off)").count() == 1
        bar(page, 14)
        assert page.evaluate("getComputedStyle(document.querySelector('#traceTypes .splitNote')).visibility") == "hidden"
        assert page.inner_text("#traceTypes small") == (NOTE_JA if lang == "ja" else NOTE_EN)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        page.context.close()
    # 320 (touch): the figure fits the window; while the peaks are hidden (a review), the window keeps it.
    page, errors = fresh(320, 640, {**PRACTICE_READY, "done": day(4)}, touch=True)
    page.click("#inspect")
    box = page.evaluate("""() => { const f = document.querySelector('#boxBody .edgeFigure').getBoundingClientRect(), b = document.getElementById('boxBody').getBoundingClientRect();
      return [f.left >= b.left, f.right <= b.right, f.width > 200, document.getElementById('boxBody').scrollWidth <= document.getElementById('boxBody').clientWidth] }""")
    assert all(box), box
    page.click("#close")
    page.click("#hunt")
    page.wait_for_selector("#graph.masked")
    page.click("#inspect")
    assert page.locator("#boxBody .edgeFigure").count() == 1 and not re.search("14|26|31", page.inner_text("#boxBody"))
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    page.context.close()
    # The lessons: their pairs as arcs; lesson 5's reading in teal. No line moves with reduced motion or Motion off.
    for motion, calm in (("reduce", False), ("no-preference", True)):
        page, errors = fresh(1280, 900, {**PRACTICE_READY, "taught": False, "calm": calm}, wait="#senderMemo", motion=motion)
        page.click("#teach")
        for i in (39, 2):
            page.click(f'.cell[data-index="{i}"]')
        page.click("#teach")
        for a, b in ((0, 1), (1, 2)):
            page.locator("#eePad button").nth(a).click()
            page.locator("#eePad button").nth(b).click()
        assert [f for _, f, _ in drawn(page)] == ["arc"] * 3 and not page.evaluate(PAIR_LINES)["problems"]
        assert page.evaluate("document.getAnimations().filter(a => a.effect && a.effect.target && a.effect.target.closest('.traces')).length") == 0
        page.click("#teach")
        second_th = page.evaluate("[...PAPERS[4].sheet.matchAll(/TH/g)].map(m => m.index)[1]")
        page.click(f'.cell[data-index="{second_th}"]')
        page.click('[data-guess="more"]')
        page.click("#teach")
        assert [f for _, f, _ in drawn(page)] == ["arc"] * 5 and not page.evaluate(PAIR_LINES)["problems"]
        page.click("#teach")
        assert drawn(page) == [["0 2", "arc", "over"]]
        page.click("#teach")
        assert [p for p, _, _ in drawn(page)] == ["0 2", "2 4"] and not page.evaluate(PAIR_LINES)["problems"]
        assert page.locator("#gridBox .traces path.arc").evaluate_all("es => es.map(e => getComputedStyle(e).stroke)") == [TEAL, TEAL]
        assert not errors, errors
        page.context.close()
    # Forced colors: the lines, the heads and the figure take the system colors (the same as the rings' Highlight).
    page, errors = fresh(1280, 900, PRACTICE_READY, forced="active")
    bar(page, 5)
    paint = page.evaluate("""() => { const s = e => getComputedStyle(e), g = document.querySelector('#gridBox .traces .split');
      return {head: s(g.querySelector('path.head')).fill, line: s(g.querySelector('path.sample')).stroke, arc: s(document.querySelector('#gridBox .traces path.arc')).stroke,
        ring: s(document.querySelector('#gridBox .cell.sampled .ink-ring')).stroke} }""")
    assert len(set(paint.values())) == 1 and paint["head"] not in ("none", "rgba(0, 0, 0, 0)"), paint
    page.click("#inspect")
    fig = page.evaluate("""() => { const f = document.querySelector('#boxBody .edgeFigure'), s = q => getComputedStyle(f.querySelector(q));
      return {line: s('.line').stroke, head: s('.head').fill, ring: s('.ring').stroke, sheet: s('.sheet').stroke, dot: s('.dot').fill, equals: s('.equals').stroke} }""")
    assert fig["line"] == fig["head"] == fig["ring"] == paint["line"], (fig, paint)
    assert all(v not in ("none", "rgba(0, 0, 0, 0)") for v in fig.values()) and fig["sheet"] == fig["dot"] == fig["equals"], fig
    assert not errors, errors
    page.context.close()
    print("PASS: round 4, second half, A2: pairs in a row as arcs kept apart (N…I at gap 5), pairs going on to the next row as two lines with matching heads (no line across the paper), gap 14 still slanted, every gap of Practices 1 and 4 and the finale clean; Trace reading and the replay straight; the note under the paper only with two lines, its place kept in one column; the Counting window's figure and sentences (JA/EN, 320, hidden peaks), as the paper draws; lessons' arcs; forced colors; no motion")


def pair_lines_round4_engines(pw):
    """Round 4, second half, A2 in Firefox (1280, keys) and WebKit (375 and 320, touch): at gaps 5, 6 and 14 of Practice
    1 the pairs pass PAIR_LINES (arcs apart, two lines with their heads, slanted lines at 14), the note under the paper
    shows only with two lines, and the Counting window's figure fits, in Japanese and English."""
    for engine, width, height, touch, lang in (("firefox", 1280, 900, False, "en"), ("webkit", 375, 667, True, "ja"), ("webkit", 320, 640, True, "en")):
        browser = getattr(pw, engine).launch()
        try:
            page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce", has_touch=touch)
            page.set_default_timeout(10000)
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
            page.goto(URL)
            page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**PRACTICE_READY, "lang": lang})
            page.reload()
            page.click("#quiet")
            page.wait_for_selector("#graph .bar")
            split_note = {"ja": "右端から出る線と、下の行の左端から入る線で1組です。", "en": "A line leaving the right edge and one entering at the left edge of a row below make one pair."}[lang]
            for gap, forms in ((5, ["arc", "arc", "split"]), (6, ["arc", "split", "arc", "split"]), (14, ["slant"] * 7)):
                page.click(f'[data-p="{gap}"]')
                page.click("#traceTypes button:first-of-type")
                result = page.evaluate(PAIR_LINES)
                assert not result["problems"] and [p[2] for p in result["pairs"]] == forms, (engine, width, gap, result)
                assert (split_note in page.inner_text("#traceTypes small")) == (gap != 14), (engine, width, gap)
            if engine == "firefox":
                page.focus("#inspect")
                page.keyboard.press("Enter")
            else:
                page.click("#inspect")
            page.wait_for_selector("#boxBody .edgeFigure")
            fit = page.evaluate("""() => { const f = document.querySelector('#boxBody .edgeFigure').getBoundingClientRect(), b = document.getElementById('boxBody').getBoundingClientRect();
              return f.left >= b.left && f.right <= b.right && f.height > 40 && document.documentElement.scrollWidth <= innerWidth }""")
            assert fit, (engine, width)
            assert page.locator("#boxBody .edgeFigure .twoLines .head").get_attribute("d").count("M") == 2
            assert not errors, (engine, width, errors)
            page.close()
        finally:
            browser.close()
    print("PASS: round 4, second half, A2 in Firefox 1280 (keys) and WebKit 375/320 (touch): arcs apart, two lines with heads, gap 14 slanted, the note only with two lines, the Counting window's figure fits")


def post_ellipsis_round4b(browser):
    """Round 4, second half, T: the owner's principle of instruction 2 (12/19 and 12/21: a part of a reading ends in "…",
    so it is not taken for the whole; "あとは同様の考えで水平展開") on the other letters too (post.js, A1's open issue).
    The cards' opening and middle, the note under a card that does not read on (the seven letters after its opening, or
    its middle after THE MOON) and hint 3 end each part in "…", once, on screen only: what is read aloud has none.
    Japanese and English at 1280, and at 320 (touch), where each card keeps its "…" inside."""
    day = lambda *ids: [{"id": n, "date": "2026-12-21"} for n in ids]
    heard = lambda page: page.evaluate("window.heard")

    def fresh(width, height, lang, touch=False):
        page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion="reduce", has_touch=touch)
        page.set_default_timeout(8000)
        page.add_init_script(HEAR)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.goto(URL)
        page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", {**PRACTICE_READY, "done": day(4), "lang": lang})
        page.reload()
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        for sel in ('[data-p="14"]', "#commit", "#skip", "#after [data-post]"):
            page.click(sel)
        page.wait_for_selector(".postLead")
        return page, errors

    def paper(page, i):
        page.click(f'[data-note="{i}"]')
        sheet = "".join(page.locator(".postGrid span").all_text_contents())
        n = len(sheet)
        totals = page.locator(".postChart .bar").evaluate_all("bs => bs.map(b => Number(b.getAttribute('aria-label').match(/[0-9]+/g)[1]))")
        reading = lambda g, start=0, k=7: "".join(sheet[((start + j) * g) % n] for j in range(k))
        return sheet, n, totals, reading

    for width, height, touch, lang in ((1280, 900, False, "ja"), (1280, 900, False, "en"), (320, 640, True, "ja"), (320, 640, True, "en")):
        ja = lang == "ja"
        tag = (width, lang)
        page, errors = fresh(width, height, lang, touch)
        # "From the shore": 13 against the other tall bar, read at 13 and at the other.
        sheet, n, totals, reading = paper(page, 0)
        ranked = sorted(range(1, 31), key=lambda g: -totals[g - 1])
        target, other = 13, next(g for g in ranked if g not in (13, 1))
        page.click(f'[data-step="{target}"]')
        page.evaluate("window.heard.length = 0")
        page.click(f'[data-step="{other}"]')
        # Read aloud when a bar is chosen: its opening and middle, no "…".
        said = " ".join(heard(page))
        assert reading(other) in said and "…" not in said, (tag, said)
        for g in (target, other):
            codes = page.locator(f'[data-try="{g}"] code').all_text_contents()
            assert codes == [reading(g) + "…", reading(g, n // 2) + "…"], (tag, g, codes)
            assert page.locator(f'[data-try="{g}"] code > i.more[aria-hidden=true]').count() == 2, (tag, g)
        # Each card keeps its "…" inside, its letters whole (320: two cards side by side).
        fit = page.evaluate("""() => [...document.querySelectorAll('#postChoices code')].every(c => {
            const r = c.querySelector('.more').getBoundingClientRect(), b = c.closest('button').getBoundingClientRect();
            return c.scrollWidth <= c.clientWidth + 1 && r.right <= b.right + 1 && r.left >= b.left - 1 })""")
        assert fit and page.evaluate("document.documentElement.scrollWidth <= innerWidth"), tag
        # A card that does not read on: the seven letters after its opening, then "…" (no period after it in English).
        page.click(f'[data-try="{other}"]')
        more = reading(other, 7)
        assert page.inner_text("#postFeedback") == (f"間隔{other}では {reading(other)} の次は {more}…。英語が続くまで、別の棒も試してみよう。" if ja else
                                                    f"Gap {other} gives {reading(other)} followed by {more}… Try another bar and look for English that keeps going."), (tag, page.inner_text("#postFeedback"))
        assert page.locator("#postFeedback > i.more[aria-hidden=true]").count() == 1
        # Hint 3: the opening and the middle at the gap, each with "…"; read aloud without.
        page.click("#postHelp")
        page.click("#morePostHint")
        page.evaluate("window.heard.length = 0")
        page.click("#morePostHint")
        hint = page.inner_text("#postHint p")
        assert hint == (f"間隔13で読むと、書き出しが {reading(13)}…、途中が {reading(13, n // 2)}… です。" if ja else
                        f"At gap 13 the opening is {reading(13)}… and the middle is {reading(13, n // 2)}…"), (tag, hint)
        said = [h for h in heard(page) if reading(13) in h]
        assert said and "…" not in said[-1] and reading(13, n // 2) in said[-1], (tag, heard(page))
        # "Under the stars": THE MOON at 8 does not read on; its middle, with "…".
        sheet, n, totals, reading = paper(page, 2)
        for g in (8, 15):
            page.click(f'[data-step="{g}"]')
        assert page.locator('[data-try="8"] code').all_text_contents() == ["THEMOON…", reading(8, n // 2) + "…"]
        page.click('[data-try="8"]')
        middle = reading(8, n // 2)
        assert page.inner_text("#postFeedback") == (f"THE MOON は「月」。文の途中の {middle}… も読めるかな？　もう一方の途中と比べよう。" if ja else
                                                    f"THE MOON fits. Can you read {middle}… in the middle? Compare it with the middle at the other gap."), (tag, page.inner_text("#postFeedback"))
        # Never twice, and nothing runs off the side.
        assert "……" not in page.inner_text("#post") and page.evaluate("document.documentElement.scrollWidth <= innerWidth"), tag
        assert not errors, (tag, errors)
        page.close()
    print("PASS: round 4, second half, T: the other letters end every part of a reading in \"…\" (the cards' opening and middle, the note after a card, hint 3), on screen only, in Japanese and English, at 1280 and 320")


# Round 4, second half, K (checked in KT): the keys of the solved letters in the archive (key archive design, 7.1).
# The sounds played: Foley is a frozen object, so the window's Foley is replaced (table.js plays through it each time).
KEY_SOUNDS = """(() => { window.sounds = []; const real = window.Foley;
  window.Foley = {enable: real.enable, stop: real.stop, play: (name, gain) => { window.sounds.push(name); return real.play(name, gain) },
    get enabled() { return real.enabled }}; })()"""
# Every key that settled on its shelf with its motion, and the motion it got: the class goes again when the motion
# ends, so it is watched.
KEY_ARRIVALS = """(() => { window.arrivals = []; window.motions = [];
  new MutationObserver(records => { for (const r of records) if (r.target.classList.contains('arriving')) {
    const s = getComputedStyle(r.target); window.arrivals.push(r.target.dataset.archive); window.motions.push(s.animationName + ' ' + s.animationDuration) } })
    .observe(document.getElementById('box'), {attributes: true, attributeFilter: ['class'], subtree: true}); })()"""
KEY_DUP_IDS = "(() => { const n = {}; for (const e of document.querySelectorAll('[id]')) n[e.id] = (n[e.id] || 0) + 1; return Object.keys(n).filter(k => n[k] > 1) })()"
# A key's table as drawn and read aloud: each row's letter (for the eyes) and its line for the ear; each symbol by its
# line for the ear (the transcription first), its count under it and its frame.
KEY_ROWS = """() => [...document.querySelectorAll('#boxBody .bookRows li')].map(li => ({letter: li.querySelector('b').textContent,
  hidden: li.querySelector('b').getAttribute('aria-hidden'), said: li.querySelector(':scope > .sr').textContent,
  signs: [...li.querySelectorAll('.bookSign')].map(s => ({said: s.querySelector('.sr').textContent, count: +s.querySelector('small').textContent,
    quiet: s.querySelector('small').getAttribute('aria-hidden'), framed: s.classList.contains('framed'), drawn: s.querySelectorAll('svg').length}))}))"""
# finale_round3's page text (G3): the page outside drawings, hidden text included, labels and values, and what was
# announced; and the later words of the finale that the summary setting never shows.
KEY_PAGE_TEXT = """() => {
  const out = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) if (!n.parentElement.closest('svg,script,style')) out.push(n.data);
  for (const el of document.querySelectorAll('[aria-label],[aria-valuetext],[title]'))
    for (const a of ['aria-label','aria-valuetext','title']) if (el.getAttribute(a)) out.push(el.getAttribute(a));
  return out.join(' ').replace(/\\s+/g, '') + ' ' + (window.heard || []).join(' ').replace(/\\s+/g, '');
}"""
KEY_LATER = re.compile("AFRAIDOFTHEGAS|GASCHAMBER|SLAVES|PARADLCE|SOOHER|WORV|ENOUGH|BECAASE|AFRAIDOFDEATH|NOTHINGWHEN|DEATH")


def key_rows(ct, key):
    """A key's table in the design's order (4.2): the letters used, A to Z; in a row the symbols most used first, the
    same count in the order they first appear on the page read across from the top left; each with its count."""
    count, first = Counter(ct), {}
    for i, c in enumerate(ct):
        first.setdefault(c, i)
    return [(letter, [(c, count[c]) for c in sorted((c for c in key if key[c] == letter), key=lambda c: (-count[c], first.get(c, len(ct))))])
            for letter in sorted(set(key.values()))]


def key_page(browser, width=1280, height=900, touch=False, motion="reduce", clock=False):
    page = browser.new_page(locale="ja-JP", viewport={"width": width, "height": height}, reduced_motion=motion, has_touch=touch)
    page.set_default_timeout(8000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.add_init_script(HEAR)
    if clock:
        page.clock.install()
    return page, errors


def key_store(page, state):
    """A record in storage, the page loaded again with it, and its sounds and arrivals noted from then on."""
    page.goto(URL)
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", state)
    page.reload()
    page.evaluate(KEY_SOUNDS)
    page.evaluate(KEY_ARRIVALS)


def key_saved(page):
    return page.evaluate("JSON.parse(localStorage.getItem('hlo.solverstable.preview.1'))")


def key_until(page, script, arg=None, what=""):
    """Wait for a script to be true by asking the page again and again, not by its frames (a stopped clock stops those)."""
    for _ in range(150):
        if page.evaluate(script, arg):
            return
        page.wait_for_timeout(20)
    raise AssertionError("timed out: " + (what or script))


def key_closed(page):
    """The window hides first; its close event gives the focus back and lets go of the view a moment later."""
    page.wait_for_selector("#box", state="hidden")
    key_until(page, "() => !document.getElementById('box').open && !document.getElementById('box').dataset.view", what="the close event")


def key_status(page, line):
    """The window's status line says the line (a frame after the window opens)."""
    key_until(page, "t => document.getElementById('boxStatus').textContent === t", line, "the status line: " + line)


def key_scene(page, scene, progress, lang="ja", **extra):
    key_store(page, {**PRACTICE_READY, "lang": lang, "caseProgress": progress, "resumeCase": True, "caseView": {"at": scene, "parts": 0}, **extra})
    page.click("#quiet")
    page.wait_for_selector("#caseTitle")


def key_dawn(page, state, pause=False):
    """The finale read to its dawn. pause stops the clock first, so that the dawn's first light (4.1 s) stays."""
    key_store(page, state)
    page.click("#quiet")
    page.wait_for_selector("#graph .bar")
    for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
        page.click(sel)
    if pause:
        page.clock.pause_at(page.evaluate("Date.now()") + 20)
    page.click("#skip")
    page.wait_for_selector("#finaleKey")


def key_table(page, ct, key, ja):
    """The Key tab's rows are the design's (4.2), every row and symbol read aloud by its letter, its transcription and its
    count (4.5), the letters and counts for the eyes only. Returns the rows. The line ends with a period or not."""
    sep = "、" if ja else ", "
    drawn = page.evaluate(KEY_ROWS)
    assert [(r["letter"], [(s["said"].split(sep)[0], s["count"]) for s in r["signs"]]) for r in drawn] == key_rows(ct, key)
    for r in drawn:
        n = len(r["signs"])
        assert r["hidden"] == "true" and r["said"].rstrip("。.") == (f"{r['letter']}、{n}種類" if ja else f"{r['letter']}, {n} symbol" + "s" * (n != 1)), r
        for s in r["signs"]:
            c, k = s["said"].split(sep)[0], s["count"]
            said = f"{c}、{k}回" + "、あなたが決めた" * s["framed"] if ja else f"{c}, {k} time" + "s" * (k != 1) + ", set by you" * s["framed"]
            assert s["said"].rstrip("。.") == said and s["quiet"] == "true" and s["drawn"] == 1, (r["letter"], s)
    return drawn


def key_archive_case(browser):
    """Round 4, second half (K): Z408's key and the archive (key archive design D1-D6, 2.1, 2.3-2.5, 3.1-3.5, 4.2-4.5,
    7.1). Before the message is read (the guess, caseProgress 1) there is no key anywhere: no button, no shelf, no key
    line on the scans' cards (R24). Once it is read (hardens, 2): the button right under the result (.stamped) and above
    the stamp (R25), plain, with the box drawing; the way on waits for the stamp; Z13's and Z32's cards say there is no
    key. Pressed: the record first (filedKeys 1, the stamps and progress as they were), then the box at the key's Key tab
    with the line, the status line, the New tag and a sheet's sound in place of the window's (R07); 23 rows in the
    design's order, E's seven, the seven framed by the guess (outlined, R14), read aloud, no id twice (no second
    sprite). The tag and the line stay through the tabs and the timeline (R01), the tab on the ways back (R02). The
    Solution tab and its summary switch (the desk's one setting, the scene below follows, the focus on the tab's heading
    and back on the redrawn button, R21); How it was solved in three steps, one under the other (R20), with no sign(s) or
    AI in English (R26). On the list the key just added has one tag, New (the finish, F). Closed: the focus on the
    button, now named "open … in the archive" (D6); opened again, no tag, no line, no status, the window's sound. From
    the list (the key marked Last viewed), the tab seen last. The card's button opens it too. The stamp
    after all that: below the button, and the way on appears. Chromium at 1280 and 390 (touch), Japanese and English,
    starting in the full text and in the summary."""
    for width, height, touch, lang, short in ((1280, 900, False, "ja", False), (1280, 900, False, "en", True),
                                              (390, 844, True, "ja", True), (390, 844, True, "en", False)):
        ja = lang == "ja"

        def w(j, e):
            return j if ja else e
        tag = (width, lang, short)
        page, errors = key_page(browser, width, height, touch)
        fits = lambda: page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        body_fits = lambda: page.evaluate("(() => { const b = document.getElementById('boxBody'); return b.scrollWidth <= b.clientWidth })()")
        dt = lambda: page.locator("#boxBody .archiveMeta dt").all_text_contents()
        pressed = lambda: page.evaluate("[...document.querySelectorAll('#boxBody [data-tab]')].map(b => b.getAttribute('aria-pressed'))")
        # The guess: no key anywhere yet.
        key_scene(page, "crib", 1, lang, brief=short)
        assert not page.locator("#caseKey").count(), tag
        page.click("#caseArchive")
        page.wait_for_selector("#box[open]")
        assert not page.locator("#boxBody .keyShelf, #boxBody .shelfHead").count(), tag
        for item in range(4):
            page.click(f'#boxBody [data-archive="{item}"]')
            assert not page.locator("#boxBody .bookFile").count() and w("対応表", "Key") not in dt(), (tag, item, dt())
        assert not page.locator(".keyBook, [data-archive='6'], [data-archive='7']").count(), tag
        page.keyboard.press("Escape")
        key_closed(page)
        # The message read: the button under the result and above the stamp, plain; the way on waits for the stamp.
        key_scene(page, "hardens", 2, lang, brief=short)
        button = page.locator("#caseKey")
        assert button.inner_text().strip() == w("Z408の対応表を資料箱に入れる", "Add the Z408 key to the archive"), (tag, button.inner_text())
        assert page.evaluate("""(() => { const k = document.getElementById('caseKey'), s = document.querySelector('#story .stamped');
          return s.nextElementSibling === k && k.nextElementSibling === document.getElementById('caseSeal') })()"""), tag
        assert button.get_attribute("aria-haspopup") == "dialog" and button.locator("svg").count() == 1 and "primary" not in (button.get_attribute("class") or "")
        assert page.is_hidden("#caseNext") and page.evaluate("document.getElementById('story').dataset.mood") == "surprise" and fits(), tag
        assert button.bounding_box()["height"] >= 44
        # Z13's and Z32's cards say there is none (R24); Z408's offers to add it.
        page.click("#caseArchive")
        page.wait_for_selector("#box[open]")
        for item in (2, 3, 0):
            page.click(f'#boxBody [data-archive="{item}"]')
            assert dt()[-1] == w("対応表", "Key"), (tag, item, dt())
            if item:
                assert page.locator("#boxBody .archiveMeta dd").last.inner_text() == w("なし（広く認められた解読結果がないため）", "None (no generally accepted solution)")
                assert not page.locator("#boxBody .bookFile").count()
            else:
                assert page.inner_text("#boxBody .bookFile").strip() == w("Z408の対応表を資料箱に入れる", "Add the Z408 key to the archive")
        page.keyboard.press("Escape")
        key_closed(page)
        assert key_saved(page)["filedKeys"] == 0, tag
        # The press: the record first, then the box at the Key tab with the line, the status line and the New tag; ×
        # focused; a sheet's sound, not the window's too (R07).
        before = key_saved(page)
        page.evaluate("window.sounds = []; window.heard.length = 0")
        button.click()
        page.wait_for_selector("#box[open]")
        line = w("Z408の対応表が資料箱に入りました。", "The Z408 key has been added to the archive.")
        key_status(page, line)
        record = key_saved(page)
        assert record["filedKeys"] == 1 and record["stamps"] == before["stamps"] and record["caseProgress"] == before["caseProgress"] == 2, (tag, record)
        assert page.inner_text("#catalogTop b") == w("Z408の対応表", "Z408 key") and pressed() == ["true", "false", "false"], tag
        assert page.locator("#boxBody [data-tab]").all_inner_texts() == [w("対応表", "Key"), w("解読結果", "Solution"), w("解き方", "How it was solved")]
        assert page.inner_text("#boxBody .shelfNote") == line and line in page.evaluate("window.heard"), tag
        assert page.evaluate("document.activeElement.id") == "close" and page.evaluate("window.sounds") == ["page"], (tag, page.evaluate("window.sounds"))
        assert page.evaluate("""[...document.querySelectorAll('#boxBody .keyShelf button')].map(b => [b.dataset.archive, b.getAttribute('aria-pressed'),
          b.querySelector('.newTag')?.textContent])""") == [["6", "true", w("新しく入った", "New")]], tag
        assert not page.locator("#boxBody .shelfHead, #boxBody .scanGate, #boxBody .shelfList").count()
        # The Key tab: its two lines, three points, the label for the eyes, the line for the ear before the rows.
        assert page.locator("#boxBody .keyBook > p").first.inner_text() == w(
            "広く認められているZ408の対応表です。枠の付いた7つは、あなたがI・KILL・LIKEを当てはめて英字を決めた記号です。",
            "This is the generally accepted key to Z408. The seven framed symbols are the ones whose letters you set by placing I, KILL and LIKE.")
        assert page.locator("#boxBody .bookPoints li").count() == 3 and page.get_attribute("#boxBody .bookTag", "aria-hidden") == "true"
        assert page.evaluate("[...document.querySelectorAll('#boxBody .keyBook p.sr')].map(p => p.textContent)") == [w(
            "記号は、書き写しに使う英字や数字で読みます（画面の形と違うこともあります）。",
            "Symbols are read by the letters and numbers used to copy them out (these may differ from the shapes on screen).")]
        assert page.evaluate("""(() => { const p = document.querySelector('#boxBody .keyBook p.sr'), r = p.getBoundingClientRect();
          return r.width <= 1 && r.height <= 1 && !!(p.compareDocumentPosition(document.querySelector('#boxBody .bookRows')) & 4) })()""")
        assert page.get_attribute("#boxBody .bookRows", "aria-label") == w("英字ごとの記号（数字は出てくる回数）", "Symbols for each letter (number = times used)")
        z408 = page.evaluate("CaseNight.z408")
        drawn = key_table(page, z408["ct"], z408["key"], ja)
        assert len(drawn) == 23, tag
        e_row = next(r["signs"] for r in drawn if r["letter"] == "E")
        assert len(e_row) == 7 and max(s["count"] for s in e_row) == 9
        sep = "、" if ja else ", "
        framed = sorted((s["said"].split(sep)[0], r["letter"]) for r in drawn for s in r["signs"] if s["framed"])
        assert framed == sorted([("9", "I"), ("/", "K"), ("U", "I"), ("B", "L"), ("%", "L"), ("P", "I"), ("Z", "E")]), framed
        assert sorted(z408["crib"]) == sorted("9/UB%PZ")
        assert page.evaluate("""[...document.querySelectorAll('#boxBody .bookSign.framed')].every(s => { const c = getComputedStyle(s);
          return c.outlineStyle === 'solid' && c.outlineWidth === '2px' })""")
        # 4.3: each symbol has the shape it has on the paper (the scene's own drawing, the three of ownSigns too, so the
        # backslash is not K's slash). One sprite on the page: the box draws its symbols whole, so no id is there twice.
        assert page.evaluate("""s => [...document.querySelectorAll('#boxBody .bookSign')].filter(b => { const c = b.querySelector('.sr').textContent.split(s)[0],
          own = document.getElementById('zs' + c.charCodeAt(0)); return !own || own.innerHTML !== b.querySelector('svg').innerHTML }).length""", sep) == 0
        assert page.evaluate(KEY_DUP_IDS) == [] and not page.locator("#box .zSprite, #box use").count(), page.evaluate(KEY_DUP_IDS)
        # The status line lives in the window, out of the body each page replaces (2.3); the desk's own is not used.
        assert page.evaluate("""(() => { const s = document.getElementById('boxStatus'); return s.matches('.sr[role=status][aria-atomic=true]') &&
          s.previousElementSibling.matches('#box > .dialog-title') && s.nextElementSibling.id === 'boxBody' })()""") and page.text_content("#announce") != line
        # The card under the tab, then the way to the scans (3.3).
        assert page.evaluate("""(() => { const b = document.getElementById('boxBody'), [k, m, s] = ['.keyBook', '.archiveMeta', '.bookScans'].map(q => b.querySelector(q));
          return !!(k.compareDocumentPosition(m) & 4) && !!(m.compareDocumentPosition(s) & 4) })()""")
        assert body_fits() and fits()
        # R01: the tag and the line stay through the tabs and the timeline; × stays put; the tab pressed keeps the focus.
        close = page.locator("#close").bounding_box()
        for t_ in ("1", "2", "0"):
            page.click(f'#boxBody [data-tab="{t_}"]')
            assert pressed() == [str(i == int(t_)).lower() for i in range(3)] and page.evaluate("document.activeElement.dataset.tab") == t_, (tag, t_)
            assert page.inner_text("#boxBody .shelfNote") == line and page.locator("#boxBody .keyShelf .newTag").count() == 1, (tag, t_)
            assert page.locator("#close").bounding_box() == close and body_fits(), (tag, t_)
            if t_ == "2":
                # How it was solved: the three steps of the record's cards, each with this desk and what really happened,
                # one sentence and two at most (R20), one under the other at every width; no sign(s) or AI (R26).
                steps = page.locator("#boxBody .bookStep").all_inner_texts()
                assert steps[:3] == [w("予想する", "Guess"), w("試し読み", "Try a reading"), w("確かめる", "Check")] and len(steps) == 5, steps
                assert page.locator("#boxBody .bookPair dt").all_inner_texts() == [w("この机で", "At this desk"), w("実際には", "What really happened")] * 3
                assert page.evaluate("""[...document.querySelectorAll('#boxBody .bookPair dd')].every(dd =>
                  dd.getBoundingClientRect().top >= dd.previousElementSibling.getBoundingClientRect().bottom - 1)""")
                if ja:
                    pairs = page.locator("#boxBody .bookPair dd").all_inner_texts()
                    assert all(d.rstrip("。").count("。") <= (0 if k % 2 == 0 else 1) for k, d in enumerate(pairs)), pairs
                how = page.inner_text("#boxBody .keyBook")
                assert w("1969年8月8日", "August 8, 1969") in how and w("ハーデン夫妻", "the Hardens") in how
                assert not SIGN_WORD.search(page.inner_text("#box")) and not re.search(r"\bAI\b", page.inner_text("#box"))
        page.click("#timeline")
        page.wait_for_selector("#shelfBack:not([hidden])")
        page.click("#shelfBack")
        page.wait_for_selector("#boxBody .keyTabs")
        assert pressed()[0] == "true" and page.inner_text("#boxBody .shelfNote") == line and page.locator("#boxBody .newTag").count() == 1, tag
        # R02: back from the timeline, by its button or the browser's Back, the key opens at the tab it showed.
        page.click('#boxBody [data-tab="1"]')
        page.click("#timeline")
        page.wait_for_selector("#shelfBack:not([hidden])")
        page.click("#shelfBack")
        page.wait_for_selector("#boxBody .keyTabs")
        assert pressed() == ["false", "true", "false"] and page.evaluate("document.activeElement.id") == "timeline", tag
        page.click("#timeline")
        page.wait_for_selector("#shelfBack:not([hidden])")
        page.go_back()
        page.wait_for_selector("#boxBody .keyTabs")
        assert pressed() == ["false", "true", "false"] and page.locator("#boxBody .shelfNote").count() == 1, tag
        # The Solution tab: the message or its summary as the setting says, and the last 18 symbols in both.
        last = w("最後の18個の記号は、この対応表で英字にすると、EBEORIETEMETHHPITIになります。その意味は、今もわかっていません。",
                 "With this key, the last 18 symbols read EBEORIETEMETHHPITI. What they mean is still unknown.")

        def full_text():
            assert page.inner_text("#boxBody .bookHead") == w("Z408の全文", "The full Z408 message") and last in page.inner_text("#boxBody .bookResult")
            assert page.inner_text("#boxBody .bookText").startswith("I LIKE KILLING PEOPLE") and page.inner_text("#boxBody .bookTail") == "EBEORIETEMETHHPITI"
            assert page.locator("#boxBody .bookGist").count() == ja and page.inner_text('#boxBody [data-brief="on"]') == w("要旨だけにする", "Show summary only")
            assert page.inner_text("#z408Head") == w("Z408の全文", "The full Z408 message") and page.locator("#story .z408Text").count() == 1
            assert key_saved(page).get("brief") is False

        def summary():
            assert page.inner_text("#boxBody .bookHead") == w("手紙の要旨", "Summary of the message") and last in page.inner_text("#boxBody .bookResult")
            said = " ".join(page.locator("#boxBody .bookResult p").all_inner_texts())
            assert not re.search(r"殺|死|kill|death|dead|\bdie", said, re.I) and not page.locator("#boxBody .bookText").count(), said
            assert page.inner_text('#boxBody [data-brief="off"]') == w("死や暴力に触れる全文を表示する", "Show the full text about death and violence")
            assert page.inner_text("#z408Head") == w("手紙の要旨", "Summary of the message") and not page.locator("#story .z408Text").count()
            assert key_saved(page)["brief"] is True

        def switch(to):
            page.evaluate("document.getElementById('caseKey').dataset.drawn = 'before'")
            page.click(f'#boxBody [data-brief="{to}"]')
            assert page.evaluate("document.activeElement.classList.contains('bookHead')") and pressed() == ["false", "true", "false"], (tag, to)
            assert not page.evaluate("document.getElementById('caseKey').dataset.drawn"), (tag, "the scene below was not drawn again")
        (summary if short else full_text)()
        if short:
            switch("off")
            full_text()
        switch("on")
        summary()
        assert page.locator("#boxBody .shelfNote").count() == 1 and body_fits()
        # The list while the window is open (the finish, F): the key just added is the item seen last too, and has one
        # tag, New; focused as the item seen last.
        page.click("#catalogTop")
        assert page.evaluate("[...document.querySelectorAll('#boxBody .keyShelf small')].map(s => s.className)") == ["newTag"], tag
        assert not page.locator("#boxBody .lastSeen").count() and page.evaluate("document.activeElement.dataset.archive") == "6", tag
        # Closed: the focus on the button drawn again under the window (R21), named for the archive now (D6).
        page.keyboard.press("Escape")
        key_closed(page)
        assert page.evaluate("document.activeElement.id") == "caseKey" and not page.evaluate("document.activeElement.dataset.drawn"), tag
        assert page.inner_text("#caseKey").strip() == w("資料箱でZ408の対応表を開く", "Open the Z408 key in the archive")
        assert page.text_content("#boxStatus") == "" and page.is_hidden("#caseNext"), tag
        # Opened again: no tag, no line, no status, the Key tab, the window's sound.
        page.evaluate("window.sounds = []")
        page.click("#caseKey")
        page.wait_for_selector("#box[open]")
        page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        assert not page.locator("#boxBody .shelfNote, #boxBody .newTag, #boxBody .arriving").count() and page.text_content("#boxStatus") == "", tag
        assert pressed() == ["true", "false", "false"] and page.evaluate("window.sounds") == ["paper"], (tag, page.evaluate("window.sounds"))
        # From the list: the heading over the shelf, the six items as they were, the key marked and focused; it opens
        # at the tab seen last (R01). New went with the window it came in, so the key seen last is marked Last viewed (F).
        page.click('#boxBody [data-tab="2"]')
        page.click("#catalogTop")
        assert page.inner_text("#boxBody .shelfHead") == w("解いた暗号の対応表", "Keys to the solved ciphers"), tag
        assert page.locator("#boxBody .shelfList [data-archive]").count() == 6 and page.locator("#boxBody .keyShelf [data-archive]").count() == 1
        assert page.evaluate("document.activeElement.dataset.archive") == "6" and page.locator('#boxBody .keyShelf [data-archive="6"] .lastSeen').count() == 1
        assert page.locator("#boxBody .lastSeen").count() == 1 and not page.locator("#boxBody .newTag").count()
        page.click('#boxBody [data-archive="6"]')
        assert pressed() == ["false", "false", "true"], tag
        # The browser's Back closes the window too.
        page.go_back()
        key_closed(page)
        assert page.evaluate("document.activeElement.id") == "caseKey", tag
        # Z408's card opens the key now (no arrival), the focus on its shelf; the key leads to the scans.
        page.click("#caseArchive")
        page.wait_for_selector("#box[open]")
        page.click('#boxBody [data-archive="0"]')
        assert page.inner_text("#boxBody .bookFile").strip() == w("Z408の対応表を開く", "Open the Z408 key")
        page.click("#boxBody .bookFile")
        assert page.inner_text("#catalogTop b") == w("Z408の対応表", "Z408 key") and not page.locator("#boxBody .shelfNote, #boxBody .newTag").count()
        assert page.evaluate("document.activeElement.dataset.archive") == "6" and key_saved(page)["filedKeys"] == 1
        assert page.locator("#boxBody .archiveMeta .sourceTag").inner_text() == w("解読の資料", "Solution notes")
        assert dt() == [w("投函日", "Mailed"), w("解読", "Solved by"), w("記号の種類", "Kinds of symbols")]
        assert page.inner_text("#toScans") == w("Z408の原紙の複製へ →", "To the Z408 scans →")
        page.click("#toScans")
        assert page.inner_text("#catalogTop b").startswith("Z408") and page.locator("#boxBody .catalog [data-archive='0'][aria-pressed='true']").count() == 1
        page.keyboard.press("Escape")
        key_closed(page)
        # The stamp is still the reader's to press: below the button, and then the way on.
        assert key_saved(page)["stamps"] & 1 == 0
        page.click("#caseSeal")
        assert page.evaluate("document.getElementById('caseKey').nextElementSibling.matches('.inkReceipt')") and page.is_visible("#caseNext"), tag
        assert key_saved(page)["stamps"] & 1 and key_saved(page)["filedKeys"] == 1
        # The other language names it as a key in the archive too (DESK 3.2: a change of language adds nothing again).
        page.click("#lang")
        assert page.inner_text("#caseKey").strip() == w("Open the Z408 key in the archive", "資料箱でZ408の対応表を開く") and page.is_hidden("#box"), tag
        assert page.evaluate("window.arrivals") == [] and fits() and not errors, (tag, errors)
        page.close()
    print("PASS: round 4, second half, K: Z408's key goes into the archive from the read message (under the result, above the stamp), opens at its Key tab with the line, the status line, the tag and a sheet's sound, keeps them through the tabs and the timeline, keeps its tab, shows 23 rows with seven framed, the Solution tab follows the summary setting with the scene below, How it was solved in three steps; the button is named for the archive after; at 1280 and 390, ja and en")


def key_archive_finale(browser):
    """Round 4, second half (K): Z340's key and the archive (key archive design D1, D6, 2.2, 2.3, 3.4, 3.5, 4.4, 4.5, 5.4,
    7.1). In the finale before its dawn there is no button, and a record with Z408's key in holds no Z340 key and no key
    line on Z340's card. At dawn the button sits right under the verdict, above the exceptions, in either setting; its
    name and View key's, and the windows they open, differ in both languages, and only it names the archive (D6, R05).
    Pressed: filedKeys 3, a sheet's sound in place of the window's (R07), 21 rows in the design's order, six each for E
    and T, nothing framed, the finale's line for the ear. The summary setting: the Solution tab has the dawn's summary,
    the line before the counts and the counts by section, no English and no id (one tallyHead on the page, R06), and
    through the three tabs and after closing nothing later than letter 91 is on the page or heard (G3, R19); How it was
    solved names the six symbols of row 10, never LIFE IS or DEATH. The full text: the two places of LIFE IS and the
    translation closed. Switching the setting in the window draws the dawn again and the focus goes back to its new
    button (R21). Again: the window's sound, no tag. Motion on (R09): while the dawn's first light is on, a key arrives
    without its motion and with the window's sound, from the button or a card, its line and status all the same; once the
    light is gone, with both; with the desk's motion off, without motion but with the sheet's sound; at Z408's page too;
    after a retry with cards the key is in, and nothing arrives. With both keys in, the ending still puts away four
    copies. Chromium at 1280 and 390 (touch), Japanese and English, the full text and the summary."""
    for width, height, touch, lang, short in ((1280, 900, False, "ja", False), (1280, 900, False, "en", True),
                                              (390, 844, True, "ja", True), (390, 844, True, "en", False)):
        ja = lang == "ja"

        def w(j, e):
            return j if ja else e
        tag = (width, lang, short)
        page, errors = key_page(browser, width, height, touch)
        fits = lambda: page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        dt = lambda: page.locator("#boxBody .archiveMeta dt").all_text_contents()
        pressed = lambda: page.evaluate("[...document.querySelectorAll('#boxBody [data-tab]')].map(b => b.getAttribute('aria-pressed'))")
        state = {**FINALE_READY, "lang": lang, "brief": short, "filedKeys": 1}
        # Before the dawn: no button; Z408's key in the box, and no key of Z340's, nor a key line on its card.
        key_store(page, state)
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        assert not page.locator("#finaleKey").count() and key_saved(page)["filedKeys"] == 1, tag
        page.click("#archive")
        page.wait_for_selector("#box[open]")
        assert page.evaluate("[...document.querySelectorAll('#boxBody .keyShelf [data-archive]')].map(b => b.dataset.archive)") == ["6"], tag
        page.click('#boxBody [data-archive="1"]')
        assert not page.locator("#boxBody .bookFile").count() and w("対応表", "Key") not in dt(), (tag, dt())
        page.keyboard.press("Escape")
        key_closed(page)
        # The dawn: right under the verdict, above the exceptions; its name and View key's, and their windows', differ.
        key_dawn(page, state)
        assert page.evaluate("""(() => { const k = document.getElementById('finaleKey');
          return k.previousElementSibling.matches('#conclusion .verdict') && k.nextElementSibling.id === 'exception' })()"""), tag
        assert page.get_attribute("#finaleKey", "aria-haspopup") == "dialog" and page.locator("#finaleKey svg").count() == 1
        assert page.locator("#finaleKey").bounding_box()["height"] >= 44 and fits()
        name, view = page.inner_text("#finaleKey").strip(), page.inner_text("#inspect").strip()
        assert name == w("Z340の対応表を資料箱に入れる", "Add the Z340 key to the archive") and view == w("記号の一覧", "View key"), (name, view)
        assert w("資料箱", "archive") in name and w("資料箱", "archive") not in view
        if short:
            assert not KEY_LATER.search(page.evaluate(KEY_PAGE_TEXT)), tag
            gist = page.locator("#conclusion p").nth(1).inner_text()
        page.click("#inspect")
        page.wait_for_selector("#box[open]")
        window = page.inner_text("#boxTitle")
        assert window == w("この手紙の対応表", "This letter’s key"), window
        page.keyboard.press("Escape")
        key_closed(page)
        # The press: filedKeys 3, the Key tab of Z340's key, a sheet's sound in place of the window's. Nothing on the desk
        # changes, not even the top bar's Archive (2.3, 2.4).
        before = key_saved(page)
        top = page.evaluate("document.getElementById('archive').outerHTML")
        page.evaluate("window.sounds = []; window.heard.length = 0")
        page.click("#finaleKey")
        page.wait_for_selector("#box[open]")
        line = w("Z340の対応表が資料箱に入りました。", "The Z340 key has been added to the archive.")
        key_status(page, line)
        heading = page.inner_text("#catalogTop b")
        assert heading == w("Z340の対応表", "Z340 key") and heading != window, (heading, window)
        assert page.evaluate("window.sounds") == ["page"], (tag, page.evaluate("window.sounds"))
        record = key_saved(page)
        assert record["filedKeys"] == 3 and record["stamps"] == before["stamps"] and record["done"] == before["done"], (tag, record)
        assert page.inner_text("#boxBody .shelfNote") == line and line in page.evaluate("window.heard") and pressed() == ["true", "false", "false"]
        assert page.evaluate("""[...document.querySelectorAll('#boxBody .keyShelf button')].map(b => [b.dataset.archive, b.getAttribute('aria-pressed'),
          !!b.querySelector('.newTag')])""") == [["6", "false", False], ["7", "true", True]], tag
        assert page.evaluate("document.activeElement.id") == "close"
        assert page.locator("#boxBody .keyBook > p").first.inner_text() == w(
            "解読チームから借りた対応表です。この机であなたが見つけたのは、記号を読む順番のほうです。",
            "This is the key borrowed from the solvers. What you found at this desk was the order in which to read the symbols.")
        assert page.locator("#boxBody .bookPoints li").count() == 1
        assert page.evaluate("[...document.querySelectorAll('#boxBody .keyBook p.sr')].map(p => p.textContent)") == [w(
            "記号は解読チームの転写の文字で読みます（画面の形とは違います）。",
            "Symbols are read by the characters the solvers used to transcribe them (these differ from the shapes on screen).")]
        z340 = page.evaluate("PAPERS[6]")
        drawn = key_table(page, z340["sheet"], z340["key"], ja)
        signs = {r["letter"]: len(r["signs"]) for r in drawn}
        assert len(drawn) == 21 and signs["E"] == signs["T"] == 6 and not any(s["framed"] for r in drawn for s in r["signs"]), signs
        # 4.3: the symbols as the finale's paper and View key draw them (Ink).
        assert page.evaluate("""s => [...document.querySelectorAll('#boxBody .bookSign')].filter(b => { const c = b.querySelector('.sr').textContent.split(s)[0],
          d = document.createElement('div'); d.innerHTML = Ink.icon(c); return d.firstElementChild.innerHTML !== b.querySelector('svg').innerHTML }).length""",
                             "、" if ja else ", ") == 0
        assert dt() == [w("投函日", "Mailed"), w("解読", "Solved by"), w("記号の種類", "Kinds of symbols"), w("この机では", "At this desk")]
        assert page.evaluate(KEY_DUP_IDS) == [], page.evaluate(KEY_DUP_IDS)
        # The Solution tab.
        page.click('#boxBody [data-tab="1"]')
        result = page.inner_text("#boxBody .bookResult")
        counts = [w("153／153", "153/153"), w("153／153", "153/153"), w("34／34", "34/34")]

        def summary():
            assert page.inner_text("#boxBody .bookHead") == w("手紙の要旨", "Summary")
            said = page.locator("#boxBody .bookResult p").all_inner_texts()
            assert said[1] == w("要旨だけ読む設定なので、英文の代わりに、英語として読めた文字の数を区画ごとに出します。",
                                "Because the summary setting is on, the number of letters read as English in each section is shown instead of the English text.")
            assert not re.search(r"殺|死|kill|death|dead|\bdie", said[0], re.I) and w("楽園", "paradise") in said[0], said
            assert page.locator("#boxBody .bookResult .tallyItem b").all_text_contents() == counts
            assert page.locator("#boxBody .bookResult .tallyItem > span").all_text_contents() == [w("1〜9行目", "Rows 1–9"), w("10〜18行目", "Rows 10–18"), w("19・20行目", "Rows 19–20")]
            group = page.locator("#boxBody .bookResult .tally")
            assert group.get_attribute("role") == "group" and group.get_attribute("aria-label") == w("英語として読めた文字（区画ごと）", "Letters read as English, by section")
            assert not page.locator("#boxBody .bookResult [id], #boxBody .bookText, #boxBody details").count()
            assert not re.search("[A-Z]{3,}", page.inner_text("#boxBody .bookResult").replace("Z340", "")), page.inner_text("#boxBody .bookResult")
            assert page.evaluate(KEY_DUP_IDS) == [] and page.locator("#tallyHead").count() <= 1, page.evaluate(KEY_DUP_IDS)
            assert key_saved(page)["brief"] is True

        def full_text():
            assert page.inner_text("#boxBody .bookHead") == w("Z340の全文", "The full Z340 message")
            assert page.inner_text("#boxBody .bookText") == z340["text"] and not page.locator("#boxBody .tally").count()
            assert page.inner_text("#boxBody .bookSpell") == w("FAN や BECAASE などは、書き手が書いたとおりのつづりです。LIFE IS は、この机の読み順どおり、最後の2行の前で読んでいます。",
                                                             "FAN, BECAASE and other misspellings are kept as the writer wrote them. LIFE IS is read where this desk’s reading order puts it, before the last two rows.")
            assert page.locator("#boxBody details.translation").count() == 1 and page.locator("#boxBody details.translation[open]").count() == 0
            assert key_saved(page).get("brief") is False

        def switch(to):
            page.evaluate("document.getElementById('finaleKey').dataset.drawn = 'before'")
            page.click(f'#boxBody [data-brief="{to}"]')
            assert page.evaluate("document.activeElement.classList.contains('bookHead')") and pressed() == ["false", "true", "false"], (tag, to)
            assert not page.evaluate("document.getElementById('finaleKey').dataset.drawn"), (tag, "the dawn was not drawn again")
        if short:
            summary()
            assert page.locator("#boxBody .bookResult p").first.inner_text() == gist
            # G3, R19, R06: nothing later than letter 91 on the page or heard, whichever tab, and after closing.
            for t_ in ("0", "2", "1"):
                page.click(f'#boxBody [data-tab="{t_}"]')
                assert not KEY_LATER.search(page.evaluate(KEY_PAGE_TEXT)), (tag, t_)
                if t_ == "2":
                    how = page.inner_text("#boxBody .keyBook")
                    assert "LIFE" not in how and "DEATH" not in how and w("10行目の右端の6字", "six symbols at the right end of row 10") in how, how
            switch("off")
            full_text()
            switch("on")
            summary()
        else:
            full_text()
            assert "LIFE IS LIFE WILL BE" in result
            page.click('#boxBody [data-tab="2"]')
            assert w("LIFE IS を読む位置には2つの案", "There are two places to read LIFE IS") in page.inner_text("#boxBody .keyBook")
            page.click('#boxBody [data-tab="1"]')
            switch("on")
            summary()
            assert not KEY_LATER.search(page.evaluate(KEY_PAGE_TEXT)), tag
        page.click('#boxBody [data-tab="2"]')
        how = page.inner_text("#boxBody .keyBook")
        assert page.locator("#boxBody .bookStep").all_inner_texts()[:3] == [w("予想する", "Guess"), w("試し読み", "Try a reading"), w("確かめる", "Check")]
        assert w("12月11日", "December 11") in how and w("間隔19", "gap 19") in how and w("37回", "37 repeats") in how
        assert not SIGN_WORD.search(page.inner_text("#box")) and not re.search(r"\bAI\b", page.inner_text("#box"))
        assert page.evaluate("(() => { const b = document.getElementById('boxBody'); return b.scrollWidth <= b.clientWidth })()")
        # Closed in the summary setting: the focus on the dawn's new button, and nothing later than letter 91 anywhere.
        page.keyboard.press("Escape")
        key_closed(page)
        assert page.evaluate("document.activeElement.id") == "finaleKey" and not page.evaluate("document.activeElement.dataset.drawn"), tag
        assert page.inner_text("#finaleKey").strip() == w("資料箱でZ340の対応表を開く", "Open the Z340 key in the archive")
        assert page.evaluate("document.getElementById('archive').outerHTML") == top, tag
        assert not KEY_LATER.search(page.evaluate(KEY_PAGE_TEXT)) and page.text_content("#boxStatus") == "", tag
        # Again: the window's sound, no tag, no line, no status.
        page.evaluate("window.sounds = []")
        page.click("#finaleKey")
        page.wait_for_selector("#box[open]")
        page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        assert page.evaluate("window.sounds") == ["paper"] and not page.locator("#boxBody .shelfNote, #boxBody .newTag").count(), tag
        assert page.text_content("#boxStatus") == "" and pressed() == ["true", "false", "false"]
        page.keyboard.press("Escape")
        key_closed(page)
        assert page.evaluate("document.activeElement.id") == "finaleKey" and fits() and not errors, (tag, errors)
        page.click("#lang")
        assert page.inner_text("#finaleKey").strip() == w("Open the Z340 key in the archive", "資料箱でZ340の対応表を開く") and page.is_hidden("#box"), tag
        page.close()

    # R07, R09: motion on, on the device and the desk. The dawn's first light kept on with the clock stopped.
    page, errors = key_page(browser, 1280, 900, motion="no-preference", clock=True)
    key_dawn(page, {**FINALE_READY}, pause=True)
    assert page.locator(".firstLight").count() == 1
    page.evaluate("window.sounds = []")
    page.click("#finaleKey")
    page.wait_for_selector("#box[open]")
    assert page.evaluate("window.arrivals") == [] and page.evaluate("window.sounds") == ["paper"], page.evaluate("[window.arrivals, window.sounds]")
    assert page.inner_text("#boxBody .shelfNote") == "Z340の対応表が資料箱に入りました。" and page.locator("#boxBody .keyShelf .newTag").count() == 1
    page.clock.run_for(100)
    key_status(page, "Z340の対応表が資料箱に入りました。")
    # A key from a card in the light (Z408's, not in yet): no motion, the window's sound, the focus on its shelf.
    page.click("#catalogTop")
    page.click('#boxBody [data-archive="0"]')
    page.evaluate("window.sounds = []")
    page.click("#boxBody .bookFile")
    assert page.evaluate("window.arrivals") == [] and page.evaluate("window.sounds") == ["paper"], page.evaluate("[window.arrivals, window.sounds]")
    assert page.evaluate("document.activeElement.dataset.archive") == "6" and key_saved(page)["filedKeys"] == 3
    assert page.locator(".firstLight").count() == 1 and page.locator("#boxBody .newTag").count() == 2
    page.keyboard.press("Escape")
    key_closed(page)
    assert not errors, errors
    page.close()
    # Once the light is gone: the motion and the sheet's sound, from the button and from a card. After a retry with
    # cards, back at dawn, the key is in: no motion, no tag, the window's sound.
    page, errors = key_page(browser, 1280, 900, motion="no-preference", clock=True)
    key_dawn(page, {**FINALE_READY}, pause=True)
    page.clock.run_for(4300)
    assert not page.locator(".firstLight").count()
    page.evaluate("window.sounds = []")
    page.click("#finaleKey")
    page.wait_for_selector("#box[open]")
    assert page.evaluate("window.arrivals") == ["7"] and page.evaluate("window.sounds") == ["page"], page.evaluate("[window.arrivals, window.sounds]")
    # 2.3: down from a little above, about 0.6 s.
    assert page.evaluate("window.motions") == ["shelveKey 0.6s"], page.evaluate("window.motions")
    page.click("#catalogTop")
    page.click('#boxBody [data-archive="0"]')
    page.evaluate("window.sounds = []")
    page.click("#boxBody .bookFile")
    assert page.evaluate("window.arrivals") == ["7", "6"] and page.evaluate("window.sounds") == ["page"], page.evaluate("[window.arrivals, window.sounds]")
    page.keyboard.press("Escape")
    key_closed(page)
    page.click("#retry")
    page.wait_for_selector("#scraps")
    for k in (0, 1, 1):
        page.locator("#scraps .slip").nth(k).click()
    page.click("#commit")
    page.click("#skip")
    page.wait_for_selector("#finaleKey")
    assert page.inner_text("#finaleKey").strip() == "資料箱でZ340の対応表を開く"
    page.clock.run_for(4300)
    assert not page.locator(".firstLight").count()
    page.evaluate("window.sounds = []; window.arrivals.length = 0")
    page.click("#finaleKey")
    page.wait_for_selector("#box[open]")
    assert page.evaluate("window.arrivals") == [] and page.evaluate("window.sounds") == ["paper"], page.evaluate("[window.arrivals, window.sounds]")
    assert not page.locator("#boxBody .shelfNote, #boxBody .newTag").count()
    page.keyboard.press("Escape")
    key_closed(page)
    assert not errors, errors
    page.close()
    # The desk's motion off (the device's on): no motion, the sheet's sound, the tag and the line all the same.
    page, errors = key_page(browser, 1280, 900, motion="no-preference")
    key_dawn(page, {**FINALE_READY, "calm": True})
    assert not page.locator(".firstLight").count()
    page.evaluate("window.sounds = []")
    page.click("#finaleKey")
    page.wait_for_selector("#box[open]")
    key_status(page, "Z340の対応表が資料箱に入りました。")
    assert page.evaluate("window.arrivals") == [] and page.evaluate("window.sounds") == ["page"] and page.locator("#boxBody .newTag").count() == 1
    page.keyboard.press("Escape")
    key_closed(page)
    # Z408's from its page, motion on: it settles on its shelf.
    key_scene(page, "hardens", 2)
    page.evaluate("window.sounds = []")
    page.click("#caseKey")
    page.wait_for_selector("#box[open]")
    assert page.evaluate("window.arrivals") == ["6"] and page.evaluate("window.sounds") == ["page"], page.evaluate("[window.arrivals, window.sounds]")
    page.keyboard.press("Escape")
    key_closed(page)
    assert not errors, errors
    page.close()
    # 5.4: with both keys in, the ending puts away the four copies as before.
    page, errors = key_page(browser, 390, 844, touch=True)
    key_store(page, {**FINALE_READY, "done": [{"id": n, "date": "2026-12-20"} for n in (4, 1, 2, 5, 6)],
                     "latest": {"4": [14], "5": [17], "6": [19]}, "memoRead": [1, 2], "filedKeys": 3})
    page.click("#topSettings")
    page.click("#review")
    page.wait_for_selector("#recapTitle")
    page.click("#watchEnding")
    page.wait_for_selector("#deskEnding[open]")
    assert page.locator("#deskEnding .endCopy").count() == 4 and key_saved(page)["filedKeys"] == 3
    assert not errors, errors
    page.close()
    print("PASS: round 4, second half, K: Z340's key at dawn, under the verdict, named apart from View key; it goes in with a sheet's sound, 21 rows, none framed; in the summary setting the Solution tab has the counts by section and nothing later than letter 91 is on the page or heard; the full text has both places of LIFE IS; the focus returns to the redrawn button; no motion while the first light is on or with motion off, motion after; nothing arrives after a retry; the ending keeps four copies")


def key_archive_store(browser):
    """Round 4, second half (K): the keys in the record and in the box's memory (key archive design D3, 3.2, 5.1-5.3,
    7.1). A record from before the keys (both letters solved, no filedKeys) gets none by itself: the scans' cards offer
    them, Z13's and Z32's say there is none, and a card's button adds its key in the open window, with the line, the
    status line, the tag and a sheet's sound, the focus on the key's shelf. After a reload the shelf and the mark of the
    item seen last are kept, the tags are not, and a key opens at its Key tab again (the tabs are kept in memory only).
    A remembered key that is not in the box gives the list, also on the way back from the timeline. A broken record
    loses the keys of the letters it has not solved, and anything but 0 to 3 is 0. The two tabs' weakness of the record
    (5.2): a tab opened before the key went in writes it out again; the card offers the key again and it arrives again.
    Settings say the keys are kept and that erasing them is part of erasing the record; erasing clears filedKeys and the
    box's memory. Chromium at 1280, Japanese."""
    solved = {**FINALE_READY, "done": FINALE_READY["done"] + [{"id": 6, "date": "2026-12-20"}]}
    dt = lambda page: page.locator("#boxBody .archiveMeta dt").all_text_contents()
    page, errors = key_page(browser, 1280, 900)
    key_store(page, solved)
    page.click("#quiet")
    page.wait_for_selector("#paperTitle")
    assert key_saved(page)["filedKeys"] == 0
    page.click("#archive")
    page.wait_for_selector("#box[open]")
    assert not page.locator("#boxBody .keyShelf, #boxBody .shelfHead").count()
    for item in (2, 3):
        page.click(f'#boxBody [data-archive="{item}"]')
        assert dt(page)[-1] == "対応表" and page.locator("#boxBody .archiveMeta dd").last.inner_text() == "なし（広く認められた解読結果がないため）", item
    page.click('#boxBody [data-archive="1"]')
    assert page.inner_text("#boxBody .bookFile").strip() == "Z340の対応表を資料箱に入れる" and dt(page)[-1] == "対応表"
    page.click('#boxBody [data-archive="0"]')
    assert page.inner_text("#boxBody .bookFile").strip() == "Z408の対応表を資料箱に入れる"
    page.evaluate("window.sounds = []")
    page.click("#boxBody .bookFile")
    key_status(page, "Z408の対応表が資料箱に入りました。")
    assert key_saved(page)["filedKeys"] == 1 and page.inner_text("#catalogTop b") == "Z408の対応表"
    assert page.evaluate("[document.activeElement.dataset.archive, document.activeElement.getAttribute('aria-pressed')]") == ["6", "true"]
    assert page.inner_text("#boxBody .shelfNote") == "Z408の対応表が資料箱に入りました。" and page.evaluate("window.sounds") == ["page"], page.evaluate("window.sounds")
    assert page.get_attribute('#boxBody [data-tab="0"]', "aria-pressed") == "true" and page.locator("#boxBody .keyShelf .newTag").count() == 1
    page.click("#catalogTop")
    page.click('#boxBody [data-archive="1"]')
    page.evaluate("window.sounds = []")
    page.click("#boxBody .bookFile")
    key_status(page, "Z340の対応表が資料箱に入りました。")
    assert key_saved(page)["filedKeys"] == 3 and page.evaluate("window.sounds") == ["page"] and page.evaluate("document.activeElement.dataset.archive") == "7"
    assert page.locator("#boxBody .keyShelf .newTag").count() == 2 and page.inner_text("#boxBody .shelfNote") == "Z340の対応表が資料箱に入りました。"
    # The list: the key added last is both new and seen last, and has one tag, New (the finish, F; once New is gone,
    # the key seen last is marked Last viewed, as after the reload below); it is focused as the item seen last. The
    # cards now open the keys, Z13's and Z32's as before.
    page.click("#catalogTop")
    assert page.evaluate("[...document.querySelectorAll('#boxBody .keyShelf [data-archive]')].map(b => b.dataset.archive + ':' + [...b.querySelectorAll('small')].map(s => s.className).join(','))") == \
        ["6:newTag", "7:newTag"]
    assert not page.locator("#boxBody .lastSeen").count() and page.evaluate("document.activeElement.dataset.archive") == "7"
    page.click('#boxBody [data-archive="0"]')
    assert page.inner_text("#boxBody .bookFile").strip() == "Z408の対応表を開く"
    page.click("#boxBody .bookFile")
    page.click('#boxBody [data-tab="2"]')
    page.keyboard.press("Escape")
    key_closed(page)
    # A reload: the shelf and the mark stay (this tab's storage), the tags do not; the key opens at its Key tab (memory).
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#paperTitle")
    page.click("#archive")
    page.wait_for_selector("#box[open]")
    assert page.evaluate("[...document.querySelectorAll('#boxBody .keyShelf [data-archive]')].map(b => b.dataset.archive)") == ["6", "7"]
    assert page.locator('#boxBody .keyShelf [data-archive="6"] .lastSeen').count() == 1 and not page.locator("#boxBody .newTag").count()
    page.click('#boxBody [data-archive="6"]')
    assert page.get_attribute('#boxBody [data-tab="0"]', "aria-pressed") == "true" and not page.locator("#boxBody .shelfNote").count()
    page.keyboard.press("Escape")
    key_closed(page)
    # A key remembered but not in the box (an older record in this tab): the list, also back from the timeline.
    key_store(page, solved)
    page.evaluate("sessionStorage.setItem('hlo.solverstable.shelf', '6:0')")
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#paperTitle")
    page.click("#archive")
    page.wait_for_selector("#box[open]")
    assert page.locator("#boxBody .shelfList").count() == 1 and not page.locator("#boxBody .keyShelf, #boxBody .keyBook").count()
    page.click("#timeline")
    page.wait_for_selector("#shelfBack:not([hidden])")
    page.click("#shelfBack")
    page.wait_for_selector("#boxBody .shelfList")
    assert not page.locator("#boxBody .keyBook").count()
    page.keyboard.press("Escape")
    key_closed(page)
    # Broken records: a key of a letter not solved is dropped; anything but a whole number from 0 to 3 is 0.
    for state, kept in (({**PRACTICE_READY, "filedKeys": 3, "caseProgress": 1}, 0), ({**PRACTICE_READY, "filedKeys": 3, "caseProgress": 2}, 1),
                        ({**FINALE_READY, "filedKeys": 3}, 1), ({**solved, "filedKeys": 2, "caseProgress": 1}, 2), ({**solved, "filedKeys": 7}, 0),
                        ({**solved, "filedKeys": -1}, 0), ({**solved, "filedKeys": 1.5}, 0), ({**solved, "filedKeys": "3"}, 0), ({**solved, "filedKeys": None}, 0)):
        key_store(page, state)
        page.click("#quiet")
        key_until(page, "() => !!document.querySelector('#paperTitle:not(:empty), #caseTitle, #teachTitle, #senderMemo')", what="the desk")
        assert key_saved(page)["filedKeys"] == kept, (state["filedKeys"], state.get("caseProgress"), key_saved(page)["filedKeys"])
        page.click("#archive")
        page.wait_for_selector("#box[open]")
        shelf = page.evaluate("[...document.querySelectorAll('#boxBody .keyShelf [data-archive]')].map(b => +b.dataset.archive)")
        assert shelf == [6 + i for i in (0, 1) if kept >> i & 1] and page.locator("#boxBody .shelfHead").count() == (kept > 0), (state["filedKeys"], shelf)
        page.keyboard.press("Escape")
        key_closed(page)
    assert not errors, errors
    page.close()
    # Two tabs (5.2): the second, opened before the key went in, writes the record out again without it. The card offers
    # the key again, and it arrives again.
    context = browser.new_context(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    first, second = context.new_page(), context.new_page()
    for page in (first, second):
        page.set_default_timeout(8000)
        page.on("pageerror", lambda exc: errors.append(str(exc)))
    key_store(first, solved)
    first.click("#quiet")
    first.wait_for_selector("#paperTitle")
    second.goto(URL)
    second.click("#quiet")
    second.wait_for_selector("#paperTitle")
    first.click("#archive")
    first.click('#boxBody [data-archive="0"]')
    first.click("#boxBody .bookFile")
    assert key_saved(first)["filedKeys"] == 1
    second.click("#lang")
    assert key_saved(first)["filedKeys"] == 0
    key_store(first, key_saved(first))
    first.click("#quiet")
    first.click("#archive")
    first.click('#boxBody [data-archive="0"]')
    assert first.inner_text("#boxBody .bookFile").strip() == "Add the Z408 key to the archive"
    first.evaluate("window.sounds = []")
    first.click("#boxBody .bookFile")
    assert key_saved(first)["filedKeys"] == 1 and first.evaluate("window.sounds") == ["page"] and first.locator("#boxBody .shelfNote").count() == 1
    context.close()
    assert not errors, errors
    # Settings name the keys among what is kept and what erasing takes; erasing clears them and the box's memory.
    page, errors = key_page(browser, 1280, 900)
    key_store(page, {**solved, "filedKeys": 3})
    page.click("#quiet")
    page.wait_for_selector("#paperTitle")
    page.click("#archive")
    page.click('#boxBody [data-archive="7"]')
    page.click('#boxBody [data-tab="2"]')
    page.keyboard.press("Escape")
    key_closed(page)
    assert page.evaluate("sessionStorage.getItem('hlo.solverstable.shelf')") == "7:0"
    page.click("#topSettings")
    page.wait_for_selector("#box[open]")
    assert "入力した名前、再生の速さ、進み具合、番号付きヒントの履歴、再生で表示した場面、試した数値、資料箱に入れた対応表を記録します。ほかの端末には引き継がれません。" in page.text_content("#boxBody .storageDetails")
    page.click("#reset")
    assert page.inner_text("#resetPanel p") == "入力した名前、練習と事件編の進み具合、解読済みの印、番号付きヒントの履歴、再生で表示した場面、試した数値、資料箱に入れた対応表、資料箱の閲覧位置、開いた手紙と日付・滞在時間の記録を消します。設定は残ります。消した記録は元に戻せません。"
    page.wait_for_timeout(800)
    page.click("#eraseRecord")
    key_closed(page)
    assert key_saved(page)["filedKeys"] == 0 and page.evaluate("sessionStorage.getItem('hlo.solverstable.shelf')") is None
    assert not errors, errors
    page.close()
    print("PASS: round 4, second half, K: an older record gets no key by itself; the cards add them in the window; the shelf and its mark survive a reload, the tags and tabs do not; a key not in the box gives the list; broken records lose the keys of unsolved letters; a second tab can write a key out and the card adds it again; Settings name the keys; erasing clears them")


def words_round4c(browser):
    """Round 4, second half, FA (the checkers' findings on words, learning, facts and English). The archive's How it was
    solved tabs name the methods as the practices did, with the practice that taught them only for a player who solved
    it, by the rule of Z408's page in the case files: Practice 3, else Practice 4 (V1-4; the desk lends its lessons). At
    Z408 the desk's guess is the symbol for I, with the words Bettye expected; the reading slides KILL; LIKE is fitted in;
    Donald's first guess stands without "too" (V1-5, V2-07). Z340: what the FBI tried Z408's key on, "paper", one reason
    first; its symbols' point names homophonic substitution (V2-08, V3-5, V3-6, V1-4). The keys' shelf and the list are
    heard with a pause before their tags (V3-12); the key just added has New only, and Last viewed once the window has
    closed (the finish, F). The scans' notes name the symbols as the case files do, in digits (V2-04, V2-03); the report
    of 1969.11.12 says no "front page" (V2-12), and that the papers reported the letter the Chronicle had received on
    the 12th and 13th, in the archive and on the clipping at Z340's page (F); the strip of days names the third day as
    received (V3-11). Practice 1's letter 81 is heard without the tag on its answer, and Z340's letter 17 with its count
    apart (V1-8, V3-9). Practices 2 and 3 speak of the paper and of the message (V3-4, V3-5). Chromium 1280."""
    day = lambda *ids: [{"id": n, "date": "2026-12-21"} for n in ids]
    known = lambda page: page.locator("#boxBody .bookList").first.inner_text()
    # Z408: by the practices solved (Practice 3 first, as on Z408's page in the case files).
    for done, n in (((), 0), ((2,), 3), ((5,), 4), ((4, 5), 4), ((2, 5), 3)):
        for lang in ("ja", "en"):
            ja = lang == "ja"
            w = lambda a, b: a if ja else b
            page, errors = key_page(browser)
            key_scene(page, "hardens", 2, lang=lang, done=day(*done))
            if done == ():
                # V3-11: the day the solution arrived, named as in the timeline.
                assert page.locator(".newsDays .dayPin small").all_inner_texts() == [w("消印", "Mailed"), w("新聞掲載", "In print"), w("回答を受領", "Received")]
            page.click("#caseKey")
            page.wait_for_selector("#boxBody .keyBook")
            page.click('#boxBody [data-tab="2"]')
            practice = (f"練習{n}と同じ" if ja else f", as in Practice {n}") if n else ""
            assert known(page) == w(f"Z408は、{practice}同音換字の暗号で、文字の順番は入れ替えていなかった",
                                    f"Z408 used homophonic substitution{practice}. The order of the letters had not been changed."), (done, known(page))
            how = page.inner_text("#boxBody .keyBook")
            assert "英字を記号に置き換えただけ" not in how and "only swapped" not in how, how
            if done == (4, 5):
                pairs = page.locator("#boxBody .bookPair dd").all_inner_texts()
                assert pairs[0] == w("記号を数えるだけでは英字が決まらないので、ベティが考えた語（IとKILL）を手がかりに、Iを書く記号を予想した",
                                     "Counting the symbols could not tell which letter each one stood for, so you used the words Bettye expected (I and KILL) to guess which symbol to write I on."), pairs
                assert pairs[1].startswith(w("ドナルドは最初、16回出る記号をEだと思ったと、1969年8月9日付のクロニクル紙で話している。",
                                             "Donald told the San Francisco Chronicle (August 9, 1969) that he first took the symbol that appears 16 times for E.")), pairs
                assert pairs[2] == w("KILLの札を1行目で動かして当てはめた", "You slid the KILL slip along row 1 to fit it in."), pairs
                assert pairs[4] == w("KILLがほかの行でも読める位置を選び、すでに入った英字に合う語（LIKE）を当てはめた",
                                     "You chose the place where KILL also reads in another row, then fitted in the word that agreed with the letters already written (LIKE)."), pairs
                assert "ドナルドも" not in how and "too, first" not in how, how
                # V3-12: the tags on the shelf's and the list's buttons are heard after a pause, the text on screen as before.
                # The finish (F): the key just added is the item seen last too, and has one tag, New.
                page.click("#catalogTop")
                assert page.locator("#boxBody .keyShelf").aria_snapshot() == w('- button "Z408の対応表 、 新しく入った"', '- button "Z408 key , New"')
                assert page.locator("#boxBody .keyShelf .newTag").inner_text() == w("新しく入った", "New") and page.locator("#boxBody .keyShelf .sr").count() == 1
                assert not page.locator("#boxBody .lastSeen").count()
                # The window closed, New is gone: the key is marked Last viewed, after a pause too.
                page.keyboard.press("Escape")
                key_closed(page)
                page.click("#caseKey")
                page.wait_for_selector("#boxBody .keyBook")
                page.click("#catalogTop")
                assert page.locator("#boxBody .keyShelf").aria_snapshot() == w('- button "Z408の対応表 、 前に見た"', '- button "Z408 key , Last viewed"')
                assert page.locator("#boxBody .keyShelf .lastSeen").inner_text() == w("前に見た", "Last viewed") and page.locator("#boxBody .keyShelf .sr").count() == 1
                assert not page.locator("#boxBody .newTag").count()
                # The scans' notes (V2-03, V2-04) and the report of 1969.11.12 (V2-12).
                for item, line in (("0", w("3枚で1つの暗号文になります。", "Together, the three sheets form one cipher.")),
                                   ("2", w("8が入った丸の記号が3回出てきます。", "Notice the circled 8, which appears three times.")),
                                   ("3", w("記号の総数に比べて、2回出てくる記号が少ないことに注目してください。", "Notice how few of its symbols repeat, compared with how many there are."))):
                    page.click(f'#boxBody [data-archive="{item}"]')
                    if page.locator("#showScans").count():
                        page.click("#showScans")
                    text = page.inner_text("#boxBody")
                    assert line in text and "印が" not in text and "一つ" not in text, (item, text)
                # The finish (F): which day the Chronicle printed it is not certain (the solvers' paper gives the 12th in
                # its text, the 13th under a figure): the papers of the 12th and 13th, dated by the first of them.
                page.click('#boxBody [data-archive="5"]')
                cutting = page.locator("#boxBody .cutting").nth(1)
                said = w("Z340の投函から4日後の11月12日から13日にかけて、新聞各紙が、クロニクル紙に届いた手紙について報じました。",
                         "Four days after Z340 was mailed, newspapers began reporting on the letter the Chronicle had received. Stories ran on November 12 and 13.")
                assert cutting.locator("h3").inner_text() == w("手紙を報道", "A letter makes the news") and cutting.locator("p").inner_text() == said, cutting.inner_text()
                assert cutting.locator("small").inner_text() == w("掲載日　1969.11.12", "Published · 1969.11.12"), cutting.inner_text()
                assert "クロニクル紙は" not in cutting.inner_text() and "the Chronicle reported" not in cutting.inner_text(), cutting.inner_text()
                assert not re.search("一面|front page|Front page", page.inner_text("#boxBody")) and w("回顧記事 ↗", "Retrospective ↗") in cutting.inner_text(), cutting.inner_text()
                # The case timeline, from the window, lists the same report.
                page.click("#timeline")
                page.wait_for_selector("#shelfBack:not([hidden])")
                assert not re.search("一面|front page|Front page", page.inner_text("#boxBody")) and w("手紙を報道", "A letter makes the news") in page.inner_text("#boxBody")
                assert page.locator('#boxBody .pressTrail li.printed time[datetime="1969-11-12"]').count() == 1
                page.keyboard.press("Escape")
                key_closed(page)
                # The same words on the clipping at Z340's page in the case files.
                key_scene(page, "hold", 8, lang=lang)
                slip = page.locator(".pressSlip")
                assert slip.locator("time").inner_text() == "1969.11.12" and slip.locator("p").inner_text() == said, slip.inner_text()
            assert not errors, errors
            page.close()
    # Z340, with Practice 4 solved and without it (Practice 3 is not its method).
    for done in ((4, 5), (4,)):
        for lang in ("ja", "en"):
            ja = lang == "ja"
            w = lambda a, b: a if ja else b
            page, errors = key_page(browser)
            key_dawn(page, {**FINALE_READY, "lang": lang, "done": day(*done)})
            page.click("#finaleKey")
            page.wait_for_selector("#boxBody .keyBook")
            assert page.inner_text("#boxBody .bookPoints").endswith(w("同じ英字をいくつもの記号で表している（同音換字）", "several symbols stand for the same letter (homophonic substitution)."))
            page.click('#boxBody [data-tab="2"]')
            four = 5 in done
            assert known(page) == w(("Z340は、練習4と同じく、" if four else "Z340は、") + "同音換字に転置を重ねた暗号だった\n"
                                    "同じ対応表で340個の記号が最後まで英文になることが、この解読が正しいと考えられている理由の1つである",
                                    ("Like the telegram in Practice 4, Z340" if four else "Z340") + " added a transposition on top of homophonic substitution.\n"
                                    "One reason the solution is accepted as correct is that a single key turns all 340 symbols into English, all the way to the end."), known(page)
            pairs = page.locator("#boxBody .bookPair dd").all_inner_texts()
            assert pairs[1].startswith(w("1969年、FBIはZ408の対応表でZ340を英字にしてみたが、読めなかった。", "In 1969, the FBI tried Z408’s key on Z340 and could not read it.")), pairs
            assert w("紙を区画に分けた候補から", "a candidate that split the paper into sections") in pairs[3], pairs
            assert w("2つの案", "two places") in page.inner_text("#boxBody .keyBook") and "二つ" not in page.inner_text("#boxBody .keyBook")
            assert not errors, errors
            page.close()
    # Practice 1, letter 81 after the TH guess: the answer is heard without its tag, as a sentence of its own (V1-8, V3-9).
    page, errors = key_page(browser)
    key_store(page, {**PRACTICE_READY, "taught": False})
    page.click("#quiet")
    page.wait_for_selector("#senderMemo")
    page.click("#teach")
    for i in (0, 40, 39, 2):
        page.click(f'.cell[data-index="{i}"]')
    page.click("#teach")
    for a, b in ((0, 1), (1, 2)):
        page.locator("#eePad button").nth(a).click()
        page.locator("#eePad button").nth(b).click()
    page.click("#teach")
    second_th = page.evaluate("[...PAPERS[4].sheet.matchAll(/TH/g)].map(m => m.index)[1]")
    page.click(f'.cell[data-index="{second_th}"]')
    # The question's tag is heard, with a pause after it.
    assert page.get_attribute("#guessAsk .guessCall", "aria-hidden") is None
    page.click('[data-guess="more"]')
    page.click("#teach")
    page.click('[data-pairs="near"]')
    page.click("#teach")
    page.click("#teach")
    page.click("#teach")
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]'):
        page.click(sel)
    page.select_option("#jump", "81")
    heard = page.text_content("#announce")
    assert page.inner_text("#proof .guessAnswer .guessCall") == "予想しよう" and page.get_attribute("#proof .guessAnswer .guessCall", "aria-hidden") == "true"
    assert "予想しよう" not in heard and re.search(r"ここでも THE の TH になりました。\s?予想どおり、並べ替えた紙では2組だった TH が", heard), heard
    page.click("#lang")
    page.select_option("#jump", "7")
    page.select_option("#jump", "81")
    heard = page.text_content("#announce")
    assert "Make a guess" not in heard and "the TH of THE here too. Just as you guessed, TH lined up 7 times at gap 14" in heard, heard
    assert not errors, errors
    page.close()
    # Z340, letter 17: the count of the dotted pair is heard apart from the note, and singular in English (V3-9, V3-8).
    page, errors = key_page(browser)
    key_store(page, {**FINALE_READY, "lang": "en"})
    page.click("#quiet")
    page.wait_for_selector("#graph .bar")
    for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
        page.click(sel)
    page.click("#pause")
    page.select_option("#jump", "17")
    heard = page.text_content("#announce")
    assert heard.endswith("press Play to read on. Dotted pair · Found 0 / 1"), heard
    assert not errors, errors
    page.close()
    # Practices 2 and 3 in English: the shape notes say "a symbol's shape" and "message", the slip moves on "the paper".
    page, errors = key_page(browser, 390, 844, touch=True)
    ramp_open(page, 1, {**PRACTICE_READY, "lang": "en"})
    assert page.inner_text("#lesson .shapeNote") == "Some symbols look like letters, but a symbol’s shape tells you nothing about the letter it stands for."
    page.click("#teach")
    page.click('[data-guess="E"]')
    page.click("#keyGo")
    assert page.inner_text("#lesson .keyShort") == "You can also select a symbol in row 1 of the paper to move the slip."
    ramp_open(page, 2, {**PRACTICE_READY, "lang": "en"})
    assert page.inner_text("#lesson .shapeNote") == "Many symbols in this message look like letters of the alphabet. Their shapes tell you nothing about the letters they stand for."
    assert not errors, errors
    page.close()
    print("PASS: round 4, second half, FA: the archive names the methods (with the practice solved), the desk's guess at Z408, Donald without too, what the FBI tried Z408's key on, paper, one reason first; the tags heard after a pause; the scans' notes and the 1969.11.12 report; Received on the strip; letter 81 heard without its tag, 17 with its count apart; paper and message in Practices 2 and 3")


# Round 4, second half, FB: the display, the controls, the focus, what is heard and the code (the checkers' V4-1 to V4-3,
# V1-7, V2-02, V2-11, V3-2 and V3-10, and what FB found on the way). A number and its unit as the desk keeps them
# (table.js and story.js unitRun, V2-02): a date, and a range or a pair of numbers before a unit, stay whole too.
UNIT_RUN = (r"\d+年\d+月(?:\d+日)?|\d+月\d+日|(?:\d+[〜～・])?\d+(?:文字目|行目|列目|番目|通目|字目|組目|本目|つ目|か所|か月|種類|週間|"
            r"万通り|文字|行|列|回|組|個|マス|日後|日間|日前|日|年|月|通|つ|人|番|字|語|本|枚|紙|社|歳)")
# A number with its unit in the elements of sel, on screen and not kept whole (.unbroken): [before, the number].
UNITS_LOOSE = """([sel, run]) => {
  const re = new RegExp(run, 'g'), out = [];
  for (const root of document.querySelectorAll(sel)) {
    const walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let n = walk.nextNode(); n; n = walk.nextNode()) {
      const p = n.parentElement;
      if (p.closest('.unbroken,.sr,[lang="en"],svg') || !p.getClientRects().length) continue;
      for (const m of n.data.matchAll(re)) out.push([n.data.slice(Math.max(0, m.index - 8), m.index), m[0]]);
    }
  }
  return out;
}"""
# What is kept whole in sel but still on two lines, or no longer in the line of its words (a span made a box by a rule
# for the spans around it, or by a flex or grid box around it).
UNITS_BROKEN = """sel => [...document.querySelectorAll(sel)].flatMap(e => [...e.querySelectorAll('.unbroken')])
  .filter(e => e.getClientRects().length > 1 || !['inline', 'inline-block'].includes(getComputedStyle(e).display)).map(e => e.textContent)"""


def units_kept(page, sel, where):
    """Every number with its unit in sel is kept whole, on one line, in the line of its words; the page does not run off
    the side."""
    loose = page.evaluate(UNITS_LOOSE, [sel, UNIT_RUN])
    broken = page.evaluate(UNITS_BROKEN, sel)
    assert page.locator(sel).count(), (where, sel)
    assert not loose and not broken, (where, sel, loose, broken)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), where


def focus_status_round4c(browser):
    """Round 4, second half, FB (V4-1 to V4-3, and FB's own find). V4-1: a scan's button on a case page opens the
    archive, where the summary switch on a key's Solution tab draws the page under the window again; closed, the window
    gives the focus back to the same scan's button (drawn again, with its id), and Tab goes on from there, not from the
    page's start. Z408's clippings at hardens, Z13's photo at name (by way of the list to Z408's key), Z340's at hold
    (the finale solved). V4-3: the window's status line says that a key went in, once: another tab, the list or another
    item empties it at once, and it empties by itself 7 s after; the visible line stays until the window closes. V4-2:
    the key desk's line after its words is not said on a page left before it came (Practice 2 with motion off, Practice
    3 with motion on and the clock run on), and still is where the desk stays. The record's way back to the read finale
    follows the summary setting changed on the record's page; from a practice's read letter it stays "Back to the
    desk". Chromium 1280 (keys)."""
    day = lambda *ids: [{"id": n, "date": "2026-12-21"} for n in ids]
    focused = lambda page: page.evaluate("document.activeElement.id")

    def summary_switch(page, scan):
        """From the open window: the key's Solution tab, then the summary; the scene below drawn again."""
        page.wait_for_selector("#boxBody .keyTabs")
        page.click('#boxBody [data-tab="1"]')
        page.evaluate("id => document.getElementById(id).dataset.drawn = 'before'", scan)
        page.click('#boxBody [data-brief="on"]')
        assert not page.evaluate("id => document.getElementById(id).dataset.drawn", scan), (scan, "the page under the window was not drawn again")
        assert page.evaluate("document.activeElement.classList.contains('bookHead')")

    # Z408's three clippings: each has its own id; from the middle one, in both languages.
    for lang in ("ja", "en"):
        page, errors = key_page(browser)
        key_scene(page, "hardens", 2, lang=lang)
        assert page.evaluate("[...document.querySelectorAll('#story .caseScan')].map(b => b.id)") == ["caseScan0-0", "caseScan0-1", "caseScan0-2"]
        page.focus("#caseScan0-1")
        page.keyboard.press("Enter")
        page.wait_for_selector("#box[open]")
        page.click("#boxBody [data-file]")
        summary_switch(page, "caseScan0-1")
        page.keyboard.press("Escape")
        key_closed(page)
        assert focused(page) == "caseScan0-1" and page.evaluate("document.activeElement.isConnected"), (lang, focused(page))
        page.keyboard.press("Tab")
        assert focused(page) == "caseScan0-2", (lang, focused(page))
        assert not errors, errors
        page.close()
    # Z13's photo, then the list and Z408's key; Z340's photo once the finale is solved (its key from its card).
    for scene, progress, scan, done, item in (("name", 4, "caseScan2-0", (), "0"), ("hold", 8, "caseScan1-0", (4, 5, 6), None)):
        page, errors = key_page(browser)
        key_scene(page, scene, progress, done=day(*done))
        page.focus("#" + scan)
        page.keyboard.press("Enter")
        page.wait_for_selector("#box[open]")
        if item:
            page.click("#catalogTop")
            page.click(f'#boxBody [data-archive="{item}"]')
        page.click("#boxBody [data-file]")
        summary_switch(page, scan)
        page.keyboard.press("Escape")
        key_closed(page)
        assert focused(page) == scan, (scene, focused(page))
        assert not errors, errors
        page.close()

    # V4-3: the status line, once.
    line = "Z408の対応表が資料箱に入りました。"
    status = lambda page: page.text_content("#boxStatus")
    page, errors = key_page(browser)
    key_scene(page, "hardens", 2)
    page.click("#caseKey")
    page.wait_for_selector("#box[open]")
    key_status(page, line)
    assert "status: " + line in page.locator("#box").aria_snapshot()
    page.click('#boxBody [data-tab="2"]')
    assert status(page) == "" and page.inner_text("#boxBody .shelfNote") == line, status(page)
    assert "status: " + line not in page.locator("#box").aria_snapshot() and page.locator("#boxBody .keyShelf .newTag").count() == 1
    page.click("#catalogTop")
    assert status(page) == ""
    # A key added from a card in the open window: said, then another item empties it.
    page.keyboard.press("Escape")
    key_closed(page)
    page.close()
    page, errors = key_page(browser)
    key_store(page, {**FINALE_READY, "done": FINALE_READY["done"] + day(6)})
    page.click("#quiet")
    page.wait_for_selector("#paperTitle")
    page.click("#archive")
    page.wait_for_selector("#box[open]")
    page.click('#boxBody [data-archive="0"]')
    page.click("#boxBody .bookFile")
    key_status(page, line)
    page.click("#toScans")
    assert status(page) == "" and page.inner_text("#catalogTop b").startswith("Z408")
    page.keyboard.press("Escape")
    key_closed(page)
    assert not errors, errors
    page.close()
    # By itself, 7 s after: the clock run on.
    page, errors = key_page(browser, clock=True)
    key_scene(page, "hardens", 2)
    page.click("#caseKey")
    page.wait_for_selector("#box[open]")
    page.clock.run_for(100)
    key_status(page, line)
    page.clock.run_for(6000)
    assert status(page) == line
    page.clock.run_for(1200)
    assert status(page) == "" and page.inner_text("#boxBody .shelfNote") == line and page.locator("#boxBody .keyShelf .newTag").count() == 1
    page.keyboard.press("Escape")
    key_closed(page)
    assert not errors, errors
    page.close()

    # V4-2: Practice 2, motion off (the line 0.6 s after the desk's words): left at once for Practice 4.
    fill = "残りの記号に英字が入りました。"
    page, errors = key_page(browser)
    ramp_open(page, 1)
    page.click("#teach")
    page.click('[data-guess="E"]')
    page.click("#keyGo")
    ramp_dial(page, 13)
    page.click("#keyPlace")
    page.click("#keyGo")
    assert page.inner_text("#teachTitle") == "残りを机が埋める"
    page.evaluate("window.heard.length = 0")
    page.click('[data-doc="5"]')
    page.wait_for_timeout(1300)
    assert page.evaluate("document.body.dataset.stage") == "5" and fill not in page.evaluate("window.heard") and page.text_content("#announce") != fill, page.evaluate("window.heard")
    assert not errors, errors
    page.close()
    # Practice 3, motion on (16 words: about 5.9 s), on a clock run on: left for Practice 1, then a desk that stays.
    for leave in (True, False):
        page, errors = key_page(browser, motion="no-preference", clock=True)
        ramp_open(page, 2)
        page.click("#teach")
        page.click("#keyGo")
        ramp_dial(page, 4)
        page.click("#keyPlace")
        page.click("#keyGo")
        page.click('[data-th="no"]')
        page.click("#keyTry")
        page.click("#keyGo")
        assert page.inner_text("#teachTitle") == "残りを机が埋める"
        page.evaluate("window.heard.length = 0")
        if leave:
            page.click('[data-doc="4"]')
        page.clock.run_for(7000)
        heard = page.evaluate("window.heard")
        assert (fill in heard) != leave and (page.text_content("#announce") == fill) != leave, (leave, heard)
        assert not errors, errors
        page.close()

    # FB: the record's way back to the read finale names what the setting shows now.
    page, errors = key_page(browser)
    key_dawn(page, {**FINALE_READY})
    page.click("#nextLetter")
    page.wait_for_selector("#recapTitle")
    assert page.inner_text("#toTable").strip() == "Z340の全文に戻る"
    page.click("#topSettings")
    page.click("#optionBrief")
    page.keyboard.press("Escape")
    key_closed(page)
    assert page.inner_text("#toTable").strip() == "Z340の要旨に戻る"
    page.click("#toTable")
    page.wait_for_selector("#showLetter")
    assert not page.locator("#hideLetter").count()
    assert not errors, errors
    page.close()
    # From Practice 1's read letter (the finale solved, so Settings has the record): the desk, whatever the setting.
    page, errors = key_page(browser)
    key_store(page, {**PRACTICE_READY, "done": day(4, 5, 6), "stage": 4, "caseProgress": 8, "brief": True})
    page.click("#quiet")
    page.wait_for_selector("#graph .bar")
    for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]', "#skip"):
        page.click(sel)
    page.wait_for_selector("#nextLetter")
    page.click("#topSettings")
    page.click("#review")
    page.wait_for_selector("#recapTitle")
    assert page.inner_text("#toTable").strip() == "机に戻る"
    assert not errors, errors
    page.close()
    print("PASS: round 4, second half, FB: the focus back on the scan's button drawn again under the window (Z408's clippings, Z13's and Z340's photos), Tab on from there; the status line said once, emptied by another page and after 7 s; the key desk's line not said on a page left before it; the record's way back named by the setting")


def focus_status_round4c_engines(pw):
    """Round 4, second half, FB (V4-1) in WebKit 375 (touch) and Firefox 1280 (keys): from Z408's clipping, the summary
    switch in the archive, then × or Escape: the focus is on the clipping's button drawn again."""
    for name, width, height, touch in (("webkit", 375, 812, True), ("firefox", 1280, 900, False)):
        try:
            browser = getattr(pw, name).launch()
        except Exception as exc:  # noqa: BLE001
            print(f"SKIP: {name} is not installed ({str(exc).splitlines()[0][:80]})")
            continue
        try:
            for lang in ("ja", "en"):
                page, errors = key_page(browser, width, height, touch)
                key_scene(page, "hardens", 2, lang=lang)
                if touch:
                    page.tap("#caseScan0-2")
                else:
                    page.focus("#caseScan0-2")
                    page.keyboard.press("Enter")
                page.wait_for_selector("#box[open]")
                page.click("#boxBody [data-file]")
                page.wait_for_selector("#boxBody .keyTabs")
                page.click('#boxBody [data-tab="1"]')
                page.click('#boxBody [data-brief="on"]')
                if touch:
                    page.tap("#close")
                else:
                    page.keyboard.press("Escape")
                key_closed(page)
                assert page.evaluate("document.activeElement.id") == "caseScan0-2", (name, lang, page.evaluate("document.activeElement.id"))
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth") and not errors, (name, lang, errors)
                page.close()
        finally:
            browser.close()
    print("PASS: round 4, second half, FB in WebKit 375 (touch) and Firefox 1280: the focus back on the clipping's button after the summary switch in the archive")


# The numbers beside the heads of pairs drawn as two lines (ink.js counted, V1-7), with the heads they go with.
PAIR_TAGS = """() => {
  // The drawing's own edges on screen (its viewBox: the element may be wider, the drawing centered in it).
  const svg = document.querySelector('#gridBox svg'), w = svg.viewBox.baseVal.width, m = svg.getScreenCTM(), s = {left: m.e, right: m.e + w * m.a};
  const paper = svg.closest('.paper').getBoundingClientRect(), box = document.getElementById('gridBox').getBoundingClientRect();
  const splits = [...svg.querySelectorAll('.traces g.split')].map(g => ({pair: g.dataset.pair,
    heads: g.querySelector('path.head').getAttribute('d').split(/(?=M)/).map(h => { const n = h.match(/-?[\\d.]+/g).map(Number); return [n[0], (n[1] + n[5]) / 2] })}));
  const tags = [...svg.querySelectorAll('.pairTags text')].map(t => { const r = t.getBoundingClientRect();
    return {pair: t.dataset.tag, n: t.textContent, x: +t.getAttribute('x'), y: +t.getAttribute('y'), left: r.left, right: r.right, width: r.width} });
  const one = svg.querySelector('.pairTags text'), head = svg.querySelector('.traces .split path.head');
  return {w, splits, tags, svg: [s.left, s.right], paper: [paper.left, paper.right], box: [box.left, box.right], hidden: svg.getAttribute('aria-hidden'),
          font: one ? getComputedStyle(one).fontSize : '', fill: one ? getComputedStyle(one).fill : '', headFill: head ? getComputedStyle(head).fill : '',
          over: document.documentElement.scrollWidth - innerWidth};
}"""


def pair_tags_check(d, where, enlarged=False):
    """Two or more pairs as two lines: each pair's number (1, 2, … in reading order) twice, beside its right head and its
    left head, at their heights, just outside the drawing; none with fewer than two such pairs."""
    splits, tags, w = d["splits"], d["tags"], d["w"]
    if len(splits) < 2:
        assert not tags, (where, tags)
        return
    firsts = [int(s["pair"].split()[0]) for s in splits]
    assert firsts == sorted(firsts) and len(tags) == 2 * len(splits), (where, firsts, len(tags))
    for k, split in enumerate(splits):
        mine = [t for t in tags if t["pair"] == split["pair"]]
        assert len(mine) == 2 and all(t["n"] == str(k + 1) for t in mine), (where, split, mine)
        right, left = sorted(mine, key=lambda t: -t["x"])
        rhead = next(h for h in split["heads"] if h[0] > w / 2)
        lhead = next(h for h in split["heads"] if h[0] < w / 2)
        assert abs(right["x"] - (w + 5)) < .01 and abs(left["x"] + 5) < .01, (where, right, left)
        assert abs(right["y"] - (rhead[1] + 4.5)) < .01 and abs(left["y"] - (lhead[1] + 4.5)) < .01, (where, split, right, left)
        if not enlarged:
            # Outside the drawing, inside the paper.
            assert right["left"] >= d["svg"][1] - .5 and left["right"] <= d["svg"][0] + .5, (where, right, left, d["svg"])
            assert d["paper"][0] - .5 <= left["left"] and right["right"] <= d["paper"][1] + .5, (where, d["paper"], left, right)
    assert d["hidden"] == "true" and d["over"] <= 0, where


def pair_tags_round4c(browser):
    """Round 4, second half, FB (V1-7): where two or more counted pairs go on to a later row (two lines each, their
    heads alike), the head out at the right edge and the head in at the left edge of one pair carry the same number,
    1, 2, … in reading order, just outside the paper beside them (no letter, ring or line there), in the rust of the
    lines, 13 px; one such pair, or slanted pairs, get none, and choosing another gap leaves none behind. Practice 1
    (gaps 22, 21, 5, 14) at 1280, 390 and 320, the finale (17, 26) at 1280 and 320. The paper is not read aloud (the
    numbers are drawn only). Forced colors: the numbers take the heads' system color. The finale's enlarged paper at
    320: its left columns in reach at the start of the scroll (FB's own find: the box's centering put them before it in
    Chromium), the left numbers there, the right numbers at the end."""
    day = lambda *ids: [{"id": n, "date": "2026-12-21"} for n in ids]
    for width, height, touch in ((1280, 900, False), (390, 844, True), (320, 640, True)):
        page, errors = key_page(browser, width, height, touch)
        key_store(page, PRACTICE_READY)
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        for gap, splits in ((22, 4), (21, 3), (5, 1), (14, 0), (22, 4)):
            page.click(f'[data-p="{gap}"]')
            if page.is_visible("#traceTypes"):
                page.click("#traceTypes button:first-of-type")
            d = page.evaluate(PAIR_TAGS)
            assert len(d["splits"]) == splits, (width, gap, len(d["splits"]))
            pair_tags_check(d, (width, "p1", gap))
            if d["tags"]:
                assert d["font"] == "13px" and d["fill"] == "rgb(142, 42, 20)", (width, gap, d["font"], d["fill"])
        assert not errors, errors
        page.close()
        if width == 390:
            continue
        page, errors = key_page(browser, width, height, touch)
        key_store(page, FINALE_READY)
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        if page.locator('[data-row="no"]').count():
            page.click('[data-row="no"]')
        for gap, splits in ((17, 4), (26, 3)):
            page.click(f'[data-p="{gap}"]')
            d = page.evaluate(PAIR_TAGS)
            assert len(d["splits"]) == splits, (width, gap, len(d["splits"]))
            pair_tags_check(d, (width, "finale", gap))
        if width == 320:
            pair_tags_enlarged(page, ("chromium", 320))
        assert not errors, errors
        page.close()
    # Forced colors: the numbers as the heads.
    context = browser.new_context(locale="ja-JP", viewport={"width": 1280, "height": 900}, reduced_motion="reduce", forced_colors="active")
    page = context.new_page()
    page.goto(URL)
    page.evaluate("v => localStorage.setItem('hlo.solverstable.preview.1', JSON.stringify(v))", PRACTICE_READY)
    page.reload()
    page.click("#quiet")
    page.wait_for_selector("#graph .bar")
    page.click('[data-p="22"]')
    d = page.evaluate(PAIR_TAGS)
    pair_tags_check(d, "forced")
    assert d["fill"] == d["headFill"] and d["fill"] != "rgb(142, 42, 20)", (d["fill"], d["headFill"])
    context.close()
    print("PASS: round 4, second half, FB: the pairs drawn as two lines carry one number at both heads when two or more are on the paper, outside the drawing, none for one; forced colors; the finale's enlarged paper from its first column, with the numbers at both ends of the scroll")


def pair_tags_enlarged(page, where):
    """The finale's paper enlarged at a narrow width, gap 17 on it: the start of the scroll shows the first column and
    the left numbers, the end the last column and the right numbers; the page does not run off the side."""
    page.click('[data-p="17"]')
    page.click("#paperZoom")
    assert page.get_attribute("#paperZoom", "aria-pressed") == "true"
    seen = """side => { const b = document.getElementById('gridBox').getBoundingClientRect(), w = document.querySelector('#gridBox svg').viewBox.baseVal.width;
      const cell = document.querySelector('#gridBox .cell[data-index="' + (side === 'left' ? 0 : 16) + '"]').getBoundingClientRect();
      const tags = [...document.querySelectorAll('#gridBox .pairTags text')].filter(t => (+t.getAttribute('x') < 0) === (side === 'left')).map(t => t.getBoundingClientRect());
      return {cell: cell.left >= b.left - .5 && cell.right <= b.right + .5, tags: tags.length === 4 && tags.every(r => r.left >= b.left - .5 && r.right <= b.right + .5)} }"""
    for side, left in (("left", 0), ("right", 1e6)):
        page.evaluate("v => document.getElementById('gridBox').scrollLeft = v", left)
        assert page.evaluate(seen, side) == {"cell": True, "tags": True}, (where, side, page.evaluate(seen, side))
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), where
    pair_tags_check(page.evaluate(PAIR_TAGS), where, enlarged=True)
    page.click("#paperZoom")


def pair_tags_round4c_engines(pw):
    """Round 4, second half, FB (V1-7) in WebKit (375 and 320, touch) and Firefox (1280, keys; 320): the numbers beside
    the heads at gaps 22 and 21 of Practice 1 and 17 and 26 of the finale, and the finale's enlarged paper at 320 from its
    first column to its last, with the numbers at both ends."""
    for name, width, height, touch in (("webkit", 375, 812, True), ("webkit", 320, 640, True), ("firefox", 1280, 900, False), ("firefox", 320, 640, False)):
        try:
            browser = getattr(pw, name).launch()
        except Exception as exc:  # noqa: BLE001
            print(f"SKIP: {name} is not installed ({str(exc).splitlines()[0][:80]})")
            continue
        try:
            for state, gaps in ((PRACTICE_READY, (22, 21)), (FINALE_READY, (17, 26))):
                page, errors = key_page(browser, width, height, touch)
                key_store(page, state)
                page.click("#quiet")
                page.wait_for_selector("#graph .bar")
                if page.locator('[data-row="no"]').count():
                    page.click('[data-row="no"]')
                for gap in gaps:
                    page.click(f'[data-p="{gap}"]')
                    if page.is_visible("#traceTypes"):
                        page.click("#traceTypes button:first-of-type")
                    d = page.evaluate(PAIR_TAGS)
                    assert len(d["splits"]) >= 3, (name, width, gap)
                    pair_tags_check(d, (name, width, gap))
                if state is FINALE_READY and width == 320:
                    pair_tags_enlarged(page, (name, width))
                assert not errors, (name, width, errors)
                page.close()
        finally:
            browser.close()
    print("PASS: round 4, second half, FB in WebKit and Firefox: the numbers beside the heads, and the enlarged finale from its first column with the numbers at both ends")


def units_round4c(pw):
    """Round 4, second half, FB (V2-02; decision 6: a number and its unit never on two lines): the places the checkers
    found broken at 320-390, Japanese, in Chromium and WebKit (touch) and Firefox (mouse) at 320. Every number with its
    unit there is kept whole (.unbroken), on one line, in the line of its words: the first window's two ways in, the
    envelope of the case files (4通), the Counting window (2組目), the pairs one at a time (41→42番), Practice 4's read
    telegram (its note and translation,
    1文字), the finale's fold (1行目 in the tip after YOU AAU), the source of 301's fix (2020年12月5日 whole), the dawn's
    verdict, notes and translation (13個, 17日前, 340個, 1つ) and its window (19マス, 1行目, 82・83文字目, 6語), in the full text
    and the summary, the archive's Z340 scan (縦20行) and press cuttings (4日後, 51年後), the timeline's cards (2日), the other
    letters (the path's line of the middle, 43文字 and 44番; a solved letter's note, 12マス), and the record's cards (50種類,
    19回)."""
    day = lambda *ids: [{"id": n, "date": "2026-12-21"} for n in ids]
    for name in ("chromium", "webkit", "firefox"):
        try:
            browser = getattr(pw, name).launch()
        except Exception as exc:  # noqa: BLE001
            print(f"SKIP: {name} is not installed ({str(exc).splitlines()[0][:80]})")
            continue
        touch = name != "firefox"
        try:
            # The first window and the envelope.
            page, errors = key_page(browser, 320, 640, touch)
            page.goto(URL)
            page.click("#quiet")
            page.wait_for_selector("#beginCase")
            units_kept(page, "#box .welcomePath small, #boxBody .welcomeMap", (name, "first"))
            assert "4通" in page.locator("#beginCase small .unbroken").all_text_contents(), name
            page.click("#begin")
            page.wait_for_selector("#teach")
            units_kept(page, "#dossiers .envTitle", (name, "envelope"))
            assert not errors, (name, errors)
            page.close()
            # The Counting window of Practice 1.
            page, errors = key_page(browser, 320, 640, touch)
            key_store(page, PRACTICE_READY)
            page.click("#quiet")
            page.wait_for_selector("#graph .bar")
            page.click("#inspect")
            page.wait_for_selector("#box[open]")
            units_kept(page, "#boxBody > p", (name, "counting"))
            assert "2組目" in page.locator("#boxBody .unbroken").all_text_contents(), name
            page.keyboard.press("Escape")
            key_closed(page)
            # The pairs one at a time, at gap 1: EE at 3→4, 40→41 and 41→42番.
            page.click('[data-p="1"]')
            page.click("#breakdown")
            page.wait_for_selector("#pairStepNote")
            units_kept(page, "#pairStepNote", (name, "pairs"))
            assert "42番" in page.locator("#pairStepNote .unbroken").all_text_contents(), name
            page.close()
            # Practice 4's read telegram.
            page, errors = key_page(browser, 320, 640, touch)
            key_store(page, {**PRACTICE_READY, "done": day(4, 5), "stage": 5})
            page.click("#quiet")
            page.wait_for_selector("#graph .bar")
            for sel in ('[data-p="17"]', "#commit", "#skip"):
                page.click(sel)
            page.wait_for_selector("#conclusion .translation")
            units_kept(page, "#conclusion p, #conclusion .translation small", (name, "telegram"))
            assert "1文字" in page.locator("#conclusion .unbroken").all_text_contents(), name
            assert not errors, (name, errors)
            page.close()
            # The finale: the fold, 301's fix, the dawn and its window, in both settings.
            page, errors = key_page(browser, 320, 640, touch)
            key_store(page, FINALE_READY)
            page.click("#quiet")
            page.wait_for_selector("#graph .bar")
            for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readTen"):
                page.click(sel)
            page.wait_for_selector("#foldOutcome .foldTip")
            units_kept(page, "#foldOutcome", (name, "fold"))
            page.click("#readNine")
            page.select_option("#jump", "301")
            page.click('[data-saved="off"]')
            page.wait_for_selector("#proof .fixSource")
            units_kept(page, "#proof .fixSource", (name, "301"))
            assert "2020年12月5日" in page.locator("#proof .fixSource .unbroken").all_text_contents(), name
            page.click("#skip")
            page.wait_for_selector("#finaleKey")
            page.click("#conclusion .translation summary")
            units_kept(page, "#conclusion p, #conclusion .translation small", (name, "dawn"))
            assert {"13個", "17日前", "340個", "1つ"} <= set(page.locator("#conclusion .unbroken").all_text_contents()), name
            for brief in (False, True):
                page.click("#exception")
                page.wait_for_selector("#box[open]")
                units_kept(page, "#boxBody > p, #boxBody .clueNote > strong, #boxBody .clueNote figcaption", (name, "notes", brief))
                assert {"19マス", "82・83文字目", "10〜18行目"} <= set(page.locator("#boxBody .unbroken").all_text_contents()), (name, brief)
                page.keyboard.press("Escape")
                key_closed(page)
                if not brief:
                    page.click("#hideLetter")
                    page.wait_for_selector("#showLetter")
                    units_kept(page, "#conclusion p", (name, "dawn summary"))
            # The archive: Z340's scan and the press cuttings, then the timeline's cards.
            page.click("#archive")
            page.wait_for_selector("#box[open]")
            page.click('#boxBody [data-archive="1"]')
            if page.locator("#showScans").count():
                page.click("#showScans")
            units_kept(page, "#boxBody > p, #boxBody .archiveMeta dd", (name, "Z340 scan"))
            assert "20行" in page.locator("#boxBody > p .unbroken").all_text_contents(), name
            page.click('#boxBody [data-archive="5"]')
            units_kept(page, "#boxBody > p, #boxBody .cutting h3, #boxBody .cutting p", (name, "press"))
            page.click("#timeline")
            page.wait_for_selector("#shelfBack:not([hidden])")
            for turn in page.locator("#boxBody .timeTurn").all():
                turn.click()
            units_kept(page, "#boxBody .timeSlip h3, #boxBody .timeNote, #boxBody .timeVoice > span, #boxBody .timeReadout > div", (name, "timeline"))
            page.keyboard.press("Escape")
            key_closed(page)
            assert not errors, (name, errors)
            page.close()
            # The other letters (FB): From the shore, the tall bars at 6 and 13, the middle at 6 (43文字, 1番, 44番) and a
            # step of its path, the hints and the pairs counted; then Morning at the telegraph read (1行は12マス).
            page, errors = key_page(browser, 320, 640, touch)
            key_store(page, {**PRACTICE_READY, "done": day(4)})
            page.click("#quiet")
            page.wait_for_selector("#graph .bar")
            for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]', "#skip", "#after [data-post]"):
                page.click(sel)
            page.wait_for_selector(".postLead")
            for sel in ('[data-step="13"]', '[data-step="6"]', '[data-part="1"]', "#postPairs summary", "#postHelp", "#morePostHint", "#morePostHint"):
                page.click(sel)
            units_kept(page, ".postLead, #trailRule, #postTask, #postPairs p, #postHint p", (name, "post"))
            assert {"43文字", "1番", "44番"} <= set(page.locator("#trailRule .unbroken").all_text_contents()), name
            page.click('[data-cell="1"]')
            units_kept(page, "#trailRule", (name, "post step"))
            page.click('[data-note="1"]')
            for sel in ('[data-step="5"]', '[data-step="8"]', '[data-try="8"]'):
                page.click(sel)
            page.wait_for_selector("#postWork .postFact")
            units_kept(page, "#postWork .postFact", (name, "post read"))
            assert "12マス" in page.locator("#postWork .postFact .unbroken").all_text_contents(), name
            assert not errors, (name, errors)
            page.close()
            # The record's cards.
            page, errors = key_page(browser, 320, 640, touch)
            key_store(page, {**FINALE_READY, "done": day(4, 1, 2, 5, 6), "latest": {"4": [14], "5": [17], "6": [19]}, "memoRead": [1, 2]})
            page.click("#quiet")
            page.click("#topSettings")
            page.click("#review")
            page.wait_for_selector("#recapTitle")
            units_kept(page, ".pathCards .clue, .pathCards .found, .cardNote, .pathEnd", (name, "record"))
            assert {"50種類", "19回"} <= set(page.locator(".pathCards .unbroken").all_text_contents()), name
            assert not errors, (name, errors)
            page.close()
        finally:
            browser.close()
    print("PASS: round 4, second half, FB: numbers keep their units on one line in Chromium, WebKit and Firefox at 320 (the first window and the envelope, the Counting window, the read telegram, the fold, 301's source, the dawn and its window in both settings, the archive's Z340 scan and press, the timeline, the record)")


def post_middle_round4c(browser):
    """Round 4, second half, FB (V2-11): on "From the shore" (86 letters), an even gap comes back to cell 1 after 43
    letters, so the letter halfway through that reading would be the opening again; the middle there starts at cell 44,
    off the opening's path, and says why. At an odd gap the middle is the halfway letter, as before. On all three
    letters, every gap's card shows a middle unlike its opening. Chromium 1280, Japanese and English."""
    day = lambda *ids: [{"id": n, "date": "2026-12-21"} for n in ids]
    card = """g => { const c = [...document.querySelectorAll('#postChoices > *')].find(e => /^(間隔|Gap )(\\d+)/.exec(e.querySelector('small')?.textContent || '')?.[2] === String(g));
      return c ? [...c.querySelectorAll('code')].map(x => x.textContent.replace('…', '')) : null }"""
    for lang in ("ja", "en"):
        ja = lang == "ja"
        page, errors = key_page(browser)
        key_store(page, {**PRACTICE_READY, "done": day(4), "lang": lang})
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]', "#skip", "#after [data-post]"):
            page.click(sel)
        page.wait_for_selector(".postLead")
        for note in ("0", "1", "2"):
            page.click(f'[data-note="{note}"]')
            sheet = "".join(page.locator(".postGrid span").all_inner_texts())
            n = len(sheet)
            for g in range(1, 31):
                page.click(f'[data-step="{g}"]')
                opening, middle = page.evaluate(card, g)
                assert opening == "".join(sheet[k * g % n] for k in range(7)), (note, g, opening)
                assert middle != opening, (note, g, opening, middle)
            if note != "0":
                continue
            assert n == 86
            for g in (6, 7):
                page.click(f'[data-step="{g}"]')
                page.click('[data-part="1"]')
                start = 43 if g % 2 == 0 else 43 * g % 86
                cells = [(start + k * g) % n + 1 for k in range(7)]
                assert page.locator(".pathSteps small").all_inner_texts() == [str(c) for c in cells], (g, cells)
                assert page.evaluate(card, g)[1] == "".join(sheet[c - 1] for c in cells), g
                rule = page.inner_text("#trailRule")
                if g % 2 == 0:
                    assert rule == ("この間隔では、43文字読むと1番に戻るので、文の途中は紙の44番から読みます。文字を押してみよう。" if ja else
                                    "At this gap, the path comes back to cell 1 after 43 letters, so the middle starts at cell 44. Select a letter to trace it."), rule
                else:
                    assert rule == (f"全86文字の中ほど、44文字目が紙の{start + 1}番です。文字を押してみよう。" if ja else
                                    f"Start halfway through. Letter 44 of 86 is in cell {start + 1}. Select a letter to trace it."), rule
                page.click('[data-part="0"]')
        assert not errors, errors
        page.close()
    print("PASS: round 4, second half, FB: the other letters' middle is never the opening again; at an even gap on 86 letters it starts at cell 44 and says why")


def english_fit_round4c(pw):
    """Round 4, second half, FB (V3-2, V3-7, V3-10) in English at 320. The finale's list of scenes names 306 "Six
    symbols" before it is reached; choosing 301 or 306, in the summary setting too, does not widen the page in WebKit
    (the chosen name ran past the box), Chromium or Firefox. The telegram's key window and its read note keep each symbol
    chip inside its paragraph: only "filled" stays on one line with its chip."""
    for name in ("webkit", "chromium", "firefox"):
        try:
            browser = getattr(pw, name).launch()
        except Exception as exc:  # noqa: BLE001
            print(f"SKIP: {name} is not installed ({str(exc).splitlines()[0][:80]})")
            continue
        touch = name != "firefox"
        try:
            for brief in (True, False):
                page, errors = key_page(browser, 320, 640, touch)
                key_store(page, {**FINALE_READY, "lang": "en", "brief": brief})
                page.click("#quiet")
                page.wait_for_selector("#graph .bar")
                for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
                    page.click(sel)
                page.select_option("#jump", "301")
                assert page.evaluate("[...document.querySelectorAll('#jump option')].find(o => o.value === '306').textContent") == "306 · Six symbols", name
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (name, brief, 301)
                page.select_option("#jump", "306")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (name, brief, 306, page.evaluate("document.documentElement.scrollWidth"))
                assert not errors, (name, errors)
                page.close()
            if name == "firefox":
                continue
            page, errors = key_page(browser, 320, 640, touch)
            # Homophonic substitution met at Z408's guess, not in Practice 3: the key window's example and the read
            # telegram's note name the two symbols for E with their chips.
            key_store(page, {**PRACTICE_READY, "lang": "en", "done": [{"id": n, "date": "2026-12-21"} for n in (4, 5)], "stage": 5, "caseProgress": 2})
            page.click("#quiet")
            page.wait_for_selector("#graph .bar")
            inside = """sel => { const p = document.querySelector(sel), r = p.getBoundingClientRect();
              return [...p.querySelectorAll('.signChip')].map(c => { const q = c.getBoundingClientRect(); return q.left >= r.left - .5 && q.right <= r.right + .5 }) }"""
            page.click("#inspect")
            page.wait_for_selector("#box[open]")
            assert "the circle with its top half filled" in page.inner_text("#boxBody > p"), name
            assert page.locator("#boxBody > p .chipWord").all_inner_texts()[1].strip() == "filled", name
            assert page.evaluate(inside, "#boxBody > p") == [True, True], (name, page.evaluate(inside, "#boxBody > p"))
            page.keyboard.press("Escape")
            for sel in ('[data-p="17"]', "#commit", "#skip"):
                page.click(sel)
            page.wait_for_selector("#conclusion .chipWord")
            note = "#conclusion p:has(.chipWord)"
            assert page.evaluate(inside, note) == [True, True], (name, page.evaluate(inside, note))
            assert not errors, (name, errors)
            page.close()
        finally:
            browser.close()
    print("PASS: round 4, second half, FB in English at 320: 306 named Six symbols ahead; 301 and 306 chosen without widening the page (WebKit, Chromium, Firefox); the telegram's chips inside their paragraphs")


def key_archive_engines(pw, shots=None):
    """Round 4, second half (K): the keys across engines, widths and ways of working (key archive design 4.6-4.8, 7.1,
    R08, R10). From a record with both letters solved and no key in: the list, the four cards (Z13's and Z32's line of
    none, Z408's and Z340's buttons), both keys added from their cards, each key's three tabs, the list with both keys
    (each tag inside its button; two columns, also in a low landscape window), the cards that open the keys, Z340's
    Solution tab in the summary setting, and the list opened again (Last viewed on the key seen last, New gone: F).
    On every page nothing runs off the side (the page or the window's body), the symbols, buttons and tabs stay inside
    the body, the three tabs share the row equally at one height (44px or more), no number is parted from its unit, and
    the window keeps its size and × where they were on the list. At 320 the buttons under Z408's result and the verdict
    are 44px or more and fit. Firefox and WebKit at 320 (Japanese and English) and 1280; Chromium too, and at 375 (touch), 390
    (touch, English), 640×400 (half of 1280×800, for 200% zoom), 740×360 (landscape, touch), 768, 800 (touch), 1023,
    1024 and 1440. Firefox at 1280 with the keyboard alone: the button, Enter, the shelf, the tabs, the switch, Escape and
    the focus back on the button, for both keys. WebKit at 375 by touch: tap, close, the focus back on the button.
    Chromium at 1280: the small text's contrast (the counts, New on the plain, hovered and pressed buttons) is 4.5:1 or
    more by the WCAG formula, from the colors the page uses; in forced colors the frames keep their 2px outline and New
    its border. shots: a folder for pictures of the pages."""
    solved = {**FINALE_READY, "done": FINALE_READY["done"] + [{"id": 6, "date": "2026-12-20"}]}
    xpos = "(() => { const r = document.getElementById('close').getBoundingClientRect(), b = document.getElementById('box').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(b.width), Math.round(b.height)] })()"
    sheet = """() => { const b = document.getElementById('boxBody'), r = b.getBoundingClientRect();
      const out = e => { const q = e.getBoundingClientRect(); return q.left < r.left - 0.5 || q.right > r.right + 0.5 };
      return {page: document.documentElement.scrollWidth <= innerWidth, body: b.scrollWidth <= b.clientWidth,
        split: [...document.querySelectorAll('#box .unbroken')].filter(e => e.getClientRects().length > 1).map(e => e.textContent),
        outside: [...b.querySelectorAll('.bookSign, .bookFile, .keyShelf button, [data-tab], .tallyItem, #toScans')].filter(out).map(e => e.className || e.id),
        tags: [...b.querySelectorAll('.keyShelf small')].filter(s => { const q = s.getBoundingClientRect(), p = s.parentElement.getBoundingClientRect();
          return q.left < p.left - 0.5 || q.right > p.right + 0.5 || q.top < p.top - 0.5 || q.bottom > p.bottom + 0.5 }).map(s => s.textContent),
        tabs: [...b.querySelectorAll('[data-tab]')].map(e => Math.round(e.getBoundingClientRect().height)),
        widths: [...b.querySelectorAll('[data-tab]')].map(e => e.getBoundingClientRect().width),
        files: [...b.querySelectorAll('.bookFile')].map(e => Math.round(e.getBoundingClientRect().height)),
        columns: [...b.querySelectorAll('.keyShelf')].map(e => getComputedStyle(e).gridTemplateColumns.split(' ').length)} }"""
    looked = []

    def tour(page, label, ja):
        """Every page of the keys from a record without them, checked as the docstring says."""
        page.click("#archive")
        page.wait_for_selector("#box[open]")
        x0 = page.evaluate(xpos)

        def look(where):
            s, x = page.evaluate(sheet), page.evaluate(xpos)
            problems = [k for k in ("page", "body") if not s[k]] + [(k, s[k]) for k in ("split", "outside", "tags") if s[k]]
            if s["tabs"] and (len(set(s["tabs"])) != 1 or min(s["tabs"]) < 44 or max(s["widths"]) - min(s["widths"]) > 1):
                problems.append(("tabs", s["tabs"], s["widths"]))
            if [h for h in s["files"] if h < 44] or [c for c in s["columns"] if c != 2]:
                problems.append(("files and shelves", s["files"], s["columns"]))
            if x != x0:
                problems.append(("× and the window's size", x, x0))
            assert not problems, (label, where, problems)
            looked.append((label, where))
            if shots:
                page.screenshot(path=str(Path(shots) / f"{label}_{where}.png"))
        look("list")
        for item in (2, 3, 1, 0):
            page.click(f'#boxBody [data-archive="{item}"]')
            assert page.locator("#boxBody .archiveMeta dt").last.inner_text() == ("対応表" if ja else "Key"), (label, item)
            look(f"card{item}")
        for k in (0, 1):
            if k:
                page.click("#catalogTop")
                page.click('#boxBody [data-archive="1"]')
            page.click("#boxBody .bookFile")
            assert page.evaluate("document.activeElement.dataset.archive") == str(6 + k), label
            for t_ in ("0", "1", "2"):
                page.click(f'#boxBody [data-tab="{t_}"]')
                look(f"key{k}_tab{t_}")
        page.click("#catalogTop")
        # Both keys new; the one seen last (Z340's) has New only (the finish, F).
        tags = "[...document.querySelectorAll('#boxBody .keyShelf [data-archive]')].map(b => b.dataset.archive + ':' + [...b.querySelectorAll('small')].map(s => s.className).join(','))"
        assert page.evaluate(tags) == ["6:newTag", "7:newTag"], (label, page.evaluate(tags))
        look("list_keys")
        for item in (0, 1):
            page.click(f'#boxBody [data-archive="{item}"]')
            look(f"card{item}_open")
        page.click("#boxBody .bookFile")
        page.click('#boxBody [data-tab="1"]')
        page.click('#boxBody [data-brief="on"]')
        assert page.locator("#boxBody .bookResult .tallyItem").count() == 3, label
        look("key1_summary")
        page.click('#boxBody [data-brief="off"]')
        page.keyboard.press("Escape")
        key_closed(page)
        # Opened again (F): New went with the window, and the key seen last is marked Last viewed, inside its button.
        page.click("#archive")
        page.wait_for_selector("#box[open]")
        assert page.evaluate(tags) == ["6:", "7:lastSeen"], (label, page.evaluate(tags))
        look("list_seen")
        page.keyboard.press("Escape")
        key_closed(page)

    runs = [(name, 320, 640, name != "firefox", lang) for name in ("chromium", "firefox", "webkit") for lang in ("ja", "en")]
    runs += [(name, 1280, 900, False, "ja") for name in ("chromium", "firefox", "webkit")]
    runs += [("chromium", w_, h_, touch, lang) for w_, h_, touch, lang in ((375, 667, True, "ja"), (390, 844, True, "en"), (640, 400, False, "ja"),
                                                                           (740, 360, True, "ja"), (768, 1024, False, "ja"), (800, 900, True, "ja"),
                                                                           (1023, 800, False, "ja"), (1024, 800, False, "ja"), (1440, 900, False, "ja"))]
    browsers = {}
    try:
        for name, width, height, touch, lang in runs:
            browser = browsers.get(name) or browsers.setdefault(name, getattr(pw, name).launch())
            page, errors = key_page(browser, width, height, touch)
            label = f"{name}_{width}x{height}_{lang}"
            key_store(page, {**solved, "lang": lang})
            page.click("#quiet")
            page.wait_for_selector("#paperTitle")
            tour(page, label, lang == "ja")
            if width == 320:
                # The buttons on the letters' pages: 44px or more, inside the screen.
                fits = "document.documentElement.scrollWidth <= innerWidth"
                key_scene(page, "hardens", 2, lang)
                box = page.locator("#caseKey").bounding_box()
                assert box["height"] >= 44 and box["x"] >= 0 and box["x"] + box["width"] <= width and page.evaluate(fits), (label, box)
                key_dawn(page, {**FINALE_READY, "lang": lang})
                box = page.locator("#finaleKey").bounding_box()
                assert box["height"] >= 44 and box["x"] >= 0 and box["x"] + box["width"] <= width and page.evaluate(fits), (label, box)
            assert not errors, (label, errors)
            page.close()

        # Firefox at 1280, the keyboard alone.
        for lang in ("ja", "en"):
            page, errors = key_page(browsers["firefox"], 1280, 900)
            focused = lambda: page.evaluate("(() => { const a = document.activeElement; return a.id || (a.dataset.archive && 'archive' + a.dataset.archive) || (a.dataset.tab && 'tab' + a.dataset.tab) || (a.dataset.brief && 'brief-' + a.dataset.brief) || a.className })()")
            key_scene(page, "hardens", 2, lang)
            page.focus("#caseKey")
            page.keyboard.press("Enter")
            page.wait_for_selector("#box[open]")
            assert focused() == "close", (lang, focused())
            for key, then in (("Tab", "archive6"), ("Tab", "tab0"), ("Tab", "tab1"), ("Enter", "tab1"), ("Tab", "tab2"), ("Tab", "brief-on"), ("Enter", "bookHead")):
                page.keyboard.press(key)
                assert focused() == then, (lang, key, then, focused())
            assert page.get_attribute('#boxBody [data-tab="1"]', "aria-pressed") == "true" and key_saved(page)["brief"] is True
            page.keyboard.press("Escape")
            key_closed(page)
            assert focused() == "caseKey", (lang, focused())
            key_dawn(page, {**FINALE_READY, "lang": lang})
            page.focus("#finaleKey")
            page.keyboard.press("Enter")
            page.wait_for_selector("#box[open]")
            for key, then in (("Tab", "archive7"), ("Tab", "tab0"), ("Tab", "tab1"), (" ", "tab1")):
                page.keyboard.press(key)
                assert focused() == then, (lang, key, then, focused())
            assert page.get_attribute('#boxBody [data-tab="1"]', "aria-pressed") == "true"
            page.keyboard.press("Escape")
            key_closed(page)
            assert focused() == "finaleKey" and not errors, (lang, focused(), errors)
            page.close()
        # WebKit at 375, by touch: closing gives the focus back to the button tapped.
        for lang in ("ja", "en"):
            page, errors = key_page(browsers["webkit"], 375, 667, touch=True)
            key_scene(page, "hardens", 2, lang)
            page.tap("#caseKey")
            page.wait_for_selector("#box[open]")
            key_status(page, "Z408の対応表が資料箱に入りました。" if lang == "ja" else "The Z408 key has been added to the archive.")
            page.tap('#boxBody [data-tab="2"]')
            page.tap("#close")
            key_closed(page)
            assert page.evaluate("document.activeElement.id") == "caseKey", lang
            key_dawn(page, {**FINALE_READY, "lang": lang})
            page.tap("#finaleKey")
            page.wait_for_selector("#box[open]")
            page.tap("#close")
            key_closed(page)
            assert page.evaluate("document.activeElement.id") == "finaleKey" and not errors, (lang, errors)
            page.close()

        # Chromium at 1280: the small text's contrast, from the colors on the page, and forced colors.
        page, errors = key_page(browsers["chromium"], 1280, 900)
        key_store(page, solved)
        page.click("#quiet")
        page.wait_for_selector("#paperTitle")
        page.click("#archive")
        for item in (0, 1):
            page.click(f'#boxBody [data-archive="{item}"]')
            page.click("#boxBody .bookFile")
            page.click("#catalogTop")
        colors = """sel => { const e = document.querySelector(sel), s = getComputedStyle(e), b = getComputedStyle(e.closest('button'));
          return {color: s.color, image: b.backgroundImage, back: b.backgroundColor, filter: b.filter, window: getComputedStyle(document.getElementById('box')).backgroundColor} }"""
        plain = page.evaluate(colors, '#boxBody .keyShelf [data-archive="6"] .newTag')
        page.hover('#boxBody .keyShelf [data-archive="6"]')
        page.wait_for_timeout(300)
        hovered = page.evaluate(colors, '#boxBody .keyShelf [data-archive="6"] .newTag')
        page.click('#boxBody .keyShelf [data-archive="6"]')
        page.mouse.move(0, 0)
        held = page.evaluate(colors, '#boxBody .keyShelf [aria-pressed="true"] .newTag')
        count = page.evaluate("getComputedStyle(document.querySelector('#boxBody .bookSign small')).color")

        def rgb(s):
            v = [float(x) for x in re.findall(r"[\d.]+", s)]
            return v[:3] + [v[3] if len(v) > 3 else 1.0]

        def over(top, base):
            return [top[3] * t + (1 - top[3]) * b for t, b in zip(top[:3], base[:3])]

        def lum(c):
            v = [min(x, 255) / 255 for x in c[:3]]
            v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
            return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]

        def ratio(a, b):
            hi, lo = sorted((lum(a), lum(b)), reverse=True)
            return (hi + 0.05) / (lo + 0.05)
        base = rgb(plain["window"])
        stops = [rgb(s) for s in re.findall(r"rgba?\([^)]*\)", plain["image"])]
        assert len(stops) == 2 and rgb(plain["back"])[3] == 0, plain
        bright = float((re.search(r"brightness\(([\d.]+)\)", hovered["filter"]) or [0, 1])[1])
        lit = lambda c: [x * bright for x in c[:3]]
        under = rgb(hovered["back"])
        found = {"count": ratio(rgb(count), base), "pressed": ratio(rgb(held["color"]), rgb(held["back"]))}
        for k, stop in enumerate(stops):
            found[f"plain {k}"] = ratio(rgb(plain["color"]), over(stop, base))
            found[f"hovered {k}"] = ratio(lit(rgb(hovered["color"])), lit(over(stop, over(under, base))))
        assert all(v >= 4.5 for v in found.values()), found
        assert under[3] == 1 and under[:3] != base[:3], hovered
        page.emulate_media(forced_colors="active")
        outline = page.evaluate("(() => { const s = getComputedStyle(document.querySelector('#boxBody .bookSign.framed')); return [s.outlineStyle, s.outlineWidth, s.outlineColor] })()")
        border = page.evaluate("getComputedStyle(document.querySelector('#boxBody .keyShelf .newTag')).borderTopStyle")
        assert outline[:2] == ["solid", "2px"] and rgb(outline[2])[3] > 0 and border == "solid", (outline, border)
        if shots:
            page.screenshot(path=str(Path(shots) / "chromium_forced_key0.png"))
        page.emulate_media(forced_colors="none")
        assert not errors, errors
        page.close()
    finally:
        for browser in browsers.values():
            browser.close()
    print(f"PASS: round 4, second half, K: the keys on {len(looked)} pages in three engines from 320 to 1440 (low landscape and 640×400 too) fit, keep × in place and units whole; the buttons are 44px or more; the keyboard and touch bring the focus back; contrast {min(found.values()):.2f}:1 at least; forced colors keep the frames")


def hover_round4_finish(pw, shots=None):
    """Round 4, second half, the finish (F): the hover looks only where a pointer hovers (@media (hover:hover) in
    table.css, story.css, post.css and clues.css; check.py round4_finish reads the sheets). WebKit at 375 by touch,
    where a tap leaves :hover where it was: Stamp and the way on from Z408's page bring Z340's page with Enlarge scan
    under the finger, as the last check saw it, unlit (Japanese and English); the archive's row after a tap and the
    timeline's switch look as they do once the pointer has gone; a cell tapped twice, no longer chosen, has no ring; the
    first E chosen in Practice 1's lesson shows its ring under the finger (the lessons hide rings under a mouse only).
    Firefox at 1280 with the mouse: the hover looks are there (a button, a text link, the top bar, the title, the marker
    over the page, the primary button, the timeline's switch, a cell's ring), and the focus looks of the title and the
    marker, split from their hover, are as before. shots: a folder for pictures."""
    look = """sel => { const e = document.querySelector(sel), s = getComputedStyle(e);
      return {hover: e.matches(':hover'), back: s.backgroundColor, image: s.backgroundImage, filter: s.filter, color: s.color} }"""
    ring = """sel => { const c = document.querySelector(sel), s = getComputedStyle(c.querySelector('.ink-ring'));
      return {hover: c.matches(':hover'), chosen: c.classList.contains('selected'), stroke: s.stroke, fill: s.fill} }"""
    # The hover colors of a button, the top bar and the timeline's switch.
    lit = {"rgb(251, 218, 151)", "rgb(58, 68, 76)", "rgb(255, 237, 187)"}
    hovering = "s => document.querySelector(s).matches(':hover')"

    def shot(page, name):
        if shots:
            page.screenshot(path=str(Path(shots) / f"{name}.png"))

    def unlit(page, sel, name):
        """sel is under the finger after a tap, and looks as it does once the pointer has gone elsewhere."""
        key_until(page, hovering, sel, "the tap's :hover on " + sel)
        tapped = page.evaluate(look, sel)
        shot(page, name)
        page.mouse.move(2, 2)
        key_until(page, "s => !document.querySelector(s).matches(':hover')", sel, "the pointer away from " + sel)
        gone = page.evaluate(look, sel)
        assert tapped.pop("hover") and not gone.pop("hover")
        assert tapped == gone and tapped["back"] not in lit and tapped["filter"] == "none", (sel, tapped, gone)

    browser = pw.webkit.launch()
    try:
        playtest5_touch(browser)
        for lang in ("ja", "en"):
            page, errors = key_page(browser, 375, 667, touch=True)
            key_scene(page, "hardens", 2, lang, brief=True)
            page.locator("#caseSeal").scroll_into_view_if_needed()
            page.tap("#caseSeal")
            page.wait_for_selector("#caseNext:not([hidden])")
            page.tap("#caseNext")
            page.wait_for_selector("#caseScan1-0")
            unlit(page, "#caseScan1-0", f"webkit375_{lang}_z340_scan_after_tap")
            assert not errors, (lang, errors)
            page.close()
        page, errors = key_page(browser, 375, 667, touch=True)
        key_scene(page, "hardens", 2)
        page.tap("#archive")
        page.wait_for_selector("#box[open]")
        page.tap('#boxBody [data-archive="5"]')
        page.tap('#boxBody [data-archive="1"]')
        unlit(page, '#boxBody [data-archive="1"]', "webkit375_ja_archive_row_after_tap")
        page.tap("#timeline")
        page.wait_for_selector("#shelfBack:not([hidden])")
        page.locator("#boxBody .timeTurn").first.scroll_into_view_if_needed()
        page.locator("#boxBody .timeTurn").first.tap()
        unlit(page, "#boxBody .timeTurn", "webkit375_ja_timeline_switch_after_tap")
        page.tap("#close")
        key_closed(page)
        # A cell chosen by a tap and let go by another: still under the finger, no ring that looks chosen.
        key_store(page, {**PRACTICE_READY})
        page.tap("#quiet")
        page.wait_for_selector("#paperTitle")
        cell = '.cell[data-index="5"]'
        page.locator(cell).scroll_into_view_if_needed()
        page.locator(cell).tap()
        assert page.evaluate(ring, cell)["chosen"], page.evaluate(ring, cell)
        page.locator(cell).tap()
        key_until(page, hovering, cell, "the tap's :hover on the cell")
        assert page.evaluate(ring, cell) == {"hover": True, "chosen": False, "stroke": "none", "fill": "none"}, page.evaluate(ring, cell)
        assert not page.locator(".cell.selected").count()
        shot(page, "webkit375_ja_cell_tapped_twice")
        # The lessons' rule that hides the ring under the pointer is the mouse's alone: by touch, the first E chosen in
        # Practice 1 (EE in a row) shows its ring at once, under the finger.
        key_store(page, {**PRACTICE_READY, "taught": False})
        page.tap("#quiet")
        page.wait_for_selector("#senderMemo")
        page.tap("#teach")
        for i in (0, 40, 39, 2):
            page.locator(f'.cell[data-index="{i}"]').tap()
        page.tap("#teach")
        page.locator(".eePlace").first.tap()
        chosen = """() => { const c = document.querySelector('.eePlace.eeStart'), s = c && getComputedStyle(c.querySelector('.ink-ring'));
          return c && {first: c === document.querySelector('.eePlace'), hover: c.matches(':hover'), fill: s.fill, stroke: s.stroke,
            lesson: !!document.querySelector('#lesson:not([hidden])')} }"""
        key_until(page, "() => !!document.querySelector('.eePlace.eeStart:hover')", what="the first E chosen, under the finger")
        assert page.evaluate(chosen) == {"first": True, "hover": True, "fill": "rgb(255, 223, 135)", "stroke": "rgb(142, 49, 24)", "lesson": True}, page.evaluate(chosen)
        shot(page, "webkit375_ja_first_e_chosen")
        assert not errors, errors
        page.close()
    finally:
        browser.close()

    browser = pw.firefox.launch()
    try:
        page, errors = key_page(browser, 1280, 900)
        key_scene(page, "hardens", 2)

        def hovered(sel, name):
            page.hover(sel)
            key_until(page, hovering, sel, "the mouse on " + sel)
            got = page.evaluate(look, sel)
            shot(page, name)
            page.mouse.move(2, 2)
            return got
        for sel, name in (("#caseSeal", "stamp"), ("#caseIndex", "text_link")):
            got = hovered(sel, "firefox1280_ja_hover_" + name)
            assert got["back"] == "rgb(251, 218, 151)" and got["filter"] == "brightness(1.09)", (sel, got)
        got = hovered("#lang", "firefox1280_ja_hover_top_bar")
        assert got["back"] == "rgb(58, 68, 76)" and got["filter"] == "brightness(1.09)", got
        got = hovered("#titleHome", "firefox1280_ja_hover_title")
        hover_title = (got["back"], got["color"])
        assert hover_title == ("rgba(20, 40, 46, 0.85)", "rgb(255, 244, 217)"), got
        # The title's focus look, by the keyboard (back from the top bar's Archive) and with the pointer elsewhere, is
        # the one it had.
        page.focus("#archive")
        for _ in range(4):
            page.keyboard.press("Shift+Tab")
            if page.evaluate("document.activeElement.id") == "titleHome":
                break
        got = page.evaluate(look, "#titleHome")
        assert page.evaluate("document.activeElement.id") == "titleHome" and page.evaluate("document.activeElement.matches(':focus-visible')") and not got["hover"], got
        assert (got["back"], got["color"]) == hover_title, got
        shot(page, "firefox1280_ja_focus_title")
        # The marker over the page, once the letter's head is out of sight: its focus look (the keyboard still the last
        # thing used), then its hover look alone.
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_selector("#deskMarker:not([hidden])")
        page.evaluate("document.getElementById('deskMarker').focus({preventScroll: true})")
        got = page.evaluate(look, "#deskMarker")
        assert page.evaluate("document.activeElement.matches('#deskMarker:focus-visible')") and not got["hover"], got
        assert (got["back"], got["color"]) == ("rgb(25, 67, 75)", "rgb(255, 243, 206)"), got
        shot(page, "firefox1280_ja_focus_marker")
        page.evaluate("document.activeElement.blur()")
        got = hovered("#deskMarker", "firefox1280_ja_hover_marker")
        assert (got["back"], got["color"]) == ("rgb(25, 67, 75)", "rgb(255, 243, 206)"), got
        page.click("#caseSeal")
        page.wait_for_selector("#caseNext:not([hidden])")
        got = hovered("#caseNext", "firefox1280_ja_hover_primary")
        assert "primary" in page.get_attribute("#caseNext", "class") and got["filter"] == "brightness(1.18)", got
        page.click("#archive")
        page.wait_for_selector("#box[open]")
        page.click("#timeline")
        page.wait_for_selector("#shelfBack:not([hidden])")
        got = hovered("#boxBody .timeTurn", "firefox1280_ja_hover_timeline_switch")
        assert got["back"] == "rgb(255, 237, 187)", got
        page.keyboard.press("Escape")
        key_closed(page)
        key_store(page, {**PRACTICE_READY})
        page.click("#quiet")
        page.wait_for_selector("#paperTitle")
        cell = '.cell[data-index="5"]'
        page.hover(cell)
        key_until(page, hovering, cell, "the mouse on the cell")
        got = page.evaluate(ring, cell)
        assert got == {"hover": True, "chosen": False, "stroke": "rgb(165, 54, 36)", "fill": "rgba(253, 218, 132, 0.6)"}, got
        shot(page, "firefox1280_ja_hover_cell")
        page.mouse.move(2, 2)
        assert page.evaluate(ring, cell)["stroke"] == "none"
        assert not errors, errors
        page.close()
    finally:
        browser.close()
    print("PASS: round 4, second half, the finish (F): by touch (WebKit 375) nothing stays lit under the finger after a tap (Z340's Enlarge scan, the archive's row, the timeline's switch, a cell let go) and the first E chosen keeps its ring; with the mouse (Firefox 1280) the hover looks are there, and the title's and the marker's focus looks are as before")


def review_read_finale(page, lang="ja"):
    """Use the full-text control state from brief_306_round4, plus a filed result for the archive route."""
    key_store(page, {**FINALE_READY, "lang": lang, "filedKeys": 1})
    page.click("#quiet")
    page.wait_for_selector("#graph .bar")
    for sel in ('[data-p="19"]', '[data-p="5"]', '[data-choice="19"]', '[data-fold="10"]', '[data-fold="9"]', "#readNine"):
        page.click(sel)


def review_read_practice(page):
    page.click('#letters [data-doc="5"]')
    page.click('[data-p="17"]')
    if page.is_visible("#decodePair"):
        page.click("#decodePair")
    page.click('[data-p="13"]')
    page.click('[data-choice="17"]')
    page.select_option("#jump", "18")


def review_tallies(browser):
    """R01. A map left on the desk must never receive the replay's new count."""
    page, errors = key_page(browser)
    key_scene(page, "map", 7, stage=5)
    hidden = page.text_content("#story .huntTally")
    review_read_practice(page)
    page.click('.cell[data-index="22"]')
    actual = (page.inner_text("#proof .huntTally"), page.text_content("#story .huntTally"), page.text_content("#announce"))
    expected = "点線の組　見つけた数 1 / 2"
    assert actual == (expected, hidden, expected), actual
    assert page.locator("#huntTally").count() == 1 and page.locator("#mapHuntTally").count() == 1
    assert page.locator("#gridBox .traces path.future.found").count() == 1 and page.locator("#gridBox .cell.hunted").count() == 2
    assert not errors, errors
    page.close()


def review_hunt_history(browser):
    """R02. Each replay keeps its own marks, including the coordinates, across Back and Forward."""
    page, errors = key_page(browser)
    review_read_finale(page)
    page.select_option("#jump", "17")

    def marks():
        return (page.inner_text("#proof .huntTally"), page.locator("#gridBox .cell.hunted").evaluate_all("es=>es.map(e=>e.dataset.index)"),
                page.locator("#gridBox .traces path.future.found").evaluate_all("es=>es.map(e=>e.getAttribute('d'))"))

    first = marks()
    assert first[0].endswith("0 / 1") and not any(first[1:]), first
    review_read_practice(page)
    for index in (22, 169):
        page.click(f'.cell[data-index="{index}"]')
    second = marks()
    assert second[0].endswith("2 / 2") and len(second[1]) == 4 and len(second[2]) == 2, second
    for button, at, expected in (("#pageBack", "17", first), ("#pageForward", "18", second)):
        for _ in range(8):
            page.click(button)
            if page.is_visible("#proof .huntTally") and page.input_value("#jump") == at:
                break
        assert marks() == expected, (button, marks(), expected)
    page.click('.cell[data-index="22"]')
    assert page.text_content("#announce").startswith("この組は、もう見つけました。") and marks() == second
    assert not errors, errors
    page.close()


def review_summary_status(browser):
    """R03. Old full-text announcements must not survive a change of reading mode or language."""
    page, errors = key_page(browser)
    for lang, source in (("ja", "settings"), ("en", "archive"), ("ja", "lang")):
        review_read_finale(page, lang)
        page.select_option("#jump", "306")
        before = page.text_content("#announce")
        assert "LIFE IS" in before, before
        if source == "lang":
            page.click("#lang")
            assert page.text_content("#announce") != before, before
            continue
        if source == "settings":
            page.click("#settings")
            page.click("#optionBrief")
        else:
            page.click("#archive")
            page.click('#boxBody [data-archive="6"]')
            page.click('#boxBody [data-tab="1"]')
            page.click('#boxBody [data-brief="on"]')
        page.keyboard.press("Escape")
        key_closed(page)
        assert key_saved(page)["brief"] is True
        assert page.evaluate("document.activeElement.id") == source
        for sel in ("#beat", "#proof", '#jump option[value="306"]', "#announce", "#boxStatus"):
            assert "LIFE IS" not in page.text_content(sel), (lang, source, sel, page.text_content(sel))
    key_scene(page, "hardens", 2)
    page.click("#caseSeal")
    assert "調査済" in page.text_content("#announce")
    page.click("#topSettings")
    page.click("#reset")
    page.click("#eraseRecord")
    key_closed(page)
    assert "調査済" not in page.text_content("#announce")
    assert not errors, errors
    page.close()

def post_limits_round4(browser):
    """R04: press the outward button before the slider's keyboard selection settles."""
    page, errors = key_page(browser, clock=True)
    try:
        key_store(page, {**PRACTICE_READY, "lang": "en", "done": [{"id": 4, "date": "2026-12-20"}]})
        page.click("#quiet")
        page.wait_for_selector("#graph .bar")
        page.clock.pause_at(page.evaluate("Date.now()") + 50)
        for sel in ('[data-p="14"]', "#commit", "#skip", "#after [data-post]"):
            page.click(sel)
        for key, edge, out, inward in (("Home", 1, "#postLess", "#postMore"), ("End", 30, "#postMore", "#postLess")):
            page.click('[data-step="8"]')
            page.focus("#postDial")
            page.keyboard.press(key)
            locked = page.is_disabled(out)
            # Raw pointer press even if the button is disabled.
            box = page.locator(out).bounding_box()
            page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            page.clock.run_for(700)
            for gap in (edge, 2 if edge == 1 else 29):
                if gap != edge:
                    page.click(inward)
                label = page.text_content("#postCount")
                trail = page.text_content("#trailRule")
                choices = page.locator("#postChoices small").all_text_contents()
                picked = page.get_attribute('[data-step][aria-pressed=true]', 'data-step')
                assert picked == page.input_value("#postDial") == str(gap), (label, picked, trail, choices)
                assert label.startswith(f"Gap {gap} · ") and label in choices and trail.startswith(f"Gap {gap}."), (label, trail, choices)
                assert page.get_attribute("#postDial", "aria-valuetext") == label.replace(" · ", ", ")
                assert locked and page.is_disabled(out) == (gap == edge) and page.is_enabled(inward)
        assert not errors, errors
    finally:
        page.close()


def key_fill_round4(page, stage=2, lang="ja"):
    """Reach the existing automatic fill scene in Practice 2 or 3."""
    ramp_open(page, stage, {**PRACTICE_READY, "lang": lang})
    page.click("#teach")
    if stage == 1:
        page.click('[data-guess="E"]')
    page.click("#keyGo")
    ramp_dial(page, 13 if stage == 1 else 4)
    page.click("#keyPlace")
    page.click("#keyGo")
    if stage == 2:
        page.click('[data-th="no"]')
        page.click("#keyTry")
        page.click("#keyGo")


def key_translation_round4(browser):
    """R05: user-opened and user-closed translations on the key desk survive redraws."""
    for stage, lang in ((1, "ja"), (2, "en")):
        page, errors = key_page(browser)
        try:
            key_fill_round4(page, stage, lang)
            page.click("#keyGo")
            opened = lambda: page.locator("#lesson .translation").evaluate("el => el.open")
            assert opened() == (lang == "ja")
            page.click("#lesson .translation summary")
            expected = lang != "ja"
            assert opened() == expected
            page.click("#pageBack")
            page.click("#pageForward")
            assert opened() == expected, (stage, lang, "history")
            page.click("#topSettings")
            page.click("#creature")
            page.keyboard.press("Escape")
            key_closed(page)
            assert opened() == expected, (stage, lang, "guide")
            for _ in range(2):
                page.click("#lang")
                assert opened() == expected, (stage, lang, "language")
            assert not errors, errors
        finally:
            page.close()


def key_notice_round4(browser):
    """R06: language and guide switches do not lose or repeat a fill notice. No speech behind a dialog."""
    for stage in (1, 2):
        page, errors = key_page(browser, motion="no-preference", clock=True)
        try:
            key_fill_round4(page, stage)
            page.evaluate("window.heard.length = 0")
            page.click("#lang")
            notices = lambda: page.evaluate("window.heard.filter(m=>['残りの記号に英字が入りました。','The rest of the symbols now have letters.'].includes(m))")
            if stage == 2:
                page.click("#topSettings")
                page.click("#creature")
                page.clock.run_for(7000)
                assert not notices(), notices()
                page.keyboard.press("Escape")
                key_closed(page)
            page.clock.run_for(7000)
            page.click("#lang")
            page.clock.run_for(7000)
            assert notices() == ["The rest of the symbols now have letters."], (stage, page.evaluate("window.heard"))
            assert not errors, errors
        finally:
            page.close()


def motion_reenable_round4(browser):
    """R07: turning motion back on must not hide completed letters, replay the arrival or keep the flash."""
    for scene in ("fill", "arrival", "dawn"):
        page, errors = key_page(browser, motion="no-preference", clock=True)
        try:
            if scene == "fill":
                key_fill_round4(page)
                assert page.locator(".found.inked").count()
                # JS's mock clock does not drive the CSS timeline.
                page.evaluate("document.getAnimations().filter(a=>['keyInk','keyWord'].includes(a.animationName)).forEach(a=>a.finish())")
                page.clock.run_for(7000)
                page.click("#motion")
                page.click("#motion")
                assert not page.evaluate("document.getAnimations().some(a=>['keyInk','keyWord'].includes(a.animationName))")
                assert not page.evaluate("[...document.querySelectorAll('#gridBox .found')].some(n=>n.classList.contains('inked') || n.style.animationDelay)")
            else:
                key_dawn(page, {**FINALE_READY}, pause=True)
                assert page.locator(".firstLight").count() == 1
                if scene == "arrival":
                    page.clock.run_for(4300)
                    page.add_style_tag(content=".keyShelf .arriving {animation-play-state:paused!important}")
                    page.click("#finaleKey")
                    assert page.locator(".keyShelf .arriving").count() == 1
                    for media in ("reduce", "no-preference"):
                        page.emulate_media(reduced_motion=media)
                        key_until(page, "c=>document.body.classList.contains('calm')===c", media == "reduce")
                        assert not page.locator(".keyShelf .arriving").count(), media
                    assert page.locator(".keyShelf .newTag").count() == 1 and key_saved(page)["filedKeys"] == 2
                else:
                    for _ in range(2):
                        page.click("#motion")
                        assert not page.locator(".firstLight").count() and page.locator("body.dawn").count() == 1
            assert not errors, errors
        finally:
            page.close()

def review_navigation_round4(browser):
    """The archive's Forward entry, the cover's record, and live guide settings on the record and extra letters."""
    for name in ("R08", "R09", "R12a", "R12b"):
        for lang in ("ja", "en"):
            page, errors = key_page(browser, width=390, height=844, touch=True)
            try:
                key_store(page, {**FINALE_READY, "lang": lang, "filedKeys": 3, "resumeCase": True,
                                 "caseView": {"at": "map", "parts": 0},
                                 "done": [{"id": n, "date": "2026-12-20"} for n in (4, 1, 2, 5, 6)]})
                if name == "R08":
                    page.click("#quiet")
                    page.click("#archive")
                    page.click('#boxBody [data-archive="6"]')
                    page.click('#boxBody [data-tab="1"]')
                    page.go_back()
                    key_closed(page)
                    page.go_forward()
                    page.wait_for_selector("#box[open]")
                    assert page.is_visible('#boxBody [data-tab="1"][aria-pressed="true"]'), "Forward lost the tab"
                    assert not page.locator("#boxBody .newTag, #boxBody .shelfNote").count()
                    page.go_back()
                    key_closed(page)
                    page.click("#archive")
                    page.wait_for_selector("#boxBody .shelfList")
                    assert not page.locator("#boxBody .keyBook").count()
                    page.go_back()
                    key_closed(page)
                    page.go_forward()
                    page.wait_for_selector("#box[open] .shelfList")
                    page.click('#boxBody [data-archive="7"]')
                    page.go_back()
                    key_closed(page)
                    # A stale entry: the archive now reports that nothing is filed.
                    page.evaluate("CaseArchive.connect({filed:()=>false})")
                    page.go_forward()
                    page.wait_for_selector("#box[open] .shelfList")
                    assert not page.locator("#boxBody .keyBook, #boxBody .keyShelf").count()
                else:
                    page.click("#topSettings")
                    page.click("#review")
                    page.wait_for_selector("#recapTitle")
                    if name == "R09":
                        if lang == "en":
                            page.click("#watchEnding")
                            page.click("#endRecord")
                        assert key_saved(page)["resumeCase"], "record replaced the resume point"
                        assert page.inner_text("#toTable") == ("表紙に戻る" if lang == "ja" else "Back to the cover")
                        page.click("#toTable")
                        page.wait_for_selector("#quiet")
                        assert page.evaluate("document.activeElement.id") in ("quiet", "light")
                        page.reload()
                        page.click("#quiet")
                        page.wait_for_selector("#signHunt summary")
                        assert key_saved(page)["resumeCase"] and key_saved(page)["caseView"]["at"] == "map"
                    else:
                        post = name == "R12b"
                        if post:
                            page.click("#watchEnding")
                            page.click("#endOthers")
                            page.click("#postHelp")
                        control = "#postHelp" if post else "#savePNG"
                        icon = "#postHelp img" if post else "#memory .mailYears .timeVoice.withFamiliar"
                        assert page.locator(icon).count() == 1, "initial guide missing"
                        handle = page.query_selector(control)
                        for visible in (False, True):
                            page.click("#topSettings" if page.is_visible("#topSettings") else "#settings")
                            page.click("#creature")
                            page.click("#close")
                            key_closed(page)
                            assert handle.evaluate("e => e.isConnected"), "a control was replaced"
                            assert page.locator(icon).count() == int(visible), (name, "icon", visible)
                            if post:
                                assert page.is_visible("#postHint") and page.get_attribute(control, "aria-expanded") == "true"
                            else:
                                text = page.inner_text("#memory .mailYears .timeVoice")
                                assert (("12歳" if lang == "ja" else "being 12") in text) == visible, text
                        if post:
                            page.click("#topSettings" if page.is_visible("#topSettings") else "#settings")
                            page.click("#creature")
                            page.click("#close")
                            key_closed(page)
                            page.click('#post [data-note="1"]')
                            assert page.is_visible("#postHelp") and not page.locator(icon).count()
                            page.click("#leavePost")
                            page.wait_for_selector("#recapTitle")
                            assert key_saved(page)["resumeCase"] and not page.locator("#memory .timeVoice.withFamiliar").count()
                assert not errors, errors
            finally:
                page.close()
    print("PASS: archive Forward, cover record return and resume, guide changes on the record and extra letters")

def review_storage(browser, cases=("R10-main", "R10-shelf", "R10-both", "R11-done", "R11-json", "R13")):
    """Failures are per store. A later save must not resurrect a different erase generation."""
    main = "hlo.solverstable.preview.1"
    shelf = "hlo.solverstable.shelf"
    state = {**PRACTICE_READY, "caseProgress": 8, "stamps": 13, "filedKeys": 3, "memoRead": [1, 2],
             "keyHints": {"2": {"th": 1}}, "done": [{"id": i, "date": "2026-12-19"} for i in (4, 1, 2, 5, 6)]}

    def erase(page):
        page.click("#topSettings")
        page.click("#reset")
        page.click("#eraseRecord")  # Playwright waits for the confirmation guard.
        key_closed(page)

    for case in cases:
        ctx = browser.new_context(locale="ja-JP", reduced_motion="reduce")
        errors = []
        try:
            p = ctx.new_page()
            p.set_default_timeout(5000)
            p.on("pageerror", lambda exc: errors.append(str(exc)))
            if case.startswith("R10"):
                deny_main, deny_shelf = case != "R10-shelf", case != "R10-main"
                key_store(p, {**state, "lang": "en" if case == "R10-both" else "ja"})
                p.evaluate("k => sessionStorage.setItem(k,'7:0')", shelf)
                p.reload()
                p.evaluate("""([m,s,local,tab]) => {
                    const proto = Storage.prototype, set = proto.setItem, remove = proto.removeItem;
                    window.allowErase = () => { proto.setItem = set; proto.removeItem = remove; };
                    proto.setItem = function(k,v) {
                        if (local && k===m) throw new DOMException('denied','QuotaExceededError');
                        return set.call(this,k,v);
                    };
                    proto.removeItem = function(k) {
                        if (tab && k===s) throw new DOMException('denied','SecurityError');
                        return remove.call(this,k);
                    };
                }""", [main, shelf, deny_main, deny_shelf])
                erase(p)
                note = p.inner_text("#notice")
                assert bool(key_saved(p)["done"]) == deny_main
                assert bool(p.evaluate("k => sessionStorage.getItem(k)", shelf)) == deny_shelf
                if deny_main:
                    assert ("progress" if case == "R10-both" else "進み具合") in note, (case, note)
                    assert p.is_visible("#resumePlace")
                if deny_shelf:
                    assert ("archive position" if case == "R10-both" else "閲覧位置") in note, (case, note)
                p.evaluate("allowErase()")
                erase(p)
                assert not key_saved(p)["done"] and not p.is_visible("#resumePlace")
                assert p.evaluate("k => sessionStorage.getItem(k)", shelf) is None
                assert not p.inner_text("#notice")
            elif case == "R11-done":
                key_store(p, {**state, "done": [state["done"][0], None, 7, {"id": []},
                    {"id": 1, "date": "2026-02-31"}, {"id": 2, "date": ["2026-12-19"]},
                    {"id": 5}, {"id": 5, "date": "2024-02-29"}, state["done"][-1]]})
                p.click("#lang")
                value = key_saved(p)
                assert [d["id"] for d in value["done"]] == [4, 1, 2, 5, 6], value["done"]
                assert [d["date"] for d in value["done"]] == ["2026-12-19", None, None, "2024-02-29", "2026-12-19"]
                assert value["filedKeys"] == 3 and value["memoRead"] == [1, 2] and value["keyHints"]["2"]["th"] == 1
                p.reload()
                p.click("#topSettings")
                p.click("#review")
                assert "Date unknown" in p.inner_text("#memory") and "null" not in p.inner_text("#memory")
            elif case == "R11-json":
                p.goto(URL)
                p.evaluate("k => localStorage.setItem(k,'{broken')", main)
                p.reload()
                p.click("#lang")
                assert p.evaluate("k => localStorage.getItem(k)", main) == "{broken"
                assert "read" in p.inner_text("#notice")
                erase(p)
                assert key_saved(p)["done"] == [] and not p.inner_text("#notice")
            else:
                key_store(p, state)
                other = ctx.new_page()
                other.set_default_timeout(5000)
                other.on("pageerror", lambda exc: errors.append(str(exc)))
                other.goto(URL)
                erase(p)
                other.click("#lang")
                assert not key_saved(p)["done"] and not key_saved(p)["filedKeys"]
                assert "Reload" in other.inner_text("#notice")
                other.click("#lang")
                assert "別のタブで記録が消されました。読み込み直してください" in other.inner_text("#notice")
                p.click("#lang")
                assert key_saved(p)["lang"] == "en"
                other.reload()
                assert not other.is_visible("#resumePlace")
                other.click("#lang")
                assert key_saved(p)["lang"] == "ja"  # both tabs can save in the same generation
                p.click("#quiet")
                p.click("#begin")
                p.wait_for_function("k=>JSON.parse(localStorage.getItem(k)).intro", arg=main)
                erase(p)
                assert key_saved(p)["generation"]
                other.click("#lang")
                assert not key_saved(p)["intro"]
                other.close()
                p.reload()
                assert not key_saved(p)["done"] and not p.is_visible("#resumePlace")
            assert not errors, errors
        finally:
            ctx.close()
        print("PASS: review", case)


def desk_gestures(browser):
    """A01–A03: observe the player's actions and the painted companion, without calling its controller."""
    active = ".df-actor[data-gesture]"
    memo = "#senderMemo .memoGuide.withGuide"

    def fresh():
        page, errors = key_page(browser, width=1280, height=1100, motion="no-preference", clock=True)
        page.add_init_script("""(() => {
            window.dfSeen = [];
            new MutationObserver(records => {
                for (const r of records) {
                    if (r.target.dataset.gesture && r.oldValue === null)
                        window.dfSeen.push(r.target.dataset.gesture);
                }
            }).observe(document, {subtree:true, attributes:true, attributeFilter:['data-gesture'], attributeOldValue:true});
        })()""")
        page.goto(URL)
        from datetime import datetime, timezone
        page.clock.pause_at(datetime.fromtimestamp((page.evaluate("Date.now()")+250)/1000, timezone.utc))
        return page, errors

    def expect(page, name=None):
        actors = page.locator(active)
        seen = page.evaluate("window.dfSeen")
        if name is None:
            assert not actors.count(), seen
            return
        assert actors.count() == 1 and actors.is_visible(), (name, seen)
        assert actors.get_attribute("data-gesture") == name and actors.get_attribute("aria-hidden") == "true", seen
        container = ".welcomeMap" if name == "greet" else memo
        assert actors.evaluate("(a,s)=>!!a.closest(s)", container)
        # Verify the gesture CSS, too. Playwright's clock advances JS timers but does not drive CSS frames.
        animation = {"greet": "df-bow", "read": "df-float", "stretch": "df-drowse"}[name]
        assert actors.evaluate("""(a,n)=>[...a.querySelectorAll('[data-df-body]')]
            .some(g=>getComputedStyle(g).animationName.includes(n))""", animation), (name, seen)

    def begin(page):
        page.click("#quiet")
        page.click("#begin")
        page.clock.fast_forward(1100)
        key_closed(page)
        assert page.is_visible(memo)
        page.locator(memo).scroll_into_view_if_needed()
        page.clock.run_for(100)
        page.keyboard.press("Shift")  # Start a known interval of inactivity after initial layout.
        page.evaluate("window.dfSeen.length=0; window.heard.length=0")

    # A01: first visit, back to the title, same choice again, then a genuine reload with saved progress.
    page, errors = fresh()
    try:
        page.click("#quiet")
        page.clock.run_for(60)
        expect(page, "greet")
        assert page.is_enabled("#begin")
        page.clock.fast_forward(850)
        expect(page)
        page.click("#close")
        key_closed(page)
        page.click("#quiet")
        page.clock.fast_forward(1000)
        expect(page)
        assert page.evaluate("window.dfSeen") == ["greet"]
        page.click("#begin")
        page.clock.fast_forward(1100)
        assert page.is_visible(memo) and key_saved(page)["intro"]
        page.reload()
        page.click("#quiet")
        page.clock.fast_forward(1100)
        assert page.is_visible(memo) and page.is_hidden("#box") and not page.locator("#begin").count()
        assert "greet" not in page.evaluate("window.dfSeen")
        assert not errors, errors
    finally:
        page.close()

    # A02: one short float, even if the pointer passes over the page. After 20 visible minutes, input
    # starts a fresh 20-second wait. No notice, prompt or extra companion during either gesture.
    page, errors = fresh()
    try:
        start = page.evaluate("Date.now()")
        begin(page)
        text = page.inner_text(memo)
        page.clock.fast_forward(11000)
        page.mouse.move(8, 8)
        expect(page)
        page.clock.fast_forward(1050)
        expect(page, "read")
        page.clock.fast_forward(1650)
        expect(page)
        page.keyboard.press("Shift")
        page.clock.fast_forward(15000)
        expect(page)
        page.clock.fast_forward(1206000 - (page.evaluate("Date.now()") - start))
        page.keyboard.press("Shift")
        page.clock.fast_forward(19900)
        expect(page)
        page.clock.fast_forward(150)
        expect(page, "stretch")
        page.clock.fast_forward(1450)
        expect(page)
        page.clock.fast_forward(60000)
        assert page.evaluate("window.dfSeen") == ["read", "stretch"]
        assert page.inner_text(memo) == text and not page.evaluate("window.heard")
        assert not errors, errors
    finally:
        page.close()

    # A03: independent first reads; settings are reached through the same buttons as in play.
    for change in ("guide", "motion", "os", "input"):
        page, errors = fresh()
        try:
            begin(page)
            page.clock.fast_forward(12100)
            expect(page, "read")
            if change == "guide":
                page.click("#topSettings")
                expect(page)
                page.click("#creature")
                page.click("#close")
                key_closed(page)
                assert not page.locator(memo).count()
                assert page.is_visible("#senderMemo .memoGuide .speech") and page.is_enabled("#teach")
                page.click("#topSettings")
                page.click("#creature")
                page.click("#close")
                key_closed(page)
            elif change == "motion":
                page.click("#motion")
                expect(page)
                assert page.locator("body.calm").count()
                page.click("#motion")
            elif change == "os":
                for media in ("reduce", "no-preference"):
                    page.emulate_media(reduced_motion=media)
                    key_until(page, "c=>document.body.classList.contains('calm')===c", media == "reduce")
                    expect(page)
            else:
                page.keyboard.press("Shift")
            expect(page)
            assert page.is_visible(memo) and not page.locator("body.calm").count()
            page.clock.fast_forward(15000)
            expect(page)
            assert page.evaluate("window.dfSeen") == ["read"], (change, page.evaluate("window.dfSeen"))
            assert not errors, errors
        finally:
            page.close()


def desk_chapters(browser):
    """C01/C02. Fixed Practice 1 and 2 routes from ramp_route. Pause the page clock, not CSS layout
    or pointer dispatch. Track the chapter's own Web Animations, not unrelated lamp or paper effects."""
    from datetime import datetime, timezone

    watch = """() => {
      const native = Element.prototype.animate;
      window.endEffects = [];
      Element.prototype.animate = function(...args) {
        const animation = native.apply(this,args);
        const part = this.dataset?.chapterEnd || this.dataset?.art;
        if (['memo','pencil','gloss','edge'].includes(part)) endEffects.push([part,animation]);
        return animation;
      };
      window.endLog = () => endEffects.map(([part,a]) => [part,a.playState]);
      window.endTime = () => Math.round(performance.now());
    }"""

    def ready(stage, audible=False):
        page, errors = key_page(browser, 1440, 1370, motion="no-preference", clock=True)
        try:
            key_store(page, {**PRACTICE_READY, "stage": stage, "memoRead": [1] if stage == 1 else []})
            page.clock.pause_at(datetime.fromtimestamp(page.evaluate("Date.now()") / 1000 + .2, tz=timezone.utc))
            page.click("#light" if audible else "#quiet")
            page.clock.run_for(1000)
            if stage == 4:
                for sel in ('[data-p="14"]', '[data-p="9"]', '[data-choice="14"]'):
                    page.click(sel)
                finish, forward = "#skip", "#nextLetter"
            else:
                page.click('[data-guess="E"]')
                page.click("#keyGo")
                ramp_dial(page, 13)
                page.click("#keyPlace")
                finish = forward = "#keyGo"
            page.clock.run_for(500)
            page.evaluate(watch)
            page.click(finish)
            start = page.evaluate("endTime()")
            assert page.is_visible(forward) and page.is_enabled(forward), (stage, forward)
            assert [row["id"] for row in key_saved(page)["done"]] == [stage]
            assert page.evaluate("sounds.filter(s => s === 'solve').length") == 1
            if stage == 4:
                # A real, visible animation is required before the interruption checks below.
                assert {"memo", "pencil"} <= {kind for kind, _ in page.evaluate("endLog()")}, page.evaluate("endLog()")
            else:
                assert page.inner_text("#teachTitle") == "残りを机が埋める"
            return page, errors, forward, start
        except Exception:
            page.close()
            raise

    def settled(page, at):
        log = page.evaluate("endLog()")
        assert all(status == "idle" for _, status in log), (at, log)
        assert not page.locator('[data-chapter-end="gloss"], [data-gesture="practice"]').count(), at
        assert page.evaluate("sounds.filter(s => s === 'solve').length") == 1, at

    for stage, target in ((4, 1), (1, 2)):
        for delay in (0, 700, 1400):
            page, errors, button, start = ready(stage)
            at = (stage, delay)
            try:
                if delay:
                    page.clock.run_for(delay)
                assert page.evaluate("endTime()") - start == delay, at
                old = page.text_content("#announce")
                if stage == 1:
                    # The first press after solve leads from fill to done, still within Practice 2.
                    # A second click in the same double click or a held Enter must not open Practice 3.
                    if delay == 700:
                        page.focus(button)
                        page.keyboard.down("Enter")
                        page.focus(button)
                        page.keyboard.down("Enter")
                        page.keyboard.up("Enter")
                    else:
                        page.click(button)
                        if delay == 0:
                            page.locator(button).dispatch_event("click", {"detail": 2})
                    assert page.inner_text("#teachTitle") == "手紙が読めました" and key_saved(page)["stage"] == 1, at
                    assert page.is_enabled(button) and page.is_visible(button), at
                    # At 0 use a new key press: a deliberate new input, distinct from the double click.
                    if delay:
                        page.clock.run_for(delay)
                    old = page.text_content("#announce") or old
                if delay == 0 and stage == 1:
                    page.locator(button).press("Enter")
                else:
                    page.click(button)
                for wait in (0, 1600):
                    if wait:
                        page.clock.run_for(wait)
                    assert key_saved(page)["stage"] == target, (at, wait)
                    assert page.locator('#letters [aria-current="step"]').get_attribute("data-doc") == str(target), at
                    assert page.evaluate("document.activeElement.id") == "paperTitle" and page.is_visible("#senderMemo"), at
                    assert not old or old != page.text_content("#announce"), (at, "previous notice still present")
                    settled(page, at)
                assert not errors, errors
            finally:
                page.close()

    for action in ("back", "rotate", "mute", "tab"):
        page, errors, button, _ = ready(4, audible=action == "mute")
        try:
            page.clock.run_for(700)
            if action == "back":
                page.click("#pageBack")
                assert page.is_visible("#graph") and page.is_hidden(button)
            elif action == "rotate":
                page.set_viewport_size({"width": 900, "height": 1440})
                page.evaluate("window.dispatchEvent(new Event('orientationchange'))")
            elif action == "mute":
                assert page.get_attribute("#sound", "aria-pressed") == "true"
                page.click("#sound")
                assert page.get_attribute("#sound", "aria-pressed") == "false"
            else:
                # Like the existing visibility test: headless tabs may both report visible.
                page.evaluate("""() => {
                  for (const hidden of [true,false]) {
                    Object.defineProperty(document,'hidden',{configurable:true,value:hidden});
                    document.dispatchEvent(new Event('visibilitychange'));
                  }
                  delete document.hidden;
                }""")
            focus = page.evaluate("document.activeElement.id")
            settled(page, action)
            page.clock.run_for(1700)
            settled(page, action)
            assert not any(part == "gloss" for part, _ in page.evaluate("endLog()")), action
            assert page.evaluate("document.activeElement.id") == focus, action
            if action == "back":
                page.click("#pageForward")
            assert page.is_visible(button) and page.is_enabled(button), action
            state = key_saved(page)
            assert state["stage"] == 4 and [d["id"] for d in state["done"]] == [4], action
            assert not errors, errors
        finally:
            page.close()
    print("PASS: desk C01 C02, two practice routes at 0/700/1400 ms, double click, held Enter, Back, rotation, mute, simulated tab change")


def audio_recovery(pw, url=URL):
    """Exercise the real context when present. Windows WebKit lacks Web Audio."""
    for engine, width in (("chromium", 390), ("webkit", 375)):
        browser = getattr(pw, engine).launch()
        try:
            page = browser.new_page(viewport={"width": width, "height": 812}, is_mobile=True,
                                    has_touch=True, locale="ja-JP", reduced_motion="reduce")
            page.set_default_timeout(6500)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.add_init_script("""(() => {
                const Native = window.AudioContext || window.webkitAudioContext;
                const a = window.probe = {native: !!Native, attempts: 0, starts: [], policy: 'allow'};
                // Only the missing API is simulated. All page and input events run in the browser.
                class TestContext extends EventTarget {
                    get state() {return this.status || 'running'}
                    get currentTime() {return performance.now()/1000}
                    async suspend() {this.status = 'suspended'; this.dispatchEvent(new Event('statechange'))}
                    async resume() {this.status = 'running'; this.dispatchEvent(new Event('statechange'))}
                    createDynamicsCompressor() {
                        return {connect(){}, threshold:{}, knee:{}, ratio:{}, attack:{}, release:{}};
                    }
                    createGain() {return {connect(){}, disconnect(){},
                        gain:{setValueAtTime(){}, linearRampToValueAtTime(){}}}}
                    createBuffer(ch, n, rate) {return {duration:n/rate, getChannelData:()=>new Float32Array(n)}}
                    createBufferSource() {return {start(){}, stop(){}, connect(){}, disconnect(){}, playbackRate:{}}}
                }
                window.AudioContext = new Proxy(Native || TestContext, {construct(Base, args) {
                    const ctx = a.ctx = new Base(...args);
                    const resume = ctx.resume.bind(ctx), source = ctx.createBufferSource.bind(ctx);
                    ctx.resume = () => {
                        a.attempts++;
                        if (a.policy === 'reject') return Promise.reject(new Error('needs input'));
                        if (a.policy === 'hold') return new Promise((_, reject) => {a.rejectLater = reject});
                        if (a.policy === 'throw') throw new Error('interrupted');
                        delete ctx.state;
                        return resume();
                    };
                    ctx.createBufferSource = () => {
                        const node = source(), start = node.start.bind(node);
                        node.start = (...args) => {a.starts.push(ctx.state); return start(...args)};
                        return node;
                    };
                    if (Native) {
                        const compressor = ctx.createDynamicsCompressor.bind(ctx);
                        a.meter = ctx.createAnalyser();
                        ctx.createDynamicsCompressor = () => {
                            const out = compressor(); out.connect(a.meter); return out;
                        };
                    }
                    return ctx;
                }});
                a.visible = visible => {
                    Object.defineProperty(document, 'hidden', {configurable:true, value:!visible});
                    Object.defineProperty(document, 'visibilityState', {configurable:true, value:visible?'visible':'hidden'});
                    document.dispatchEvent(new Event('visibilitychange'));
                };
            })()""")
            page.goto(url)
            page.tap("#light")
            page.tap("#begin")
            page.wait_for_selector("#teachTitle")
            native = page.evaluate("probe.native")
            assert native or engine == "webkit"
            # Poll with evaluate so the page's script-src policy stays in force.
            def wait_audio(predicate="() => probe.ctx.state === 'running'"):
                for _ in range(120):
                    if page.evaluate(predicate):
                        return
                    page.wait_for_timeout(25)
                raise AssertionError(page.evaluate("[probe.ctx.state, probe.attempts, probe.starts]"))

            wait_audio()

            def check_switch(on):
                assert page.get_attribute("#sound", "aria-pressed") == str(on).lower()
                assert page.inner_text("#sound .onOff") == ("ON" if on else "OFF")
                assert page.evaluate("Foley.enabled") is on
                assert key_saved(page)["silent"] is not on

            check_switch(True)
            page.evaluate("""async () => {
                const a = probe;
                a.visible(false);
                await a.ctx.suspend();
                a.attempts = 0; a.starts = []; a.policy = 'reject';
                a.visible(true);
            }""")
            attempts = page.evaluate("probe.attempts")
            page.evaluate("""() => new Promise(resolve => setTimeout(() => {
                Foley.play('pen'); Foley.play('tick'); resolve();
            }, 30))""")
            check_switch(True)
            assert page.evaluate("probe.attempts") > attempts
            assert page.evaluate("probe.ctx.state === 'suspended' && !probe.starts.length")
            page.evaluate("probe.policy = 'allow'")
            page.tap("#teachTitle")
            wait_audio()
            page.wait_for_timeout(120)
            assert page.evaluate("probe.starts") == []
            page.evaluate("Foley.play('light')")
            assert page.evaluate("probe.starts") == ["running"]
            if native:
                wait_audio("""() => {
                    const samples = new Float32Array(probe.meter.fftSize);
                    probe.meter.getFloatTimeDomainData(samples);
                    return samples.some(x => Math.abs(x) > .0001);
                }""")
            # Model iOS interruption, including an unresolved resume from the foreground event.
            page.evaluate("""async () => {
                await probe.ctx.suspend();
                Object.defineProperty(probe.ctx,'state',{configurable:true,value:'interrupted'});
                probe.starts = []; probe.policy = 'throw'; Foley.play('tick');
                probe.policy = 'hold'; probe.visible(true);
            }""")
            assert page.evaluate("!!probe.rejectLater && !probe.starts.length")
            page.evaluate("probe.policy = 'allow'")
            page.keyboard.press("Shift")
            wait_audio()
            page.evaluate("probe.rejectLater(new Error('late rejection'))")
            check_switch(True)
            page.evaluate("Foley.play('tick')")
            assert page.evaluate("probe.starts") == ["running"]

            page.evaluate("""async () => {
                await probe.ctx.suspend(); probe.policy = 'allow';
                probe.visible(false); probe.visible(true);
            }""")
            wait_audio()
            # A click without a pointerdown (e.g. an accessibility action) can also resume.
            page.evaluate("() => probe.ctx.suspend()")
            page.locator("#teachTitle").evaluate("n => n.click()")
            wait_audio()
            page.tap("#sound")
            check_switch(False)
            page.evaluate("""async () => {
                await probe.ctx.suspend(); probe.attempts = 0; probe.starts = [];
                probe.visible(false); probe.visible(true); Foley.play('pen');
            }""")
            page.tap("#teachTitle")
            page.keyboard.press("Shift")
            assert page.evaluate("!probe.attempts && !probe.starts.length && probe.ctx.state === 'suspended'")
            check_switch(False)
            page.tap("#sound")
            wait_audio()
            check_switch(True)
            assert not errors, errors
            print("PASS: audio recovery, interrupted, no backlog, mute", engine,
                  "native AudioContext + signal" if native else "simulated AudioContext")
        finally:
            browser.close()


def h1_open(browser, width, height, mode, url):
    """Fresh touch context, through all five panels of Practice 1, without a saved record."""
    p = browser.new_page(viewport={"width": width, "height": height}, is_mobile=True,
                         has_touch=True, locale="ja-JP",
                         reduced_motion="reduce" if mode == "os" else "no-preference")
    p.set_default_timeout(10000)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.goto(url)
    assert key_saved(p) is None
    p.tap("#quiet")
    p.tap("#begin")
    if mode == "off":
        p.tap("#motion")
    assert ("OFF" in p.inner_text("#motion")) == (mode != "on")
    p.tap("#teach")
    for i in (0, 40, 39, 2):
        p.tap(f'.cell[data-index="{i}"]')
    p.tap("#teach")
    for i in (0, 1, 1, 2):
        p.locator("#eePad button").nth(i).tap()
    p.tap("#teach")
    p.tap('.cell[data-index="27"]')
    for _ in range(4):
        p.tap("#teach")
    p.tap('[data-p="14"]')
    p.tap('[data-p="9"]')
    p.wait_for_selector('[data-choice="14"]')
    return p, errors


def h1_same_spot(p, spot):
    """Scroll the card to the position End will occupy after layout changes."""
    x = round(spot["x"] + spot["width"]/2)
    y = round(spot["y"] + spot["height"]/2)
    p.locator('[data-choice="14"]').evaluate("""(el,y) => {
        const r = el.getBoundingClientRect();
        scrollBy({top:r.top+r.height/2-y, behavior:'instant'});
        window.hits = [];
        document.addEventListener('click', e => {
            const b = e.target.closest('button');
            window.hits.push(b?.dataset.choice || b?.id);
        }, true);
    }""", y)
    p.touchscreen.tap(x, y)
    p.touchscreen.tap(x, y)
    assert p.evaluate("hits") == ["14", "skip"], p.evaluate("hits")
    assert p.inner_text("#counter") == "0 / 91", ("second tap jumped to End", p.inner_text("#counter"))
    assert p.is_visible("#pause.awaiting") and p.is_hidden("#nextLetter")
    # A deliberate tap farther along the same button still works immediately.
    p.touchscreen.tap(x + 28, y)
    assert p.inner_text("#counter") == "91 / 91" and p.is_visible("#after .sceneReview")


def h1_touch_playback(pw, url=URL):
    for engine, w, h in (("chromium", 360, 800), ("chromium", 390, 844), ("webkit", 375, 812)):
        b = getattr(pw, engine).launch()
        try:
            modes = ("on", "os", "off", "fast") if w == 360 else ("on", "os", "off")
            for mode in modes:
                p, errors = h1_open(b, w, h, "on" if mode == "fast" else mode, url)
                if mode == "fast":
                    p.tap("#settings")
                    p.tap('[data-pace="fast"]')
                    p.tap("#close")
                    assert key_saved(p)["basePace"] == "fast"
                # Sample each change, not just the counter at chapter end. CSS hides future glyphs.
                p.evaluate("""() => {
                    const counter = document.querySelector('#counter');
                    window.h1Frames = [];
                    new MutationObserver(() => {
                        const n = parseInt(counter.textContent, 10);
                        const visible = [...document.querySelectorAll('#translated .character')].filter(c =>
                            c.getClientRects().length && getComputedStyle(c).visibility === 'visible' && c.textContent.trim());
                        const done = document.querySelector('#playback').classList.contains('complete');
                        const endUI = !!document.querySelector('#nextLetter, #after .sceneReview, #conclusion .translation');
                        h1Frames.push([n, visible.length, done, endUI]);
                    }).observe(counter, {childList:true, characterData:true, subtree:true});
                }""")
                p.tap('[data-choice="14"]')
                p.wait_for_timeout(1600)  # longer than the end-of-chapter animation
                assert p.is_visible("#pause.awaiting") and p.evaluate("h1Frames") == [[0, 0, False, False]]
                if mode in ("on", "fast"):
                    spot = p.locator("#skip").bounding_box()
                    stops = []
                    while p.is_visible("#pause") and len(stops) < 5:
                        stops.append(int(p.inner_text("#counter").split()[0]))
                        p.tap("#pause")
                        p.wait_for_selector("#pause.awaiting, #playback.complete", timeout=45000)
                    assert stops in ([0, 8, 81], [0, 1, 8, 81]), stops
                else:
                    for n in range(1, 92):
                        p.tap("#step")
                        assert p.inner_text("#counter") == f"{n} / 91", (engine, w, mode, n)
                p.wait_for_timeout(1600)
                frames = p.evaluate("h1Frames")
                assert frames == [[n, n, n == 91, n == 91] for n in range(92)], (engine, w, mode, frames)
                assert p.is_visible(".translation[open]") and p.is_visible("#nextLetter")
                assert key_saved(p)["shownScenes"]["4"] == [1, 7, 8, 81]
                assert not p.locator("#after .sceneReview").count()
                assert not errors, errors
                p.close()
                print("PASS: H1 touch 0..91, waiting, scenes, chapter end", engine, w, mode)
            p, errors = h1_open(b, w, h, "on", url)
            h1_same_spot(p, spot)
            assert not errors, errors
            print("PASS: H1 repeated tap on Continue over End, then deliberate End", engine, w)
        finally:
            b.close()


def desk_scene_review(browser):
    """Replay navigation only. End and a manual scene change must not imply seeing every scene."""
    for lang,width in (("ja",360),("en",320)):
        p,errors=key_page(browser,width,800,touch=True)
        try:
            review_read_finale(p,lang)
            p.select_option("#jump","9")
            p.click("#skip")
            p.wait_for_selector("#after .sceneReview")
            state=key_saved(p)
            assert state["shownScenes"]["6"]==[9]
            assert p.locator("#after .missed").count()==9
            p.click("#after .sceneReview summary")
            p.tap('#after [data-scene="1"]')
            assert p.input_value("#jump")=="1"
            p.click("#pageBack")
            assert p.is_visible('#after [data-scene="1"] .seen')
            assert p.locator("#after .missed").count()==8
            p.click("#nextLetter")
            root='#memory [data-review="6"]'
            p.click(root+' summary')
            p.locator(root+' [data-scene="10"]').press("Enter")
            assert p.input_value("#jump")=="10"
            assert p.is_visible("#returnToRecord")
            assert p.evaluate("document.activeElement.id")=="jump"
            p.click("#returnToRecord")
            assert p.locator(root+" .missed").count()==7
            assert p.evaluate("document.activeElement.dataset.scene")=="10"
            p.click("#pageForward")
            assert p.input_value("#jump")=="10"
            p.click("#pageBack")
            assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
            for name in ("done","stamps","stage","filedKeys","trials","latest"):
                assert state.get(name)==key_saved(p).get(name),name
            p.reload()
            p.click("#topSettings")
            p.click("#review")
            p.click(root+' summary')
            assert p.locator(root+" .missed").count()==7
            assert p.locator(root+" .seen").count()==3
            assert not errors,errors
        finally:
            p.close()
        p,errors=key_page(browser,width,780,touch=True)
        try:
            complete={**FINALE_READY,"lang":lang,"brief":True,"taught":True,"stamps":15,
                      "hits":{},"shownScenes":{"5":[-2,999],"6":[1,9]},
                      "done":[{"id":i,"date":"2026-12-20"} for i in (4,1,2,5,6)]}
            key_store(p,complete)
            p.click("#topSettings")
            p.click("#review")
            assert ("英単語のヒントは記録しません" if lang=="ja" else "Word clues aren’t recorded") in p.inner_text("#memory")
            assert ("番号付きヒント　なし" if lang=="ja" else "Numbered hints: none") in p.inner_text("#memory")
            assert not p.locator('#memory [data-review="1"], #memory [data-review="2"]').count()
            for chapter,point in ((4,81),(5,18)):
                section=f'#memory [data-review="{chapter}"]'
                p.click(section+" summary")
                assert not p.locator(section+" .missed").count()
                assert not p.locator(section+" .seen").count()
                p.click(section+f' [data-scene="{point}"]')
                assert p.input_value("#jump")==str(point)
                assert p.is_visible("#returnToRecord")
                p.click("#returnToRecord")
                assert key_saved(p)["stamps"]==15 and key_saved(p)["stage"]==complete["stage"]
            p.click(root+" summary")
            assert "LIFE IS" not in p.inner_text(root)
            p.click("#lang")
            assert p.is_visible(root+' [data-scene="306"]')
            assert "LIFE IS" not in p.inner_text(root)
            assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
            p.click('#memory [data-retry="4"]')
            p.click("#wordHint")
            assert p.is_visible("#wordNote")
            p.click("#pageBack")
            assert ("Numbered hints: none" if lang=="ja" else "番号付きヒント　なし") in p.locator("#memory .cardRecord").first.inner_text()
            assert key_saved(p)["shownScenes"]=={"6":[1,9]}
            p.click("#titleHome")
            p.click("#topSettings")
            p.click("#reset")
            p.wait_for_timeout(800)
            p.click("#eraseRecord")
            assert key_saved(p)["shownScenes"]=={}
            assert not errors,errors
        finally:
            p.close()
    print("PASS: playback scenes skipped, reviewed, restored and unknown in both languages", browser.browser_type.name)


def desk_chart_position(browser):
    """Use three adjacent hit areas at one physical height in both ordinary and review layouts."""
    for width,height,lang in [(360,800,"ja"),(1280,800,"ja"),(320,700,"en")]:
        for review in (False,True):
            p,errors=key_page(browser,width,height,touch=width<720,motion="no-preference")
            try:
                state={**FINALE_READY,"lang":lang,"calm":False,"hits":{}}
                if review:
                    state["done"]=[{"id":i,"date":"2026-12-20"} for i in (4,1,2,5,6)]
                key_store(p,state)
                if review:
                    p.click("#topSettings")
                    p.click("#review")
                    p.click('[data-again-graph="6"]')
                else:
                    p.click("#quiet")
                chart=p.locator("#graph .bars")
                chart.wait_for()
                p.wait_for_timeout(550)
                chart.evaluate("el=>el.scrollIntoView({block:'center',behavior:'instant'})")
                p.wait_for_timeout(100)
                initial=chart.bounding_box()
                y=initial["y"]+initial["height"]-8
                for index in (1,2,3):
                    rect=chart.locator(".bar").nth(index).bounding_box()
                    x=rect["x"]+rect["width"]/2
                    if width<720:
                        p.touchscreen.tap(x,y)
                    else:
                        p.mouse.click(x,y)
                    p.wait_for_timeout(170)
                    delta=chart.bounding_box()["y"]-initial["y"]
                    assert abs(delta)<2,(width,lang,review,index,delta)
                assert key_saved(p)["trials"]["6"][-3:]==[2,3,4]
                assert not errors,errors
            finally:
                p.close()
    print("PASS: chart stays under repeated taps and clicks in normal and review modes", browser.browser_type.name)


def score1_display(browser):
    """End of practice: keep the replay view, selection and stamps across normal returns."""
    p,errors=key_page(browser,320,700,touch=True,motion="no-preference")
    try:
        complete={**FINALE_READY,"lang":"en","calm":False,"stamps":15,"filedKeys":3,
                  "taught":True,"memoRead":[1,2],"done":[{"id":i,"date":"2026-12-20"} for i in (4,1,2,5,6)]}
        key_store(p,complete)
        p.click("#topSettings")
        p.click("#review")
        p.wait_for_selector("#recapTitle")
        assert p.locator("#memory [data-practice-again]").count()==2
        p.click('#memory [data-retry="4"]')
        cards=p.locator("#scraps .slip")
        p.wait_for_selector("#scraps")
        p.wait_for_timeout(480)
        marker=p.locator("#deskMarker").bounding_box()
        top=p.locator("#question").bounding_box()["y"]
        assert (marker["y"]+marker["height"] if marker else 0)-1<=top<700, (top,marker)
        cards.first.tap()
        p.click("#titleHome")
        p.click("#quiet")
        p.wait_for_selector("#scraps")
        assert p.locator("#scraps .unfolded").count()==1
        cards.last.tap()
        p.reload()
        p.click("#quiet")
        p.wait_for_selector("#scraps")
        assert p.locator("#scraps .unfolded").count()==2
        assert not p.locator('#scraps [aria-pressed="true"]').count()
        cards.first.tap()
        p.reload()
        p.click("#quiet")
        p.wait_for_selector("#scraps")
        assert cards.first.get_attribute("aria-pressed")=="true"
        p.click("#manual")
        p.reload()
        p.click("#quiet")
        p.wait_for_selector("#graph")
        assert not p.locator("#scraps").count()
        assert key_saved(p)["stamps"]==15
        assert not errors,errors
    finally:
        p.close()
    print("PASS: narrow-screen replay title, cards, explicit selection and graph resume",browser.browser_type.name)


def playtest5_revisit(browser):
    """Second pass: focus while browsing, and where to look for saved results."""
    for lang,w,h in (("ja",360,800),("en",320,660),("ja",1024,768),("ja",1440,900)):
        ja=lang=="ja"
        p,errors=key_page(browser,w,h,touch=w<1100)
        try:
            p.goto(URL)
            if not ja:
                p.click("#lang")
            for selector in ("#quiet","#begin","#teach","#zoom"):
                p.locator(selector).press("Enter")
            for key in ("ArrowRight","ArrowRight","Enter"):
                p.keyboard.press(key)
            def selected(n):
                assert p.is_visible("#lens") and p.get_attribute("#zoom","aria-expanded")=="true"
                assert p.evaluate("document.activeElement.dataset.i")==str(n), (lang,w,n)
                assert p.get_attribute('#lens button[aria-pressed="true"]','data-i')==str(n)
            selected(2)
            for n in (15,28,41):
                p.keyboard.press("ArrowDown")
                selected(n)
            p.keyboard.press("Enter")
            assert not p.is_visible("#lens") and p.evaluate("document.activeElement.id")=="teach"
            assert p.get_attribute("#zoom","aria-expanded")=="false"
            assert not errors, errors
        finally:
            p.close()
        p,errors=key_page(browser,w,h,touch=w<1100)
        try:
            key_store(p,{**FINALE_READY,"lang":lang,"stamps":13,"filedKeys":1,
                         "done":[{"id":i,"date":"2026-12-20"} for i in (4,1,2,5,6)]})
            p.click("#topSettings")
            p.click("#review")
            p.wait_for_selector("#recapTitle")
            text=p.inner_text("#memory .caseLedger .dayCaption")
            names=("解読結果","解き方") if ja else ("solution","how")
            assert all(s in text for s in names),text
            for idx in (0,1):
                p.click(f'#memory [data-day-letter="{idx}"]')
                b=p.locator("#boxBody .bookFile")
                def check_guide(control):
                    guide=p.locator("#boxBody #archiveKeyGuide")
                    assert guide.count()==1 and guide.is_visible()
                    assert all(s in guide.inner_text().lower() for s in names)
                    assert control.get_attribute("aria-describedby")=="archiveKeyGuide"
                    assert control.evaluate("""el => Boolean(document.getElementById('archiveKeyGuide')
                        .compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING)""")
                    assert p.eval_on_selector("#boxBody","e=>e.scrollWidth<=e.clientWidth+1")
                check_guide(b)
                assert ("Z408" if not idx else "Z340") in b.inner_text()
                b.click()
                for tab in (1,2):
                    t=p.locator(f'#boxBody [data-tab="{tab}"]')
                    t.click()
                    assert t.get_attribute("aria-pressed")=="true"
                p.click("#catalogTop")
                check_guide(p.locator("#boxBody .keyShelf button").first)
                p.click("#close")
            assert key_saved(p)["stamps"]==13 and key_saved(p)["filedKeys"]==3
            key_scene(p,"papers",8,lang,stamps=15,filedKeys=3)
            assert ("今回開けた封筒" if ja else "Opened this visit") in p.inner_text(".caseChrono")
            assert "Z408" in p.inner_text("#caseLead+p") and key_saved(p)["stamps"]==15
            assert not errors,errors
        finally:
            p.close()
    p,errors=key_page(browser,360,800,touch=True)
    try:
        key_dawn(p,{**FINALE_READY,"stamps":13,"filedKeys":1})
        assert "Z340" in p.inner_text("#after .afterNote") and key_saved(p)["stamps"]==13
        p.click("#nextLetter")
        p.wait_for_selector("#recapTitle")
        assert "Z340" in p.inner_text("#toTable")
        p.click("#caseSeal")
        p.wait_for_selector("#caseSeal",state="hidden")
        assert key_saved(p)["stamps"]==15
        p.click("#toTable")
        p.wait_for_selector("#finaleKey")
        assert not p.locator("#after .afterNote").count()
        assert not errors,errors
    finally:
        p.close()
    print("PASS: magnifier focus, recap, review reminder and archive links")


def playtest5_touch(browser):
    """WebKit can send input and touchend without change on a tapped native range."""
    p,errors=key_page(browser,1024,768,touch=True)
    try:
        review_read_finale(p)
        assert "1文字目でいったん止まります" in p.inner_text("#proof")
        p.select_option("#jump","249")
        slider=p.locator("#fixCol")
        slider.evaluate("n=>n.scrollIntoView({block:'center',behavior:'instant'})")
        assert "fixFirst" in p.get_attribute("#pause","class")
        # Same control state as the keyboard test, reached with a real touch event.
        box=slider.bounding_box()
        x=box["x"]+8+(box["width"]-16)*3/16
        p.touchscreen.tap(x,box["y"]+box["height"]/2)
        p.wait_for_selector("#pause.awaiting:not(.fixFirst)",timeout=3000)
        assert "「再生」を押すと続きます" in p.inner_text("#playCue")
        assert not errors,errors
    finally:
        p.close()
    print("PASS: tablet tap and playback cue",browser.browser_type.name)


def playtest5_wayfinding(browser):
    """No solving or saved personal data. Check the destinations visible in the fifth UI trial."""
    for lang, w, h in (("ja",360,800),("ja",1024,768),("en",320,680),("en",1440,900)):
        ja = lang == "ja"
        p = browser.new_page(locale="ja-JP", viewport={"width":w,"height":h}, has_touch=w<1100, reduced_motion="reduce")
        p.set_default_timeout(5000)
        errors = []
        p.on("pageerror",lambda e: errors.append(str(e)))
        p.on("console",lambda m: errors.append(m.text) if m.type=="error" else None)
        def fits(where):
            assert p.evaluate("document.documentElement.scrollWidth <= innerWidth"), (lang,w,where)
        def tap(target):
            if w<1100:
                p.tap(target)
            else:
                p.locator(target).press("Enter")
        try:
            p.goto(URL)
            if not ja:
                tap("#lang")
            tap("#quiet")
            welcome = p.inner_text(".welcomeMap")
            assert ("画面の上" if ja else "top of the screen") in welcome, welcome
            tap("#begin")
            p.wait_for_selector("#senderMemo")
            for step in range(2):
                assert ("グラフ" if ja else "graph") in p.inner_text("#bypass"), step
                fits("intro")
                if not step:
                    tap("#teach")
            if w<770:
                p.locator("#bypass").scroll_into_view_if_needed()
                tap("#letterUp")
                assert p.evaluate("document.activeElement.id") == "paperTitle"
                assert p.evaluate("""() => {
                  const bottom=document.querySelector('#deskMarker').getBoundingClientRect().bottom;
                  return document.querySelector('#deck').getBoundingClientRect().top>=bottom;
                }""")
                assert p.evaluate("""() => {const r=document.querySelector('#gridBox').getBoundingClientRect();
                   return r.top>=44 && r.bottom<=innerHeight}""")
            else:
                assert not p.is_visible("#letterUp")
            tap("#bypass")
            p.wait_for_selector("#graph .bar")
            fits("graph")
            tap("#dossiers")
            tap("#caseEnter")
            assert p.locator(".mailOrder .mail").count()==0
            assert p.locator(".mailOrder .mailSlot").all_text_contents()==[
                (str(i)+"通目" if ja else "No. "+str(i)) for i in range(1,5)]
            assert p.locator(".mailOrder strong").all_text_contents()==["Z408","Z340","Z13","Z32"]
            assert p.locator(".mailOrder time").first.evaluate("""n => {
              const s=getComputedStyle(n);return s.backgroundColor==="rgba(0, 0, 0, 0)" && s.paddingLeft==="0px";
            }""")
            fits("list")
            entry = "#readNotes" if w<770 else ".mailHint"
            assert p.is_visible(entry) and ("調査ノート" if ja else "notes") in p.inner_text(entry)
            assert p.evaluate("""s => document.querySelector(s).getBoundingClientRect().bottom <=
                document.querySelector('.mailOrder').getBoundingClientRect().top+1""",entry)
            if w<770:
                tap("#readNotes")
                assert p.evaluate("document.activeElement.id")=="caseLead"
            else:
                assert p.is_visible("#caseLead")
            tap("#caseNext")
            positions = lambda: p.locator(".clipping").evaluate_all(
                "(rows) => rows.map(el=>el.getBoundingClientRect().top+scrollY)")
            initial = positions()
            assert len(initial)==3
            for i,who in enumerate(("バレーホ","エグザミナー","クロニクル") if ja else ("Times-Herald","Examiner","Chronicle")):
                name=p.get_attribute(f'[data-paper="{i}"]',"aria-label") or ""
                assert name.startswith("開封する" if ja else "Open") and "ABC"[i] in name and who in name, name
            for i in range(3):
                tap(f'[data-paper="{i}"]')
                if i<2:
                    assert all(abs(x-y)<1 for x,y in zip(initial,positions())), (lang,w,i,initial,positions())
            tap("#caseNext")
            assert ("選び直せます" if ja else "try again") in p.inner_text("#iAsk")
            reminder=p.inner_text("#openReminder")
            assert ("操作ボタン" if ja else "controls") in reminder, reminder
            tap("#openReminder")
            assert p.evaluate("""() => {const n=document.activeElement,b=n.getBoundingClientRect();
              return n.matches('[data-ipick],#killDial,[data-pick]') && b.top>=0 && b.bottom<=innerHeight;}""")
            fits("return link")
            tap("#archive")
            tap('#boxBody [data-archive="2"]')
            press = p.inner_text("#pressOnly")
            assert ("1・2通目" if ja else "1 and 2") in press,press
            tap("#pressOnly")
            assert p.locator(".cutting").count()==3
            assert all(name in p.inner_text("#boxBody .tagNote") for name in ["Z408","Z340"])
            fits("news")
            tap("#close")
            assert not errors,errors
        finally:
            p.close()
    print("PASS: fifth trial navigation, both languages and touch/keyboard")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            playtest5_wayfinding(browser)
            playtest5_revisit(browser)
            score1_display(browser)
            desk_scene_review(browser)
            desk_chart_position(browser)
            playtest5_touch(browser)
            run(browser)
            navigation(browser)
            for fast in (False, True):
                finale_timing(browser, fast)
                practice_waits(browser, fast)
            finale_fix_autoplay(browser)
            practice(browser)
            practice_round2(browser)
            twin_guess_keys(browser)
            counting_edges(browser)
            case_first(browser)
            crib_keys(browser)
            case_narrow(browser)
            crib_motion(browser)
            finishing(browser)
            fixed_sheets(browser)
            reading_waits(browser)
            finale_round2(browser)
            finale_brief_fixes(browser)
            finale_fixes_by_hand(browser)
            case_return(browser)
            found_marks(browser)
            crib_gate(browser)
            brief_from_gate(browser)
            z13_fit_keys(browser)
            english_symbols(browser)
            english_walk(browser)
            fixes_as_they_stand(browser)
            narrow_waits(browser)
            practice_round2_fixes(browser)
            case_round2_fixes(browser)
            spoken_and_english(browser)
            practice_round3(browser)
            finale_round3(browser)
            case_round3_s1(browser)
            finish_round3(browser)
            round3_more(browser)
            fix_round3(browser)
            # Round 4: the practice ramp (H33, design 5.7) and the round's items (H1-H31).
            ink_keyed(browser)
            chapter_table(browser)
            ramp_practice2(browser)
            ramp_practice3(browser)
            ramp_p4_paths(browser)
            ramp_no_leak(browser)
            ramp_route(browser)
            ramp_save(browser)
            case_round4_s1(browser)
            replay_round4(browser)
            post_and_dials_round4(browser)
            post_leads_round4(browser)
            waits_round4(browser)
            key_window_round4(browser)
            finale_round4(browser)
            recap_round4(browser)
            windows_round4(browser)
            finishing_round4(browser)
            ending_copies(browser)
            a1_round4b(browser)
            # Round 4, second half, A2: the pair lines on the paper (arcs, two lines, the figure and the note).
            pair_lines_round4(browser)
            # Round 4, second half, T: the "…" after a part of a reading on the other letters too (A1's open issue).
            post_ellipsis_round4b(browser)
            # Round 4, second half, K (checked in KT): the keys of the solved letters in the archive (key archive design 7.1).
            key_archive_case(browser)
            key_archive_finale(browser)
            key_archive_store(browser)
            # Round 4, second half, FA: the checkers' findings on words, learning, facts and English.
            words_round4c(browser)
            # Round 4, second half, FB: the display, the controls, the focus, what is heard and the code.
            focus_status_round4c(browser)
            pair_tags_round4c(browser)
            post_middle_round4c(browser)
            # Cross-chapter regressions from the final Round 4 review (R14 keeps the existing line checks).
            review_tallies(browser)
            review_hunt_history(browser)
            review_summary_status(browser)
            post_limits_round4(browser)
            key_translation_round4(browser)
            key_notice_round4(browser)
            motion_reenable_round4(browser)
            review_navigation_round4(browser)
            review_storage(browser)
            desk_gestures(browser)
            desk_chapters(browser)
        finally:
            browser.close()
        audio_recovery(pw)
        h1_touch_playback(pw)
        other_engines(pw)
        engines_round3(pw)
        fix_round3_engines(pw)
        engines_round4(pw)
        finale_round4_engines(pw)
        case_round4_s1_engines(pw)
        finishing_round4_engines(pw)
        ramp_narrow(pw)
        ramp_engines(pw)
        ending_return(pw)
        ending_round4(pw)
        # Round 4, second half, A1: the owner's instructions of 12/21 (lessons 2, 4 and 5 of Practice 1, the "…" after a
        # part of a reading, the tallies' units), and G3 at 306 in the summary setting, put back as decided.
        a1_round4b_engines(pw)
        pair_lines_round4_engines(pw)
        key_archive_engines(pw)
        brief_306_round4(pw)
        # Round 4, second half, FB in WebKit and Firefox: the focus after the summary switch, the pairs' numbers, the
        # units kept whole at 320, and the English that ran past the side at 320.
        focus_status_round4c_engines(pw)
        pair_tags_round4c_engines(pw)
        units_round4c(pw)
        english_fit_round4c(pw)
        # Round 4, second half, the finish (F): no hover look left under the finger after a tap (WebKit), and the hover
        # looks with the mouse (Firefox).
        hover_round4_finish(pw)
