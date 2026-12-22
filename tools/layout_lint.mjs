// Layout checker: boots the game with level 2 laid out, records every object the game places and every collision
// box, and reports anything standing where people or lorries must pass (ramp, dock, bays, gates, lane, work spots).
//   node tools/layout_lint.mjs <url> [l3]   (l3: also lays out level 3: goods-in by bay 2, the North field, the press)
//   node tools/layout_lint.mjs <url> <mode> gen2   (also fits Generator Mk II, Mk III and the fuel saver, every step: build 0.49)
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, mode, extra] = process.argv.slice(2);
const LV = /^l\d+$/.test(mode || '') ? +mode.slice(1) : 2;   // the level laid out
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:600000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} window.__ivLint = []; window.__ivNoBake = true; });   // unbaked: every object stays in the scene, so what is hidden or taken away can be told from what stands
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
await p.evaluate(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); await v.previewL2Layout(); v.buildKennel(); }); if (LV >= 3) await p.evaluate(async () => { const v = window.__iv; await v.loadModels([v.hdOn() ? 'tool_press_hd' : 'tool_press', 'level3']); v.S.plots.north.st = 3; v.S.level = 3; v.buyField(false); v.buildLevel3(); v.finishPress(false); });
if (LV >= 4) await p.evaluate(async () => { const v = window.__iv; v.S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift && v.buyForklift(false); v.S.levelUp = true; await v.startLevel(4); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.startSaw2Build(false); v.finishSaw2(false); });
if (LV >= 5) await p.evaluate(async () => { const v = window.__iv; v.S.plots.road = { st:3 }; v.finishPlot('road', false); v.S.levelUp = true; await v.startLevel(5); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.startMill2Build(false); v.finishMill2(false); });
if (LV >= 6) await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(6); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l6.tarp = 1; v.finishRefit('saw', false); v.buildLevel6(); for (const id of ['canteen', 'conductor', 'changeover']) v.applyRestore(id, false); v.M.tarp || 0; });
if (mode === 'l6') await p.evaluate(() => { const v = window.__iv; if (!v.M.tarp) { v.S.l6.tarp = 1; } });
if (LV >= 7) await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(7); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.applyRestore('clock', false); v.buildDockLamps(); });
if (LV >= 8) await p.evaluate(async () => { const v = window.__iv; v.S.lv3.field = true; v.S.levelUp = true; await v.startLevel(8); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l8.pad = 'A'; v.chooseStore; v.applyRestore('bus', false); });
if (LV >= 9) await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(9); v.closeOffice(); while (v.cardOpen) v.nextCard(); for (const id of ['conv1', 'conv2', 'conv3', 'shutters']) v.applyRestore(id, false); });
if (LV >= 10) await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(10); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l10.raise = 1; v.S.l10.towers = 4; for (let i = 0; i < 4; i++) if (!v.M.flood10[i]) v.putTower(i); v.S.l10.terms = 2; v.signRosa(); v.applyRestore('ncanteen', false); for (const k of ['saw', 'saw2', 'pipe', 'mill2', 'tool']) { v.S.l6.tier[k] = 3; v.t3Cabinet(k); } });
if (LV >= 11) await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(11); v.closeOffice(); while (v.cardOpen) v.nextCard(); for (const k of ['lathep', 'calkit', 'gradea', 'rigspeed']) v.S.up[k] = 3; v.applyRestore('gallery', false); });
if (LV >= 12) await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(12); v.closeOffice(); while (v.cardOpen) v.nextCard(); for (const k of ['packspeed', 'boxcrane', 'dradio']) v.S.up[k] = 3; v.applyRestore('tflood', false); v.S.l12.sub = 2; v.showSub(1); v.applyUpgradeVisuals(); });
if (extra === 'gen2') await p.evaluate(async () => { const v = window.__iv, S = v.S; if (v.hdOn()) await v.loadModels(['generator_mk2_hd']); S.up.gen2 = 7; S.up.gen3 = 5; S.up.fuel = 3; v.applyUpgradeVisuals(); });
// v2.0: every new purchase placed, so the checker sees its posts and cases
await p.evaluate(() => { const v = window.__iv; for (const id of ['counter', 'urn', 'awning', 'bell', 'window', 'lamps', ...(v.S.level >= 4 ? ['canopy'] : [])]) v.applyRestore(id, false); });
const V2 = await p.evaluate(() => { const v = window.__iv; return { pay:v.PAY_AT, q:v.PAY_Q, ice:v.ICE_AT, nap:v.BOLT_NAP, shade:v.BOLT_SHADE }; });
const D = await p.evaluate(() => { const v = window.__iv; const seen = o => { for (let q = o; q; q = q.parent) { if (!q.visible) return false; if (q.isScene) return true; } return false; };   // in the scene and shown
  // what stands at the end, where it stands (a panel cut back to a gate post, a post moved off a walkway), not where it was first put
  const T = v.THREE, now = (x, i) => { const o = window.__ivLintObj && window.__ivLintObj[i]; if (!o) return x; if (!seen(o)) return null; o.updateMatrixWorld(true); const bb = new T.Box3();   // 0.49: only what shows (an HD machine's hidden stage parts, a replaced set's hidden model)
    o.traverse(m => { if (!m.isMesh) return; for (let q = m; q && q !== o; q = q.parent) if (!q.visible) return; bb.expandByObject(m); }); if (!isFinite(bb.min.x)) return null;
    return { ...x, at:[+o.position.x.toFixed(2), +o.position.z.toFixed(2)], box:[bb.min.x, bb.min.z, bb.max.x, bb.max.z].map(q => +q.toFixed(2)), h:+bb.max.y.toFixed(2) }; };
  return { put:window.__ivLint.map(now).filter(Boolean), col:[...v.COL.entries()].map(([k, b]) => ({ k:String(k), b })), P:v.P, ramp:v.LDOCK.ramp, deck:v.LDOCK.deck, lane:v.S.level >= 4 ? v.LANE4 : null, fork:v.LDOCK.fork, more:v.LDOCK.more || [], l5:v.S.level >= 5, l6:v.S.level >= 6, l7:v.S.level >= 7, l8:v.S.level >= 8, l9:v.S.level >= 9 ? { pads:v.PADS.filter(q => q.lv === 9).map(q => [q.id, q.at]), nav:v.NAV9, sh:v.S9, seats:v.MESS9.map(i => [v.SEATS[i].ax, v.SEATS[i].az]), wcf:v.WC_FRONT.slice(2), wcq:[...v.WC_Q[2], ...v.WC_Q[3], ...v.TAPS[1].q, v.TAPS[1].spot], hide:v.BOLT_HIDE } : null, l10:v.S.level >= 10 ? { pads:v.PADS.filter(q => q.lv === 10).map(q => [q.id, q.at]), s:v.S10 } : null, l11:v.S.level >= 11 ? { pads:v.PADS.filter(q => q.lv === 11).map(q => [q.id, q.at]), s:v.S11, nav:v.NAV11, lane:v.LAB_L, wcf:v.WC_FRONT.slice(4, 6), wcq:[...v.WC_Q[4], ...v.WC_Q[5], ...v.TAPS[2].q, v.TAPS[2].spot] } : null, l12:v.S.level >= 12 ? { pads:v.PADS.filter(q => q.lv === 12).map(q => [q.id, q.at]), s:v.S12, nav:v.NAV12, lane:v.LANE12, wcf:v.WC_FRONT.slice(6), wcq:[...v.WC_Q[6], ...v.WC_Q[7], ...v.TAPS[3].q, v.TAPS[3].spot] } : null, pads8:v.PADS.filter(q => q.lv === 8).map(q => [q.id, q.at]), zones8:v.PADS8, sign8:v.SIGN_RING, pads7:v.PADS.filter(q => q.lv === 7).map(q => [q.id, q.at]), ring7:v.BOARD_RING, pads6:v.PADS.filter(q => q.lv === 6).map(q => [q.id, q.at]) }; });
