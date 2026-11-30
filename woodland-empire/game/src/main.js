// Woodland Empire - boot, loop, input and glue (bible Ch. 29-30).
// Boot order follows the Playables rules: first frame drawn -> firstFrameReady(); save loaded
// (loadData awaited before any saveData); loading screen removed -> gameReady().
import { RAW, MAPS } from './generated/defs.js';
import { makeWorld, TICK_HZ, seasonOf } from './sim/world.js';
import { newGame, command, step, plotView, pileTotal, levelNet, currentObjective } from './sim/sim.js';
import { serialize, deserialize } from './sim/save.js';
import { createPlatform } from './platform/platform.js';
import { Telemetry } from './platform/telemetry.js';
import { Sfx } from './audio/sfx.js';
import { t, fmtTime, fmtMoney, fmtKg, fmtPerKg } from './i18n/strings.js';
import { Hud } from './ui/hud.js';
import { Ftue } from './ui/ftue.js';

const BUILD = 'L1-0.1.0';
const params = new URLSearchParams(location.search);
const DEBUG = params.has('debug');
const loadBar = document.getElementById('loadBar');
const progress = (p) => { loadBar.style.width = `${Math.round(p * 100)}%`; };

const platform = createPlatform();
const telemetry = new Telemetry({ build: BUILD, debug: DEBUG });
const sfx = new Sfx();
const world = makeWorld(RAW, MAPS, 1);

let state, view, hud, ftue;
let lastSaved = null;
let saveTimer = 0;
let running = false;
let rafId = 0;
let acc = 0;
let lastT = 0;
let frames = 0;
let speed = Number(params.get('speed')) || 1; // test hook: fast-forward in debug
const netSamples = [];
let ftueView = null;
let lastProgressTick = 0, lastProgressKey = '';
let prefs = { sfx: 0.8, text: 1, motion: 'full', contrast: 'normal', quality: 'auto' };

// ------------------------------------------------------------------ boot
async function boot() {
  // The loading screen is the first frame: tell the platform at once (bible Ch. 30).
  platform.firstFrameReady();
  progress(0.05);
  state = newGame(world, 1);
  // Load the save (always awaited before any save).
  let loadedWall = 0;
  try {
    const str = await platform.load();
    const loaded = deserialize(str);
    if (loaded) { state = loaded.state; lastSaved = str; loadedWall = loaded.wall; }
  } catch (e) { platform.logError?.(e); }
  progress(0.1);
  // Preferences saved with the game (older saves may still carry a language; it is ignored).
  const savedPrefs = state.flags.prefs || safeJson(platform.prefs.get());
  if (savedPrefs) { const { lang, ...rest } = savedPrefs; prefs = { ...prefs, ...rest }; }
  const forced = params.get('quality');
  const { View, autoQuality, QUALITY } = await import('./render/scene.js');
  const quality = QUALITY[forced] ? forced : QUALITY[prefs.quality] ? prefs.quality : autoQuality();
  const canvas = document.getElementById('game');
  view = new View(canvas, world, { quality });
  resize();
  await view.load((p) => progress(0.15 + p * 0.8));
  applyPrefs();
  hud = new Hud(document.getElementById('app'), world, actions);
  ftue = new Ftue(world, telemetry);
  hud.translate();
  bindInput(canvas);
  platform.onPause(pause);
  platform.onResume(resume);
  sfx.setPlatformEnabled(platform.audioEnabled());
  platform.onAudioChange((on) => sfx.setPlatformEnabled(on));
  window.addEventListener('resize', resize);
  view.update(state, 1, 0); // compile shaders and draw the world behind the loading screen
  progress(1);
  telemetry.track('session_start', { level: state.level, build: BUILD, platform: platform.name, resumed: !!lastSaved, quality, play_minutes: Math.round(state.tick / TICK_HZ / 60) });
  if (!state.lvl.started) { state.lvl.started = true; telemetry.track('level_start', { level: state.level }); }
  const loading = document.getElementById('loading');
  loading.classList.add('hide');
  setTimeout(() => {
    loading.remove();
    platform.gameReady();
    resume();
  }, 380);
  exposeTestHooks(loadedWall);
}
const safeJson = (s) => { try { return s ? JSON.parse(s) : null; } catch { return null; } };

