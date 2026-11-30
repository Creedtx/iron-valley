// End-to-end checks for the Level 1 browser build, in the pre-installed headless Chromium.
//   node tools/e2e_level1.mjs [--shots]
// Serves woodland-empire/ itself, then checks: boot and FTUE, a full Level 1 played through the
// real UI hooks at high speed, save and reload, the YouTube Playables lifecycle against a stand-in
// SDK (same rules as Iron Valley's tools/playables_check.mjs), dollars by weight, render budgets, phone portrait, and
// that the game makes no outside network requests. --shots writes docs/screenshots/level1/*.png.
import { createServer } from 'node:http';
import { readFile, mkdir } from 'node:fs/promises';
import { extname, join, dirname, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const require = createRequire(import.meta.url);
const { chromium, devices } = require('playwright');
const SHOTS = process.argv.includes('--shots');
const shotDir = join(root, 'docs', 'screenshots', 'level1');
if (SHOTS) await mkdir(shotDir, { recursive: true });

const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml' };
const server = createServer(async (req, res) => {
  const path = normalize(decodeURIComponent(new URL(req.url, 'http://x').pathname)).replace(/^(\.\.[/\\])+/, '');
  try {
    const body = await readFile(join(root, path));
    res.writeHead(200, { 'content-type': types[extname(path)] || 'application/octet-stream' });
    res.end(body);
  } catch { res.writeHead(404); res.end(); }
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const base = `http://127.0.0.1:${server.address().port}/game/index.html`;

const results = [];
const check = (ok, msg) => { results.push({ ok: !!ok, msg }); console.log(`${ok ? 'PASS' : 'FAIL'}  ${msg}`); };
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });

async function open(ctxOpts = {}, initScript = null) {
  const ctx = await browser.newContext(ctxOpts);
  const outside = [];
  await ctx.route('**/*', (route) => {
    const u = new URL(route.request().url());
    // The Playables page loads the SDK from YouTube; the stand-in SDK is injected instead.
    if (u.href === 'https://www.youtube.com/game_api/v1') return route.fulfill({ body: '', contentType: 'text/javascript' });
    if (u.hostname !== '127.0.0.1') { outside.push(u.href); return route.abort(); }
    return route.continue();
  });
  if (initScript) await ctx.addInitScript(initScript);
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  return { ctx, page, errors, outside };
}
const shot = async (page, name) => { if (SHOTS) await page.screenshot({ path: join(shotDir, `${name}.png`) }); };

// Plays like the node bot, but through window.__we in the real page.
const PLAY = `(() => new Promise((resolve) => {
  const w = __we.world;
  __we.setSpeed(60);
  const id = setInterval(() => {
    const s = __we.state;
    if (s.lvl.done) { clearInterval(id); __we.setSpeed(1); resolve(true); return; }
    if (s.oldTree.state === 'mature') __we.cmd({ type: 'harvest', plot: 'old' });
    if (s.buyer.state === 'present' && __we.pileTotal() > 0) __we.cmd({ type: 'sell', qty: 'all' });
    if (!s.owned.hand_trolley && s.stats.planted >= 12 && s.cash >= 40) __we.cmd({ type: 'buy', key: 'hand_trolley' });
    if (s.owned.hand_trolley && !s.owned.row2 && s.cash >= 200) __we.cmd({ type: 'buy', key: 'row2' });
    for (const p of w.plots) {
      const ps = s.plots[p.id];
      if (!ps.open || ps.stump > 0) continue;
      if (!ps.sp && s.cash >= 10 && !s.queue.some((j) => j.plot === p.id)) __we.cmd({ type: 'plant', plot: p.id });
      else if (ps.sp && ps.prog >= 1 && !s.queue.some((j) => j.plot === p.id)) __we.cmd({ type: 'harvest', plot: p.id });
      else if (ps.sp && s.stats.watered === 0 && ps.prog > 0.2 && ps.prog < 0.55 && !s.queue.some((j) => j.k === 'water')) __we.cmd({ type: 'water', plot: p.id });
    }
  }, 50);
}))()`;

try {
  // ---------------------------------------------------------------- web build: full level
  {
    const { ctx, page, errors, outside } = await open({ viewport: { width: 1280, height: 720 } });
    await page.goto(`${base}?debug`);
    await page.evaluate(() => localStorage.clear());
    await page.reload();
    const t0 = Date.now();
    await page.waitForFunction(() => window.__we && window.__we.running() && !document.getElementById('loading'), null, { timeout: 60000 });
    check(true, `boots to a running game in ${((Date.now() - t0) / 1000).toFixed(1)} s (software GL)`);
    check(await page.evaluate(() => __we.state.cash === 250 && __we.state.level === 1), 'fresh game: Level 1, $250');
    const mentor = await page.waitForFunction(() => !!document.querySelector('#mentor:not([hidden])'), null, { timeout: 15000 }).then(() => true, () => false);
    check(mentor, 'mentor bubble shows the FTUE intro');
    await shot(page, '01_start');
    // Tap the first plot through the real tap -> intent path
    await page.evaluate(() => { const p = __we.world.plots[0]; __we.tap(p.x, p.z); });
    check(await page.evaluate(() => __we.state.queue.some((j) => j.k === 'plant') || __we.state.owner.job?.k === 'plant'), 'tapping an empty plot queues planting');
    check(await page.evaluate(() => __we.state.cash === 240), 'seedling charged ($10)');
    // Screen tap on the canvas lands on a plot
    const pt = await page.evaluate(() => { const p = __we.world.plots[1]; return __we.project(p.x, p.z); });
    await page.mouse.click(pt.x, pt.y);
    check(await page.evaluate(() => __we.state.cash === 230), 'clicking a plot on screen plants it (picking works)');
    await page.waitForTimeout(4000);
    await shot(page, '02_planting');
    await page.evaluate(PLAY);
    const s = await page.evaluate(() => ({ done: __we.state.lvl.done, net: __we.state.lvl.income - __we.state.lvl.spend, min: __we.state.lvl.doneTick / 600 }));
    check(s.done, `Level 1 completed through the page in ${s.min.toFixed(1)} game minutes (net $${s.net})`);
    await page.waitForTimeout(1500);
    check(await page.evaluate(() => __we.hud().sheetOpen === 'complete'), 'level-complete card opens');
    // Render budget (bible Ch. 32) with the full woodlot on screen, after the level.
    const info = await page.evaluate(() => __we.renderInfo());
    check(info.triangles <= 150000 && info.calls <= 120, `render budget at ${info.quality} (incl. shadow pass): ${info.triangles} triangles (<= 150K), ${info.calls} draw calls (<= 120)`);

    await shot(page, '04_complete');
    const sale = await page.evaluate(() => __we.telemetry.events.find((e) => e.name === 'sale'));
    check(sale && sale.kg > 0 && Math.abs(sale.usd - sale.kg * 0.06) < 0.01, `logs sold by weight in dollars (${sale?.kg} kg -> $${sale?.usd})`);
    check(await page.evaluate(() => /^\$[\d,.]+/.test(document.getElementById('cashV').textContent)), 'HUD shows cash in US dollars');
    const tel = await page.evaluate(() => __we.telemetry.events.map((e) => e.name));
    for (const n of ['session_start', 'level_start', 'ftue_step', 'milestone_complete', 'sale', 'purchase', 'level_complete']) check(tel.includes(n), `telemetry event ${n}`);
    // Save and reload
    await page.evaluate(() => __we.save());
    const size = await page.evaluate(() => __we.lastSaved().length);
    check(size < 64 * 1024, `save is ${(size / 1024).toFixed(1)} KiB (< 64 KiB)`);
    await page.reload();
    await page.waitForFunction(() => window.__we && window.__we.running(), null, { timeout: 60000 });
    check(await page.evaluate(() => __we.state.lvl.done && __we.state.owned.row2 && __we.state.stats.planted > 12), 'reload restores the completed level from the save');
    check(errors.length === 0, `no page errors (${errors.slice(0, 3).join(' | ')})`);
    check(outside.length === 0, `no outside network requests (${outside.slice(0, 3).join(', ')})`);
    await ctx.close();
  }

  // ---------------------------------------------------------------- Playables lifecycle (source and packaged bundle)
  const targets = [['source', base]];
  if (await readFile(join(root, 'dist', 'playables', 'game.js')).then(() => true, () => false)) targets.push(['bundle', base.replace('/game/index.html', '/dist/playables/index.html')]);
  for (const [label, url] of targets) {
    console.log(`-- Playables lifecycle: ${label}`);
    const MOCK = `(() => { const L = window.__yt = { log: [], saves: [], loadDone: false, audioOn: true };
      const t = (n) => L.log.push([n, Math.round(performance.now()), !!document.getElementById('loading')]);
      window.ytgame = { IN_PLAYABLES_ENV: true, SDK_VERSION: 'mock',
        game: { firstFrameReady() { t('firstFrameReady'); }, gameReady() { t('gameReady'); },
          loadData() { t('loadData'); return new Promise((r) => setTimeout(() => { L.loadDone = true; t('loadDone'); r(''); }, 300)); },
          saveData(s) { L.saves.push({ len: s.length, beforeLoad: !L.loadDone }); return Promise.resolve(); } },
        system: { isAudioEnabled() { return L.audioOn; }, onAudioEnabledChange(cb) { L.audio = cb; }, onPause(cb) { L.pause = cb; }, onResume(cb) { L.resume = cb; }, getLanguage() { return Promise.resolve('ur-PK'); } },
        engagement: { sendScore() { return Promise.resolve(); } }, health: { logError() {}, logWarning() {} } }; })();`;
    const { ctx, page, errors, outside } = await open({ viewport: { width: 1280, height: 720 } }, MOCK);
    await page.goto(url);
    await page.waitForFunction(() => window.__we && window.__yt.log.some((x) => x[0] === 'gameReady'), null, { timeout: 60000 });
    const L = await page.evaluate(() => window.__yt.log);
    const idx = (n) => L.findIndex((x) => x[0] === n);
    check(await page.evaluate(() => __we.platform === 'playables'), 'Playables adapter selected when ytgame.IN_PLAYABLES_ENV');
    check(idx('firstFrameReady') === 0 && L[0][2] === true, 'firstFrameReady is the first SDK call, while the loading screen shows');
    check(idx('loadDone') >= 0 && idx('loadDone') < idx('gameReady'), 'save loaded before gameReady');
    check(idx('gameReady') > idx('firstFrameReady') && L[idx('gameReady')][2] === false, 'gameReady only after the loading screen is gone');
    await page.evaluate(() => { const p = __we.world.plots[0]; __we.tap(p.x, p.z); __we.cmd({ type: 'buy', key: 'hand_trolley' }); });
    await page.waitForTimeout(300);
    const saves = await page.evaluate(() => window.__yt.saves);
    check(saves.length > 0 && saves.every((x) => !x.beforeLoad), `saveData only after loadData (${saves.length} saves)`);
    check(await page.evaluate(() => document.documentElement.lang === 'en' && document.documentElement.dir === 'ltr'), 'English only, whatever language the platform reports (ur-PK here)');
    const f0 = await page.evaluate(() => { window.__yt.pause(); return __we.frames(); });
    await page.waitForTimeout(600);
    const f1 = await page.evaluate(() => __we.frames());
    check(f0 === f1 && !(await page.evaluate(() => __we.running())), `onPause stops the loop and rendering (frames ${f0} -> ${f1})`);
    check(await page.evaluate(() => window.__yt.saves.length) > saves.length, 'onPause saves');
    await page.evaluate(() => window.__yt.resume());
    await page.waitForTimeout(400);
    check((await page.evaluate(() => __we.frames())) > f1, 'onResume restarts the loop');
    await page.evaluate(() => window.__yt.audio(false));
    check((await page.evaluate(() => __we.audio().platformOn)) === false, 'YouTube mute turns game audio off');
    await page.evaluate(() => window.__yt.audio(true));
    check((await page.evaluate(() => __we.audio().platformOn)) === true, 'YouTube unmute turns game audio back on');
    check(errors.length === 0, `no page errors (${errors.slice(0, 3).join(' | ')})`);
    check(outside.length === 0, 'no outside network requests');
    await ctx.close();
  }

  // ---------------------------------------------------------------- phone portrait + accessibility prefs + low quality
  {
    const { ctx, page, errors } = await open({ ...devices['Pixel 7'] });
    await page.goto(`${base}?debug&quality=low`);
    await page.evaluate(() => localStorage.clear());
    await page.reload();
    await page.waitForFunction(() => window.__we && window.__we.running() && !document.getElementById('loading'), null, { timeout: 60000 });
    const lowInfo = await page.evaluate(() => __we.renderInfo());
    check(lowInfo.quality === 'low' && lowInfo.triangles <= 100000 && lowInfo.calls <= 80, `low quality on a phone: ${lowInfo.triangles} triangles, ${lowInfo.calls} draw calls`);
    await page.evaluate(() => { __we.hud().a.setPref('text', 1.25); });
    await page.waitForTimeout(500);
    check(await page.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue('--scale').trim() === '1.25'), 'text size preference applies');
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth);
    check(overflow, 'no horizontal overflow on a phone in portrait');
    const small = await page.evaluate(() => [...document.querySelectorAll('button')].filter((b) => b.offsetParent && (b.getBoundingClientRect().height < 44 || b.getBoundingClientRect().width < 44)).map((b) => b.id || b.textContent.trim()));
    check(small.length === 0, `tap targets at least 44 px (${small.join(', ')})`);
    await shot(page, '06_phone');
    check(errors.length === 0, `no page errors (${errors.slice(0, 3).join(' | ')})`);
    await ctx.close();
  }
} finally {
  await browser.close();
  server.close();
}
const failed = results.filter((r) => !r.ok).length;
console.log(`\n${results.length - failed}/${results.length} checks passed`);
process.exit(failed ? 1 : 0);