await b.close();
const P = D.P, sq = (pt, r = .45) => [pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r];
// a spot's own thing stands at it: the timber trolley in its park, the coil in mill 2's cradle, the saw bench its operator works at
const OWN = { trolleyPark:/^(trolleyPark|env_trolley)$/, coil2:/^coil2$/, op2:/^(saw2|Scene)$/ }, ownOf = k => OWN[k] || /^$/;
const ZONES = [
  ['dock ramp', D.ramp, /loading_dock/], ['dock deck', D.deck, /loading_dock/],
  ['truck bay 1', [P.truck[0] - 1.25, 4.95, P.truck[0] + 1.25, 10.2], /truck|loading_dock|canopy/], ['truck bay 2', [P.bay2[0] - 1.25, 4.95, P.bay2[0] + 1.25, 10.2], /truck|canopy/],
  ['lorry path through the gate', [P.truck[0] - 2.4, 10.2, P.bay2[0] + 1.6, 14.3], /truck/], ['main gate', [3.1, 10.8, 6.9, 14.3], /gate|^leaf\d/],
  ['goods-in stack (loaders reach it from the yard side)', P.goodsIn ? [P.goodsIn[0] - .9, P.goodsIn[1] - .7, P.goodsIn[0] - .5, P.goodsIn[1] + .7] : [0, 0, 0, 0], /^$/],
  ['North field gateway', [12.25, -12.7, 15.35, -11.3], /gate|fence/],
  ['loading lane', [2.6, 5.0, 9.95, 6.6], /^$/],
  ['trolley bay', [-2.65, 6.35, .4, 7.15], /^$/], ...[[-2.25, 5.9], [-1.5, 5.9], [-.75, 5.9], [0, 5.9]].map((s, i) => [`trolley handle ${i + 1}`, sq(s, .3), /^$/]),
  ['pay hatch', sq(V2.pay, .4), /^$/], ...V2.q.map((q, i) => [`pay queue ${i + 1}`, sq(q, .3), /^$/]), ['ice-cream ring', sq(V2.ice, .4), /^$/], ['Bolt nap spot', sq(V2.nap, .3), /^$/], ['Bolt shade spot', sq(V2.shade, .3), /^$/],
  ...['op', 'pallet', 'drop', 'cash', 'pop', 'pfeedRing', 'prackSpot', 'coilSpot', 'whSpotC', 'whSpotP', 'whSpotT', 'whBuild', 'deskRing', 'feedRing', 'timberRing', 'gus2', 'dockWait', 'trolleyPark', 'tfeedRing', 'tfix', 'trackSpot', 'unload', 'top', 'loaderHome', 'loaderWait', 'sawFix', 'genFix', 'wsDoor', 'frontIn', 'trade']
    .filter(k => P[k]).map(k => [`work spot ${k}`, sq(P[k]), ownOf(k)]),
];
// level 4: the forklift lane (1.1 m wide truck, 0.2 m to spare each side) and the forklift ramp keep clear of everything
if (D.lane) { for (const [i, j] of D.lane.links) { const a = D.lane.pts[i], b = D.lane.pts[j]; if (D.fork && a[0] > 14.9 && a[1] > .9) continue; ZONES.push([`forklift lane ${i}-${j}`, [Math.min(a[0], b[0]) - .55, Math.min(a[1], b[1]) - .55, Math.max(a[0], b[0]) + .55, Math.max(a[1], b[1]) + .55], /^$/]); }
  ZONES.push(['forklift ramp', D.fork, /^$/]); for (const k of ['op2', 'feed2Ring', 'forkFeed2', 'saw2Fix', 'stallRing', 'forkStore', 'fork2', 'forkWh']) if (P[k]) ZONES.push([`work spot ${k}`, sq(P[k]), ownOf(k)]); }
