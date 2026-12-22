/* Day140, stage 3. This file never writes game state, plays audio, moves focus
   or chooses a destination. The caller paints the usable final screen first. */
;(function (root) {
  'use strict';

  const ids = {practice:[4,1,2,5], stamp:[0,1,2,3], post:[0,1,2]};
  const rank = {chapter:1, stamp:2, text:3, archive:3, dialog:3, dawn:4, ending:4};
  const ease = 'cubic-bezier(.18,.68,.24,1)';
  const signal = (el, name, css) => {
    const node = el.ownerDocument.createElement('span');
    node.setAttribute('aria-hidden','true');
    node.setAttribute('data-chapter-end',name);
    node.style.cssText = 'position:absolute;pointer-events:none;user-select:none;' + css;
    el.append(node);
    return node;
  };

  // Also call this for restored memos. The final graphite mark is static.
  function pencil(memo) {
    if (!memo) return null;
    return memo.querySelector('[data-chapter-end="pencil"]') ||
      signal(memo,'pencil','left:72%;top:70%;width:15%;height:1px;border-radius:50%;' +
        'background:#454137;opacity:.7;transform:rotate(-4deg);transform-origin:left center;');
  }

  function visible(node, win) {
    if (!node || !node.isConnected || node.closest?.('[hidden]')) return false;
    const style = win.getComputedStyle(node);
    if (style.visibility !== 'visible' || style.display === 'none' || Number(style.opacity) === 0) return false;
    if (node.checkVisibility && !node.checkVisibility({opacityProperty:true,visibilityProperty:true})) return false;
    const r = node.getBoundingClientRect();
    if (!(r.width && r.height && r.bottom > 0 && r.right > 0 &&
          r.top < win.innerHeight && r.left < win.innerWidth)) return false;
    const img = node.tagName === 'IMG' ? node : node.querySelector?.('img');
    return !img || (img.complete && img.naturalWidth > 0);
  }

  function envelope(doc,target) {
    if (target === 'case') return doc.querySelector('#letters #dossiers .mail');
    if (target === 6 || ids.practice.includes(target)) {
      return doc.querySelector('#letters [data-doc="' + target + '"] .mail');
    }
    return null;
  }

  function create(options = {}) {
    const {win = root, doc = win.document, now = () => win.performance.now(),
      companion, busy = () => false} = options;
    const reduced = win.matchMedia('(prefers-reduced-motion: reduce)');
    const contrast = win.matchMedia('(forced-colors: active)');
    const narrow = win.matchMedia('(max-width: 430px)');
    const settings = {animate:options.animate !== false, guide:options.guide !== false, muted:!!options.muted};
    const seen = new Set(), holds = new Set(), remove = [];
    let active = null, disposed = false, away = false, blurred = false, discard = null;

    function blocked() {
      return disposed || away || blurred || doc.hidden || holds.size > 0 ||
        !settings.animate || reduced.matches || contrast.matches ||
        !!doc.querySelector('dialog[open], .firstLight') || busy();
    }
    function resting() {
      companion?.configure({guide:settings.guide, animate:settings.animate, suspend:!!blocked()});
    }
    function safely(fn) {
      try { fn(); }
      catch (error) { options.onError?.(error); }
    }
    function end(run) {
      if (active !== run) return;
      active = null;
      win.clearTimeout(run.timer);
      for (const finish of run.cleanups) safely(finish);
      if (run.ownsGuide) safely(() => companion.stop());
      safely(resting);
    }
    function cancel(reason = 'leave') {
      if (disposed) return;
      const run = active;
      if (run) end(run);
      else safely(resting);
      // A screen's existing sound or delayed announcement can outlive its visual.
      const drop = discard;
      discard = null;
      if (drop) safely(() => drop(reason));
    }
    function block(name,on = true) {
      if (disposed || !(rank[name] >= rank.text)) return;
      if (on) {
        holds.add(name);
        cancel(name);
      } else if (holds.delete(name) && !active) resting();
    }
    function configure(update) {
      if (disposed) return;
      const newlyMuted = !settings.muted && update.muted === true;
      const guideChanged = typeof update.guide === 'boolean' && settings.guide !== update.guide;
      const motionChanged = typeof update.animate === 'boolean' && settings.animate !== update.animate;
      for (const k of Object.keys(settings)) if (typeof update[k] === 'boolean') settings[k] = update[k];
      if (!newlyMuted && !guideChanged && !motionChanged) return;
      if (newlyMuted || !settings.animate) {
        cancel(newlyMuted ? 'mute' : 'motion');
      } else if (!active) resting();
      else if (guideChanged) {
        // The paper can finish. Never reschedule an omitted wave when re-enabled.
        active.skipGuide = true;
        if (active.kind === 'stamp') cancel('guide');
        else companion?.configure({guide:settings.guide,suspend:true});
      }
    }

    // Only this run's own animations and transient layers can be removed.
    function animate(run,node,frames,ms,extras = {}) {
      if (!node?.animate || ms <= 0) return;
      const animation = node.animate(frames,{duration:ms,easing:ease,fill:'backwards',...extras});
      run.cleanups.push(() => animation.cancel());
    }
    function paper(run,ui) {
      if (narrow.matches) {
        if (visible(ui.edge,win)) {
          animate(run,ui.edge,[{clipPath:'inset(0 100% 0 0)'},{clipPath:'inset(0)'}],300,{delay:350});
        }
        return;
      }
      if (!visible(ui.memo,win)) return;
      const mark = pencil(ui.memo);
      animate(run,mark,[{clipPath:'inset(0 100% 0 0)'},{clipPath:'inset(0)'}],350);
      // Hold the initial offset for the pencil pass. Only move between 350 and 650.
      animate(run,ui.memo,[{translate:'0 -3px'},{translate:'0 0'}],300,{delay:350});
    }
    function reflect(run,ui,remaining) {
      const mail = envelope(doc,ui.next);
      if (!visible(mail,win) || !mail.animate) return;
      const gloss = signal(mail,'gloss','inset:0;border-radius:inherit;opacity:0;' +
        'background:linear-gradient(112deg,transparent 40%,#fff9d99c 50%,transparent 60%) 100% 0/260% 100% no-repeat;');
      run.cleanups.push(() => gloss.remove());
      animate(run,gloss,[{backgroundPosition:'100% 0',opacity:0},
        {backgroundPosition:'50% 0',opacity:.86},{backgroundPosition:'0% 0',opacity:0}],remaining,{easing:'linear'});
    }
    function gesture(run,ui) {
      if (!companion || run.skipGuide || !settings.guide || !visible(ui.actor,win)) return;
      companion.configure({suspend:false});
      run.ownsGuide = companion.cue(run.kind,{first:true,id:run.id});
    }
    function execute(run,fn) {
      if (active !== run) return;
      try {
        if (blocked()) { cancel('blocked'); return; }
        fn();
      }
      catch (error) {
        // A removed layer or unavailable animation must never block navigation.
        end(run);
        options.onError?.(error);
      }
    }

    // Absolute deadlines, one pending callback. A delayed tick never queues past work.
    function timeline(run,steps) {
      let i = 0;
      function tick() {
        execute(run,() => {
          while (active === run && i < steps.length) {
            const [at,perform] = steps[i];
            const elapsed = now() - run.start;
            if (elapsed < at) {
              run.timer = win.setTimeout(tick,Math.ceil(at-elapsed));
              return;
            }
            i++;
            perform(elapsed);
          }
        });
      }
      tick();
    }
    function chapter(run,ui) {
      if (run.kind === 'post') {
        if (!visible(ui.ribbon,win)) { end(run); return; }
        animate(run,ui.ribbon,[{translate:'0 -5px',clipPath:'inset(0 0 70% 0)'},
          {translate:'0 0',clipPath:'inset(0)'}],450);
        timeline(run,[[450,() => end(run)]]);
        return;
      }
      paper(run,ui);
      const steps = [
        [650, elapsed => {
          // Skip a stale wave. Allow small timer jitter but don't start the
          // reflection before the hand has finished. The rim ends at 1300.
          if (elapsed < 700) {
            gesture(run,ui);
            if (run.ownsGuide) steps[1][0] = elapsed + 400;
          }
        }],
        [1050, elapsed => { if (elapsed < 1400) reflect(run,ui,1400-elapsed); }],
        [1300, () => {
          if (run.ownsGuide) {
            companion.stop();
            run.ownsGuide = false;
            companion.configure({suspend:true});
          }
        }],
        [1400, () => end(run)]
      ];
      timeline(run,steps);
    }
    function stamp(run,ui) {
      if (run.skipGuide || !companion || !visible(ui.actor,win)) { end(run); return; }
      const nod = () => execute(run,() => {
        win.clearTimeout(run.timer);
        if (now() - run.start > 1000) { end(run); return; }
        gesture(run,ui);
        if (!run.ownsGuide) { end(run); return; }
        run.timer = win.setTimeout(() => end(run),500);
      });
      // pressSeal: 370 ms. The 350 ms clip may play at 0.91x (under 385 ms).
      const wait = settings.muted ? 370 : 385;
      if (ui.ready) {
        run.timer = win.setTimeout(() => end(run),1000);
        const ready = typeof ui.ready === 'function' ? ui.ready() : ui.ready;
        Promise.resolve(ready).then(nod,() => end(run));
      } else {
        run.timer = win.setTimeout(nod,wait);
      }
    }

    // Called from DeskRecord.onFirst only AFTER the final static view is usable.
    function first(event,ui = {}) {
      if (disposed || !event) return false;
      if (event.type === 'dawn' || event.type === 'caseEnd') {
        cancel(event.type);
        return false;
      }
      const kind = event.type;
      if (event.first !== true || !Object.hasOwn(ids,kind) || !ids[kind].includes(event.id)) return false;
      const key = kind + ':' + event.id;
      if (seen.has(key)) return false;
      seen.add(key);
      const priority = kind === 'stamp' ? rank.stamp : rank.chapter;
      if (active && active.priority > priority) return false;
      if (active || discard) cancel('replace');
      if (typeof ui.onLeave === 'function') discard = ui.onLeave;
      if (ui.quiet || blocked()) return false;
      const run = {kind,id:event.id,start:now(),priority,cleanups:[],timer:null,
        ownsGuide:false,skipGuide:!settings.guide};
      active = run;
      execute(run,() => {
        companion?.configure({suspend:true});
        if (kind === 'stamp') stamp(run,ui);
        else chapter(run,ui);
      });
      return true;
    }

    // Wrap a forward action. A button can be reused after a dialog closes.
    const handled = new WeakSet();
    let previous = null, enter = false, enterUsed = false;
    function next(go) {
      let inCall = false;
      return function advance(event) {
        if (disposed || inCall || event?.repeat || event?.currentTarget?.isConnected === false) return;
        if (event && handled.has(event)) return;
        if (event?.detail > 0) {
          const t = now(), x = event.clientX, y = event.clientY;
          const sameSpot = previous && Number.isFinite(x) && Number.isFinite(y) &&
            Math.abs(previous.x-x) <= 5 && Math.abs(previous.y-y) <= 5 &&
            previous.kind === event.pointerType;
          if (previous && ((event.detail > 1 && t-previous.time < 500) ||
                           (sameSpot && t-previous.time < 280))) return;
          previous = {time:t,x,y,kind:event.pointerType};
        } else if (enter) {
          if (enterUsed) return;
          enterUsed = true;
        }
        if (event) handled.add(event);
        inCall = true;
        try {
          cancel('next');
          return go.call(this,event);
        } finally {
          inCall = false;
        }
      };
    }
    function listen(target,name,fn) {
      target.addEventListener(name,fn,true);
      remove.push(() => target.removeEventListener(name,fn,true));
    }
    function resetKeys() { enter = enterUsed = false; }
    listen(doc,'keydown',e => {
      if (e.key !== 'Enter' || e.isComposing) return;
      if (!e.repeat) { enter = true; enterUsed = false; }
      else if (e.target?.closest?.('#nextLetter,#keyGo,#caseNext,#nextPost,[data-chapter-next]')) {
        e.preventDefault();
      }
    });
    listen(doc,'keyup',e => { if (e.key === 'Enter') resetKeys(); });
    listen(doc,'visibilitychange',() => { resetKeys(); cancel('visibility'); });
    // Capture also observes focus moving between two buttons in this document.
    listen(win,'blur',e => {
      if (e.target !== win) return;
      blurred = true;
      resetKeys();
      cancel('blur');
    });
    listen(win,'focus',e => {
      if (e.target !== win) return;
      blurred = false;
      if (!active) resting();
    });
    listen(win,'pagehide',() => { away = true; resetKeys(); cancel('pagehide'); });
    listen(win,'pageshow',() => { away = false; if (!active) resting(); });
    listen(win,'resize',() => cancel('resize'));
    listen(win,'orientationchange',() => cancel('rotate'));
    listen(reduced,'change',() => cancel('motion'));
    listen(contrast,'change',() => cancel('contrast'));
    function destroy() {
      if (disposed) return;
      cancel('destroy');
      disposed = true;
      for (const fn of remove.splice(0)) fn();
    }
    safely(resting);
    return {first,next,cancel,block,configure,destroy};
  }
  const api = Object.freeze({create,pencil});
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.DeskChapterEnd = api;
})(globalThis);