// ------------------------------------------------------------------ loop
function frame(now) {
  if (!running) return;
  rafId = requestAnimationFrame(frame);
  const dtMs = Math.min(250, now - (lastT || now));
  lastT = now;
  frames++;
  telemetry.frame(dtMs);
  if (frames % 600 === 0) telemetry.track('render_info', view.info());
  acc += (dtMs / 1000) * speed;
  let steps = 0;
  const maxSteps = speed > 1 ? 2000 : 10;
  while (acc >= 1 / TICK_HZ && steps < maxSteps) {
    view.beforeTick(state);
    const ev = step(world, state);
    handleEvents(ev);
    if (state.tick % TICK_HZ === 0) sampleNet();
    acc -= 1 / TICK_HZ; steps++;
  }
  if (steps >= maxSteps) acc = 0;
  const now2 = now / 1000;
  ftueView = ftue.update(state, now2, (s) => { command(world, state, { type: 'flag', key: 'ftue', value: s }); });
  // work sounds while chopping
  if (state.owner.job && state.owner.t > 0 && (state.owner.job.k === 'harvest' || state.owner.job.k === 'harvest_old')) {
    if (now2 - (frame.lastChop || 0) > 0.5) { frame.lastChop = now2; sfx.play('chop'); view.burst(state.owner.x + Math.sin(state.owner.dir) * 0.8, 0.9, state.owner.z + Math.cos(state.owner.dir) * 0.8, 0xe8c58f, 3, 0.6, 1.2); }
  }
  sfx.ambience(now2);
  view.update(state, acc * TICK_HZ, dtMs / 1000, { ring: ftueView?.target || null });
  if (frames % 6 === 0) renderHud();
  saveTimer += dtMs / 1000;
  if (saveTimer > 60) save('interval');
  stallCheck();
}

function renderHud() {
  const perMin = netSamples.length > 1 ? (netSamples[netSamples.length - 1] - netSamples[0]) * (60 / (netSamples.length - 1)) : 0;
  const hasEmptyRow = !!emptiestRow();
  hud.render(state, {
    perMin,
    objective: currentObjective(world, state),
    plantRow: hasEmptyRow,
    highlight: ftueView?.highlight || null,
    mentorKey: ftueView && !ftueView.quiet ? ftueView.key : null,
  });
  const tg = ftueView?.target;
  hud.pointer(tg && !hud.sheetOpen ? view.project(tg.x, 4, tg.z, window.innerWidth, window.innerHeight) : null);
}

function sampleNet() {
  netSamples.push(levelNet(state));
  if (netSamples.length > 61) netSamples.shift();
}

function pause() {
  if (!running) return;
  running = false;
  cancelAnimationFrame(rafId);
  sfx.suspend();
  save('pause');
  telemetry.flushPerf({ level: state.level });
  telemetry.track('session_end', { level: state.level, play_minutes: Math.round(state.tick / TICK_HZ / 60) });
}
function resume() {
  if (running) return;
  running = true;
  lastT = 0;
  sfx.resume();
  rafId = requestAnimationFrame(frame);
}

// ------------------------------------------------------------------ events -> feedback
function handleEvents(events) {
  for (const e of events) {
    view.onEvent(e, state);
    switch (e.type) {
      case 'planted': sfx.play('plant'); break;
      case 'watered': sfx.play('water'); break;
      case 'felled': sfx.play('fall'); break;
      case 'stacked': sfx.play('stack'); break;
      case 'buyer_arrived': sfx.play('donkey'); break;
      case 'objective_done':
        sfx.play('objective');
        hud.toast(t('toast.objective'), true);
        telemetry.track('milestone_complete', { level: state.level, milestone_id: e.id, minutes_into_level: +(state.tick / TICK_HZ / 60).toFixed(2) });
        save('milestone');
        break;
      case 'level_complete':
        sfx.play('level');
        telemetry.track('level_complete', { level: e.level, minutes_active: +e.minutes.toFixed(2), net_earned: state.lvl.doneNet ?? levelNet(state) });
        save('level');
        setTimeout(() => hud.openComplete(state, e.minutes), 900);
        break;
      default: break;
    }
  }
}