// level 5: dock 2 on Ada's corner, the white lorry's bay, its gate and the wicket, the zebra, the office door, mill 2's spots
if (D.l5) { ZONES.push(['snowman', [-7.9, 5.7, -6.9, 6.7], /^$/]); for (const m of D.more) { ZONES.push(['dock 2 ramp', m.ramp, /loading_dock/], ['dock 2 deck', m.deck, /loading_dock/]); }
  ZONES.push(['white lorry bay', [P.truck2[0] - 1.25, P.truck2[1] - 2.6, P.truck2[0] + 1.25, P.truck2[1] + 2.6], /truck|loading_dock/], ['lorry gate 2', [25.0, 18.6, 27.6, 19.8], /gate|truck/], ['zebra crossing', [4.2, 14.4, 5.8, 18.1], /zebra|road|crossing/]);
  ZONES.push(['plot goods gate', [14.15, 18.6, 16.75, 20.9], /gate|^leaf/], ['mill 2 apron', [14.6, 19.6, 16.4, 20.7], /^$/], ['works zebra', [13.45, 13.4, 15.45, 18.9], /zebra|road|crossing|beacon|belisha|kerb/]);   // build 0.43: the corner plot's goods gate, mill 2 set back from it
  for (const k of ['coil2', 'coil2Ring', 'rack2Spot', 'mill2Fix', 'priya', 'crossN', 'crossS']) if (P[k]) ZONES.push([`work spot ${k}`, sq(P[k]), ownOf(k)]); }
