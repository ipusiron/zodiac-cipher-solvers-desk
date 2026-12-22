/* Day140 desk details. No game writes, DOM changes, sound or automatic startup.
   Use as a classic script, paste after a statement, or require it in Node. */
;(function (root) {
  'use strict';
  const KEY = 'hlo.solverstable.preview.1.desk.v1';
  const PRACTICE = [4, 1, 2, 5], CASE = [0, 1, 2, 3], POST = [0, 1, 2];
  const FIELDS = ['started', 'seconds', 'opened'];
  const CHAPTER = ['find', 'fold', 'read', 'done'];
  const WARNING = Object.freeze({
    ja: '追加の記録は、この画面を閉じると残りません。',
    en: 'Extra details won’t be kept after you close this page.'
  });
  const list = x => Array.isArray(x) ? x : [];
  const generationOf = x => typeof x?.generation === 'string' && /^[a-zA-Z0-9_-]{1,96}$/.test(x.generation) ? x.generation : null;
  const validSeconds = n => Number.isFinite(n) && n >= 0 && n <= Number.MAX_SAFE_INTEGER / 1000;
  const union = (a,b) => [...new Set([...a,...b])];
  const difference = (a,b) => a.filter(id => !b.includes(id));

  function validDate(text) {
    if (typeof text !== 'string' || !/^[0-9]{4}-[0-9]{2}-[0-9]{2}$/.test(text)) return false;
    const [y,m,d] = text.split('-').map(Number);
    const leap = y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0);
    return y > 0 && d > 0 && d <= [0,31,leap ? 29 : 28,31,30,31,30,31,31,30,31,30,31][m];
  }
  function localDate(date) {
    const two = n => String(n).padStart(2,'0');
    const value = [date.getFullYear(),two(date.getMonth()+1),two(date.getDate())].join('-');
    return validDate(value) ? value : null;
  }
  function formatTime(seconds, lang = 'ja') {
    if (!validSeconds(seconds)) return null;
    const min = Math.floor(seconds / 60), hours = Math.floor(min / 60), rest = min % 60;
    if (lang === 'en') {
      if (!min) return 'Under a minute';
      if (!hours) return 'About ' + min + ' min';
      return 'About ' + hours + ' h' + (rest ? ' ' + rest + ' min' : '');
    }
    if (!min) return '1分未満';
    if (!hours) return '約' + min + '分';
    return '約' + hours + '時間' + (rest ? rest + '分' : '');
  }
  function caseId(view) {
    switch (view?.at) {
      case 'papers': return Number.isInteger(view.parts) && view.parts >= 1 && view.parts <= 7 ? 0 : null;
      case 'crib': case 'hardens': return 0;
      case 'hold': case 'return': return 1;
      case 'name': case 'nameNote': return 2;
      case 'letter': case 'map': return 3;
      default: return null;
    }
  }
  function area(view) {
    if (view.phase === 'case' || view.phase === 'post') return view.phase;
    if (view.phase === 'key') return [1,2].includes(view.stage) ? 'practice' : null;
    if (!CHAPTER.includes(view.phase)) return null;
    if (view.stage === 6) return 'finale';
    return [4,5].includes(view.stage) ? 'practice' : null;
  }
  // Work on the already restored game state. Never keep a reference to a mutable array.
  function facts(saved) {
    // A restored null date is a completed chapter with no known day (R11).
    const done = list(saved.done).filter(d => d?.date === null || validDate(d?.date));
    const mask = saved.stamps;
    return {
      practices: PRACTICE.filter(id => done.some(d => d.id === id)),
      posts: POST.filter(id => list(saved.posts).includes(id)),
      stamps: CASE.filter(i => Number.isInteger(mask) && mask >= 0 && mask <= 15 && (mask & (1 << i))),
      finaleDone: done.some(d => d.id === 6),
      finale: done.find(d => d.id === 6)?.date || null
    };
  }
  function remember(before, after) {
    return {
      practices: union(before.practices, after.practices),
      stamps: union(before.stamps, after.stamps),
      posts: union(before.posts, after.posts),
      finaleDone: before.finaleDone || after.finaleDone,
      finale: before.finale || after.finale
    };
  }
  function changes(action, before, after, opened) {
    const events = [];
    const add = (type,id) => events.push({type,id,first:true});
    if (action === 'open' && opened !== null) add('letter',opened);
    if (action === 'finish' || action === 'solve') {
      const route = action === 'finish' ? [4,5] : [1,2];
      for (const id of difference(after.practices,before.practices)) {
        if (route.includes(id)) add('practice',id);
      }
      if (action === 'finish' && !before.finaleDone && after.finaleDone) add('dawn',6);
    }
    if (action === 'stamp') for (const id of difference(after.stamps,before.stamps)) add('stamp',id);
    if (action === 'win') for (const id of difference(after.posts,before.posts)) add('post',id);
    return events;
  }

  // Persist only these six fields. A generation identifies a play history, not a user.
  function fresh(legacy, generation) {
    return {version:1, generation:generation || Date.now().toString(36) + '-' + Math.random().toString(36).slice(2),
      started:null, seconds:0, opened:[], unknown:legacy ? [...FIELDS] : []};
  }
  function decode(raw) {
    let x;
    try { x = JSON.parse(raw); } catch { return null; }
    if (x?.version !== 1 || !generationOf(x)) return null;
    const unknown = new Set(Array.isArray(x.unknown) && x.unknown.every(k => FIELDS.includes(k))
      ? x.unknown : FIELDS);
    if (!validDate(x.started)) unknown.add('started');
    if (!validSeconds(x.seconds)) unknown.add('seconds');
    const opened = CASE.filter(i => list(x.opened).includes(i));
    if (!Array.isArray(x.opened) || x.opened.some(id => !CASE.includes(id))) unknown.add('opened');
    if (opened.length === 4) unknown.delete('opened');
    return {version:1, generation:x.generation, started:unknown.has('started') ? null : x.started,
      seconds:validSeconds(x.seconds) ? Math.floor(x.seconds * 1000 + 0.00001) / 1000 : 0,
      opened, unknown:[...unknown]};
  }

  function create(options = {}) {
    const {saved = {}, win = root, doc = win.document, now = () => win.performance.now(),
      today = () => new Date(), onFirst = () => {}, onWarning = () => {}} = options;
    const existing = saved.intro === true || saved.resumeCase === true;
    let known = facts(saved), screen = {}, serial = 0, stopped = false, stale = false;
    let db, memory = false, raw = null, last = null, pending = 0, timer = null;
    let pageHidden = false, blurred = false, retryErase = false;
    const blockers = new Set(), off = [];
    function warn() {
      if (memory) return;
      memory = true;
      onWarning(WARNING);
    }
    try {
      db = options.storage === undefined ? win.localStorage : options.storage;
      raw = db.getItem(KEY);
    } catch { warn(); }
    // Before the first reset only the extra record may have a generation. From then
    // on the main generation wins, including after removal of an old record failed.
    const generation = generationOf(saved);
    const restored = existing && decode(raw);
    const loaded = restored && (!generation || restored.generation === generation) ? restored : null;
    let data = loaded || fresh(existing,generation);
    let initialized = existing, dirty = !loaded;
    function unknown(k) {
      if (!data.unknown.includes(k)) { data.unknown.push(k); dirty = true; }
    }
    function addLetter(id) {
      if (!CASE.includes(id) || data.opened.includes(id)) return null;
      data.opened.push(id);
      data.opened.sort((a,b) => a-b);
      if (data.opened.length === 4) data.unknown = data.unknown.filter(k => k !== 'opened');
      dirty = true;
      return id;
    }
    // The legacy mask can contain automatic stamps. Only direct evidence counts.
    const legacyView = existing ? caseId(saved.caseView) : null;
    function useEvidence() {
      if (!data.unknown.includes('opened')) return;
      addLetter(legacyView);
      if (known.finaleDone) addLetter(1);
    }
    useEvidence();
    function checkDates() {
      if (known.finale && data.started && data.started > known.finale) {
        data.started = null;
        unknown('started');
        dirty = true;
      }
    }
    checkDates();

    function disarm() {
      if (timer !== null) win.clearInterval(timer);
      timer = null;
      last = null;
    }
    function retire(revoked) {
      disarm();
      stopped = true;
      stale = revoked;
      serial++;
      pending = 0;
      for (const remove of off.splice(0)) remove();
      if (revoked) {
        known = facts({});
        data.started = null;
        data.opened = [];
        data.seconds = 0;
        data.unknown = [];
        initialized = false;
      }
    }
    // Compare against the generation captured before the first game save.
    // If a peer has advanced the clock, its interval wins over our overlapping delta.
    function refresh() {
      if (stopped) return false;
      // Check the main record even when our own key looks unchanged. A tab can
      // miss a storage event or resume between resetting the two keys (R13).
      try {
        if (options.isCurrent && !options.isCurrent()) { retire(true); return false; }
      } catch { warn(); return true; }
      if (memory) return true;
      let current;
      try { current = db.getItem(KEY); } catch { warn(); return true; }
      if (current === raw) return true;
      const peer = decode(current);
      // Two title pages may have opened before the first-ever desk write.
      // Adopt that initial write only while we have no generation on disk.
      if (raw === null && peer && (!generation || generation === peer.generation) && last === null && !pending) {
        raw = current;
        data = peer;
        initialized = true;
        dirty = false;
        useEvidence();
        checkDates();
        return true;
      }
      if (!peer || peer.generation !== data.generation) {
        retire(true);
        return false;
      }
      raw = current;
      if (peer.seconds !== data.seconds) {
        data.seconds = Math.max(peer.seconds,data.seconds);
        pending = 0;
        if (last !== null) last = now();
      }
      if (peer.started !== data.started) {
        data.started = null;
        unknown('started');
      }
      for (const k of peer.unknown) if (k !== 'opened' || data.opened.length < 4) unknown(k);
      for (const id of peer.opened) addLetter(id);
      dirty = dirty || data.opened.some(id => !peer.opened.includes(id));
      checkDates();
      return true;
    }
    function flush() {
      if (!initialized || !refresh() || (!dirty && !pending)) return;
      const total = (Math.round(data.seconds * 1000) + pending) / 1000;
      if (validSeconds(total)) data.seconds = total;
      else unknown('seconds');
      pending = 0;
      dirty = false;
      if (memory) return;
      const next = JSON.stringify(data);
      if (next === raw) return;
      try { db.setItem(KEY,next); raw = next; } catch { warn(); }
    }

    function front() {
      return !stopped && !pageHidden && !blurred && !doc.hidden &&
        (!doc.visibilityState || doc.visibilityState === 'visible') && doc.hasFocus() &&
        !blockers.size && !screen.paused && !doc.querySelector?.('dialog[open]');
    }
    function tick() {
      if (last === null) return;
      const t = now();
      const gap = t - last;
      if (gap >= 0 && gap <= 15000) pending += Math.floor(t) - Math.floor(last);
      last = t;
      if (pending >= 30000) flush();
    }
    function close() {
      if (last === null) return;
      tick();
      disarm();
      flush();
    }
    function poll() {
      if (!front() || !area(screen)) close();
      else tick();
    }
    function reconcile() {
      const zone = area(screen);
      if (!zone || !front()) { close(); return null; }
      if (!refresh()) return null;
      if (!initialized) {
        if (zone !== 'practice' && zone !== 'case') return null;
        initialized = true;
        data.started = localDate(today());
        if (!data.started) unknown('started');
        checkDates();
        dirty = true;
      }
      let opened = null;
      if (screen.paper === true) {
        if (zone === 'case') opened = addLetter(caseId(screen.caseView));
        if (zone === 'finale') opened = addLetter(1);
      }
      if (dirty) flush();
      if (!stopped && last === null) {
        last = now();
        timer = win.setInterval(poll,5000);
      }
      return opened;
    }
    function snapshot() {
      poll();
      const unknown = [...data.unknown];
      return {practices:[...known.practices], posts:[...known.posts], stamps:[...known.stamps],
        opened:[...data.opened], unknown, started:data.started, finale:known.finale,
        seconds:!initialized || unknown.includes('seconds') ? null :
          (Math.round(data.seconds * 1000) + pending) / 1000, memory, stale};
    }
    function card({lang = 'ja', dates = false, time = false} = {}) {
      const value = snapshot(), n = value.opened.length;
      const partial = value.unknown.includes('opened');
      const openedLabel = partial && n === 0 ? null : lang === 'en'
        ? (partial ? 'At least ' + n + ' case letter' + (n === 1 ? '' : 's') + ' opened' : 'Case letters opened · ' + n)
        : (partial ? '確認できた開封数 ' + n + '通以上' : '事件の手紙を開いた数 ' + n + '通');
      const result = {openedLabel, stamps:value.stamps.length, practices:value.practices.length,
        posts:value.posts.length};
      if (dates && value.started) result.started = value.started;
      if (dates && value.finale) result.finale = value.finale;
      if (time && value.seconds !== null) result.time = formatTime(value.seconds,lang);
      return Object.freeze(result);
    }

    // Capture before mutation. Consume exactly once AFTER the main save and final paint.
    function begin(action = 'sync', before) {
      const token = ++serial;
      if (!stopped && before) known = remember(known,facts(before));
      return function painted(after, view) {
        if (stopped || token !== serial) return;
        const committed = ++serial;
        const prior = known;
        known = remember(known,facts(after));
        checkDates();
        screen = {phase:view.phase, stage:view.stage, paper:view.paper === true,
          caseView:{at:view.caseView?.at, parts:view.caseView?.parts}, paused:view.paused === true};
        const opened = reconcile();
        if (!area(screen) && !(screen.phase === 'recap' && action === 'stamp')) return;
        for (const event of changes(action,prior,known,opened)) {
          if (committed !== serial || !front()) break;
          onFirst(event,snapshot());
        }
      };
    }
    function sync(saved, view) { begin()(saved,view); }
    function block(name, on) {
      if (stopped) return;
      if (on) { blockers.add(name); serial++; }
      else blockers.delete(name);
      reconcile();
    }
    function listen(target, type, fn) {
      target.addEventListener(type,fn);
      off.push(() => target.removeEventListener(type,fn));
    }
    function resume() { if (!stopped) reconcile(); }
    listen(doc,'visibilitychange',() => { serial++; resume(); });
    listen(win,'blur',() => { serial++; blurred = true; close(); });
    listen(win,'focus',() => { blurred = false; resume(); });
    listen(win,'pagehide',() => { serial++; pageHidden = true; close(); });
    listen(win,'pageshow',() => { pageHidden = false; blurred = !doc.hasFocus(); resume(); });
    listen(win,'storage',e => {
      if (e.storageArea && e.storageArea !== db) return;
      if (e.key === null || (e.key === KEY && e.newValue === null)) retire(true);
      else if (e.key === KEY && !memory) refresh();
    });

    function revoke() {
      retryErase = false;
      if (!stopped) retire(true);
    }
    function erase() {
      if (stopped && !retryErase) return false;
      revoke(); // do not flush the old interval on this path
      try {
        if (!db) db = options.storage === undefined ? win.localStorage : options.storage;
        const current = db.getItem(KEY);
        if (current !== null && current !== raw && decode(current)?.generation !== data.generation) return false;
        db.removeItem(KEY);
        if (db.getItem(KEY) === null) return true;
      } catch { /* Keep the stopped instance available only to retry removal. */ }
      retryErase = true;
      warn();
      return false;
    }
    function destroy() { if (!stopped) { close(); if (!stopped) retire(false); } }
    return {begin, sync, block, snapshot, card, erase, revoke, destroy};
  }
  const api = Object.freeze({KEY, create, caseId, formatTime});
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.DeskRecord = api;
})(globalThis);