function run(cmd, { quiet = false } = {}) {
  const r = command(world, state, cmd);
  if (!r.ok) {
    if (!quiet) {
      const map = { no_cash: 'toast.noCash', already_queued: 'toast.alreadyQueued', no_buyer: 'toast.noBuyer', already_watered: 'toast.alreadyWatered', not_mature: 'toast.notMature' };
      if (map[r.reason]) { hud.toast(t(map[r.reason])); sfx.play('reject'); }
    }
    return r;
  }
  handleEvents(r.events);
  for (const e of r.events) {
    if (e.type === 'sold') {
      sfx.play('coin');
      const [x, z] = world.map.buyer_spot.pos;
      hud.coin(view.project(x, 2, z, innerWidth, innerHeight), e.amount);
      hud.toast(t('toast.sold', { kg: fmtKg(e.kg), price: fmtPerKg(e.perKg), money: fmtMoney(e.amount) }), true);
      telemetry.track('sale', { product: 'log_bundle', qty: e.qty, kg: e.kg, usd: e.amount, level: state.level });
      save('sale');
    }
    if (e.type === 'bought') {
      sfx.play('buy');
      hud.toast(t('toast.bought', { item: t(`shop.${e.key}`) }), true);
      telemetry.track('purchase', { item_id: e.key, usd: e.cost, cash_after: state.cash });
      save('purchase');
    }
    if (e.type === 'queued') sfx.play('tap');
  }
  return r;
}

// ------------------------------------------------------------------ save
async function save(reason) {
  saveTimer = 0;
  try {
    state.flags.prefs = prefs;
    const str = serialize(state, lastSaved, Math.floor(Date.now() / 1000));
    await platform.save(str);
    lastSaved = str;
    if (DEBUG) console.debug('saved', reason, str.length);
  } catch (e) {
    telemetry.track('save_error', { reason: String(e.message || e).slice(0, 80), size_bytes: lastSaved?.length || 0 });
    hud?.toast(t('toast.saveError'));
  }
}

// ------------------------------------------------------------------ actions (from HUD)
function emptiestRow() {
  let best = null, n = 0;
  for (const row of world.map.rows) {
    const c = world.plots.filter((p) => p.row === row.id && plotView(world, state, p.id).state === 'empty' && !state.queue.some((j) => j.k === 'plant' && j.plot === p.id)).length;
    if (c > n) { n = c; best = row.id; }
  }
  return best;
}
const actions = {
  build: BUILD,
  state: () => state,
  prefs: () => prefs,
  plantRow: () => { const r = emptiestRow(); if (r) run({ type: 'plantRow', row: r }); },
  cancel: () => run({ type: 'cancel' }),
  sell: (qty) => run({ type: 'sell', qty }),
  buy: (key) => run({ type: 'buy', key }),
  showMe: () => {
    const o = currentObjective(world, state);
    const m = world.map;
    let p = null;
    if (!o) return;
    if (o.type === 'sell') p = m.buyer_spot.pos;
    else if (o.type === 'buy') { hud.openShop(); return; }
    else if (o.type === 'harvest') { const pl = world.plots.find((x) => plotView(world, state, x.id).state === 'mature'); p = pl ? [pl.x, pl.z] : state.oldTree.state === 'mature' ? m.old_tree.pos : null; }
    else { const pl = world.plots.find((x) => ['empty', 'young'].includes(plotView(world, state, x.id).state)); p = pl ? [pl.x, pl.z] : [0, 0]; }
    if (p) view.focus(p[0], p[1]);
  },
  setPref: async (k, v) => {
    prefs[k] = ['sfx', 'text'].includes(k) ? Number(v) : v;
    applyPrefs();
    hud.translate();
    await save('prefs');
    // Graphics quality rebuilds the renderer, so it takes effect on a reload.
    if (k === 'quality' && v !== view.qualityName) location.reload();
  },
  reset: () => {
    state = newGame(world, 1);
    netSamples.length = 0;
    view.prevOwner = null;
    telemetry.track('reset', {});
    save('reset');
  },
  sheetChanged: () => {},
};

function applyPrefs() {
  sfx.setVolume(prefs.sfx);
  document.documentElement.style.setProperty('--scale', prefs.text);
  document.documentElement.dataset.motion = prefs.motion;
  document.documentElement.dataset.contrast = prefs.contrast;
  if (view) view.reducedMotion = prefs.motion === 'reduced' || matchMedia('(prefers-reduced-motion: reduce)').matches;
  try { platform.prefs.set(JSON.stringify(prefs)); } catch { /* optional */ }
  document.getElementById('game').setAttribute('aria-label', t('a11y.canvas'));
}