// level 6: the crane's stand in the gateway (kept clear of fixed things), the new pads, the offices' path and the M.D.'s car lane (0.58)
if (D.l6) { ZONES.push(['grandad tarp', [22.0, -11.45, 23.8, -10.05], /tarp6|^env_sale_sign$|^saleSign\d+$/], ['crane stand', [3.85, 7.5, 6.15, 14.0], /gate|road|zebra|fence|crane/], ['offices path and entrance', [4.45, 19.6, 5.55, 22.5], /^$/], ['offices car lane', [9.55, 19.6, 11.05, 22.0], /^$/], ['crane set-down', [6.85, 7.75, 9.05, 12.3], /^$/]); for (const [id, at] of D.pads6) ZONES.push([`pad ${id}`, sq(at, .5), /^$/]); }
if (D.l7) { ZONES.push(['order board ring', sq(D.ring7, .5), /^$/]); for (const [id, at] of D.pads7) ZONES.push([`pad ${id}`, sq(at, .5), /^$/]); }
if (D.l8) { ZONES.push(['train signing ring', sq(D.sign8, .5), /^$/], ['back gate', [-13.9, -12.4, -12.2, -11.6], /gate/], ['forklift-yard gate', [-21.6, -4.3, -18.6, -3.7], /gate/]); for (const [id, at] of D.pads8) ZONES.push([`pad ${id}`, sq(at, .5), /^$/]); for (const [k, [x, z]] of Object.entries(D.zones8)) ZONES.push([`build zone ${k}`, [x - 1.8, z - 1.1, x + 1.8, z + 1.1], /^$/]); }
// level 9: the east gate, the shed's doors, aisle and lane, the racks and the pallet, the second WC, its queues and tap, the cabin's door
if (D.l9) { const L = D.l9; ZONES.push(['east gate', [22.9, -5.25, 25.9, -2.75], /env_gate_post/], ['shed goods door', [26.2, -1.0, 28.1, 1.2], /assembly|^Scene$/], ['shed aisle', [28.0, -.45, 33.3, .45], /assembly|^Scene$/], ['shed side door', [35.15, 5.4, 36.05, 7.3], /assembly|^Scene$/], ['way to the mess cabin', [27.0, 6.5, 35.8, 7.4], /assembly|cabin|^Scene$/], ['cabin door', [31.35, 7.3, 32.05, 8.4], /cabin|^Scene$/], ['lane past the second WC', [24.9, .4, 25.5, 8.2], /wc_leanto|wc_hd|^Scene$/]);
  for (const [id, at] of L.pads) ZONES.push([`pad ${id}`, sq(at, .4), /assembly|cabin|^Scene$/]); L.nav.forEach((q, i) => ZONES.push([`way point ${i} (${q})`, sq(q, .27), /assembly|cabin|wc_|^Scene$/]));
  L.seats.forEach((q, i) => ZONES.push([`cabin seat ${i}`, sq(q, .2), /cabin|^Scene$/])); L.wcf.forEach((q, i) => ZONES.push([`second WC door ${i}`, sq(q, .27), /wc_|^Scene$/])); L.wcq.forEach((q, i) => ZONES.push([`second WC queue ${i} (${q})`, sq(q, .25), /wc_|cabin|assembly|^Scene$/])); ZONES.push(['storm ring', sq(L.sh.coil, .4), /^$/], ['Bolt hiding place', sq(L.hide, .2), /^$/]); }
