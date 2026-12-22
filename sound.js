// Each cue is synthesized locally as a single stereo sample. Its delayed notes,
// reflections and incidental sounds can therefore be stopped together.
(() => {
  'use strict';
  const rate = 32000;
  const tau = 2 * Math.PI;
  const clips = new Map();
  const active = new Set();
  const last = new Map();
  let context, output, pending, enabled = false;

  // A small desk: dry sounds up close, a few warm reflections farther away.
  function render(seconds, draw) {
    const length = Math.ceil(seconds * rate);
    const clip = context.createBuffer(2, length, rate);
    const left = clip.getChannelData(0);
    const right = clip.getChannelData(1);
    const pan = x => [Math.sqrt(1 - x), Math.sqrt(1 + x)];

    // A struck object. A nonzero swell turns the impact into a soft pad.
    function ring(at, hz, duration, gain, x = 0, swell = .002) {
      const offset = Math.round(at * rate);
      const size = Math.min(length - offset, Math.ceil(duration * rate));
      const rise = 1 / (rate * swell);
      const decay = Math.exp(-5 / size);
      const [l, r] = pan(x);
      const angle = tau * hz / rate;
      const c = Math.cos(angle) * decay, s = Math.sin(angle) * decay;
      let re = gain, im = 0;
      for (let i = 0; i < size; i++) {
        const sample = im * Math.min(1, i * rise, (size - i) / 96);
        left[offset + i] += l * sample;
        right[offset + i] += r * sample;
        const next = c * re - s * im;
        im = c * im + s * re;
        re = next;
      }
    }

    // Short bands of friction noise, with a different contact envelope per material.
    function rub(at, hz, duration, gain, x = 0, attack = .12, q = .85) {
      const offset = Math.round(at * rate);
      const size = Math.min(length - offset, Math.ceil(duration * rate));
      const [l, r] = pan(x);
      const w = tau * hz / rate;
      const a = Math.sin(w) / (2 * q);
      const b = a / (1 + a), c = 2 * Math.cos(w) / (1 + a), d = (a - 1) / (a + 1);
      let n1 = 0, n2 = 0, y1 = 0, y2 = 0;
      for (let i = 0; i < size; i++) {
        const noise = 2 * Math.random() - 1;
        const y = b * (noise - n2) + c * y1 + d * y2;
        n2 = n1; n1 = noise;
        y2 = y1; y1 = y;
        const t = i / size;
        const env = Math.min(t / attack, (1 - t) / (1 - attack));
        const sample = gain * y * env * (2 - env);
        left[offset + i] += l * sample;
        right[offset + i] += r * sample;
      }
    }

    function leaf(at) {
      rub(at, 630, .20, .115, -.32, .28);
      rub(at + .028, 2900, .146, .048, -.24, .46);
      rub(at + .11, 1070, .25, .12, .24, .34);
      rub(at + .203, 4120, .13, .032, .28);
      rub(at + .29, 370, .17, .18, .34);
      for (let i = 0; i < 11; i++)
        rub(at + .02 + i * .026, 1950 + i * 240, .012 + Math.random() * .018, .034, (i - 5) / 10);
    }

    function bell(at, hz, gain, x, duration) {
      ring(at, hz, duration, gain, x, .009);
      ring(at, hz * 1.997, duration * .44, gain * .23, x);
      ring(at, hz * 3.94, duration * .16, gain * .11, x, .001);
    }

    function bird(at, from, to, duration, x) {
      const offset = Math.round(at * rate), size = Math.ceil(duration * rate);
      const [l, r] = pan(x);
      let phase = 0;
      for (let i = 0; i < size; i++) {
        const t = i / size, arc = Math.sin(t * Math.PI);
        phase += tau * (from + t * (to - from) + 365 * arc) / rate;
        const sample = .009 * arc * arc * Math.sin(phase);
        left[offset + i] += l * sample;
        right[offset + i] += r * sample;
      }
    }

    draw({ ring, rub, leaf, bell, bird });
    if (seconds > .4) {
      for (let i = 1800; i < length; i++) {
        left[i] += right[i - 1800] * .125;
        right[i] += left[i - 1357] * .105;
      }
    }
    return clip;
  }

  // A D–A–E motif returns in a different register at each discovery.
  const palette = {
    light: () => render(2.4, ({ ring, rub, bell }) => {
      ring(0, 1180, .08, .093, -.33);
      ring(.033, 375, .125, .095, -.28);
      rub(.038, 3660, .062, .095, -.28);
      rub(.057, 440, .48, .19, -.24, .19);
      ring(.24, 146.83, 2.12, .095, 0, .18);
      bell(.147, 440, .066, -.15, 2.1);
      bell(.335, 659.26, .046, .21, 1.93);
    }),
    paper: () => render(.55, ({ leaf }) => leaf(0)),
    page: () => render(.62, ({ rub }) => {
      // The corner lifts on the right, the sheet bows, then lands on the left.
      rub(0, 3180, .113, .058, .38, .43);
      rub(.036, 1120, .16, .109, .32, .73);
      rub(.098, 540, .245, .16, .1, .52);
      rub(.154, 2250, .154, .066, -.07, .32);
      rub(.215, 890, .17, .108, -.22, .65);
      rub(.305, 355, .136, .22, -.34, .06);
      rub(.314, 3350, .067, .052, -.32, .08);
      rub(.347, 1330, .151, .058, -.37, .25);
    }),
    stamp: () => render(.35, ({ ring, rub }) => {
      // A muted impact through paper and wood, then a lighter release.
      rub(0, 1670, .033, .168, .11, .07);
      rub(.003, 440, .089, .22, .11, .08);
      ring(.002, 143, .18, .158, .09, .001);
      ring(.004, 306, .097, .079, .12, .0008);
      rub(.156, 2460, .043, .063, .13, .32);
      rub(.173, 780, .097, .069, .15);
    }),
    watch: () => render(.96, ({ ring, rub }) => {
      // Two tick-tock pairs in one sample, including the escapement's second tap.
      for (const at of [0, .5]) {
        for (const [t, hz] of [[at, 2670], [at + .25, 1960]]) {
          rub(t, 4100, .009, .081, .22, .06);
          ring(t, hz, .043, .058, .22, .0003);
          ring(t + .008, hz * .46, .065, .045, .22, .0005);
          rub(t + .009, 1820, .013, .047, .22);
        }
      }
    }),
    seal: () => render(.69, ({ ring, rub, leaf }) => {
      rub(0, 840, .102, .17, 0, .77);
      for (const t of [.067, .08, .107, .127]) {
        rub(t, 3700, .021, .175, -.14);
        ring(t, 312 + t * 1880, .05, .103, .07, .0008);
      }
      leaf(.163);
    }),
    tick: () => render(.097, ({ ring, rub }) => {
      rub(0, 2910, .012, .042);
      ring(0, 743, .037, .038, -.09, .0008);
      ring(.002, 1874, .086, .038, .1, .0008);
      ring(.013, 488, .039, .039);
    }),
    click: () => render(.12, ({ ring, rub }) => {
      ring(0, 316, .074, .071);
      rub(0, 2340, .023, .064);
      ring(.017, 640, .083, .044);
    }),
    mark: () => render(.285, ({ rub }) => {
      rub(0, 388, .064, .135, -.3);
      rub(.018, 1390, .156, .11, -.17, .27, 2);
      rub(.044, 4170, .14, .034, 0, .6);
      rub(.084, 925, .157, .135, .23, .6, 1.6);
      rub(.189, 2700, .065, .058, .35);
    }),
    pen: () => render(.075, ({ rub, ring }) => {
      rub(0, 2480, .046, .059, -.06, .27);
      rub(.021, 4700, .043, .032, .06);
      ring(.003, 1024, .036, .013);
    }),
    hint: () => render(1.18, ({ bell }) => {
      bell(0, 880, .042, .28, .68);
      bell(.091, 1318.51, .029, .39, .81);
      bell(.166, 1174.66, .026, .28, .94);
    }),
    pair: () => render(1.02, ({ bell, ring }) => {
      ring(0, 220, .52, .05);
      bell(.01, 440, .065, -.22, .82);
      bell(.103, 587.33, .055, .18, .88);
    }),
    solve: () => render(2.54, ({ ring, bell }) => {
      ring(0, 146.83, 2.4, .079, 0, .07);
      [293.66, 440, 554.37, 659.26, 880].forEach((hz, i) =>
        bell(i * .117, hz, .07 - i * .006, (i - 2) / 6, 2.04));
    }),
    dawn: () => render(5.65, ({ ring, bell, bird, rub }) => {
      // Deliberately unhurried: the suspended second rises to the major third.
      [[0, 146.83], [.17, 220], [.43, 329.63], [1.01, 369.99], [1.36, 587.33]].forEach(
        ([at, hz], i) => {
          ring(at, hz, 4.14, .085 - i * .009, -.31, .38);
          ring(at + .024, hz * 1.003, 4.10, .063 - i * .007, .31, .43);
        });
      bell(.087, 440, .048, -.24, 2.65);
      bell(.46, 659.26, .039, .09, 2.52);
      bell(1.02, 739.99, .042, .26, 2.47);
      bell(1.36, 880, .039, -.2, 3.41);
      rub(.34, 390, 3.98, .029, .11, .49);
      bird(2.21, 1830, 2480, .15, .52);
      bird(2.416, 2300, 1610, .23, .52);
      bird(3.35, 1640, 2180, .155, -.59);
      bird(3.548, 2020, 1540, .124, -.59);
      bird(3.7, 2180, 1680, .142, -.59);
    }),

    // Closing the desk. Leave the pauses between gestures to the scene.
    endFold: () => render(.52, ({ rub }) => {
      // The loose edge sweeps across, lands, then a finger presses the crease.
      rub(0, 2680, .143, .055, .27, .46);
      rub(.024, 790, .182, .148, .12, .57);
      rub(.157, 410, .115, .21, -.18, .07);
      rub(.159, 1840, .054, .083, -.2, .06);
      rub(.225, 1240, .19, .077, -.04, .44);
      rub(.26, 3560, .138, .026, .17, .55);
    }),
    endStack: () => render(.55, ({ ring, rub }) => {
      for (const [at, gain] of [[0, 1], [.235, .83]]) {
        rub(at, 2250, .045, .092 * gain, -.1, .09);
        rub(at + .005, 520, .095, .185 * gain, -.09, .07);
        ring(at + .007, 172, .152, .095 * gain, -.09);
        ring(at + .01, 322, .083, .046 * gain, -.05);
      }
    }),
    endSleeve: () => render(1.18, ({ rub }) => {
      rub(0, 510, .235, .17, -.24, .58);
      rub(.09, 1870, .146, .076, -.19, .32);
      rub(.216, 345, .746, .17, .05, .47);
      rub(.229, 1170, .448, .076, .22, .44);
      rub(.515, 910, .417, .081, -.18, .6);
      rub(.838, 460, .179, .164, -.22, .13);
      rub(.857, 2290, .097, .047, -.23);
    }),
    endCord: () => render(1.22, ({ ring, rub }) => {
      rub(0, 445, .154, .198, -.1, .17);
      rub(.013, 1780, .088, .084, -.1);
      for (const [at, x] of [[.133, -.16], [.355, .16], [.58, -.14]]) {
        rub(at, 1020, .222, .083, x, .57, 1.7);
        rub(at + .035, 3060, .138, .035, x, .62);
      }
      rub(.742, 1920, .123, .066, .13, .77);
      ring(.833, 294, .238, .056, .12);
      ring(.834, 586, .109, .026, .12);
    }),
    endDrawer: () => render(1.27, ({ ring, rub }) => {
      // A cork seats in glass, then the wooden runner slides to its stop.
      rub(0, 1240, .098, .103, .18, .68);
      ring(.064, 521, .113, .073, .18);
      ring(.066, 1620, .153, .033, .18);
      rub(.266, 268, .672, .198, .32, .44);
      rub(.356, 744, .395, .067, .31, .53, 2);
      rub(.859, 485, .122, .196, .28, .07);
      ring(.862, 128, .29, .121, .27);
      ring(.863, 277, .136, .058, .3);
    }),
    endKeys: () => render(4.12, ({ ring, rub }) => {
      // A2 to D3. A felt hammer, two slightly detuned strings and short upper partials.
      for (const [at, hz, x, gain] of [[0, 110, -.14, .061], [1.03, 146.83, .14, .056]]) {
        rub(at, 510, .069, .057, x, .09);
        ring(at, hz, 2.96, gain, x, .012);
        ring(at + .004, hz * 1.002, 2.87, gain * .46, -x, .016);
        ring(at, hz * 2.001, 1.95, gain * .68, x, .009);
        ring(at, hz * 3.006, 1.04, gain * .27, x, .006);
        ring(at, hz * 4.014, .49, gain * .13, x);
      }
    }),
    endFlame: () => render(.56, ({ rub }) => {
      rub(0, 420, .337, .13, -.32, .36);
      rub(.053, 1320, .248, .054, -.32, .5);
      rub(.169, 3720, .067, .029, -.31, .15);
      rub(.205, 310, .226, .088, -.31, .18);
    }),
    endBird: () => render(.49, ({ bird }) => {
      bird(0, 1830, 1580, .31, .52);
    })
  };

  function fade(voice) {
    const t = context.currentTime;
    voice.volume.gain.setValueAtTime(voice.volume.gain.value, t);
    voice.volume.gain.linearRampToValueAtTime(0, t + .009);
    voice.source.stop(t + .01);
    active.delete(voice);
  }

  // The audio clock stops during an interruption. A scheduled fade would
  // finish on return, so detach interrupted voices immediately instead.
  function discard() {
    for (const { source, volume } of active) {
      source.stop();
      source.disconnect();
      volume.disconnect();
    }
    active.clear();
    last.clear();
  }

  function stop() {
    if (document.hidden || context?.state !== 'running') return discard();
    active.forEach(fade);
    last.clear();
  }

  function prepare() {
    if (context && context.state !== 'closed') return true;
    const Audio = window.AudioContext || window.webkitAudioContext;
    if (!Audio) return false;
    try {
      const ctx = new Audio();
      output = ctx.createDynamicsCompressor();
      output.threshold.value = -12;
      output.knee.value = 6;
      output.ratio.value = 8;
      output.attack.value = .003;
      output.release.value = .16;
      output.connect(ctx.destination);
      context = ctx;
      ctx.addEventListener('statechange', () => {
        if (ctx === context && ctx.state !== 'running') discard();
      });
      return true;
    } catch {
      return false;
    }
  }

  // The preference survives suspended and interrupted states. A new user
  // gesture can retry even if an earlier resume has yet to settle.
  function wake() {
    if (!enabled || document.hidden || context?.state === 'running') return;
    discard();
    if (!prepare()) return;
    try {
      const attempt = context.resume();
      pending = attempt;
      const settled = () => { if (pending === attempt) pending = null; };
      attempt.then(settled, settled);
    } catch {
      pending = null;
    }
  }

  function enable(on) {
    if (!on) {
      enabled = false;
      stop();
      return false;
    }
    if (!prepare()) return false;
    enabled = true;
    wake();
    return true;
  }

  function play(name, intensity = 1) {
    if (!enabled || document.hidden || !Object.prototype.hasOwnProperty.call(palette, name)) return;
    if (!Number.isFinite(intensity) || intensity <= 0) return;
    // Never enqueue cues against a stopped clock, even if resume succeeds later.
    if (context.state !== 'running') {
      if (!pending) wake();
      return;
    }
    const now = context.currentTime;
    const small = name === 'pen' || name === 'tick';
    if (last.has(name) && now - last.get(name) < (small ? .025 : .06)) return;
    last.set(name, now);
    if (!clips.has(name)) clips.set(name, palette[name]());

    // Keep the long cues audible even when scrubbing a dial or stepping rapidly.
    for (const v of active) if (v.name === name && !small) fade(v);
    if (active.size >= 10) {
      const oldest = Array.from(active).find(v => v.name !== 'solve' && v.name !== 'dawn');
      if (oldest) fade(oldest);
    }
    const source = context.createBufferSource();
    const volume = context.createGain();
    const voice = { source, volume, name };
    source.buffer = clips.get(name);
    if (source.buffer.duration < .75) source.playbackRate.value = .91 + .18 * Math.random();
    volume.gain.setValueAtTime(Math.min(1, intensity), context.currentTime);
    source.connect(volume);
    volume.connect(output);
    source.onended = () => {
      active.delete(voice);
      source.disconnect();
      volume.disconnect();
    };
    active.add(voice);
    source.start();
  }

  for (const type of ['pointerdown', 'touchend', 'click', 'keydown']) {
    document.addEventListener(type, wake, { capture: true, passive: true });
  }
  document.addEventListener('visibilitychange', () => document.hidden ? discard() : wake());
  window.addEventListener('pagehide', discard);
  window.addEventListener('pageshow', wake);
  window.Foley = Object.freeze({ enable, play, stop, get enabled() { return enabled; } });
})();
