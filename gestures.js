/* Stage 2, standalone. One owner per document. No saved game data or audio. */
(() => {
  'use strict';

  const duration = Object.freeze({
    greet: 850, letter: 600, read: 1600, practice: 650, stamp: 500, stretch: 1400
  });
  const priority = {read: 1, stretch: 1, practice: 2, stamp: 3, letter: 4, greet: 4};
  const longVisit = 20 * 60 * 1000;
  let owner;

  // Only label existing parts. The two strokes in guide.svg describe ONE limb.
  function prepare(actor) {
    const svg = actor.querySelector('svg');
    if (!svg) return;
    const seal = svg.querySelector('#sigil');
    const ref = svg.querySelector('use[href="#sigil"]');
    if (seal && ref) ref.replaceWith(seal); // animate the original lines, not a <use> shadow
    const ring = seal || svg.querySelector('g[transform="translate(192 134) rotate(18)"]');
    const body = svg.querySelector('.fam-body, g[stroke-linejoin="round"]');
    if (body) body.setAttribute('data-df-body', '');
    if (ring) {
      ring.setAttribute('data-df-ring', '');
      for (const circle of ring.children) {
        if (circle.localName !== 'circle') continue;
        const r = circle.getAttribute('r');
        if (!['116', '99', '98'].includes(r)) continue;
        circle.setAttribute('pathLength', '100');
        circle.setAttribute('data-df-rim', r === '116' ? 'outer' : 'inner');
      }
    }
  }

  function create({blocked = () => false} = {}) {
    if (owner) owner.destroy();
    const media = window.matchMedia('(prefers-reduced-motion: reduce)');
    const seen = new Set();
    const listeners = new AbortController();
    let actor = null, screen = '', reading = false, disposed = false;
    let show = true, motion = true, paused = false;
    let active = '', serial = 0, animationTimer, waitTimer, idleTimer;
    let elapsed = 0, visibleSince = document.hidden ? null : performance.now();
    const visibleTime = () => elapsed + (visibleSince === null ? 0 : performance.now() - visibleSince);
    let quietSince = 0;
    const pointers = new Set();

    function enabled() {
      return !disposed && actor && actor.isConnected && show && motion && !paused &&
        !media.matches && visibleSince !== null && !document.hidden && !blocked();
    }
    function canRead() {
      return enabled() && reading && !pointers.size && !active &&
        (actor.dataset.pose === 'think' || actor.dataset.size === 'hint') &&
        !document.querySelector('dialog[open]') && window.getSelection()?.isCollapsed !== false;
    }
    function clear() {
      ++serial; // invalidate callbacks even when the same DOM node survives a redraw
      clearTimeout(animationTimer);
      clearTimeout(waitTimer);
      clearTimeout(idleTimer);
      if (actor) delete actor.dataset.gesture;
      active = '';
    }
    function stop() {
      if (disposed) return;
      clear();
      quietSince = visibleTime();
      schedule();
    }
    function run(name) {
      if (!enabled() || !Object.hasOwn(duration, name)) return false;
      const modal = document.querySelector('dialog[open]');
      if (modal && (name !== 'greet' || !modal.contains(actor))) return false;
      const rect = actor.getBoundingClientRect();
      if (!rect.width || !rect.height || rect.bottom <= 0 || rect.right <= 0 ||
          rect.top >= innerHeight || rect.left >= innerWidth ||
          getComputedStyle(actor).visibility !== 'visible') return false;

      // For an SVG <g> a CSS px is one unit in the 320 × 320 viewBox.
      const unit = 320 / rect.width;
      actor.style.setProperty('--df-time', duration[name] + 'ms');
      actor.style.setProperty('--df-rise', -(name === 'greet' ? 4 : 3) * unit + 'px');
      active = name;
      actor.dataset.gesture = name;
      const token = serial;
      animationTimer = setTimeout(() => {
        if (serial !== token) return;
        delete actor.dataset.gesture;
        active = '';
        schedule();
      }, duration[name]);
      return true;
    }
    function schedule() {
      clearTimeout(idleTimer);
      if (!canRead()) return;
      const readKey = 'read:' + screen;
      const floatAt = seen.has(readKey) ? Infinity : quietSince + 12000;
      const stretchAt = seen.has('stretch') ? Infinity : Math.max(longVisit, quietSince) + 20000;
      const due = Math.min(floatAt, stretchAt);
      if (!Number.isFinite(due)) return;
      idleTimer = setTimeout(() => {
        if (!canRead()) return;
        const now = visibleTime();
        if (now < due) return schedule();
        const stretch = now >= stretchAt;
        if (!run(stretch ? 'stretch' : 'read')) return;
        seen.add(stretch ? 'stretch' : readKey);
        // Never play a second, overdue idle gesture after a throttled timer.
        if (stretch && now >= floatAt) seen.add(readKey);
      }, Math.max(0, Math.ceil(due - visibleTime())));
    }

    // Call once for a committed event. A redraw never calls cue().
    // "ready" may be the end of the paper motion and stamp sound. No input waits on it.
    function cue(name, {first = false, id, delay = 0, ready} = {}) {
      if (disposed || !['greet','letter','practice','stamp'].includes(name)) return false;
      if (name !== 'greet' && (!first || id == null)) return false;
      const key = name === 'greet' ? name : name + ':' + id;
      if (seen.has(key)) return false;
      seen.add(key); // skip, never queue, when hidden, superseded or switched off
      if (!enabled() || (active && priority[active] >= priority[name])) return false;
      if (actor.dataset.pose === 'surprise' ||
          (name === 'stamp' && actor.dataset.pose === 'joy')) return false;
      clear();
      const token = serial;
      active = name;
      function start() {
        if (token !== serial) return;
        if (!run(name)) stop();
      }
      if (ready) Promise.resolve(ready).then(start, () => { if (token === serial) stop(); });
      else if (delay > 0) waitTimer = setTimeout(start, delay);
      else start();
      return true;
    }
    function mount(node, key, {readable = false} = {}) {
      if (disposed) return;
      clear();
      actor = node;
      screen = String(key);
      reading = readable;
      if (actor) {
        actor.classList.add('df-actor');
        actor.setAttribute('aria-hidden', 'true');
        actor.toggleAttribute('data-df-off', !show);
        prepare(actor);
      }
      stop();
    }
    function configure({guide = show, animate = motion, suspend = paused} = {}) {
      if (disposed) return;
      show = guide;
      motion = animate;
      paused = suspend;
      if (actor) actor.toggleAttribute('data-df-off', !show);
      stop();
    }
    function visibility(hidden) {
      if (hidden) {
        elapsed = visibleTime();
        visibleSince = null;
        pointers.clear();
      } else if (visibleSince === null) visibleSince = performance.now();
      stop();
    }
    function listen(target, names, action) {
      for (const name of names.split(' ')) {
        target.addEventListener(name, action, {capture:true, passive:true, signal:listeners.signal});
      }
    }
    listen(document, 'pointerdown', e => { pointers.add(e.pointerId); stop(); });
    listen(document, 'pointerup pointercancel', e => { pointers.delete(e.pointerId); stop(); });
    // Capture before the application's click handler. Hovering is intentionally ignored.
    listen(document, 'keydown input click wheel scroll dragstart', stop);
    let selecting = false;
    listen(document, 'selectionchange', () => {
      // Focus changes can also send a collapsed selection after the click handler.
      const next = window.getSelection()?.isCollapsed === false;
      if (next || selecting) stop();
      selecting = next;
    });
    listen(document, 'visibilitychange', () => visibility(document.hidden));
    listen(window, 'pagehide', () => visibility(true));
    listen(window, 'pageshow', () => { if (visibleSince === null) visibility(document.hidden); });
    listen(window, 'blur', () => { pointers.clear(); stop(); });
    listen(window, 'resize', stop);
    listen(media, 'change', stop);

    function destroy() {
      listeners.abort();
      clear();
      disposed = true;
      actor = null;
      if (owner === api) owner = null;
    }
    const api = {mount, configure, cue, stop, destroy};
    owner = api;
    return api;
  }
  // Keep a single moving figure. The original CSS guide remains the fallback.
  // The greeting uses the same geometry as art/guide.svg; its small-size rules live in gestures.css.
  const greeting="<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"512\" height=\"512\" viewBox=\"0 0 320 320\"><defs><radialGradient id=\"halo\"><stop stop-color=\"#ffb320\" stop-opacity=\".65\"/><stop offset=\".73\" stop-color=\"#ffa417\" stop-opacity=\".2\"/><stop offset=\"1\" stop-color=\"#ffb52c\" stop-opacity=\"0\"/></radialGradient><linearGradient id=\"brass\" x1=\"0\" y1=\"0\" x2=\".8\" y2=\"1\"><stop stop-color=\"#ffac21\"/><stop offset=\".23\" stop-color=\"#fffac1\"/><stop offset=\".52\" stop-color=\"#ffba39\"/><stop offset=\".73\" stop-color=\"#fff69d\"/><stop offset=\"1\" stop-color=\"#ffa121\"/></linearGradient><radialGradient id=\"gold\" cx=\".33\" cy=\".28\" r=\".77\"><stop stop-color=\"#fffbba\"/><stop offset=\".35\" stop-color=\"#ffe45c\"/><stop offset=\".72\" stop-color=\"#ffbd1a\"/><stop offset=\".92\" stop-color=\"#ec8611\"/><stop offset=\"1\" stop-color=\"#ffcb30\"/></radialGradient><linearGradient id=\"rim\" x2=\".3\" y2=\"1\"><stop stop-color=\"#fffeda\"/><stop offset=\".51\" stop-color=\"#ffdc50\"/><stop offset=\"1\" stop-color=\"#fff296\"/></linearGradient><path id=\"spark\" d=\"M0-14Q1-1 9 0Q1 1 0 14Q-1 1-9 0Q-1-1 0-14Z\" fill=\"#fff9b1\"/><g id=\"point\"><path d=\"M0-126L6-114 0-102-6-114Z\" fill=\"#392a18\" stroke=\"#ffe38a\" stroke-width=\"1.8\"/><path d=\"M0-119L2.4-114 0-109-2.4-114Z\" fill=\"#ffdc68\" stroke=\"none\"/></g><g id=\"sector\"><use href=\"#point\"/><g class=\"fine\"><path d=\"M-10-110L0-99 10-110M-6-98L0-92 6-98\"/><circle transform=\"rotate(30)\" cy=\"-106\" r=\"4.3\" fill=\"#453524\" stroke=\"#ffdf87\"/><path transform=\"rotate(30)\" d=\"M0-117V-110M0-102V-96\"/></g></g><g id=\"sigil\" fill=\"none\" stroke=\"#ffd470\" stroke-width=\"1.5\"><circle r=\"116\" stroke=\"url(#brass)\" stroke-width=\"2.7\"/><circle class=\"fine\" r=\"111\" stroke-width=\"1\"/><circle r=\"99\" stroke=\"#ffec99\" stroke-width=\"1.8\"/><circle class=\"fine\" r=\"105.5\" stroke-dasharray=\"1 6.85\" stroke-linecap=\"round\" stroke-width=\"2.1\"/><path d=\"M0-98L84.87 49H-84.87ZM0 98L84.87-49H-84.87Z\" stroke=\"#ffdc76\" stroke-width=\"2\"/><g class=\"fine\" stroke=\"#ffedb0\" stroke-width=\"1.15\"><path d=\"M0-90L77.94 45H-77.94ZM0 90L77.94-45H-77.94Z\"/><circle r=\"76\"/><circle r=\"56.5\"/><path d=\"M0-98L84.87-49V49L0 98-84.87 49V-49Z\"/></g><use href=\"#sector\"/><use href=\"#sector\" transform=\"rotate(60)\"/><use href=\"#sector\" transform=\"rotate(120)\"/><use href=\"#sector\" transform=\"rotate(180)\"/></g><path id=\"body\" d=\"M80 120Q83 92 97 71Q107 55 137 49Q176 48 187 60\n      Q210 85 217 119Q226 156 223 191Q221 213 216 236Q213 251 216 270\n      Q233 287 245 291Q214 287 190 286Q142 286 124 279Q105 272 88 249\n      Q74 234 72 193Q71 158 99 118Z\"/><path id=\"hand\" d=\"M123 110L28 84L13 103M28 84L24 105M28 84L36 108\"/></defs><circle cx=\"165\" cy=\"155\" r=\"155\" fill=\"url(#halo)\"/><circle cx=\"137\" cy=\"190\" r=\"132\" fill=\"url(#halo)\" opacity=\".6\"/><g transform=\"translate(192 134) rotate(18)\"><circle class=\"fine\" r=\"116\" stroke=\"#ffbf38\" stroke-width=\"7\" opacity=\".12\" fill=\"none\"/><use href=\"#sigil\"/></g><g stroke-linejoin=\"round\" stroke-linecap=\"round\"><use href=\"#body\" class=\"edge\" stroke=\"url(#rim)\" fill=\"#ffd341\"/><use href=\"#hand\" class=\"edge\" stroke=\"#ffe782\" fill=\"none\"/><use href=\"#body\" class=\"line\" stroke=\"#36200f\" fill=\"url(#gold)\"/><g class=\"fine\" fill=\"none\"><path d=\"M87 112Q94 72 123 60Q143 52 168 59\" stroke=\"#ffffd4\" stroke-width=\"3.4\"/><path d=\"M82 210C73 182 87 149 100 129\" stroke=\"#fff28d\" stroke-width=\"2.7\"/><path d=\"M212 148Q217 173 208 226Q204 254 210 270Q179 278 151 275Q103 269 88 237Q100 270 144 277Q178 282 229 284L213 271Q209 252 214 224Q223 179 212 148Z\" fill=\"#ffd844\"/><path d=\"M180 64Q195 77 201 97M203 104L205 110\" stroke=\"#fff494\" stroke-width=\"3\"/><path d=\"M122 271Q141 280 181 280\" stroke=\"#fff584\" stroke-width=\"2\"/></g><circle id=\"eye\" cx=\"115\" cy=\"86\" r=\"6.9\" fill=\"#392616\"/><use href=\"#hand\" class=\"line\" stroke=\"#2e1c0d\" fill=\"none\"/></g><g class=\"fine\"><use href=\"#spark\" transform=\"translate(79 50) scale(.8)\"/><use href=\"#spark\" transform=\"translate(269 46) scale(.85)\"/><use href=\"#spark\" transform=\"translate(297 181)\"/><use href=\"#spark\" transform=\"translate(58 224) scale(.67)\"/><use href=\"#spark\" transform=\"translate(239 242) scale(.62)\"/><g fill=\"#fff3a1\"><circle cx=\"276\" cy=\"232\" r=\"2\"/><circle cx=\"67\" cy=\"67\" r=\"2\"/><circle cx=\"258\" cy=\"266\" r=\"1.6\"/><circle cx=\"52\" cy=\"175\" r=\"2.2\"/></g></g></svg>\n";
  function bind(){
    const companion=create({blocked:()=>document.hidden||!document.hasFocus()||
      !!document.querySelector('#deskEnding[open],.firstLight')});
    let slot,host,key,settings='';
    const visible=el=>el&&el.getClientRects().length&&!el.closest('[hidden]');
    function paint(opts){
      const {guide,motion,welcome,phase,stage,screen,mood,event,quiet}=opts;
      const prefs=[guide,motion,quiet].join('/');
      if(settings!==prefs){
        settings=prefs;
        companion.configure({guide,animate:motion,suspend:quiet});
      }
      if(quiet){companion.stop();return null}
      let parent,pose='think',face='read',role='speech';
      if(welcome){
        parent=document.querySelector('.welcomeMap.guideLine');
        role='greeting';pose='guide';face='greet';
      }else if(phase==='case'){
        parent=document.querySelector('#story .memoGuide.withGuide');
        if(event?.type!=='stamp'&&mood!=='think'){pose=mood;face=mood}
      }else if(phase==='done'&&stage!==6){
        parent=document.querySelector('#beat');role='result';pose=face='joy';
      }else if(phase==='key'||phase==='find'){
        parent=Array.from(document.querySelectorAll('#senderMemo .memoGuide.withGuide,#lesson .memoGuide.withGuide,#advice.withGuide')).find(visible);
        if(phase==='key'&&opts.filled){
          pose=face='joy';
          if(!parent){parent=document.querySelector('#teachTitle');role='result'}
        }
      }
      if(!guide||!visible(parent))parent=null;
      const next=[screen,pose,face,role].join('/');
      if(parent!==host||key!==next||(parent&&!slot?.isConnected)){
        slot?.remove();host=parent;key=next;slot=null;
        if(host){
          slot=document.createElement('span');
          slot.className='df-actor df-'+role;
          slot.dataset.face=face;slot.dataset.pose=pose;
          slot.dataset.side=welcome?'right':'left';
          slot.setAttribute('aria-hidden','true');
          // Other chapters can still contain a hidden copy with the original SVG ids.
          slot.innerHTML=welcome?greeting:window.Familiar.icon()
            .replaceAll('id="fam-','id="desk-fam-').replaceAll('#fam-','#desk-fam-');
          if(welcome)host.prepend(slot);else host.append(slot);
        }
        companion.mount(slot,next,{readable:!welcome&&pose==='think'});
      }
      if(welcome)companion.cue('greet');
      if(event?.type==='letter')companion.cue('letter',{...event,ready:opts.ready});
      if(opts.firstPractice)companion.cue('letter',{id:'practice-'+stage,first:true,ready:opts.ready});
      return slot;
    }
    return {companion,paint};
  }
  window.DeskFamiliar = Object.freeze({create,bind,duration});
})();