// level 10: the boxes at the towers' feet, the time clock, the night canteen's hatch
if (D.l10) { const L = D.l10; for (const [id, at] of L.pads) ZONES.push([`pad ${id}`, sq(at, .4), /^$/]); L.s.stand.forEach((q, i) => ZONES.push([`tower ${i} box`, sq(q, .27), /night|flood|^Scene$/])); ZONES.push(['time clock', sq(L.s.clockAt, .27), /night|clock10|^Scene$/], ['Ma\'s hatch', sq(L.s.maAt, .27), /night|canteen|^Scene$/]); }
// level 11: the lab's gate and doorway, the places to stand in it, the parts stand, the beam truck's lane to the rack, the third WC
if (D.l11) { const L = D.l11, own = /lab_hd|lb_|wcL|wc_|^Scene$/; for (const [id, at] of L.pads) ZONES.push([`pad ${id}`, sq(at, .4), own]); ZONES.push(['lab gate', [-26.6, 4.75, -25.4, 6.9], /env_gate_post/], ['lab doorway', [-28.9, 5.15, -28.5, 6.25], /lab_hd|^Scene$/], ['way round the lab', [-38.7, 8.4, -28.2, 11.6], /^$/]);
  for (const k of ['lathe', 'rig', 'trays', 'cal', 'round', 'stand', 'wait', 'fix']) ZONES.push([`lab: ${k}`, sq(L.s[k], .27), own]); L.nav.forEach((q, i) => ZONES.push([`lab way point ${i} (${q})`, sq(q, .27), own]));
  L.wcf.forEach((q, i) => ZONES.push([`third WC door ${i}`, sq(q, .27), /wc|^Scene$/])); L.wcq.forEach((q, i) => ZONES.push([`third WC queue ${i} (${q})`, sq(q, .25), /wc|^Scene$/]));
  for (let i = 1; i < L.lane.length; i++) { const a = L.lane[i - 1], c = L.lane[i]; ZONES.push([`beam truck lane ${i}`, [Math.min(a[0], c[0]) - (i === L.lane.length - 1 ? 1 : .6), Math.min(a[1], c[1]) - .6, Math.max(a[0], c[0]) + .6, Math.max(a[1], c[1]) + .6], /lab_hd|^Scene$/]); } }
// level 12: the meadow gate, the terminal forklift's lane, the places to stand, the crane's legs' rails, the fourth WC and its queues
if (D.l12) { const L = D.l12, own = /depot_hd|dp_|crLeg|wcT|wc_|sub12|^Scene$/; for (const [id, at] of L.pads) ZONES.push([`pad ${id}`, sq(at, .4), own]); ZONES.push(['meadow gate', [30.0, -6.6, 33.0, -5.2], /env_gate_post/]);
  for (const k of ['packer', 'rack', 'seal', 'board', 'sign', 'hank', 'sub', 'fix']) ZONES.push([`terminal: ${k}`, sq(L.s[k], .27), own]); L.nav.forEach((q, i) => ZONES.push([`terminal way point ${i} (${q})`, sq(q, .27), own]));
  for (const z of [-22.35, -12.9]) ZONES.push([`crane rail ${z}`, [37.2, z - .5, 60.8, z + .5], own]);
  L.wcf.forEach((q, i) => ZONES.push([`fourth WC door ${i}`, sq(q, .27), /wc|^Scene$/])); L.wcq.forEach((q, i) => ZONES.push([`fourth WC queue ${i} (${q})`, sq(q, .25), /wc|^Scene$/]));
  for (let i = 1; i < L.lane.length; i++) { const a = L.lane[i - 1], c = L.lane[i]; ZONES.push([`terminal forklift lane ${i}`, [Math.min(a[0], c[0]) - .6, Math.min(a[1], c[1]) - .6, Math.max(a[0], c[0]) + .6, Math.max(a[1], c[1]) + .6], /env_gate_post|^Scene$/]); } }
const ov = (a, b) => { const w = Math.min(a[2], b[2]) - Math.max(a[0], b[0]), d = Math.min(a[3], b[3]) - Math.max(a[1], b[1]); return w > .06 && d > .06 ? +(w * d).toFixed(2) : 0; };
const out = [];
for (const [zn, z, own] of ZONES) {
  for (const o of D.put) { const w = o.box[2] - o.box[0], d = o.box[3] - o.box[1]; if (o.h < .12 || w > 30 || d > 30 || own.test(o.name) || /^env_tree/.test(o.name)) continue; const a = ov(o.box, z); if (a) out.push(`${zn.padEnd(30)} ← ${o.name} at [${o.at}] (overlap ${a} m², ${o.h} m tall)`); }   // a tree is checked by its trunk's box (the crown is over head height)
  for (const c of D.col) { const a = ov(c.b, z); if (a && !/dock|ramp|truck|kerb|cartBay/.test(c.k) && !own.test(c.k)) out.push(`${zn.padEnd(30)} ← collision box '${c.k}' [${c.b.map(v => v.toFixed(1))}]`); }
}
console.log(out.length ? out.join('\n') : 'layout clean'); console.log(`checked ${D.put.length} placed objects, ${D.col.length} collision boxes, ${ZONES.length} keep-clear zones`);