// ------------------------------------------------------------------ tap -> intent
function targetsAt(x, z) {
  const m = world.map;
  const near = (p, r) => Math.hypot(p[0] - x, p[1] - z) <= r;
  if (state.buyer.state === 'present' && near(m.buyer_spot.pos, 1.6)) return { kind: 'buyer' };
  if (state.oldTree.state === 'mature' && near(m.old_tree.pos, 1.8)) return { kind: 'oldTree' };
  if (near(m.log_pile.pos, 1.8)) return { kind: 'pile' };
  if (near(m.seedling_crate.pos, 1.3)) return { kind: 'crate' };
  const half = m.plot_size_m / 2 + 0.15;
  const plot = world.plots.find((p) => Math.abs(p.x - x) <= half && Math.abs(p.z - z) <= half);
  if (plot) return { kind: 'plot', id: plot.id };
  return { kind: 'ground', x, z };
}

function act(target) {
  sfx.unlock();
  switch (target.kind) {
    case 'buyer': case 'pile':
      if (state.buyer.state === 'present') hud.openSell(); else hud.toast(t('toast.noBuyer'));
      break;
    case 'crate': hud.openShop(); break;
    case 'oldTree': run({ type: 'harvest', plot: 'old' }); break;
    case 'plot': {
      const v = plotView(world, state, target.id);
      if (v.state === 'locked') { hud.toast(t('plot.locked')); hud.openShop(); }
      else if (v.state === 'empty') run({ type: 'plant', plot: target.id });
      else if (v.state === 'mature') run({ type: 'harvest', plot: target.id });
      else if (v.state === 'young' && state.plots[target.id].wStage !== 'young') run({ type: 'water', plot: target.id });
      else if (v.state !== 'stump') {
        const sp = world.d.species[v.species];
        const left = ((1 - v.progress) * sp.growth_min * 60) / seasonOf(world, state.tick).growth;
        hud.toast(t('plot.ready', { t: fmtTime(left) }));
      }
      break;
    }
    default: run({ type: 'move', x: target.x, z: target.z }, { quiet: true });
  }
}

