// Build 0.58 (bug 7): the walk-in melt shop at Level 8, and the stand-offs round it. The furnace house is a melt shop the
// owner can walk into: a tilting arc furnace with its electrode mast, a ladle on its transfer car, the caster and the strand
// out through the south wall to the cooling bed, the glazed pulpit, the crane, the stack. The first hand sits at the pulpit
// console, the second on the slag-door platform; Joe watches from the walkway. At the lunch whistle both walk out by the
// shop door and the fork gate and eat in the mess; the beam truck starts no run while they go and come back; a worker asked
// out of a forklift's way never walks through it to get clear. The WC alley: queue spots are not way points, the lines
// stand clear of the walking lane, and nobody stands stuck in the alley.
//   node tools/fixes069.mjs <url> <outDir>
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, out] = process.argv.slice(2); fs.mkdirSync(out, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:2400000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:900, height:1100, deviceScaleFactor:1 });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 20', { timeout:300000 });
const ev = (f, a) => p.evaluate(f, a), wait = ms => new Promise(r => setTimeout(r, ms));
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
const run = (secs, cond) => ev(([secs, cond]) => { const v = window.__iv, S = v.S, f = cond ? new Function('v', 'S', 'return ' + cond) : null; v.hold = true; let t = 0;
  while (t < secs) { if (v.cardOpen && !window.__keep) v.nextCard(); if (S.call) { if (S.call.dock === 2) v.acceptCall2(S.call), S.call = null; else v.acceptCall(); v.closeOffice(); } if (S.order && !S.order.briefed) v.briefOrder(null);
    if (S.order && S.order.ready && v.truck.state === 'docked' && !v.trip) v.signOrder(v.owner); if (S.order2 && S.order2.ready && v.truckB && v.truckB.state === 'docked') v.signOrder2(v.owner);
    if (S.store < 12 && !S.delivery) v.orderTimber(24); if (S.coils < 3 && !S.delivery) v.orderSteel(4); window.__each && window.__each(v); v.step(.05); t += .05; if (f && f(v, S)) break; }
  v.hold = false; return t; }, [secs, cond]);
const shot = async (name, at, zoom = 1.4) => { await ev(([at, zoom]) => { const v = window.__iv; v.hold = false; v.camLock = at; v.camZoom = zoom; }, [at, zoom]); await wait(2600); await p.screenshot({ path:path.join(out, name) }); await ev(() => { window.__iv.camLock = null; }); };
// Level 8 by the quick road: every level's build done, the furnace lit, two furnace hands and the foreman, the beam store at zone A
await ev(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 300000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true; v.evNext = 1e9;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(2); v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false); v.hire('operator'); v.hire('loader'); v.hire('helper'); v.closeOffice(); v.applyRestore('hatch', false);
  S.plots.north = { st:3 }; v.buyField(false); S.levelUp = true; await v.startLevel(3); v.closeOffice(); v.startPressBuild(false); v.finishPress(false); v.hire('operator'); v.hire('mechanic'); v.hire('helper'); v.closeOffice();
  S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift && v.buyForklift(false); S.levelUp = true; await v.startLevel(4); v.closeOffice(); v.startSaw2Build(false); v.finishSaw2(false); v.hire('operator'); v.hire('loader'); v.closeOffice(); S.plots.road = { st:3 }; v.finishPlot('road', false);
  for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(5); while (v.cardOpen) v.nextCard(); v.closeOffice();
  S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.startMill2Build(false); v.finishMill2(false); v.hire('operator'); v.hire('loader'); v.hire('mechanic'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.gus.retired = true; S.perks.freeClerk = true; S.shipped = 1990;
  S.levelUp = true; await v.startLevel(6); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.hire('clerk'); v.hire('forklift'); v.closeOffice(); for (const k of ['saw', 'pipe', 'tool']) v.finishRefit(k, false); S.levelUp = true; await v.startLevel(7); while (v.cardOpen) v.nextCard(); v.closeOffice(); S.levelUp = true; await v.startLevel(8); while (v.cardOpen) v.nextCard(); v.closeOffice();
  S.cash += 400000; S.l8.scrap = 30; S.l8.ore = 30; v.syncHeaps && v.syncHeaps(); v.applyRestore('hd', true); v.applyRestore('furnace', true); v.hire('operator'); v.hire('operator'); v.hire('foreman'); v.closeOffice(); for (const st of S.staff) st.posted = true; v.S.time = v.dayNo() * 600 + 90;
  S.l8.zonesShown = true; v.chooseStore('A'); v.hire('forklift'); v.closeOffice(); for (const st of S.staff) st.posted = true; v.owner.o.position.set(-2, 0, 6); });
