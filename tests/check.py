"""Day140 design checks. Python 3.10+, standard library, no downloads or output files.
Run python -B -X utf8 check.py from any directory. All coordinates printed are 1-based.
"""
from collections import Counter
import datetime
from csv import DictReader, QUOTE_NONE
from itertools import groupby
import json
from math import comb, factorial, log2, perm, gcd
from pathlib import Path
import random
import re
from statistics import median, pstdev, mean

# Norvig, https://www.norvig.com/mayzner.html (single letters, Google Books)
EN = "ETAOINSRHLDCUMFPGWYBVKXJQZ"
assert len(set(EN)) == len(EN) == 26

# Original neutral practice material. The shuffled sentence mixtures below
# are stress tests, not a sample of independent English authors or a story.
NOTES = """
A letter waits on the table in the reading room.
At the top of the page there is a date and a tiny star.
The letter is written in blue ink on a thin sheet of paper.
A small boat is drawn in the margin next to the last line.
We turn the page over to see the other side.
The note on the back tells us where to look.
An old map of the town hangs on the wall.
A line on the map runs from the station to the river.
There is a stone bridge at the end of the road.
In the center of town a clock tower stands beside the library.
The clock strikes ten and the doors open.
There are two windows in the room and a desk between them.
One of the windows looks out on a quiet garden.
The sun comes in through the other window in the afternoon.
A row of tall trees shades the path to the gate.
In winter the trees have no leaves and the hills are easy to see.
The oldest book in the room is a collection of maps.
Each map shows the coast at a different time.
In one of them an island appears where the sea is today.
There are no names on the islands in the east.
The names on the west coast are written in a different hand.
A new line of type begins at the top of each page.
In a print shop each letter has a place in a case.
To set a line of type the printer takes the letters out one at a time.
The letters on the metal blocks face the other way.
On paper the line reads from left to right.
We put a clean sheet on the table and copy the first line.
The shape of a letter can change over time.
Some of the marks on this page stand for more than one letter.
A dot at the end of a line can be part of a sign.
The scribe left a small space at the start of each line.
A second copy of the same text is in the next room.
The two copies agree on the date but not on the name of the town.
People once sent messages over long distances by wire.
A short signal and a long signal sound different.
To send a letter the operator taps out a pattern.
The space between two letters is longer than the space between two signals in a letter.
A second operator listens at the other end of the line.
The words arrive in the same order in which they were sent.
The first train of the day leaves the station at six.
The train rolls out of the station and into the morning mist.
At the next stop a bag of letters is taken off the train.
A post office near the station sorts the letters by street.
The last letter in the bag has a green stamp.
A line of ink runs across the stamp and onto the paper.
On the envelope we can still see the outline of a circle.
The date in the circle is hard to read.
A stamp in the same set shows a ship at sea.
The ship is heading for a port on the other side of the ocean.
A beam of light from the shore sweeps over the water.
At night the light flashes three times and then goes dark.
The time between flashes tells a sailor which light it is.
From the deck we can see the lights of the town.
The tide will turn in an hour.
In the morning the water is still and the sky is clear.
A paper wheel turns on a pin in the middle of a card.
The alphabet runs around the edge of the wheel.
A second alphabet is printed on the card.
We turn the wheel until the two marks line up.
For each letter on the wheel we read the letter below it.
The first and last letters of the note are the same.
Two lines of the note begin with the same three letters.
A group of four signs appears twice in the middle of the note.
The number of signs stays the same when we change their order.
""".strip().splitlines()


def clean(text):
    return re.sub("[^A-Z]", "", text.upper())


def samples(n):
    rng = random.Random(140)
    for _ in range(100):
        yield clean(" ".join(rng.sample(NOTES, len(NOTES))))[:n]


def ranks(s):
    """Compare symbol ranks to EN, ties by first appearance. Also bound all tie orders.
    A fixed relabeling of symbols cannot affect this rule, so strings serve as
    the one-to-one case. A tuple (letter, variant) is one opaque symbol for counting.
    """
    counts = Counter(s)
    ids = sorted(counts, key=counts.get, reverse=True)
    # In a homophonic test IDs have a letter component for evaluation only.
    labels = dict(zip(ids, EN))
    mask = [labels.get(i) == i[0] for i in s]
    low = high = offset = 0
    for size, group in groupby(ids, counts.get):
        group = list(group)
        letters = {i[0] for i in group}
        targets = set(EN[offset:offset+len(group)])
        high += size * len(letters & targets)
        # A group of >=2 different letters has a zero-match assignment.
        if len(letters) == 1 and letters & targets:
            low += size
        offset += len(group)
    assert low <= sum(mask) <= high
    return low, sum(mask), high, mask


def variants(text, m, mode="balance"):
    """Rotate symbols in first-use order. Allocate by count, or equally per letter."""
    counts = Counter(text)
    k = dict.fromkeys(counts, 1)
    assert len(counts) <= m <= len(text)
    for _ in range(m - len(counts)):
        def benefit(c):
            if mode == "equal":
                return -k[c]
            return counts[c] ** 2 / (k[c] * (k[c] + 1))
        best = max((c for c in counts if k[c] < counts[c]), key=benefit)
        k[best] += 1
    used = Counter()
    out = []
    for c in text:
        out.append((c, used[c] % k[c]))
        used[c] += 1
    assert len(set(out)) == m and "".join(c for c, _ in out) == text
    return out


def flat(s):
    counts = Counter(s).values()
    return pstdev(counts)/mean(counts), min(counts), max(counts)


def repeats(s, p):
    """Ordered, overlapping, no circular wrap. First instance excluded."""
    return len(s) - p - len(set(zip(s, s[p:])))


def path(h, w, step=2):
    assert gcd(w, step*h) == 1
    order = [(i % h) * w + (step*i % w) for i in range(h*w)]
    assert sorted(order) == list(range(h*w))
    return order


def write_grid(text, h, w, step=2):
    cells = [None] * len(text)
    assert h*w == len(text)
    order = path(h, w, step)
    for pos, symbol in zip(order, text):
        cells[pos] = symbol
    assert [cells[i] for i in order] == list(text)
    return cells


def peaks(text, h, w, m=0, step=2, stop=None):
    symbols = variants(text, m) if m else text
    grid = write_grid(symbols, h, w, step)
    target = w + step
    values = {p: repeats(grid, p) for p in range(1, (stop or 30)+1)}
    other = max((v, -p) for p, v in values.items() if p != target)
    return values[target], other[0], -other[1]


def strong(v):
    a,b,_ = v
    return a-b >= 5 and 4*a >= 5*b


def note(*indices):
    return " ".join(NOTES[i] for i in indices)


def nwords(text, mask):
    words = re.findall("[A-Z]+", text.upper())
    it = iter(mask)
    return sum(all([next(it) for _ in w]) for w in words), len(words)