// ------------------------------------------------------------------ input
function bindInput(canvas) {
  const pointers = new Map();
  let downAt = null, moved = 0, pinch0 = 0;
  canvas.addEventListener('pointerdown', (e) => {
    sfx.unlock();
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY, button: e.button });
    if (pointers.size === 1) { downAt = { x: e.clientX, y: e.clientY, t: performance.now() }; moved = 0; }
    if (pointers.size === 2) { const [a, b] = [...pointers.values()]; pinch0 = Math.hypot(a.x - b.x, a.y - b.y); }
  });
  canvas.addEventListener('pointermove', (e) => {
    const p = pointers.get(e.pointerId);
    if (!p) return;
    const dx = e.clientX - p.x, dy = e.clientY - p.y;
    if (pointers.size === 2) {
      const [a, b] = [...pointers.values()];
      p.x = e.clientX; p.y = e.clientY;
      const d = Math.hypot(a.x - b.x, a.y - b.y);
      if (pinch0) view.zoom(pinch0 / d);
      pinch0 = d;
      view.dragPan(dx / 2, dy / 2, canvas.clientHeight);
      moved += 99;
      return;
    }
    p.x = e.clientX; p.y = e.clientY;
    moved += Math.abs(dx) + Math.abs(dy);
    if (moved > 12 || p.button === 2) view.dragPan(dx, dy, canvas.clientHeight);
  });
  const up = (e) => {
    const p = pointers.get(e.pointerId);
    pointers.delete(e.pointerId);
    if (!p || pointers.size > 0 || !downAt) return;
    if (moved <= 12 && p.button !== 2) {
      const g = view.pick(e.clientX, e.clientY, canvas.clientWidth, canvas.clientHeight);
      if (g) act(targetsAt(g.x, g.z));
    }
    downAt = null;
  };
  canvas.addEventListener('pointerup', up);
  canvas.addEventListener('pointercancel', (e) => { pointers.delete(e.pointerId); downAt = null; });
  canvas.addEventListener('contextmenu', (e) => e.preventDefault());
  canvas.addEventListener('wheel', (e) => { e.preventDefault(); view.zoom(e.deltaY > 0 ? 1.12 : 1 / 1.12); }, { passive: false });
  // Keyboard: arrows/WASD move the owner, Tab cycles targets, Enter acts, +/- zoom, 1 shop, 2 sell.
  const held = new Set();
  let focusIdx = -1;
  const keyTargets = () => {
    const m = world.map; const list = [];
    if (state.oldTree.state === 'mature') list.push({ kind: 'oldTree', pos: m.old_tree.pos, label: t('target.oldTree') });
    world.plots.forEach((p) => { if (state.plots[p.id].open) list.push({ kind: 'plot', id: p.id, pos: [p.x, p.z], label: t('target.plot', { n: p.id + 1 }) }); });
    list.push({ kind: 'pile', pos: m.log_pile.pos, label: t('target.pile') });
    if (state.buyer.state === 'present') list.push({ kind: 'buyer', pos: m.buyer_spot.pos, label: t('target.buyer') });
    return list;
  };
  window.addEventListener('keydown', (e) => {
    if (hud.sheetOpen) return;
    const k = e.key.toLowerCase();
    if (['arrowup', 'arrowdown', 'arrowleft', 'arrowright', 'w', 'a', 's', 'd'].includes(k)) { held.add(k); e.preventDefault(); }
    else if (k === 'tab') {
      e.preventDefault();
      const list = keyTargets();
      focusIdx = (focusIdx + (e.shiftKey ? -1 : 1) + list.length) % list.length;
      const tg = list[focusIdx];
      view.focus(tg.pos[0], tg.pos[1]);
      keyFocus = tg;
      hud.toast(tg.label);
    } else if (k === 'enter' || k === ' ') {
      if (keyFocus) { e.preventDefault(); act(keyFocus.kind === 'plot' ? { kind: 'plot', id: keyFocus.id } : { kind: keyFocus.kind }); }
    } else if (k === '+' || k === '=') view.zoom(1 / 1.15);
    else if (k === '-') view.zoom(1.15);
    else if (k === '1') hud.openShop();
    else if (k === '2') hud.openSell();
  });
  window.addEventListener('keyup', (e) => held.delete(e.key.toLowerCase()));
  let keyFocus = null;
  setInterval(() => {
    if (!held.size || !running) return;
    let dx = 0, dz = 0;
    // screen-relative directions for the 45° camera
    if (held.has('arrowup') || held.has('w')) { dx -= 1; dz -= 1; }
    if (held.has('arrowdown') || held.has('s')) { dx += 1; dz += 1; }
    if (held.has('arrowleft') || held.has('a')) { dx -= 1; dz += 1; }
    if (held.has('arrowright') || held.has('d')) { dx += 1; dz -= 1; }
    if (dx || dz) { const l = Math.hypot(dx, dz); run({ type: 'move', x: state.owner.x + (dx / l) * 1.2, z: state.owner.z + (dz / l) * 1.2 }, { quiet: true }); }
  }, 120);
}

function resize() {
  if (!view) return;
  view.resize(window.innerWidth, window.innerHeight);
}

function stallCheck() {
  const key = `${state.stats.planted}-${state.stats.harvested}-${state.stats.sold}-${state.lvl.bought.length}`;
  if (key !== lastProgressKey) { lastProgressKey = key; lastProgressTick = state.tick; return; }
  if (state.tick - lastProgressTick > 180 * TICK_HZ) {
    telemetry.track('stall', { level: state.level, last_action: key });
    lastProgressTick = state.tick;
  }
}

// ------------------------------------------------------------------ test hooks
function exposeTestHooks(loadedWall) {
  window.__we = {
    build: BUILD,
    get state() { return state; },
    world,
    telemetry,
    platform: platform.name,
    loadedWall,
    frames: () => frames,
    running: () => running,
    cmd: (c) => run(c),
    tap: (x, z) => act(targetsAt(x, z)),
    project: (x, z) => view.project(x, 0, z, innerWidth, innerHeight),
    setSpeed: (s) => { speed = s; },
    save: () => save('test'),
    lastSaved: () => lastSaved,
    pileTotal: () => pileTotal(state),
    audio: () => ({ ctx: sfx.ctx?.state || 'none', platformOn: sfx.platformOn, volume: sfx.volume }),
    hud: () => hud,
    renderInfo: () => view.info(),
    camera: (x, z, dist) => { view.focus(x, z); if (dist) view.cam.targetDist = dist; },
  };
}

boot().catch((e) => {
  console.error(e);
  platform.logError?.(e);
  document.getElementById('loadTip').textContent = `Error: ${e.message}`;
});