// 1. the shop
check(await ev(() => { const v = window.__iv, m = v.M.melt; return !!m && v.isHD(m) && ['ms_shell', 'ms_south', 'ms_roof', 'ms_tilt', 'ms_elec', 'ms_ladle', 'ms_tip', 'ms_crane'].every(n => m.getObjectByName(n)); }), 'the melt shop stands, HD, with its tilting furnace, electrode mast, ladle car, ladle, crane, roof and south wall');
check(await ev(() => { const v = window.__iv, k = v.COLKEYS(); return ['furnace', 'msPulpit', 'msE', 'msS1', 'msS2', 'msTable', 'msStack'].every(n => k.includes(n)); }), 'its colliders: the hot zone behind the railing, the pulpit, the walls either side of the door, the roller table, the stack');
check(await ev(() => { const v = window.__iv; let glass = 0; v.M.melt.getObjectByName('ms_shell').traverse(o => { if (o.isMesh && o.material.name === 'IV_Lamp' && o.material.transparent && o.material.opacity < .5) glass++; }); return glass > 0; }), 'the pulpit\'s windows are glass');
// the owner walks in by the door to the pulpit; the hot zone is behind the railing
const walkIn = await ev(() => { const v = window.__iv, c = [...v.staffObj.values()].find(s => s.st.role === 'loader'), from = [-16.6, -6.2], bad = [];
  for (const sp of [[-16.85, -13.85], [-16.9, -10.8]]) { c.o.position.set(from[0], 0, from[1]); v.goTo(c, sp[0], sp[1]); let a = from, ok = c.path && c.path.length; for (const q of c.path || []) { if (v.segBlocked(a[0], a[1], q[0], q[1], .05)) ok = false; a = q; } const e = c.path && c.path[c.path.length - 1]; if (!ok || !e || Math.hypot(e[0] - sp[0], e[1] - sp[1]) > .05) bad.push(sp.join(',')); }
  c.path = null; return { bad, hot:v.segBlocked(-17.2, -12.6, -19.5, -12.6, .05) && v.segBlocked(-17.2, -14.0, -21.0, -14.0, .05) }; });