def practice():
    assert len(NOTES) == 64
    print("\nS1/2: letters; correct by rank (worst, first, best); words; CV, min, max")
    story = ("I find a note inside an old book. " + note(1, 3, 4).replace("We turn", "I turn")
             + " I see a row of stars on a map.")
    t = clean(story)
    print(story, len(t), Counter(t).most_common())
    naive = dict(zip(sorted(Counter(t), key=Counter(t).get, reverse=True), EN))
    print("S1 guessed, no corrections:", "".join(naive.get(c,c) for c in story.upper()))
    for m in (0, 30, 40, 50, 54, 63, 72):
        s = variants(t, m) if m else t
        a, b, c, mask = ranks(s)
        print(len(set(s)), a, b, c, nwords(story, mask), flat(s),
              "E split", sorted(f for x, f in Counter(s).items() if x[0] == "E"))
    assert len(t) == 165 and ranks(t)[:3] == (105, 132, 140)
    assert nwords(story, ranks(t)[3]) == (31, 54)
    hom = variants(t, 54)
    assert ranks(hom)[:3] == (0, 0, 43)
    print("54, balanced", Counter(Counter(hom).values()), "equal split", flat(variants(t, 54, "equal")))
    print("stress: N; median %; >=50% by rank; >=50% even in worst ties;"
          " m:(median CV, median % correct, CV<=0.35 and correct<=10% out of 100)")
    for n in [80, 120, 165, 240, 360, 480, 720, 960]:
        texts = list(samples(n))
        rs = [ranks(x) for x in texts]
        print(n, round(median(r[1] for r in rs)*100/n, 1),
              sum(r[1]*2 >= n for r in rs), sum(r[0]*2 >= n for r in rs), end=" ")
        for m in [40, 50, 54, 63]:
            enc = [variants(x, m) for x in texts]
            cv = [flat(x)[0] for x in enc]
            corr = [ranks(x)[1] for x in enc]
            print(m, (round(median(cv), 3), round(median(corr)*100/n, 1),
                      sum(v <= 0.35 and 10*j <= n for v, j in zip(cv, corr))), end=" ")
        print()

    print("\nS4/5: counts against p=1..30, target, best other, its p. No padding.")
    for ix, h, w, step, m in [((48, 54), 7, 13, 1, 0), ((33, 34, 35, 36), 13, 15, 2, 50)]:
        text = note(*ix)
        t = clean(text)
        print(text, len(t), h, w, step)
        s = variants(t, m) if m else t
        grid = write_grid(s, h, w, step)
        order = path(h, w, step)
        assert "".join(grid[i][0] for i in order) == t
        assert "".join(grid[i][0] for i in range(len(grid))) != t
        print("R", [repeats(grid, p) for p in range(1, 31)])
        assert strong(peaks(t, h, w, m, step, len(t)-1))
        # The recap says "most" letters w+step apart had been neighbors: not all, the path wraps at the edges.
        gap, at = w + step, {cell: k for k, cell in enumerate(order)}
        near = sum(abs(at[i+gap] - at[i]) == 1 for i in range(len(grid)-gap))
        print("pairs", gap, "apart, neighbors in reading order", near, "of", len(grid)-gap)
        assert 0.8*(len(grid)-gap) <= near < len(grid)-gap
        if not m:
            # Practice 1's counting dialog: with the top and bottom edges joined, and the left and right edges too,
            # the pairs across the edges keep the tallest bar where it is, but not the order below it.
            n = len(grid)
            across = lambda i, p: ((i//w + p//w) % h)*w + (i % w + p % w) % w
            around = [n - len(set((grid[i], grid[across(i, p)]) for i in range(n))) for p in range(1, 31)]
            inside = [repeats(grid, p) for p in range(1, 31)]
            print("tallest inside / across the edges", max(inside), inside.index(max(inside))+1, max(around), around.index(max(around))+1)
            assert inside.index(max(inside)) == around.index(max(around)) == gap-1 and around.count(max(around)) == 1
            assert sorted(range(30), key=lambda p: -inside[p])[1] != sorted(range(30), key=lambda p: -around[p])[1]
            # The dialog's own example (E3): joining the edges takes gap 14 from 26 to 31 repeats.
            assert (gap, max(inside), max(around)) == (14, 26, 31)
        print("read diagonally instead of writing diagonally, first 30", sorted(
            [(repeats([s[j] for j in order], p), p) for p in range(1, 31)], reverse=True)[:3])
        for count in [0, 30, 40, 50, 54, 63]:
            print(count, peaks(t, h, w, count, step), "all p", peaks(t, h, w, count, step, len(t)-1))
        if not m:
            print("S4 first seven", "".join(grid[::w+step]), "next", grid[order[h]],
                  "pairs", Counter(zip(grid,grid[w+step:])).most_common(3))
            print("S4 right 2", peaks(t, h, w, 0, 2), peaks(t, h, w, 50, 2))
        else:
            print("S5 symbol pairs", Counter(zip(grid,grid[w+step:])).most_common(4))
    print("stress: rows columns N; right1 plain / right2 plain / right2 m30,40,50,63")
    print("Each cell: unique maximum / strong / median lead. All p=1..30.")
    for h, w in [(5, 7), (7, 9), (7, 13), (9, 13), (9, 17), (13, 15), (13, 19), (15, 19)]:
        texts = list(samples(h*w))
        print(h, w, h*w, end=" ")
        for step, m in [(1, 0), (2, 0), (2, 30), (2, 40), (2, 50), (2, 63)]:
            if m >= h*w:
                print("-", end=" ")
                continue
            v = [peaks(x, h, w, m, step) for x in texts]
            print((sum(a>b for a,b,_ in v), sum(map(strong, v)), median(a-b for a,b,_ in v)), end=" ")
        print()


def historical():
    root = Path(__file__).resolve().parents[1] / "tests/fixtures"
    z = json.loads((root/"z340.json").read_text(encoding="utf-8"))
    q = json.loads((root/"z408.json").read_text(encoding="utf-8"))
    # Compare the same reference rows without bundling the external transcription.
    from hashlib import sha256
    ref = json.loads((root / "reference.json").read_text(encoding="utf-8"))
    def matches(row, text):
        return sha256(text.encode("utf-8")).hexdigest() == ref["sha256"][str(row)]
    with (root/"z340_readorder.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(DictReader(f, delimiter="\t", quoting=QUOTE_NONE))
    # Rebuild in the order of the original page, before doing any statistics.
    pt, order, cells = [], [], [None]*340
    for k, row in enumerate(rows, 1):
        r, c = int(row["row"]), int(row["col"])
        i = (r-1)*17 + c-1
        assert (1 <= r <= 20 and 1 <= c <= 17 and int(row["k"]) == k
                and cells[i] is None and int(row["section"]) == min(3, 1+(r-1)//9))
        cells[i] = row["symbol"]
        order.append(i)
        pt.append(row["letter"])
    s = "".join(cells)
    assert len(s) == 340 and matches(2, s) and len(set(s)) == len(z["key"]) == 63
    assert order == z["order"] and "".join(pt) == z["pt"] and matches(5, z["pt"])
    row3 = "".join(s[i] for i in order)
    assert matches(3, row3)
    assert "".join(z["key"][s[i]] for i in order) == z["pt"]
    # Independent coordinate rule. Move the last cell of row 15 to local col 4.
    pos = list(range(340))
    pos.insert(14*17+3, pos.pop(14*17+16))
    diag = path(9, 17)
    second = [pos[i+153] for i in diag if not 11 <= i < 17]
    third = pos[306:]
    for a, b in [(307,310), (315,316), (317,318), (323,325), (326,327), (328,335)]:
        third[a-307:b-306] = reversed(third[a-307:b-306])
    assert order == diag + second + pos[164:170] + third
    assert "".join(pt[300:306]) == "LIFEIS"
    assert "".join(pt[:65]).endswith("TVSHOW") and "FAN" in z["pt"][:65]
    # Letter 301 (clues.js fix 'saved'): on the second section's diagonal, the six saved signs of row 10
    # add a letter every nine, L I F E I S. The desk shows I AM NOT AFRAID BECAUSE, which has no
    # misspelling, so its fixed line is plain English; three of the extras fall inside it.
    walk, plain_at, j = [], [], 153
    for i in diag:
        if 11 <= i < 17:
            walk.append(z["key"][s[153+i]].lower()); plain_at.append(-1)
        else:
            walk.append(pt[j]); plain_at.append(j); j += 1
    assert j == 300 and "".join(c for c in walk if c.islower()) == "lifeis"
    text = "".join(pt)
    a = text.index("IAMNOTAFRAIDBECAUSE")
    assert text.count("IAMNOTAFRAIDBECAUSE") == 1 and 153 <= a and a + 19 <= 300
    stretch = "".join(walk[plain_at.index(a):plain_at.index(a+18)+1])
    print("Z340 letter 301 example", stretch)
    assert stretch == "IfAMNOTAFReAIDBECAUiSE"
    print("Z340 shift (read index)", order.index(254)+1, "LIFEIS", order.index(164)+1)
    print("First section, steps equal to +19", sum(b-a == 19 for a,b in zip(diag,diag[1:])), "/152")
    print("first 19 read indices (zero based)", diag[:19])
    print("Z340 R[1..30]", [repeats(s,p) for p in range(1,31)])
    for mode in ("linear", "concatenated strides"):
        dist = {}
        for p in range(1,len(s)):
            value = (repeats(s, p) if mode == "linear"
                     else repeats("".join(s[i::p] for i in range(p)), 1))
            dist[p] = value
        print(mode, [(p,dist[p]) for p in (1,2,5,11,15,17,18,19,20,39,85)])
        for hi in (20,30,170,339):
            other = [dist[p] for p in range(1,hi+1) if p != 19]
            print(hi, "others", min(other), max(other), "n>=25, p>=2",
                  sum(dist[p] >= 25 for p in range(2,hi+1)))
        assert dist[19] == 37
    pairs = Counter(zip(s,s[19:]))
    assert sum(x-1 for x in pairs.values()) == 37
    print("p19 distinct/repeated kinds, counts", len(pairs), sum(x>1 for x in pairs.values()), Counter(pairs.values()))
    print("Wrong TSV order R19", repeats(row3,19))
    inv = {i: k for k,i in enumerate(order,1)}
    near = [(i,inv[i],inv[i+19]) for i in range(321) if pairs[s[i],s[i+19]]>1]
    assert len(near) == 67 and sum(b==a+1 for _,a,b in near) == 53
    assert all(pairs[s[i],s[i+19]]==1 for i in order[:8])
    for p in (1,5,19):
        print("first nine at p", p, "".join(z["key"][x] for x in s[:9*p:p]))
    print("repeated pairs / neighbours", len(near), sum(b==a+1 for _,a,b in near))
    print("first 17", "".join(pt[:17]), "linear +19 mod 153 matches",
          sum((19*j)%153 == v for j,v in enumerate(diag)))
    for code in ("k.", "G+"):
        hits = [(i+1,i+20,a,b) for i,a,b in near if s[i]+s[i+19]==code]
        print(code, hits)
        if code == "k.":
            assert hits == [(10,29,82,83), (97,116,15,16)]
            assert z["pt"][12:17] == "AVING" and z["pt"][79:84] == "POINT"
    print("p19 pair ^D", [(i+1, i+20) for i in range(321) if s[i]+s[i+19]=="^D"])
    # Empirical context only. Preserve symbol counts, vary order, compare max over same range.
    rng = random.Random(340)
    scrambled = list(s)
    null = []
    for _ in range(1000):
        rng.shuffle(scrambled)
        null.append([repeats(scrambled,p) for p in range(1,31)])
    print("shuffle: mean R19, max R1..30 median, count max>=37",
          mean(row[18] for row in null), median(max(row) for row in null),
          sum(max(row)>=37 for row in null))
    cipher, plain, key = q["ct"], q["pt"], q["key"]
    assert matches(0, cipher) and matches(1, plain) and len(cipher) == 408 and len(set(cipher)) == 54
    assert "".join(key[c] for c in cipher) == plain
    # The guess scene (story.js) and the Hardens' notes rest on these facts.
    counts = Counter(cipher)
    top, n = counts.most_common(1)[0]
    assert (top, n, key[top]) == ("q", 16, "M") and sorted(counts.values())[-2] < 16
    assert [c for c, v in key.items() if v == "K"] == ["/"] and cipher.count("/") == 6
    assert sorted(c for c, v in key.items() if v == "L") == ["#", "%", "B"]
    # Row 1: I on its first symbol (14 copies on the page), KILL from symbol 6, two symbols for L.
    row1 = cipher[:17]
    assert row1 == "9%P/Z/UB%kOR=pX=B" and plain[:17] == "ILIKEKILLINGPEOPL"
    assert key[row1[0]] == "I" and cipher.count(row1[0]) == 14
    assert sorted({c for c, p in zip(row1, plain) if p == "L"}) == ["%", "B"]
    kills = [i for i in range(len(plain)) if plain.startswith("KILL", i)]
    assert kills == [5, 53, 121, 278] and all(cipher[i] == "/" for i in kills)
    assert [cipher[i+2:i+4] for i in kills] == ["B%", "#B", "#B", "%%"]
    # Rows 1 and 17 both read KILL, with different symbols: /UB% and /9%%. Row 17 reads only because
    # every one of its symbols already has a letter (9 from the first move, / and % from KILL in row 1).
    assert cipher[5:9] == "/UB%" and cipher[278:282] == "/9%%" and set(cipher[278:282]) <= {cipher[0]} | set(cipher[5:9])
    assert [(i//17 + 1, i % 17 + 1) for i in kills] == [(1, 6), (4, 3), (8, 3), (17, 7)]

    def place(at):
        """KILL from symbol `at` of row 1, after I on the first symbol: clash, other KILLs, letters known."""
        seen = {cipher[0]: "I"}
        for j, letter in enumerate("KILL"):
            sign = cipher[at-1+j]
            if seen.get(sign, letter) != letter:
                return True, [], seen
            seen[sign] = letter
        found = [i for i in range(len(cipher)-3) if all(seen.get(cipher[i+j]) == c for j, c in enumerate("KILL"))]
        return False, [i for i in found if i != at-1], seen
    results = {at: place(at) for at in range(1, 15)}
    assert [at for at, r in results.items() if r[0]] == [1, 3, 4, 13]
    assert {at: r[1] for at, r in results.items() if r[1]} == {6: [278]}
    # After KILL at 6, row 4 reads KI?L. Its unknown symbol is a third symbol for L, absent from row 1.
    seen = results[6][2]
    hunch = [i for i in range(len(cipher)-3) if seen.get(cipher[i]) == "K" and seen.get(cipher[i+1]) == "I"
             and cipher[i+2] not in seen and seen.get(cipher[i+3]) == "L"]
    assert hunch == [53] and key[cipher[55]] == "L" and cipher[55] not in row1
    # Move 3: symbols 2-5 of row 1 after I and KILL. Symbol 2 already reads L (%), symbol 4 K (/).
    # LIKE agrees. HIKE clashes at symbol 2, LIVE at symbol 4. LIKE writes I under P and E under Z.
    def third(word):
        known = dict(seen)
        for j, letter in enumerate(word):
            sign = cipher[1+j]
            if known.get(sign, letter) != letter:
                return j+2
            known[sign] = letter
        return 0
    assert {w: third(w) for w in ("HIKE", "LIKE", "LIVE")} == {"HIKE": 2, "LIKE": 0, "LIVE": 4}
    assert cipher[1:5] == "%P/Z" and plain[1:5] == "LIKE" and (cipher.count("P"), cipher.count("Z")) == (11, 8)
    # The second hint of move 3: with I and KILL known, symbols 2-5 read L ? K ?, so the word must fit L?K?.
    # Of the three offered words, only LIKE does.
    assert "".join(seen.get(c, "?") for c in cipher[1:5]) == "L?K?"
    assert [w for w in ("HIKE", "LIKE", "LIVE") if re.fullmatch("L.K.", w)] == ["LIKE"]
    # Why counting fails: E is 54 of the 408 letters, but its 7 symbols appear at most 9 times each.
    e_signs = [c for c, v in key.items() if v == "E"]
    assert plain.count("E") == 54 and len(e_signs) == 7 and sorted(cipher.count(c) for c in e_signs) == [6, 6, 8, 8, 8, 9, 9]
    # Symbol by symbol, as the plan's E6 lists them: W and E nine times, Z, + and 6 eight, p and N six.
    assert {c: cipher.count(c) for c in e_signs} == {"W": 9, "E": 9, "Z": 8, "+": 8, "6": 8, "p": 6, "N": 6}
    # The commonest symbol, q for M, outnumbers every symbol for E.
    assert cipher.count("q") == 16 > max(cipher.count(c) for c in e_signs)
    print("Z408 guess: top", top, n, key[top], "clashes", [at for at, r in results.items() if r[0]],
          "other KILL row/col", [(i//17+1, i % 17+1) for i in results[6][1]],
          "KI?L row/col", [(i//17+1, i % 17+1) for i in hunch])
    print("Z408 R1", repeats(cipher, 1))
    for target in ("LL", "identical"):
        print(target, [(i+1, cipher[i:i+2],plain[i:i+2]) for i in range(407)
                       if (plain[i:i+2]=="LL" if target=="LL" else cipher[i]==cipher[i+1])])
    assert cipher[105] == "!" and cipher[107] == "E" and plain[99:108] == "DANGEROUE"
    for alt in ("!", "I"):
        src = cipher[:105]+alt+cipher[106:136]
        for letter, cycle in [("E","ZpW+6NE"), ("T","HI5L"), ("O","X!Td")]:
            seq = [(i+1,c) for i,c in enumerate(src) if key[c]==letter]
            print(alt, letter, seq, "first mismatch", next(((i,c,cycle[j%len(cycle)]) for j,(i,c) in
                                                        enumerate(seq) if c!=cycle[j%len(cycle)]), None))
            if letter == "E":
                assert "".join(c for i,c in seq[:14]) == cycle*2
                valid = [(i,c) for i,c in seq if i!=108]
                assert "".join(c for i,c in valid) == cycle*2 and valid[-1][0]==129
    print("S hypothesis (98,108 as S)", [(i+1,cipher[i],"F@K7"[j%4])
          for j,i in enumerate(i for i in range(136) if plain[i]=="S" or i+1 in (98,108))])
    a,b = ref["short_samples"]
    assert len(a)==13 and len(set(a))==8 and len(b)==32 and len(set(b))==29
    # Z13 as the case files draw it, its repeats, and ALFRED E NEUMAN: only squares 3 and 11 disagree (F and M).
    assert a == "AENz0K0M0[NAM"
    assert {c: [i+1 for i, x in enumerate(a) if x == c] for c in dict.fromkeys(a) if a.count(c) > 1} == \
        {"A": [1, 12], "N": [3, 11], "0": [5, 7, 9], "M": [8, 13]}
    # The case files' Z32 (story.js z32): 17 + 15 symbols, 29 kinds; only C, the triangle and O appear twice.
    assert b == "C9J|#Ok[AMf8?ORTGX6FDVj%HCELzPW9"
    assert {c: [i+1 for i, x in enumerate(b) if x == c] for c in dict.fromkeys(b) if b.count(c) > 1} == {"C": [1, 26], "9": [2, 32], "O": [6, 14]}
    assert "const z32='" + b + "'" in (Path(__file__).resolve().parents[1] / "story.js").read_text(encoding="utf-8")
    neuman = "ALFREDENEUMAN"
    assert [(i+1, j+1, neuman[i], neuman[j]) for i in range(13) for j in range(i+1, 13)
            if a[i] == a[j] and neuman[i] != neuman[j]] == [(3, 11, "F", "M")]
    print("glyph union", len(set(cipher+s+a+b)), "Z340 only relative to Z408", len(set(s)-set(cipher)))
    for msg in (a,b):
        print("repeats", [[i+1 for i,x in enumerate(msg) if x==c] for c in dict.fromkeys(msg) if msg.count(c)>1])
    for test in ("IN THE DESERT IS", "ON THE DEFEAT OF"):
        word = clean(test)
        mapping = dict(zip(a, word))
        assert len(set(mapping.values())) == len(mapping) == 8
        assert "".join(mapping[c] for c in a) == word
        print(test, "shape OK")
    print("Z13 sensitivity: label, log2 budget, /3.2, /(0.7 log2(10)), /2.33")
    one = 1+13*25
    two = one+comb(13,2)*25**2
    for label, count in (("all", factorial(26)), ("observed", perm(26,8)), ("hom",26**8),
                         ("<=1",26**8*one), ("<=2",26**8*two), ("perm",26**8*factorial(13)),
                         ("<=1+perm",26**8*one*factorial(13)), ("Z32 hom",26**29)):
        h = log2(count)
        print(label, *(round(x, 3) for x in [h,h/3.2,h/(0.7*log2(10)),h/2.33]))
    # Direct equality-pattern check for uniform random strings, not an English language model.
    print("P(strict), P(equalities)", perm(26,8)/26**13, 26**-5)


def finale_round2():
    """The finale of round 2. Every number and reading on those pages, from z340_readorder.tsv."""
    root = Path(__file__).resolve().parents[1] / "tests/fixtures"
    with (root/"z340_readorder.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(DictReader(f, delimiter="\t", quoting=QUOTE_NONE))
    cells, order, key = [None]*340, [], {}
    for row in rows:
        i = (int(row["row"])-1)*17 + int(row["col"])-1
        cells[i] = row["symbol"]
        order.append(i)
        key[row["symbol"]] = row["letter"]
    s, pt = "".join(cells), "".join(row["letter"] for row in rows)
    read = lambda i: key[s[i]]
    # E1: going down the whole paper after row 9, column 17 reaches row 10 column 2, then row 11 column 4,
    # whose symbol "/" reads U: I HOPE YOU AAU. Wrapping inside nine rows gives ARE.
    down = [(n % 20)*17 + (2*n) % 17 for n in range(11)]
    wrap = [(n % 9)*17 + (2*n) % 17 for n in range(11)]
    assert [divmod(i, 17) for i in down[8:]] == [(8, 16), (9, 1), (10, 3)] and s[down[10]] == "/"
    assert "".join(map(read, down)) == "IHOPEYOUAAU" and "".join(map(read, wrap)) == "IHOPEYOUARE"
    # The same, cell by cell (rows and columns from 1): (9,17) and (10,2) read A, (11,4) holds "/" for U.
    # The old path wrapped after ten rows, to (1,4), which reads N: I HOPE YOU AAN.
    cell = lambda r, c: (r-1)*17 + c-1
    assert (read(cell(9, 17)), read(cell(10, 2)), s[cell(11, 4)], key["/"], read(cell(1, 4))) == ("A", "A", "/", "U", "N")
    # E11: the first block read with h rows. Only 9 keeps all 153 letters; fewer break after h, more after 9.
    for h in range(6, 13):
        good = 0
        while good < 153 and read((good % h)*17 + (2*good) % 17) == pt[good]:
            good += 1
        assert good == (153 if h == 9 else min(h, 9)), (h, good)
    # Of the heights 8 to 11, only 9 goes on as I HOPE YOU ARE.
    eleven = {h: "".join(read((n % h)*17 + (2*n) % 17) for n in range(11)) for h in range(8, 12)}
    assert eleven == {8: "IHOPEYOULCE", 9: "IHOPEYOUARE", 10: "IHOPEYOUAAN", 11: "IHOPEYOUAAU"}, eleven
    # E10, letter 249: the end symbol of row 15 goes back to column c. Only column 4 reads
    # WHERE EVERYONE ELSE HAS (letters 198-217) and SO THEY ARE (246-254). Letter 249 reads the end symbol.
    first = 14*17

    def fifteen(c, k):
        i = order[k]
        if not first <= i < first+17:
            return pt[k]
        w = i - first
        x = w if w < 3 else 3 if w == 16 else w + 1
        return read(first+x if x < c-1 else first+16 if x == c-1 else first+x-1)
    a, b = pt.index("WHEREEVERYONEELSEHAS"), pt.index("SOTHEYARE")
    assert (a, b, order.index(first+16)) == (197, 245, 248)
    lines = {c: "".join(fifteen(c, k) for k in [*range(a, a+20), *range(b, b+9)]) for c in range(1, 18)}
    assert [c for c, v in lines.items() if v == pt[a:a+20] + pt[b:b+9]] == [4]
    assert lines[17] == "WHEREESERYONEELHEHAS" + "SOTREYARE" and lines[16].startswith("WHEREEHERYONE")
    assert all(lines[c].endswith("SOTREYARE") for c in range(1, 18) if c != 4)
    # The first hint: letter 248 is row 14, column 2. One down and two right is row 15, column 4.
    assert divmod(order[247], 17) == (13, 1)
    # E10, letter 301: walking the second section's diagonal over the six row-10 symbols adds L I F E I S,
    # one every nine letters.
    diag = path(9, 17)
    extra = [k for k, i in enumerate(diag) if 11 <= i < 17]
    assert [y - x for x, y in zip(extra, extra[1:])] == [9]*5
    assert "".join(read(153 + diag[k]) for k in extra) == pt[300:306] == "LIFEIS"
    # E10, letter 307: rows 19-20 read diagonally make no English. Across gives EFIL WILL EB NA EASY ENO,
    # and across with each backward word from the right gives the solution, LIFE WILL BE AN EASY ONE.
    base = 18*17
    last = [base + i for i in path(2, 17)]
    assert "".join(map(read, last[:19])) == "ENWIEAEAEOLCLRAEYNI"
    assert "".join(map(read, range(base, base+19))) == "EFILWILLEBNAEASYENO"
    assert "".join(map(read, order[306:325])) == pt[306:325] == "LIFEWILLBEANEASYONE"
    # The reading as it stands, which the desk shows (running text and paper) until each exception is fixed.
    # Row 15 as written changes letters 159, 168, 177, 186, 195, 204, 213 and 249 of the first 249, and puts
    # the diagonal of letter 249 on row 15, column 4 (cell 241, symbol R): ... WHERE ESERYONE ELHE ... SO TR.
    raw15 = "".join(fifteen(17, k) for k in range(249))
    assert [k+1 for k in range(249) if raw15[k] != pt[k]] == [159, 168, 177, 186, 195, 204, 213, 249]
    assert raw15[197:217] == "WHEREESERYONEELHEHAS" and raw15[245:249] == "SOTR"
    w = order[248] - first
    assert first + (w if w < 3 else 3 if w == 16 else w + 1) == 241 == cell(15, 4)
    # The six row-10 symbols on the diagonal: each comes after letters 252, 260, 268, 276, 284 and 292, and the
    # second section then reads ... SO THEY ALRE AFRAID IOF DEATH I FAM NOT AFREAID BECAUISE I VNOW TSHAT MY NEW.
    # Its 153 cells are all read by then; the last is row 18, column 16 (cell 304).
    walk, j = [], 153
    for k, i in enumerate(diag):
        if 11 <= i < 17:
            walk.append((read(153 + i), j - 1))
        else:
            walk.append((pt[j], None))
            j += 1
    assert [after + 1 for _, after in walk if after is not None] == [252, 260, 268, 276, 284, 292]
    assert len(walk) == 153 and "".join(c for c, _ in walk).endswith("SOTHEYALREAFRAIDIOFDEATHIFAMNOTAFREAIDBECAUISEIVNOWTSHATMYNEW")
    assert 153 + diag[-1] == 304 == cell(18, 16)
    # The last two rows taken diagonally start at row 19, column 1 with E; the solution starts at column 4 with L.
    assert (last[0], read(last[0]), order[306], read(order[306])) == (cell(19, 1), "E", cell(19, 4), "L")
    print("Z340 round 2: AAU, heights 6-12, the row-15 slider, LIFE IS every nine letters, the last two rows, the readings as they stand")



def finale_round3():
    """Round 3 of the finale, from the data (T2). G3: the summary setting shows letters 1-91, which end with A POINT
    ABOUT ME and hold both IN pairs and no word of death or violence; letter 92 begins I AM NOT AFRAID OF THE GAS
    CHAMBER. The counts per section are out of 153, 153 and 34, and at letter 249 with row 15 as written, 88 of the
    96 second-section letters read as English. G2: the stretch at 307 runs to IN PARADICE (29 letters) and holds all
    six backward words, not DEATH. G19: the row-15 slider leaves THEY broken in every column but 4; column 17 also
    breaks EVERYONE and ELSE, column 16 EVERYONE only."""
    root = Path(__file__).resolve().parents[1] / "tests/fixtures"
    z = json.loads((root/"z340.json").read_text(encoding="utf-8"))
    with (root/"z340_readorder.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(DictReader(f, delimiter="\t", quoting=QUOTE_NONE))
    cells, order, key = [None]*340, [], {}
    for row in rows:
        i = (int(row["row"])-1)*17 + int(row["col"])-1
        cells[i] = row["symbol"]
        order.append(i)
        key[row["symbol"]] = row["letter"]
    s, pt = "".join(cells), z["pt"]
    read = lambda i: key[s[i]]
    assert order == z["order"] and "".join(map(read, order)) == pt
    # G3: the first 91 letters, and where the summary setting stops showing English.
    assert pt[:91] == "IHOPEYOUAREHAVINGLOTSOFFANINTRYINGTOCATCHMETHATWASNTMEONTHETVSHOWWHICHBRINGOUPAPOINTABOUTME"
    assert pt[91:].startswith("IAMNOTAFRAIDOFTHEGASCHAMBER")
    for word in ("KILL", "DEATH", "DIE", "GAS", "SLAVE", "CHAMBER", "AFRAID", "PARADICE", "PARADLCE"):
        assert word not in pt[:91], word
    assert (pt[14:16], pt[81:83], pt[23:26]) == ("IN", "IN", "FAN")
    # The sections by row (1-9, 10-18, 19-20), read in that order; the six row-10 symbols (LIFE IS, letters 301-306)
    # belong to the second.
    section = [0 if i//17 < 9 else 1 if i//17 < 18 else 2 for i in order]
    assert section == [0]*153 + [1]*153 + [2]*34
    assert pt[300:306] == "LIFEIS" and all(i//17 == 9 for i in order[300:306])
    # Row 15 as written up to letter 249: 8 of the 96 second-section letters read so far are wrong.
    first = 14*17

    def fifteen(c, k):
        i = order[k]
        if not first <= i < first+17:
            return pt[k]
        w = i - first
        x = w if w < 3 else 3 if w == 16 else w + 1
        return read(first+x if x < c-1 else first+16 if x == c-1 else first+x-1)
    assert sum(fifteen(17, k) == pt[k] for k in range(153, 249)) == 88
    # G19: the words of the two stretches shown at 249, broken by column.
    words = [("WHERE", 197), ("EVERYONE", 202), ("ELSE", 210), ("HAS", 214), ("SO", 245), ("THEY", 247), ("ARE", 251)]
    assert all(pt[a:a+len(w)] == w for w, a in words)
    broken = {c: [w for w, a in words if "".join(fifteen(c, k) for k in range(a, a+len(w))) != w] for c in range(1, 18)}
    assert broken[4] == [] and broken[17] == ["EVERYONE", "ELSE", "THEY"] and broken[16] == ["EVERYONE", "THEY"]
    assert all(broken[c] == ["THEY"] for c in [*range(1, 4), *range(5, 16)]), broken
    # G2: rows 19-20 across, 29 letters up to IN PARADICE: six backward words, and DEATH left out.
    base = 18*17
    across, solved = "".join(map(read, range(base, base+29))), pt[306:335]
    assert solved == "LIFEWILLBEANEASYONEINPARADICE" and pt[335:] == "DEATH"
    assert across == "EFILWILLEBNAEASYENONIECIDARAP"
    lens = [4, 4, 2, 2, 4, 3, 2, 8]
    starts = [sum(lens[:n]) for n in range(len(lens))]
    backward = [across[a:a+n] for a, n in zip(starts, lens) if across[a:a+n] != solved[a:a+n]]
    assert backward == ["EFIL", "EB", "NA", "ENO", "NI", "ECIDARAP"] and all(b[::-1] == solved[a:a+len(b)] for a, b in
        zip([a for a, n in zip(starts, lens) if across[a:a+n] != solved[a:a+n]], backward))
    print("Z340 round 3: letters 1-91 for the summary, sections of 153, 153 and 34, 88 of 96 at 249 as written, row-15 words by column, the last rows to IN PARADICE")


def round3_facts():
    """Round 3 (TEST): the facts behind the new stops, lines and counts, from the data, and the prototype's files
    where they state a number. Letter 84 (G1, G10) ends POINT (letters 80-84), whose IN (82-83) is the dotted pair of
    cells 10 and 29, as the note at 84 says. The summary setting's border (G3) is letter 91 (table.js briefLimit),
    the end of a word in data.js. The counts per section it shows at each stop follow from the desk's rule. The
    row-15 slider (G19) reads THEY as TREY in every column but 4; column 17 reads ESERYONE and ELHE, 16 EHERYONE.
    Rows 19-20 (G2) hold six backward words at letters 307-310, 315-316, 317-318, 323-325, 326-327 and 328-335, all
    inside the stretch shown at 307 (clues.js lastStretch), which stops before DEATH. Practice 1 (G20): 91 letters,
    90 neighbor pairs; added up as they are, the pairs at gap p are always 91 - p however the letters stand, and
    only the repeats (each pair's first appearance left out) tell the gaps apart: 16 at gap 1, 14 at gap 2, 26 at
    gap 14."""
    work = Path(__file__).resolve().parents[1]
    root, proto = work / "tests/fixtures", work
    z = json.loads((root/"z340.json").read_text(encoding="utf-8"))
    with (root/"z340_readorder.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(DictReader(f, delimiter="\t", quoting=QUOTE_NONE))
    cells, order, key = [None]*340, [], {}
    for row in rows:
        i = (int(row["row"])-1)*17 + int(row["col"])-1
        cells[i] = row["symbol"]
        order.append(i)
        key[row["symbol"]] = row["letter"]
    s, pt = "".join(cells), z["pt"]
    read = lambda i: key[s[i]]
    assert order == z["order"] and "".join(map(read, order)) == pt
    table = (proto/"table.js").read_text(encoding="utf-8")
    clues = (proto/"clues.js").read_text(encoding="utf-8")
    data = (proto/"data.js").read_text(encoding="utf-8")
    text6 = re.search(r'\n  6: \{.*?text: "(.*?)"', data, re.S).group(1)
    assert re.sub("[^A-Z]", "", text6.upper()) == pt
    words, ends, n = text6.split(" "), [], 0
    for word in words:
        n += len(re.sub("[^A-Za-z]", "", word))
        ends.append(n)
    # G1, G10: the finale waits at letter 84, the T of POINT (letters 80-84). Its IN (82-83) is the dotted pair asked
    # about at letter 17: cells 10 and 29, 19 apart, the symbols k and the dot. The other IN, in HAVING (letters
    # 15-16), is cells 97 and 116. The note at 84 names the cells and the letters, in both languages.
    assert pt[79:84] == "POINT" and 84 in ends and pt[81:83] == "IN" and (order[81], order[82]) == (9, 28)
    assert s[9] + s[28] == "k." and 28 - 9 == 19 and pt[11:17] == "HAVING" and (order[14], order[15]) == (96, 115)
    ja = re.search(r"左上から数えて(\d+)番と(\d+)番の記号が、(\d+)、(\d+)文字目で隣どうし", table)
    en = re.search(r"symbols in cells (\d+) and (\d+), counting from the top left, sit side by side as letters (\d+) and (\d+)", table)
    assert ja and en and tuple(map(int, ja.groups())) == tuple(map(int, en.groups())) == (order[81]+1, order[82]+1, 82, 83)
    # Letter 154, the other new wait, is the first letter of the second section (row 10).
    assert order[152] // 17 == 8 and order[153] // 17 == 9
    # G3: the summary setting builds the running text word by word up to letter 91, which ends A POINT ABOUT ME.
    # Letter 92 begins the next word, I of I AM NOT AFRAID OF THE GAS CHAMBER.
    assert re.search(r"const briefLimit=(\d+);", table).group(1) == "91"
    cut = ends.index(91) + 1
    assert words[cut-4:cut] == ["A", "POINT", "ABOUT", "ME"] and words[cut:cut+8] == ["I", "AM", "NOT", "AFRAID", "OF", "THE", "GAS", "CHAMBER"]
    # The counts per section of the summary setting (table.js syncTally): every letter read so far whose reading as
    # it stands gives the solved letter. Until each fix, row 15 reads as written (clues.js rawCell shift), the six
    # row-10 symbols are off the count at letters 301-306, and rows 19-20 read diagonally (rawCell reversed). A fix
    # left undone stops counting as such once the reading has passed its letter.
    first, base = 14*17, 18*17

    def tally(step, shift=False, saved=False, back=False):
        got, size = [0, 0, 0], [0, 0, 0]
        for k, cell in enumerate(order):
            section = 0 if cell // 17 < 9 else 1 if cell // 17 < 18 else 2
            size[section] += 1
            if k >= step or saved and 300 <= k <= 305:
                continue
            at = None
            if back and k >= base:
                at = base + ((k-base) % 2)*17 + (2*(k-base)) % 17
            if at is None and shift and first <= cell < first+17:
                w = cell - first
                at = first + (w if w < 3 else 3 if w == 16 else w+1)
            got[section] += read(cell if at is None else at) == pt[k]
        return [f"{a}/{b}" for a, b in zip(got, size)]
    assert tally(154, True, True, True) == ["153/153", "1/153", "0/34"]
    assert tally(249, True, True, True)[1] == "88/153" and tally(249, False, True, True)[1] == "96/153"
    assert tally(250, False, True, True)[1] == "97/153" and tally(301, False, True, True)[1] == "147/153"
    assert tally(302, False, False, True)[1] == "149/153" and tally(306, False, False, True)[1:] == ["153/153", "0/34"]
    assert tally(307, False, False, True)[2] == "0/34" and tally(308)[2] == "2/34"
    assert tally(340) == ["153/153", "153/153", "34/34"]
    # G19: the row-15 slider, column by column, in the three words its status names (EVERYONE, ELSE and THEY).
    def fifteen(c, k):
        i = order[k]
        if not first <= i < first+17:
            return pt[k]
        w = i - first
        x = w if w < 3 else 3 if w == 16 else w + 1
        return read(first+x if x < c-1 else first+16 if x == c-1 else first+x-1)
    named = [("EVERYONE", pt.index("WHEREEVERYONE")+5), ("ELSE", pt.index("ELSEHAS")), ("THEY", pt.index("SOTHEYARE")+2)]
    readings = {c: ["".join(fifteen(c, k) for k in range(a, a+len(w))) for w, a in named] for c in range(1, 18)}
    assert readings[17] == ["ESERYONE", "ELHE", "TREY"] and readings[16] == ["EHERYONE", "ELSE", "TREY"]
    assert readings[4] == ["EVERYONE", "ELSE", "THEY"]
    assert all(readings[c] == ["EVERYONE", "ELSE", "TREY"] for c in [*range(1, 4), *range(5, 16)]), readings
    # FIX (V1): where only TREY is left, the status names its R, letter 249, read as written from cell 241 (row 15,
    # column 4: the ringed cell); hint 1 starts from TREY's T, letter 248 in row 14, column 2 (cell 222).
    they = pt.index("SOTHEYARE") + 2
    assert they + 1 == 248 and order[they] == 13*17 + 1 and order[they + 1] == first + 16
    assert all(fifteen(c, they + 1) == "R" for c in [*range(1, 4), *range(5, 16)]) and fifteen(4, they + 1) == "H"
    assert "15行目で丸を付けたマスから読んでいます" in clues and "TREY の T は、14行2列の記号です" in clues
    # G2: rows 19-20 are written straight across from the left, and six words of LIFE WILL BE AN EASY ONE IN PARADICE
    # DEATH are written backward: the solution reads each of those six from the right. By letters and by cells.
    assert sorted(order[306:]) == list(range(base, 340))
    stretch = re.search(r"const lastStretch='([A-Z]+)'", clues).group(1)
    assert stretch == pt[306:335] and pt[335:] == "DEATH"
    last, a = [], 306
    for word, end in zip(words, ends):
        if end > 306:
            across = "".join(read(cell) for cell in range(a, end))
            if across != word:
                assert across[::-1] == word and order[a:end] == list(range(end-1, a-1, -1))
                last.append((across, a+1, end, [divmod(cell, 17) for cell in (a, end-1)]))
            else:
                assert order[a:end] == list(range(a, end))
            a = end
    assert [(w, x, y) for w, x, y, _ in last] == [("EFIL", 307, 310), ("EB", 315, 316), ("NA", 317, 318),
                                                    ("ENO", 323, 325), ("NI", 326, 327), ("ECIDARAP", 328, 335)]
    assert [[(r+1, c+1) for r, c in ends_] for *_, ends_ in last] == [[(19, 1), (19, 4)], [(19, 9), (19, 10)], [(19, 11), (19, 12)],
                                                                      [(19, 17), (20, 2)], [(20, 3), (20, 4)], [(20, 5), (20, 12)]]
    assert all(y <= 335 for _, _, y, _ in last) and "DEATH" not in stretch
    assert re.search("逆向きに書かれた語が(.)つあり", table).group(1) == "6" and "But six words were written backward" in table
    # G20, practice 1 (data.js PAPERS[4], the sheet this file's practice() builds from notes 48 and 54).
    plain4 = clean(note(48, 54))
    sheet4 = "".join(re.findall(r'"([A-Z]+)"', re.search(r"\n  4: \{.*?sheet: \[(.*?)\]", data, re.S).group(1)))
    assert len(sheet4) == 91 and sheet4 == "".join(write_grid(plain4, 7, 13, 1))
    for p in range(1, 31):
        for letters in (sheet4, plain4):
            assert sum(Counter(zip(letters, letters[p:])).values()) == 91 - p
    gaps = [repeats(sheet4, p) for p in range(1, 31)]
    assert (gaps[0], gaps[1], gaps[13]) == (16, 14, 26) and max(gaps) == 26 and gaps.count(26) == 1
    assert repeats(plain4, 1) == 30
    pairs = Counter(zip(sheet4, sheet4[1:]))
    assert (pairs[("E", "E")], pairs[("T", "H")]) == (3, 2)
    print("Z340 round 3, TEST: 84 ends POINT (IN at 82-83 from cells 10 and 29), the summary border at 91 ends a word,",
          "counts per section at each stop, row-15 readings by column, six backward words by letter and cell;",
          "practice 1: 91 - p pairs at gap p, repeats", gaps[:2], "and", gaps[13], "at 14")


def ramp():
    """Round 4, the practice ramp (H33; design sections 2.1, 2.2,
    5.7). Practice 2 (stage 1, substitution, "A reply from the lighthouse") and Practice 3 (stage 2, homophonic
    substitution, "Night at the lighthouse") as data.js has them, and every number their screens say. Computed as
    the reference calculation does. Positions are 1-based, as on screen.
    Practice 2: 90 letters, 18 symbols (one per letter), none of the telegram's 50. E's symbol is the commonest (19,
    then 10). THE is in five places, always the same three symbols. On row 1 the THE slip clashes nowhere at 6 (ARE,
    THE reads only there) and 13 (THE reads in five places); it clashes at ten places because the third symbol is not
    E's and at one (8) because E's symbol is under T or H. q and z stand for M and D, as in Z408.
    Practice 3: 135 letters with all 50 symbols of the telegram, each for the same letter. The filled square (H) is the
    commonest (11, then 6); E's 19 are split over 8 symbols, at most 3 each. LIGHTHOUSE fits row 1 only at symbol 4
    (with one letter per symbol too); then THE reads in row 2 (column 7) and LIGHT in row 4 (column 12), and row 1
    reads TH?LIGHTHOUSE??, whose third symbol the slip leaves open. No symbol of Practice 2."""
    work = Path(__file__).resolve().parents[1]
    proto = work
    data = (proto/"data.js").read_text(encoding="utf-8")
    ink = (proto/"ink.js").read_text(encoding="utf-8")

    def paper(n):
        body = re.search(r"\n  %d: \{(.*?)\n  \}," % n, data, re.S).group(1)
        rows, cols = map(int, re.search(r"rows: (\d+), cols: (\d+)", body).groups())
        sheet = "".join(json.loads("[" + re.search(r"sheet: \[(.*?)\]\.join", body, re.S).group(1).strip().rstrip(",") + "]"))
        pairs = re.findall(r'"((?:\\.|[^"])+)": "([A-Z])"', re.search(r"key: \{(.*?)\},\n", body, re.S).group(1))
        kind = re.search(r'kind: "(\w+)"', body)
        return {"rows": rows, "cols": cols, "sheet": sheet, "key": {json.loads('"' + k + '"'): v for k, v in pairs},
                "text": re.search(r'text: "(.*?)"', body).group(1), "kind": kind and kind.group(1),
                "read in place": "order:" not in body and "target:" not in body}

    p2, p3, tele = paper(1), paper(2), paper(5)["key"]
    telegram = paper(5)["sheet"]
    assert len(tele) == 50 and len(telegram) == 195
    # ink.js: the IDs it draws as shapes (the others are drawn as letters), and the names of Practice 2's symbols.
    block = ink[ink.index("const parts = {"):ink.index("};", ink.index("const parts = {"))]
    parts = set(re.findall(r"(?:^|[\s,{])'((?:\\\\|\\'|[^'])+)':", block))
    names = json.loads(re.search(r"const names = (\{.*?\n  \});", ink, re.S).group(1))
    looks_like_letter = set("Yy|j[q^;:&")              # drawn shapes that look like a letter (calc LETTER_LIKE_SHAPES)

    # Practice 2 (stage 1).
    key2, sheet2 = p2["key"], p2["sheet"]
    plain2 = clean(p2["text"])
    assert (p2["kind"], p2["read in place"], p2["rows"], p2["cols"]) == ("sub", True, 6, 15)
    assert len(sheet2) == len(plain2) == 90 and "".join(key2[s] for s in sheet2) == plain2
    assert len(re.findall("[A-Z]+", p2["text"].upper())) == 25
    assert set(key2) == set(sheet2) and len(key2) == len(set(key2.values())) == 18   # one symbol per letter, both ways
    assert not set(key2) & set(tele)                    # nothing of Practices 3 and 4 (the telegram's 50)
    # Each ID is one character of the BMP: ink.js names its drawing 'letter'+charCodeAt(0). All are drawn as shapes.
    assert all(len(s) == 1 and ord(s) < 0x10000 for s in key2) and set(key2) <= parts
    # The ten shapes drawn for Practice 2 stand for its ten commonest letters; the eight others are ink.js shapes.
    new = {s for s in parts if ord(s) > 127}
    assert len(new) == 10 and new <= set(key2) and "".join(sorted(key2[s] for s in new)) == "".join(sorted("EHSITPLARN"))
    count2 = Counter(sheet2)
    e2 = next(s for s, l in key2.items() if l == "E")
    assert count2.most_common(1) == [(e2, 19)]
    assert sorted(count2.values(), reverse=True) == [19, 10, 7, 7, 7, 6, 6, 5, 5, 3, 3, 3, 2, 2, 2, 1, 1, 1]
    the2 = [m.start() for m in re.finditer("(?=THE)", plain2)]
    assert [(i//15 + 1, i % 15 + 1) for i in the2] == [(1, 13), (2, 5), (3, 11), (4, 8), (5, 7)]
    assert len({sheet2[i:i+3] for i in the2}) == 1
    row2 = sheet2[:15]
    assert plain2[:15] == "SHIPSARENEARTHE" and set(row2) <= new

    def slip2(at):
        """THE on row 1 from symbol `at`, after E: the reason it clashes and the cell the status marks, or the
        places THE reads afterwards (cell indexes from 0). Practice 2's rule is one letter, one symbol, both ways."""
        a, b, c = row2[at-1:at+2]
        if c != e2:
            return "third symbol not E's", [at + 2]
        if e2 in (a, b):
            return "E's symbol under T or H", [at + j for j in (0, 1) if row2[at-1+j] == e2]
        assert a != b
        found = {a: "T", b: "H", e2: "E"}
        return None, [k for k in range(len(sheet2) - 2) if all(found.get(sheet2[k+j]) == "THE"[j] for j in range(3))]
    slips2 = {at: slip2(at) for at in range(1, 14)}
    assert [at for at, (why, _) in slips2.items() if not why] == [6, 13]
    assert plain2[5:8] == "ARE" and slips2[6][1] == [5] and slips2[13][1] == the2
    assert Counter(why for why, _ in slips2.values() if why) == {"third symbol not E's": 10, "E's symbol under T or H": 1}
    assert slips2[8] == ("E's symbol under T or H", [8])
    # At 7, 9 and 10 both reasons hold; the status names the first, and marks only the third symbol.
    assert [at for at in range(1, 14) if slips2[at][0] == "third symbol not E's" and e2 in row2[at-1:at+1]] == [7, 9, 10]
    # Cells with a letter: E's 19, then 36 after THE at 13. The decoy at 6 writes T and H in pencil on 10 cells.
    at6 = {row2[5]: "T", row2[6]: "H"}
    assert (count2[e2], sum(count2[s] for s, l in key2.items() if l in "THE"), sum(count2[s] for s in at6)) == (19, 36, 10)
    # The desk fills the rest word by word: the words of the letter that add a letter, in order.
    known, fill = set("THE"), []
    for w in re.findall("[A-Z]+", p2["text"].upper()):
        if set(w) - known:
            fill.append(w)
            known |= set(w)
    assert fill == ["SHIPS", "ARE", "NEAR", "CAPE", "DEEP", "FOG", "LIGHT", "LAMP", "WELL", "MY"] and known == set(plain2)
    # q and z keep their Z408 letters (M, D). No shape stands for a letter it looks like; the Z13 and Z32 shapes
    # (0 ? [) go to letters seen once or twice. Five symbols look like letters: [ j q y |.
    z408 = json.loads((work/"tests/fixtures"/"z408.json").read_text(encoding="utf-8"))["key"]
    assert (key2["q"], key2["z"]) == (z408["q"], z408["z"]) == ("M", "D")
    looks = {"y": "Y", "|": "IL", "j": "TJ", "[": "LJ", "q": "Q", "0": "O", "?": "O"}
    assert all(l not in looks.get(s, "") for s, l in key2.items()) and all(count2[s] <= 2 for s in "0?[")
    assert sorted(set(key2) & looks_like_letter) == sorted("[jqy|")
    # The key list names Practice 2's symbols by shape, in both languages, and never calls a symbol a sign.
    assert set(names) == set(key2) and all(len(v) == 2 and all(v) and "sign" not in v[1] for v in names.values())

    # Practice 3 (stage 2).
    key3, sheet3 = p3["key"], p3["sheet"]
    plain3 = clean(p3["text"])
    assert (p3["kind"], p3["read in place"], p3["rows"], p3["cols"]) == ("homo", True, 9, 15)
    assert len(sheet3) == len(plain3) == 135 and "".join(key3[s] for s in sheet3) == plain3
    assert len(re.findall("[A-Z]+", p3["text"].upper())) == 36
    # The telegram's key, all 50 symbols, each for the same letter: Practice 4 uses the key built here.
    assert key3 == tele and set(sheet3) == set(tele) and not set(sheet3) & set(key2)
    count3 = Counter(sheet3)
    bars3 = sorted(count3.values(), reverse=True)
    assert count3.most_common(1) == [("#", 11)] and [s for s, l in tele.items() if l == "H"] == ["#"]
    assert bars3[:3] == [11, 6, 5] and max(bars3[3:]) == 4         # the figure: 11, 6, 5, the rest 4 or fewer
    assert bars3[:20] == [11, 6, 5, 4, 4, 4, 4, 4] + [3]*12 and sum(n <= 3 for n in bars3) == 42 and bars3.count(1) == 6
    e3 = sorted((count3[s] for s, l in tele.items() if l == "E"), reverse=True)
    assert plain3.count("E") == 19 and e3 == [3, 3, 3, 2, 2, 2, 2, 2]
    row3 = sheet3[:15]
    assert plain3[:15] == "THELIGHTHOUSEST" and row3 == "_#27>/#_#^Z)*6%"
    assert {s: [k+1 for k, x in enumerate(row3) if x == s] for s in set(row3) if row3.count(s) > 1} == {"#": [2, 7, 9], "_": [1, 8]}
    crib = "LIGHTHOUSE"

    def clash3(at):
        """story.js clash(): the first symbol under the slip that would take a second letter. The status names the
        two row-1 cells (where it got its first letter, where it would get the second) and the two letters."""
        win, first = row3[at-1:at-1+len(crib)], {}
        for j, (x, l) in enumerate(zip(win, crib)):
            if x in first and first[x][1] != l:
                return [at + first[x][0], at + j], first[x][1], l
            first.setdefault(x, (j, l))
        return None

    def strict(at):
        win = row3[at-1:at-1+len(crib)]
        return all(len({w for w, l in zip(win, crib) if l == c}) == 1 for c in crib) and \
            all(len({l for w, l in zip(win, crib) if w == x}) == 1 for x in win)
    clashes = {at: clash3(at) for at in range(1, 7)}
    assert [at for at, c in clashes.items() if not c] == [4] and [at for at in range(1, 7) if strict(at)] == [4]
    assert {at: c for at, c in clashes.items() if c} == {1: ([2, 7], "I", "O"), 2: ([2, 7], "L", "H"), 3: ([7, 9], "T", "O"),
                                                        5: ([7, 9], "G", "T"), 6: ([7, 9], "I", "H")}
    assert all(row3[a-1] == row3[b-1] == "#" for (a, b), _, _ in filter(None, clashes.values()))
    placed = {row3[3+j]: l for j, l in enumerate(crib)}

    def reads(found, word):
        return [k for k in range(len(sheet3) - len(word) + 1) if all(found.get(sheet3[k+j]) == c for j, c in enumerate(word))]
    assert len(placed) == 9 and sum(count3[s] for s in placed) == 40
    # Outside the slip: THE in row 2, columns 7-9 (stands on THE cape), and LIGHT from row 4, column 12 to row 5,
    # column 1 (to LIGHT the lamp).
    assert reads(placed, "THE") == [21] and divmod(21, 15) == (1, 6)
    assert reads(placed, "LIGHT") == [3, 56] and (divmod(56, 15), divmod(56 + 4, 15)) == ((3, 11), (4, 0))
    assert "".join(placed.get(s, "?") for s in row3) == "TH?LIGHTHOUSE??"
    # TH?: the third symbol (the circle with its top half filled) has no letter yet and is not the slip's E (symbol 13).
    # It is E: cells 3, 78 and 134. With E, 43 cells read; rows 6 and 9 still cannot confirm it there.
    assert row3[2] == "2" and "2" not in placed and key3["2"] == "E" and placed[row3[12]] == "E" and row3[12] != "2"
    assert [k+1 for k, s in enumerate(sheet3) if s == "2"] == [3, 78, 134] and telegram.count("2") == 4
    guessed = dict(placed, **{"2": "E"})
    assert sum(count3[s] for s in guessed) == 43
    assert ["".join(guessed.get(s, "?") for s in sheet3[r*15:(r+1)*15]) for r in (5, 8)] == ["??E???O??I?????", "?????H??U??I?E?"]
    # Symbols that look like letters: the 23 drawn as a letter and Y ^ ; : & (28). In row 1, the caret (O) and the Z (U).
    lettery = {s for s in set(sheet3) if s not in parts or s in looks_like_letter}
    assert len(lettery) == 28 and len(set(sheet3) - parts) == 23
    assert [(k+1, s, key3[s]) for k, s in enumerate(row3) if s in lettery] == [(10, "^", "O"), (11, "Z", "U")]
    # The desk fills the rest word by word: the words that add a symbol, in order.
    known, at, fill = set(guessed), 0, []
    for w in re.findall("[A-Z]+", p3["text"].upper()):
        if set(sheet3[at:at+len(w)]) - known:
            fill.append(w)
            known |= set(sheet3[at:at+len(w)])
        at += len(w)
    assert fill == ["STANDS", "ON", "CAPE", "EVERY", "EVENING", "GO", "UP", "THE", "STAIRS", "TO", "LAMP", "TONIGHT",
                    "FOG", "OVER", "WAVES", "BY"] and known == set(tele)
    # Practice 4 (the telegram, same key): its row 1 read across with the key, for the guess "will it read across?".
    assert "".join(tele[s] for s in telegram[:8]) == "PEABNCFL"

    # The design's numbers (practice_ramp_data.json, from practice_ramp_calc.py): the papers were pasted from its
    # data_js_snippet as they are, and ink.js draws and names Practice 2's symbols as it does. Skipped where the
    # design folder is not next to this one (a copy of the checks).
    calc = work / "tests/fixtures" / "practice_ramp_data.json"
    if calc.exists():
        d = json.loads(calc.read_text(encoding="utf-8"))
        drawn = dict(re.findall(r"""'([^\x00-\x7f])':'(<path [^']*/>)'""", block))
        assert d["data_js_snippet"] in data
        assert drawn == d["practice2"]["new_shapes_svg"] and names == d["practice2"]["names"]
    else:
        print("practice_ramp_data.json not found: the paste check was skipped")
    print(f"Practice ramp (round 4): Practice 2, 90 letters on 18 symbols, E {count2[e2]} then 10, THE slip free at 6 and 13;",
          f"Practice 3, 135 letters on the telegram's 50, H {count3['#']} then {bars3[1]}, E on {len(e3)} symbols,",
          "LIGHTHOUSE only at 4, then", "".join(placed.get(s, "?") for s in row3))


def round4_facts():
    """Round 4 (TEST): the numbers that round 4's new lines state, from the data and the prototype's files.
    H22 (S1): Z408's row 1 repeats symbols 2 and 9 and symbols 4 and 6 under the KILL slip at symbol 6 (story.js twins:
    the slip's symbols whose twin comes earlier in row 1), so with I first the row opens I L?K? KILL. H26 (S1): the
    Hardens' solution reached the Chronicle 8 days after the postmark (7/31 to 8/8) and 6 days after the cipher was
    printed there (8/2; archive.js). H6 (T4b): read 10 rows high, the first section breaks at letter 10 (AAN) and the
    next word's place reads TRYING, a word of the letter (clues.js chance); no other height from 6 to 12 has such a word
    in its first 17 letters. H21 (T4b): in the second section the diagonal goes down one row a letter and from row 18
    back to row 10, so it passes row 10 every nine letters (table.js says so at 301). H28 (b) (T4b): Z340's row 1 read
    across with the key gives IRONCAOOI, nine symbols. H10 (T4b): 19 = 17 + 2, the finale's 17 columns."""
    work = Path(__file__).resolve().parents[1]
    root, proto = work / "tests/fixtures", work
    story = (proto/"story.js").read_text(encoding="utf-8")
    table = (proto/"table.js").read_text(encoding="utf-8")
    archive = (proto/"archive.js").read_text(encoding="utf-8")
    data = (proto/"data.js").read_text(encoding="utf-8")
    # H22: the pairs of the second KILL hint.
    z408 = json.loads((root/"z408.json").read_text(encoding="utf-8"))
    ct, key408 = z408["ct"], z408["key"]
    row1, answer = ct[:17], 6
    twins = sorted([row1.index(ct[i]) + 1, i + 1] for i in range(answer-1, answer+3) if row1.index(ct[i]) < answer-1)
    assert twins == [[2, 9], [4, 6]], twins
    assert "".join(key408[c] for c in ct[answer-1:answer+3]) == "KILL" and key408[ct[0]] == "I"
    # Row 1 with I first and KILL at 6: every symbol of the slip writes its letter wherever it stands in row 1.
    slip = ct[answer-1:answer+3]
    opening = "".join("I" if i == 0 else key408[row1[i]] if row1[i] in slip else "?" for i in range(9))
    assert opening == "IL?K?KILL", opening
    assert "'番目と'+b1+'番目、'+a2+'番目と'+b2+'番目が同じ記号だよ" in story and "ct.slice(0,17).indexOf" in story
    # H26: the strip of days (story.js dates and received, archive.js reports: the first report is the printing).
    day = lambda v: int(datetime.date(*map(int, v.split("."))).toordinal())
    mailed = re.search(r"const dates=\['(\d{4}\.\d\d\.\d\d)'", story).group(1)
    received = re.search(r"const received='(\d{4}\.\d\d\.\d\d)'", story).group(1)
    printed = re.search(r"return \[\s*\['(\d{4}\.\d\d\.\d\d)'", archive).group(1)
    assert (mailed, printed, received) == ("1969.07.31", "1969.08.02", "1969.08.08")
    assert day(received) - day(mailed) == 8 and day(received) - day(printed) == 6
    assert "2人の回答は、8日後の1969年8月8日にクロニクル紙に届きました。" in story and "Eight days later, on August 8, 1969" in story
    # The finale (z340_readorder.tsv).
    with (root/"z340_readorder.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(DictReader(f, delimiter="\t", quoting=QUOTE_NONE))
    cells, key = [None]*340, {}
    for row in rows:
        cells[(int(row["row"])-1)*17 + int(row["col"])-1] = row["symbol"]
        key[row["symbol"]] = row["letter"]
    s, pt = "".join(cells), "".join(row["letter"] for row in rows)
    read = lambda i: key[s[i]]
    # H28 (b): row 1 across.
    assert "".join(read(i) for i in range(9)) == "IRONCAOOI"
    # H6: heights 6 to 12 of the first section, as clues.js heights() and chance() read them.
    text6 = re.search(r'\n  6: \{.*?text: "(.*?)"', data, re.S).group(1)
    words = re.findall("[A-Za-z]+", text6)
    vocabulary, ends, n = {w.upper() for w in words}, set(), 0
    for w in words:
        n += len(w)
        ends.add(n)
    found = {}
    for h in range(6, 13):
        at = lambda k: read((k % h)*17 + (2*k) % 17)
        good = 0
        while good < 153 and at(good) == pt[good]:
            good += 1
        start, first, word_found = 0, "", ""
        for k in range(17):
            if k + 1 not in ends:
                continue
            word = "".join(at(start+i) for i in range(k + 1 - start))
            if k >= good and not first:
                first = word
            elif start > good and not word_found and word in vocabulary:
                word_found = word
            start = k + 1
        found[h] = (good + 1 if good < 153 else None, first, word_found)
    assert found[10] == (10, "AAN", "TRYING") and found[9] == (None, "", ""), found
    assert all(not found[h][2] for h in range(6, 13) if h != 10), found
    assert "TRYING" in vocabulary and pt.index("TRYING") > 17
    # H21: the second section's diagonal (rows 10-18): one row down a letter, row 18 back to row 10.
    diag = path(9, 17)
    rows9 = [i // 17 for i in diag]
    assert all((b - a) % 9 == 1 for a, b in zip(rows9, rows9[1:])) and rows9[:2] == [0, 1]
    assert [k for k, r in enumerate(rows9) if r == 0] == list(range(0, 153, 9))
    assert "斜めの道は1字ごとに1行ずつ下がり、18行目の次は10行目に戻ります。そのため、9文字ごとに10行目を通ります。" in table
    # H10: the finale's width and its gap.
    assert re.search(r"\n  6: \{.*?cols: 17", data, re.S) and 19 == 17 + 2
    print("Round 4, TEST: Z408 row 1 twins [2,9] and [4,6] (I L?K? KILL), 8 and 6 days to the Hardens' solution,",
          "TRYING at 10 rows only (after AAN), row 10 every nine letters, IRONCAOOI across")


def key_archive(proto=None):
    """Round 4, second half (K, checked in KT): the keys of the solved letters in the archive (key archive design 3.5,
    4 and 7.3), from the prototype's own data and words. Z408 (story.js z408, the same as tests/fixtures/z408.json): 54
    symbols for 23 letters, no J, Q or Z; E has seven symbols, none used more than nine times; the commonest symbol, q
    (16 times), stood for M; K has one symbol, /. The guess's three moves (I on the first symbol, KILL where its letters
    read KILL again elsewhere, LIKE on symbols 2-5) set seven symbols, {9, /, U, B, %, P, Z}, each as the key does, and
    story.js hands those to the archive to frame (CaseNight.z408.crib, D5). Z340 (data.js PAPERS[6]): 63 symbols, as
    the background window says, all of them in the first nine rows, and 37 repeats at gap 19 (the How tab); its 21
    letters and its six symbols each for E and T are left to the table, never to the words (R03). The words of the key
    pages (archive.js): Z408's three points with 54, 23, 7, 9 and 16, Z340's one with 63 and 26, and none of 21, six
    each or 24; in English no sign(s) (A3) and no AI (R26). This checks the data against the words, not the facts (R03).
    proto: another copy of the prototype (the one saved before K, to see this fail there)."""
    work = Path(__file__).resolve().parents[1]
    proto = Path(proto) if proto else work
    story = (proto/"story.js").read_text(encoding="utf-8")
    archive = (proto/"archive.js").read_text(encoding="utf-8")
    table = (proto/"table.js").read_text(encoding="utf-8")
    data = (proto/"data.js").read_text(encoding="utf-8")
    # Z408 as story.js holds it, the same as the data it was made from.
    ct = json.loads(re.search(r'\n    ct:("(?:[^"\\]|\\.)*"),\n', story).group(1))
    key = json.loads(re.search(r'\n    key:(\{.*?\})\n', story).group(1))
    z408 = json.loads((work/"tests/fixtures"/"z408.json").read_text(encoding="utf-8"))
    assert ct == z408["ct"] and key == z408["key"] and len(ct) == 408
    count = Counter(ct)
    letters = set(key.values())
    assert set(ct) == set(key) and len(key) == 54 and len(letters) == 23 and not letters & set("JQZ")
    e_signs = [c for c in key if key[c] == "E"]
    assert len(e_signs) == 7 and max(count[c] for c in e_signs) == 9
    top = count.most_common(2)
    assert top[0] == ("q", 16) and top[1][1] < 16 and key["q"] == "M"
    assert [c for c in key if key[c] == "K"] == ["/"]
    # The guess (story.js word, firstI, settles, answer, fit, wordAt): I on the first symbol; KILL at the first place in
    # row 1 where its letters agree with that I and read KILL somewhere else too; LIKE on symbols 2-5.
    first_i, word, fit, word_at = ct[0], "KILL", "LIKE", 1

    def settles(at):
        seen = {first_i: "I"}
        for s, letter in zip(ct[at-1:at+3], word):
            if seen.get(s, letter) != letter:
                return False
            seen[s] = letter
        return any(i != at-1 and all(seen.get(ct[i+j]) == word[j] for j in range(4)) for i in range(len(ct)-3))
    answer = next(a for a in range(1, 15) if settles(a))
    settled = {first_i: "I", **{ct[answer-1+j]: c for j, c in enumerate(word)}, **{ct[word_at+j]: c for j, c in enumerate(fit)}}
    assert answer == 6 and set(settled) == set("9/UB%PZ") and all(key[s] == c for s, c in settled.items()), (answer, settled)
    assert sorted(settled.values()) == sorted("IIIKLLE")
    assert "const word='KILL',firstI=z408.ct[0];" in story and "fit='LIKE',wordAt=1;" in story
    assert "crib:[...settled.keys()]" in story and "mine=crib.includes(c)" in archive
    # Z340 as data.js holds it.
    found = re.search(r"\n  6: \{.*?sheet: \[(.*?)\]\.join\(\"\"\),\s*key: \{(.*?)\}", data, re.S)
    sheet = "".join(json.loads("[" + found.group(1).strip().rstrip(",") + "]"))
    key340 = json.loads("{" + found.group(2).strip().rstrip(",") + "}")
    assert len(sheet) == 340 and set(sheet) == set(key340) and len(key340) == 63
    assert "記号の種類は解読チームの数え方で63です" in table and "of 63 kinds in the solvers’ transcription" in table
    assert set(sheet[:9*17]) == set(key340) and repeats(sheet, 19) == 37
    by_letter = Counter(key340.values())
    assert len(by_letter) == 21 and by_letter["E"] == by_letter["T"] == 6 and Counter(sheet).most_common(1) == [("+", 24)]
    # The words on the key pages: archive.js, the lines of its two keys.
    points = re.search(r"const points=z408\?\[(.*?)\];\n", archive, re.S)
    assert points, "archive.js has no points for the keys"
    z408_points, z340_points = points.group(1).split("]:[")
    for words in ("54種類", "23種類", "（J・Q・Zは出てこない）", "Eを表す記号は'+nb('7種類')", "9回", "16回", "はMを表す", "Kを表す記号は'+nb('1種類')",
                  "54 kinds of symbols stand for 23 letters", "E has seven symbols, none used more than nine times", "(16 times) stands for M",
                  "K has only one symbol"):
        assert words in z408_points, words
    assert "63種類" in z340_points and "26種類" in z340_points and "There are 63 kinds of symbols" in z340_points
    assert z340_points.count("t(") == 1 and z408_points.count("t(") == 3
    assert "'間隔19')+'の山（'+nb('37回')" in archive and "chose the peak at gap 19 (37 repeats)" in archive
    assert "最初の'+nb('9行')+'には'+nb('63種類')+'の記号がすべて出てくる" in archive and "All 63 kinds of symbols appear in the first nine rows" in archive

    # The strings of a piece of code, comments left out; english=True keeps those without Japanese.
    def literals(code, english=False):
        code = "\n".join(line for line in code.split("\n") if not line.lstrip().startswith("//"))
        found = re.findall(r"'((?:[^'\\\n]|\\.)*)'", code)
        return [s for s in found if not re.search("[　-鿿＀-￯]", s)] if english else found
    # R03: the numbers counted only in the data stay out of what the pages say, in either language.
    said = " ".join(literals(archive))
    for words in ("21種類", "21 letters", "21 kinds", "6種類", "six kinds", "six symbols each", "six symbols for", "24回", "24 times"):
        assert not re.search(r"(?<!\d)" + re.escape(words), said), words
    # English on the key pages: the strings of archive.js and of the two Solution tabs (story.js result, table.js
    # keyResult). No sign(s) for the symbols (A3) and no AI (R26): words at their boundaries, so that pairs or AFRAID
    # do not count.
    english = literals(archive, True) + literals(re.search(r"\n  function result\(t,brief\)\{.*?\n  \}\n", story, re.S).group(0), True) + \
        literals(re.search(r"\nfunction keyResult\(i\)\{.*?\n\}\n", table, re.S).group(0), True)
    words = " ".join(english)
    assert "has been added to the archive" in words and "How it was solved" in words
    assert not re.search(r"\bsigns?\b", words, re.I) and not re.search(r"\bAI\b", words), re.findall(r".{30}\b(?:signs?|AI)\b.{10}", words, re.I)
    print("Keys in the archive: Z408 54 symbols / 23 letters, E 7 (at most 9 times), q 16 = M, K only /; the guess sets",
          "".join(sorted(settled)), "(KILL at", str(answer) + "); Z340 63 symbols, all in rows 1-9, 37 at gap 19; 21 letters and",
          "E, T 6 each stay out of the words; no sign(s) or AI in English")


def round4c_static(proto=None):
    """Round 4, second half, FA and FB: what can be read from the prototype's code. The numbers in digits (V2-03): no
    一つ, 二つ, 一語, 二語, ひとつ or 例えば in the Japanese strings, the other letters' badge says 解読済 like the other
    badges. The number and its unit kept whole (V2-02): table.js and story.js hold one and the same unitRun (H29), longer
    units before shorter (組目 before 組, 日前 before 日), with 番, 月, 語 and 字, and dates and ranges whole; the dates
    of the exceptions' sources are kept whole in the HTML; the other letters get the desk's keepUnits (FB). 306's name before it is reached is "Six symbols" (V3-7, A3).
    Only "filled" stays on one line with its chip in English (V3-10). The CSS: the chosen scene's name kept inside its
    box (V3-2), the welcome box's text spans only (V2-02), the enlarged paper from its first column (FB). The heads of
    the pairs drawn as two lines have their numbers (V1-7), the key desk's delayed line stops with the page (V4-2), the
    scans' buttons have ids (V4-1) and the window's status line is emptied (V4-3)."""
    work = Path(__file__).resolve().parents[1]
    proto = Path(proto) if proto else work
    read = lambda name: (proto / name).read_text(encoding="utf-8")
    table, story, post, archive, clues, ink, css = (read(n) for n in ("table.js", "story.js", "post.js", "archive.js", "clues.js", "ink.js", "table.css"))
    code = lambda text: "\n".join(line for line in text.split("\n") if not line.lstrip().startswith("//"))
    japanese = " ".join(re.findall(r"'((?:[^'\\\n]|\\.)*)'", " ".join(code(x) for x in (table, story, post, archive, clues))))
    for word in ("一つ", "二つ", "三つ", "一語", "二語", "ひとつ", "ふたつ", "例えば"):
        assert word not in japanese, word
    assert "t('解読済 ','Solved ')" in post and "解読済み '" not in post
    # The gaps tried, in full-width parentheses, and the replay's band with its unit next to the number (FA, V2-03).
    assert "t('（'+items.length+'）',' ('+items.length+')')" in table and "t('間隔','GAP ')+p+'  ·  '+counts[p-1]+t('回',' REPEATS')" in table
    runs = [re.search(r"const unitRun=(/.*?/g);", x).group(1) for x in (table, story)]
    assert runs[0] == runs[1], runs
    units = re.search(r"\(\?:文字目\|(.*?)\)/g", runs[0]).group(1).split("|")
    for a, b in (("組目", "組"), ("日前", "日"), ("日後", "日"), ("番目", "番"), ("字目", "字"), ("本目", "本"), ("つ目", "つ")):
        assert a in units and b in units and units.index(a) < units.index(b), (a, b)
    assert {"番", "月", "語", "字"} <= set(units) and runs[0].startswith("/\\d+年\\d+月(?:\\d+日)?|\\d+月\\d+日|(?:\\d+[〜～・])?"), runs[0]
    pattern = re.compile(runs[0][1:-2])
    for text, kept in (("2020年12月5日に", "2020年12月5日"), ("10〜18行目の区画", "10〜18行目"), ("82・83文字目", "82・83文字目"),
                       ("2組目から", "2組目"), ("17日前に", "17日前"), ("41→42番", "42番"), ("6語は", "6語")):
        assert pattern.search(text).group(0) == kept, (text, pattern.search(text).group(0))
    assert table.count('<span class="unbroken">2020年12月5日</span>') == 2 and table.count('<span class="unbroken">2020年12月4日</span>') == 1
    # The other letters keep their units as the key desk does (FB): the desk lends keepUnits to both.
    assert "t,play,announce,keepUnits,done:saved.posts," in table and post.count("const keep=el=>{if(el&&ctx.keepUnits)ctx.keepUnits(el)};") == 2
    assert "t('6字の並び','Six symbols')" in table and "t('6字の並び','Six letters')" not in table
    assert "nameSign('the circle with its top half filled" not in table and table.count("the circle with its top half '+nameSign('filled ','2')") == 2
    assert re.search(r"#scenes select\{[^}]*contain:paint", css) and ".welcomePath>span{display:grid" in css and ".welcomePath span{" not in css
    assert re.search(r"#gridBox\.enlarged\{[^}]*justify-items:start", css) and re.search(r"#gridBox\.enlarged \.chart\{[^}]*padding-inline:14px", css)
    assert "tips.push([-TAG," in ink and "tips.push([w+TAG," in ink and "if(tips.length<2)return drawn;" in ink and "'<g class=\"pairTags\">'" in ink and ".traces .pairTags text{fill:Highlight}" in css
    assert "KeyDesk.stop();" in table and "function stop(){clearTimeout(fillTimer);fillTimer=0;fillDialog?.();fillDialog=null}" in post
    assert "id=\"caseScan'+i+'-'+part+'\"" in story
    assert "hush:hushBox" in table and "desk?.hush?.()" in archive and "setTimeout(hushBox,7000)" in table
    print("Round 4c: digits for one and two; one unitRun in table.js and story.js with 番, 月, 語, 字, dates and ranges; 306 Six symbols; filled with its chip; the scene list, the welcome box and the enlarged paper in CSS; numbers at the heads; the key desk stops; scans with ids; the status line emptied")


def round4_finish(proto=None):
    """Round 4, second half, the finish (F): the three small points the last check left to Nagisa. The report of
    1969.11.12 (archive.js reports): which day the Chronicle printed it is not certain (the solvers' paper gives the
    12th in its text, the 13th under a figure), so the line speaks of the papers of the 12th and 13th, not of the
    Chronicle alone, and its date is the first of them, four days after Z340's postmark (story.js dates). The keys'
    shelf (archive.js keyShelf): a key just added has New only, and Last viewed once New is gone. The hover looks
    (table.css, story.css, post.css, clues.css): every rule with :hover is inside @media (hover:hover), so that a tap on
    a touch screen leaves no look behind; the only others are a focus look that names :hover too (:focus:hover) and the
    touch screens' own @media (hover:none). The looks split from a hover (the title's and the marker's focus, a chosen
    cell, the first E chosen) stay outside any @media, with the same declarations as their hover halves.
    proto: another copy of the prototype (the one saved before F, to see this fail there)."""
    work = Path(__file__).resolve().parents[1]
    proto = Path(proto) if proto else work
    read = lambda name: (proto / name).read_text(encoding="utf-8")
    archive, story = read("archive.js"), read("story.js")
    # The report of 1969.11.12, four days after Z340's postmark, the first day of the papers it names.
    row = re.search(r"\['1969\.11\.12',t\('手紙を報道','A letter makes the news'\),t\('((?:[^'\\]|\\.)*)','((?:[^'\\]|\\.)*)'\)", archive)
    assert row, "archive.js has no report of 1969.11.12"
    ja, en = row.groups()
    dates = re.findall(r"'(\d{4}\.\d\d\.\d\d)'", re.search(r"const dates=\[(.*?)\];", story).group(1))
    day = lambda v: datetime.date(*map(int, v.split("."))).toordinal()
    assert dates[1] == "1969.11.08" and day("1969.11.12") - day(dates[1]) == 4, dates
    assert "Z340の投函から4日後の11月12日から13日にかけて" in ja and "新聞各紙" in ja and "クロニクル紙に届いた手紙" in ja and "クロニクル紙は" not in ja, ja
    assert "Four days after Z340 was mailed" in en and "newspapers" in en and "November 12 and 13" in en and "the Chronicle reported" not in en, en
    # The keys' shelf: one tag to a key.
    shelf = re.search(r"\n  function keyShelf\(t,current,seen=-1\)\{.*?\n  \}\n", archive, re.S).group(0)
    assert "(arrived.has(i)?pause(t)+'<small class=\"newTag\">'" in shelf and "(i===seen&&!arrived.has(i)?pause(t)+'<small class=\"lastSeen\">'" in shelf, shelf

    def rules(css):
        """(the at-rules around it, its selectors, its declarations) for every style rule, comments left out."""
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        stack, found, text = [], [], ""
        for ch in css:
            if ch == "{":
                stack.append(text.strip())
                text = ""
            elif ch == "}":
                if text.strip() and stack:
                    found.append((tuple(stack[:-1]), stack[-1], text.strip()))
                text = ""
                if stack:
                    stack.pop()
            else:
                text += ch
        assert not stack, stack
        return found

    def selectors(text):
        """The selectors of a list, split at the commas outside parentheses."""
        out, depth, now = [], 0, ""
        for ch in text:
            depth += (ch == "(") - (ch == ")")
            if ch == "," and not depth:
                out.append(now.strip())
                now = ""
            else:
                now += ch
        return out + [now.strip()]
    media = lambda outer, feature: any(a.startswith("@media") and re.search(r"\(\s*hover\s*:\s*" + feature + r"\s*\)", a) for a in outer)
    inside, others, outside = Counter(), [], []
    for name in ("table.css", "story.css", "post.css", "clues.css"):
        for outer, head, body in rules(read(name)):
            for one in selectors(head):
                if ":hover" not in one:
                    continue
                if media(outer, "hover"):
                    inside[name] += 1
                elif media(outer, "none") or ":focus:hover" in one:
                    others.append(one)
                else:
                    outside.append((name, one, body))
    assert not outside, outside
    assert sorted(others) == ["#postChoices button:hover", "#response .readChoice:hover", ".twoBars>button:focus:hover"], others
    table = rules(read("table.css"))
    top = {(head, body) for outer, head, body in table if not outer}
    hovered = {(head, body) for outer, head, body in table if media(outer, "hover")}
    for still, hover, body in (("#titleHome:focus-visible", "#titleHome:hover", "background:#14282ed9;color:#fff4d9"),
                               ("#deskMarker:focus-visible", "#deskMarker:hover", "background:#19434b;color:#fff3ce"),
                               (".cell.selected .ink-ring", ".cell:hover .ink-ring", "stroke:#a53624;stroke-width:1.7;fill:#fdda8499"),
                               ("#deck #gridBox .eePlace.eeStart .ink-ring", "#deck #gridBox .eePlace:hover .ink-ring", "fill:#ffdf87;stroke:#8e3118;stroke-width:2")):
        assert (still, body) in top and (hover, body) in hovered, (still, hover)
    assert ("button:not(:disabled):hover", "filter:brightness(1.09)") in hovered and \
        ("button:not(:disabled):where(:not([aria-pressed=true])):hover", "background-color:#fbda97") in hovered
    print("Round 4, finish: the report of 1969.11.12 names the papers of the 12th and 13th (4 days after 1969.11.08); one tag to a key on the shelf;",
          "every :hover in @media (hover:hover) (" + ", ".join(f"{k} {v}" for k, v in inside.items()) + "), besides a focus look and (hover:none);",
          "the focus and chosen looks split from them kept")


if __name__ == "__main__":
    historical()
    practice()
    finale_round2()
    finale_round3()
    round3_facts()
    ramp()
    round4_facts()
    key_archive()
    round4c_static()
    round4_finish()