check(walkIn.bad.length === 0 && walkIn.hot, `in from the yard by the shop door to the pulpit door and the walkway (${walkIn.bad.join(' ') || 'all reached'}); the furnace and the rails are behind the railing (${walkIn.hot})`);
await ev(() => { const v = window.__iv; v.owner.o.position.set(-16.6, 0, -11.2); v.owner.autoPath = null; v.owner.stepTo = null; v.hold = false; }); await p.waitForFunction(() => { const f = window.__iv.M.fade.find(g => g.nodes.some(n => n.name === 'ms_roof')); return f && f.a < .3; }, { timeout:60000, polling:500 }).catch(() => {});
const fade = await ev(() => { const f = window.__iv.M.fade.find(g => g.nodes.some(n => n.name === 'ms_roof')); return f ? { inside:f.inside, a:+(f.a ?? 1).toFixed(2), n:f.nodes.map(n => n.name) } : null; });
check(!!fade && fade.inside && fade.a < .3 && fade.n.includes('ms_south'), 'the owner on the walkway: the roof and the south wall fade, the works are in view ' + JSON.stringify(fade));
// 2. the crew at their posts, and a heat
await run(80, "v.furnOps().filter(c => c.state === 'furnace' && c.msAt != null).length === 2");
const posts = await ev(() => window.__iv.furnOps().map(c => [c.msAt, +c.o.position.x.toFixed(2), +c.o.position.y.toFixed(2), +c.o.position.z.toFixed(2), c.anim || '']));
check(posts.length === 2 && posts.some(q => q[0] === 0 && Math.hypot(q[1] + 17.35, q[3] + 15.6) < .1) && posts.some(q => q[0] === 1 && Math.hypot(q[1] + 22.4, q[3] + 12.0) < .1 && Math.abs(q[2] - .45) < .02), 'the first hand at the pulpit console, the second up on the slag-door platform ' + JSON.stringify(posts));
const heat = await ev(() => { const v = window.__iv, seen = { tilt:0, ladle:0, tip:0, stream:0, bar:0, arc:0 }; v.hold = true; let t = 0;
  while (t < 40) { v.step(.05); t += .05; const A = v.msA; if (!A) continue; if (A.tilt < -.2) seen.tilt++; if (A.ladle > 2.7) seen.ladle++; if (A.tip > .5) seen.tip++; if (v.M.msStream.visible) seen.stream++; if (v.M.msBar.visible) seen.bar++; if (v.M.furnLight.intensity > 10 && A.elec < .05) seen.arc++; }
  v.hold = false; return { seen, made:v.S.l8.made }; });
check(Object.values(heat.seen).every(n => n > 0) && heat.made >= 2, `a heat: the arc under the electrodes, the furnace tilts to tap, the ladle runs to the caster and tips, the stream, the strand out to the bed (${JSON.stringify(heat)})`);
await ev(() => { const v = window.__iv; v.owner.o.position.set(-16.6, 0, -11.5); }); await shot('ms_walkway.png', [-20, -12.6], 1.0);
// 3. a long stretch: the beam truck, the foreman's stop, nobody stuck round the compound or in the WC alley
await ev(() => { const v = window.__iv; v.owner.o.position.set(-2, 0, 6); window.__mon = { still:0, worst:0, last:null, un:[], n0:v.S.unstuck || 0, joe:99, walls:[] }; const SH = [-25, -17.5, -15.5, -8.5], inS = (x, z) => x > SH[0] && x < SH[2] && z > SH[1] && z < SH[3], prev = new Map();
  window.__each = v => { const m = window.__mon, f = v.fork8; if (f.o) { const k = f.o.position.x.toFixed(2) + ',' + f.o.position.z.toFixed(2); if ((f.state === 'go' || f.state === 'fetch') && k === m.last) { m.still += .05; m.worst = Math.max(m.worst, m.still); } else m.still = 0; m.last = k; }
    if ((v.S.unstuck || 0) > m.n0) { m.n0 = v.S.unstuck; const e = v.S.unstuckLog[v.S.unstuckLog.length - 1], at = (/ at (-?[\d.]+),(-?[\d.]+)/.exec(e) || []).slice(1).map(Number);
      const near = at.length ? [...v.staffObj.values(), v.owner].filter(c => c && c.o.visible && Math.hypot(c.o.position.x - at[0], c.o.position.z - at[1]) < 1.3 && Math.hypot(c.o.position.x - at[0], c.o.position.z - at[1]) > .05).map(c => (c === v.owner ? 'owner' : c.st.name + ':' + c.state) + '@' + c.o.position.x.toFixed(1) + ',' + c.o.position.z.toFixed(1)) : [];
      m.un.push({ e, at, near }); }
    for (const j of v.staffOf('foreman')) m.joe = Math.min(m.joe, Math.hypot(j.o.position.x - v.MS.joe[0], j.o.position.z - v.MS.joe[1]));
    for (const c of v.furnOps()) { const x = c.o.position.x, z = c.o.position.z, q = prev.get(c); if (q && inS(x, z) !== inS(q[0], q[1]) && !(Math.min(x, q[0]) > -17.3 && Math.max(x, q[0]) < -15.9 && Math.abs(z + 8.5) < .6)) m.walls.push(c.st.name); prev.set(c, [x, z]); } }; });
const atPark = []; await ev(() => { window.__lunch = []; const e = window.__each; window.__each = v => { e(v); const m = v.dayMin(); if (m >= 296 && m < 340 && Math.round(m * 2) % 4 === 0) window.__lunch.push([+m.toFixed(1), v.fork8.state, ...v.furnOps().map(c => [c.state, c.lunch || '', +c.o.position.x.toFixed(1), +c.o.position.z.toFixed(1)])]); }; });
await run(420);
const mon = await ev(() => { const m = window.__mon, L = window.__lunch; window.__each = null; return { worst:+m.worst.toFixed(1), un:m.un, joe:+m.joe.toFixed(2), walls:m.walls, lunch:L, store:window.__iv.S.l8.store, made:window.__iv.S.l8.made }; });
const mid = mon.lunch.filter(r => r[0] >= 316 && r[0] <= 326);
console.log('lunch', JSON.stringify(mon.lunch.filter((r, i) => i % 4 === 0)));
const ate = [0, 1].every(i => mon.lunch.some(r => r[0] >= 306 && r[0] < 330 && r[2 + i] && r[2 + i][1] === 'eat'));
check(mid.length > 0 && mid.every(r => r.slice(2).every(q => q[0] === 'lunch' && q[2] > -14)) && ate, 'at the lunch whistle both furnace hands walk out of the compound to the mess and sit down to eat');
check(mon.lunch.filter(r => r[0] >= 300 && r[0] < 338).every(r => r[1] === 'park'), 'the beam truck stands parked while the crew walk out to dinner and back');
check(mon.walls.length === 0, 'in and out of the shop only by its door (' + (mon.walls.join(' ') || 'never through a wall') + ')');
check(mon.worst < 6 && mon.store > 0, `the beam truck keeps moving: its longest wait on somebody ${mon.worst} s; ${mon.store} beams in the store`);
const unHere = mon.un.filter(u => u.at[0] < -11 && u.at[1] < -2);   // the compound, the melt shop, the WC alley
console.log('watchdog step-overs elsewhere:', JSON.stringify(mon.un.filter(u => !unHere.includes(u))));
check(unHere.length === 0, 'nobody stuck round the melt shop, the fork gate or the WC alley over seven minutes: ' + (unHere.map(u => u.e).join(' | ') || 'no watchdog step-overs'));
check(mon.joe < .6, `Joe stops on the walkway to watch the heat on his rounds (closest ${mon.joe} m)`);
// 4. the WC alley
const alley = await ev(() => { const v = window.__iv, N = v.navGraph(), spots = [...v.WC_Q[0], ...v.WC_Q[1], ...v.TAP_Q], onNav = spots.filter(s => N.some(n => Math.hypot(n.x - s[0], n.z - s[1]) < .05));
  const men = v.WC_Q[0], tap = v.TAP_Q, gap = Math.min(...men.map(m => Math.min(...tap.map(t => Math.abs(t[0] - m[0]))))) - .54;
  return { onNav:onNav.length, head:men[0][1], gap:+gap.toFixed(2), fence:+(Math.min(...men.map(m => m[0])) + 13.9).toFixed(2) }; });
check(alley.onNav === 0 && alley.head > -7.0 && alley.gap > .7 && alley.fence >= .27, `the WC alley: no queue spot is a way point (${alley.onNav}), the men's line starts clear of the strip by the WC (head at z ${alley.head}), a ${alley.gap} m lane between the lines, the men a body's width off the fence`);
await shot('ms_outside.png', [-19.5, -10], 1.3);
check(errs.length === 0, 'no page errors: ' + errs.slice(0, 4).join(' | '));
console.log(fail.length ? `\n${fail.length} FAILED` : '\nALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
