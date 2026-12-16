// The whole-game watchdog: the pacing bot plays Levels 1-8 from the first morning to the last charter, and after every game
// step a set of rules is checked; every break is logged with the level, the day and time, who and where. It is the check
// that the game stays sensible over whole playthroughs, not only along the scripted test steps.
//   node watchdog/watchdog.mjs <url> <outDir> [weather: mixed|wet|snow] [fromLevel] [toLevel]
// Rules: nobody inside or through a wall or fence; the crew in the yard (except arriving or leaving); nobody walking on Mill
// Road except on a zebra; nobody walking with somewhere to go standing still for 20 s; no lorry or car stopped mid-route for
// 30 s; no call, walk-in or lorry after the whistle; no machine running without its operator at it, none at night; no
// forklift moving after the gates shut; nobody floating or sunk; no bad numbers; no page errors.
//   node tools/sim.mjs <url> <outDir> [fromLevel] [toLevel]
import { createRequire } from 'node:module';   // the libraries live in tools/ (cd tools && npm install)
const requireTools = createRequire(new URL('../tools/package.json', import.meta.url)), pc = requireTools('puppeteer-core'), puppeteer = pc.default || pc;
import fs from 'node:fs'; import path from 'node:path';
const [url, out] = process.argv.slice(2); fs.mkdirSync(out, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:2400000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:900, height:1100, deviceScaleFactor:1 });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, '../tools/node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 20', { timeout:300000 });
const ev = (f, a) => p.evaluate(f, a), wait = ms => new Promise(r => setTimeout(r, ms));
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
const run = (secs, cond) => ev(([secs, cond]) => { const v = window.__iv, S = v.S, f = cond ? new Function('v', 'S', 'return ' + cond) : null; v.hold = true; let t = 0;
  while (t < secs) { if (v.cardOpen && S.gus.party === 3 && !S.gus.gift) v.giveGift('clock'); if (v.cardOpen && !window.__keep) v.nextCard(); if (S.call) { if (S.call.dock === 2) v.acceptCall2(S.call), S.call = null; else v.acceptCall(); v.closeOffice(); } if (S.order && !S.order.briefed) v.briefOrder(null);
    if (!window.__nosign) { if (S.order && S.order.ready && v.truck.state === 'docked' && !v.trip) v.signOrder(v.owner); if (S.order2 && S.order2.ready && v.truckB.state === 'docked') v.signOrder2(v.owner); }
    if (S.store < 12 && !S.delivery) v.orderTimber(24); if (S.coils < 3 && !S.delivery) v.orderSteel(4); window.__each && window.__each(v); v.step(.05); t += .05; if (f && f(v, S)) break; }
  v.hold = false; return t; }, [secs, cond]);

const [, , , , WX = 'mixed', L0 = '1', L1 = '8'] = process.argv; const from = +L0, to = +L1;
const TARGET = { 1:30, 2:30, 3:40, 4:40, 5:50, 6:40, 7:50, 8:50 };
await ev(() => { window.__noLL = true; });
// ---- the Bible (v2.0), as data: what the game is checked against --------------------------------------------------
const BIBLE = {
  levels:{ 1:{ date:'Monday 2 April 1973', cash:4000, days:3 }, 2:{ date:'Wednesday 18 April 1973', cash:10000, days:3 }, 3:{ date:'Tuesday 5 June 1973', cash:24000, days:4 }, 4:{ date:'Tuesday 7 August 1973', cash:55000, days:4 },
    5:{ date:'Monday 14 January 1974', cash:120000, days:5 }, 6:{ date:'Tuesday 16 April 1974', cash:250000, days:4 }, 7:{ date:'Monday 7 October 1974', cash:600000, days:5 }, 8:{ date:'Monday 7 April 1975', cash:1500000, days:5 } },   // 6.1
  caps:{ 1:{ operator:1, loader:1 }, 2:{ operator:2, loader:2, helper:1 }, 3:{ operator:3, loader:2, helper:2, mechanic:1 }, 4:{ operator:4, loader:3, helper:3, mechanic:1, supervisor:1, forklift:1 },
    5:{ operator:5, loader:4, helper:4, mechanic:2, supervisor:1, forklift:1 }, 6:{ operator:5, loader:4, helper:4, mechanic:2, supervisor:1, forklift:2, clerk:1 },
    7:{ operator:6, loader:5, helper:5, mechanic:2, supervisor:2, forklift:2, clerk:1 }, 8:{ operator:8, loader:5, helper:5, mechanic:3, supervisor:2, forklift:3, clerk:1, foreman:1 } },   // 12.2
  hire:{ operator:220, loader:150, helper:120, mechanic:180, forklift:160, clerk:260, foreman:400 },   // 12.1: +35% a further hire, +25% a company level, the first operator and loader free
  cycles:{ SAW_CYCLE:2, PIPE_CYCLE:4, TOOL_CYCLE:8, FURN_T:12 },   // 13.2
  clock:{ DAY_S:600, PAY_MIN:570, lunch:[300, 330] },   // 3.1: 10 minutes a day, lunch 12:00-12:30, Friday 16:30 pay
  weather:{ 1:[[1, 'shower', 'the first rain shower on Tuesday']], 2:[[1, 'shower', 'Thursday\'s shower'], [1, 'rainbow', 'a rainbow after it']], 3:[[1, 'fog', 'fog on the North field']], 4:[[2, 'heat', 'Thursday\'s heat wave'], [2, 'icecream', 'the ice-cream van'], [3, 'storm', 'the thunderstorm']],
    5:[[0, 'heavysnow', 'heavy snow on Monday'], [4, 'snow', 'snow falling at Gus\'s goodbye']], 6:[[1, 'hail', 'the hail']], 7:[[3, 'gale', 'Thursday\'s gale']], 8:[[2, 'downpour', 'the downpour']] },   // 17.4
  sections:{ clock:'3.1', payDay:'3.3', levelDate:'6.1', levelGoal:'6.1', levelDays:'6.1', staffCap:'12.2', onePost:'12.3', neverQuit:'12.1', hirePrice:'12.1', cycles:'13.2', stock:'12.3', lunch:'3.1', weather:'17.4', afterHours:'3.3 / 5.1' },
};
// ---- the watchdog, wrapped round the game's step ----------------------------------------------------------------------
await ev(B => { window.__bible = B; if (window.__iv) window.__iv.trace = []; }, BIBLE);   /* the game records every move that puts somebody in or across a wall, and which code made it */
await ev(() => { const v = window.__iv; if (window.__wd) return; const orig = v.step;
  const W = window.__wd = { n:{}, ev:{}, tr:new Map(), veh:{}, mt:{}, lastCall:null, lastWalker:null, lastTruck:null, steps:0 };
  const hhmm = () => { const m = v.dayMin(), h = 7 + Math.floor(m / 60); return `${String(h).padStart(2, '0')}:${String(Math.floor(m % 60)).padStart(2, '0')}`; };
  W.add = (type, msg) => { W.n[type] = (W.n[type] || 0) + 1; const a = W.ev[type] ||= []; if (a.length < 10) a.push(`L${v.S.level} day ${v.dayNo()} ${hhmm()} · ${msg}`); };
  const f1 = n => (+n).toFixed(1), at = p => `(${f1(p.x)}, ${f1(p.z)})`;
  const segWall = (ax, az, bx, bz) => { const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, bz - az) / .05)); for (let i = 1; i < n; i++) { const k = v.wallAt(ax + (bx - ax) * i / n, az + (bz - az) * i / n); if (k) return k; } return null; };
  const watch = dt => { const S = v.S; W.steps++; const D = S.day || {}, closing = !!D.closing, shut = !!(D.closing && D.closing.shut), b = v.siteBounds();
    if (!isFinite(S.cash)) W.add('badNumber', 'cash is ' + S.cash);
    const people = [...v.staffObj.values()].map(c => ['crew', c]).concat([...v.folk.values()].map(c => ['visitor', c]));
    if (v.owner && v.owner.o.visible && !v.trip) people.push(['owner', v.owner]);
    for (const [kind, c] of people) { if (!c || !c.o || !c.o.visible || c.gone) { W.tr.delete(c); continue; }
      const p = c.o.position, name = kind === 'owner' ? 'the owner' : (c.st && c.st.name) || c.folk || '?', st = c.state || '-';
      if (!isFinite(p.x) || !isFinite(p.z) || !isFinite(p.y)) { W.add('badNumber', `${name} position ${p.x},${p.z}`); continue; }
      const last = W.tr.get(c), k = v.wallAt(p.x, p.z);
      const jump = last && Math.hypot(p.x - last.x, p.z - last.z) > 1.0;   /* a respawn or the bot moving the owner, not a walk */
      if (last && !jump && !last.k && !k && !c.seated && !c.seated8) { const k2 = segWall(last.x, last.z, p.x, p.z); if (k2) W.add('throughWall', `${name} (${kind}, ${st}) went through ${k2} to ${at(p)}`); }
      const goal = c.path && c.path.length ? c.path[c.path.length - 1] : c.goal; if (k && !(last && last.k === k) && !(goal && v.wallAt(goal[0], goal[1]) === k) && !c.lunch && !c.seated && !c.seated8 && !(st === 'furnace' && k === 'furnace') && !(kind === 'visitor' && v.lunchTime()) && !/sit|eat|bench/i.test(c.clip || '')) W.add('inWall', `${name} (${kind}, ${st}, ${c.clip}) inside ${k} at ${at(p)}`);   /* sitting on a bench is not being in a wall */
      const away = p.x < b[0] - .6 || p.x > b[1] + .6 || p.z < b[2] - .6 || p.z > b[3] + .6;
      const mouth = p.z < 14.3 && p.z > 12.2;   /* the pavement in front of the fence and the gateways: the way in and out, not the road */
      if (kind === 'crew' && away && !mouth && !c.leaving && !['arrive', 'leave'].includes(st) && c.st.posted !== false && !c.seated && !c.seated8) W.add('outsideYard', `${name} (${c.st.role}, ${st}) at ${at(p)}`);
      if (kind === 'owner' && away && !(v.iceRoamOn && v.iceRoamOn())) W.add('outsideYard', `the owner at ${at(p)}`);   /* out at the ice-cream van (Level 4) is allowed */
      if (!c.seated && !c.seated8 && !['toFork', 'toFork8'].includes(st) && v.forkLocal) for (const f of [v.fork, v.fork8]) { if (!f || !f.o || !f.o.visible || !f.o.parent) continue; const [lx, lz] = v.forkLocal(f, p.x, p.z); if (lx > -.9 && lx < 1.64 && lz > -.55 && lz < .55) { const key = name + Math.floor(W.steps / 200); if (!(W.inF ||= {})[key]) { W.inF[key] = 1; const by = [...v.COL].filter(([k, b]) => !/^(truck2?|supply|car|vehTmp|fork|cartBay\d|tarp|palletStack)$/.test(k) && p.x > b[0] - .45 && p.x < b[2] + .45 && p.z > b[1] - .45 && p.z < b[3] + .45).map(([k]) => k); W.add('inForklift', `${name} (${kind}, ${st}) inside the forklift's outline at ${at(p)} (forklift ${f.state})${by.length ? ' · pressed against ' + by.join('/') : ''}`); } } }
      if (p.z > 14.3 && p.z < 18.1 && !(p.x > 4.0 && p.x < 6.0) && !(v.M.zebra2 && p.x > 13.5 && p.x < 15.4)) W.add('onRoad', `${name} (${kind}, ${st}) walking on Mill Road at ${at(p)}`);
      if (!c.seated && !c.seated8 && !c.lunch && !['sit', 'eat', 'sleep', 'training'].includes(st)) { const g = v.groundY(p.x, p.z); if (Math.abs(p.y - g) > .12) W.add('height', `${name} (${kind}, ${st}) at height ${p.y.toFixed(2)}, ground ${g.toFixed(2)}, ${at(p)}`); }
      const walking = !!(c.path && c.path.length) && !c.seated; let still = 0, flag = false;
      if (last && walking && Math.hypot(p.x - last.x, p.z - last.z) < .003) { still = last.still + dt; flag = last.flag; if (still > 20 && !flag) { flag = true; const g = c.path[c.path.length - 1]; const nx = c.path[0], why = [nx && v.wallAt(nx[0], nx[1]) ? 'next point in ' + v.wallAt(nx[0], nx[1]) : '', nx && segWall(p.x, p.z, nx[0], nx[1]) ? 'wall ahead ' + segWall(p.x, p.z, nx[0], nx[1]) : '', v.gateShut && v.gateShut() ? 'gates shut' : '', c.holdUntil ? 'held' : '', c.pauseUntil > v.T ? 'stepped aside, pausing' : '', (() => { if (!nx) return ''; const dx = nx[0] - p.x, dz = nx[1] - p.z, d = Math.hypot(dx, dz) || 1, sx = p.x + dx / d * .1, sz = p.z + dz / d * .1, w = v.vehInWay(c, sx, sz); return w === 'wait' ? 'waiting for a vehicle' + (v.carLane(sx, sz) ? ' (kerb rule: the car\'s lane)' : '') : w && w.round ? 'going round a stopped vehicle' : ''; })()].filter(Boolean).join(', '); const near = [...v.staffObj.values(), ...v.folk.values(), v.owner].filter(o => o && o !== c && o.o.visible && Math.hypot(o.o.position.x - p.x, o.o.position.z - p.z) < 1.0).map(o => (o === v.owner ? 'owner' : (o.st && o.st.name) || o.folk || '?') + ':' + (o.state || '-')); W.add('stuck', `${name} (${kind}, ${st}) at ${at(p)}${near.length ? ' [beside ' + near.join(', ') + ']' : ''} for 20 s, heading for (${f1(g[0])}, ${f1(g[1])}), next (${nx ? f1(nx[0]) + ', ' + f1(nx[1]) : '-'}) ${c.path.length} pts${why ? ' · ' + why : ''}`); } }
      W.tr.set(c, { x:p.x, z:p.z, k, still, flag }); }
    // every issue raised, by level and kind (Bible 13.6: about one every 3 minutes from Level 3)
    for (const f of S.faults || []) if (f.id > (W.fseq || 0)) { W.fseq = f.id; const fl = ((W.info.faults ||= {})['L' + S.level] ||= {}); fl[f.kind] = (fl[f.kind] || 0) + 1; }
    // an issue left open more than five minutes of the working day: which, and where its fixer is
    for (const f of S.faults || []) if (f.t > 300 && !f.wdLate && !v.FAULTS[f.kind].svc) { f.wdLate = true; const tr = v.FAULTS[f.kind].trade, fx = [...v.staffObj.values()].filter(c => c.st.role === tr);
      W.add('faultOpen', `${f.kind} (${tr}) at ${f.where} open 5 min${f.by ? ', taken by ' + ((v.staffObj.get(f.by) || {}).st || { name:'crew #' + f.by }).name + ' (' + ((v.staffObj.get(f.by) || {}).state || 'gone') + ')' : ''}; ${fx.map(c => `${c.st.name} ${c.state} at ${at(c.o.position)}${c.task ? ' task ' + (c.task.kind || c.task.id || '?') : ''}`).join('; ') || 'no ' + tr}`); }
    // nobody works an order before the boss has told him about it (stock for the warehouse or a gate customer is fine)
    /* a machine may finish the piece it had started for stock: only one still running a whole cycle later counts */
    const bfT = W.bfT ||= {}, K = W.K ||= v.BIBLE_K(), cyc = { saw:K.SAW_CYCLE, saw2:K.SAW_CYCLE, pipe:K.PIPE_CYCLE, tool:K.TOOL_CYCLE };
    for (const [n, on, by] of v.machinesNow()) { const stock = !on || !by || by === v.owner || n === 'mill2' || !(S.order && !S.order.briefed) || closing ? 1 : n === 'saw' || n === 'saw2' ? v.stockLeftC() : n === 'pipe' ? v.stockLeftP() : n === 'tool' ? v.stockLeftT() : 0;
      if (stock > 0) { bfT[n] = 0; continue; } if ((bfT[n] = (bfT[n] || 0) + dt) < cyc[n] * 1.2) continue;
      if (W.bf !== S.order.id + n) { W.bf = S.order.id + n; W.add('briefFirst', `${n} running for order #${S.order.id} (${S.order.client}) before anybody briefed ${(by.st && by.st.name) || 'its operator'} (order left ${v.orderLeft()}, stock ${stock}, gate ${v.gateLeft('crate')}, pallet ${S.pallet}, trip ${v.trip ? v.trip.phase : '-'}, ${n} on ${bfT[n].toFixed(1)} s)`); } }
    /* nor loads the customer's lorry for it: it may back in before the briefing, but nobody carries a thing onto it until then */
    if (S.order && !S.order.briefed && !closing) { const ld = [...v.staffObj.values()].filter(c => ['crates', 'pipes', 'tools', 'whCrates', 'whPipes', 'whTools'].includes(c.task)).map(c => `${c.st.name} (${c.task})`);
      if (v.fork && v.fork.o && ['cratesTruck', 'whTruck'].includes(v.fork.task) && v.fork.dest === 'truck' && ['toDrop', 'drop'].includes(v.fork.state) && v.fork.stack.length) ld.push(`the forklift (${v.fork.task}, ${v.fork.state})`);   /* 0.41e: its load on the way to the lorry, not a job name left over from the last order (it turns for the warehouse or waits at the ramp until the briefing) */
      if (ld.length && W.bfL !== S.order.id) { W.bfL = S.order.id; W.add('briefFirst', `loading the lorry for order #${S.order.id} (${S.order.client}) before anybody briefed it: ${ld.join(', ')}`); } }
    // dock 2 never waits on stock it could have: the white lorry at its dock, pipes in the second mill's rack or the warehouse, and nobody carrying them for 45 s
    if (S.order2 && !S.order2.ready && v.truckB.state === 'docked' && v.need2('p') > 0 && (S.l5.rack2 > 0 || (S.wh.p > 0 && v.whReady())) && !closing) { const moving = [...v.staffObj.values()].some(c => ['toRack2', 'takeRack2', 'toTruck2', 'dropTruck2', 'toWhTake2', 'takeWh2'].includes(c.state));
      W.d2t = moving ? 0 : (W.d2t || 0) + dt; if (W.d2t > 45 && W.d2f !== S.order2.id) { W.d2f = S.order2.id; W.add('dock2Idle', `dock 2 #${S.order2.id} wants ${v.need2('p')} pipes, rack 2 has ${S.l5.rack2}, the warehouse ${S.wh.p}, and nobody has carried any for 45 s (loaders: ${v.staffOf('loader').map(c => c.st.name + ' ' + c.state + (c.task ? '/' + c.task : '')).join(', ')})`); } } else W.d2t = 0;
    // a contractor is on the site only for a job: walking in, building, walking out (never idle, never stuck leaving)
    for (const k of Object.keys(v.M)) { const b = v.M[k]; if (!b || !b.st || b.st.role !== 'contractor' || !b.o || !b.o.visible) continue; const ct = (W.ct ||= {}), r = ct[k] ||= { st:b.state, t:0 };
      if (r.st !== b.state) { r.st = b.state; r.t = 0; } r.t += dt;
      if (!['toSite', 'build', 'leave'].includes(b.state) && !r.flag) { r.flag = true; W.add('idleContractor', `the contractor (${k}) stands about ${b.state} at ${at(b.o.position)}`); }
      if (b.state === 'leave' && r.t > 60 && !r.flagL) { r.flagL = true; W.add('idleContractor', `the contractor (${k}) has been leaving for a minute at ${at(b.o.position)}`); } }
    // visitors go home at night: nobody left standing in the yard or at the fence after the gates shut
    if (shut) for (const [k, c] of v.folkMap) { if (!c || !c.o || !c.o.visible || c.gone) continue; const key = k + v.dayNo(); if ((W.vn ||= {})[key]) continue; W.vn[key] = 1; W.add('visitorAtNight', `${c.folk || k} still in sight after the gates shut, at ${at(c.o.position)}`); }
    // the yard empties within two minutes of the whistle: when the 120 s fail-safe has to shut the gates, say who was still out
    if (D.closing && !D.closing.shut && D.closing.t > 118.5 && W.lateDay !== D.n) { W.lateDay = D.n; const out = [];
      for (const c of v.staffObj.values()) if (!c.gone && c.st.posted !== false) out.push(`${c.st.name} (${c.st.role}, ${c.state}${c.leaving ? ', leaving' : ''}${c.seated || c.seated8 ? ', seated' : ''}) at ${at(c.o.position)}${c.path && c.path.length ? ' going to (' + f1(c.path[c.path.length - 1][0]) + ', ' + f1(c.path[c.path.length - 1][1]) + ')' : ''}`);
      if (v.fork.o && v.fork.state !== 'park') { const bb = v.fork.blockBy; out.push(`forklift ${v.fork.state} at ${at(v.fork.o.position)}${bb ? ', held by ' + (bb === v.owner ? 'the owner' : (bb.st && bb.st.name) || bb.folk || 'someone') + ' (' + (bb.state || '-') + (bb.path && bb.path.length ? ', walking' : ', standing') + ') at ' + at(bb.o.position) : ''}`); } if (v.fork8 && v.fork8.o && v.fork8.state !== 'park') out.push(`beam forklift ${v.fork8.state}`);
      const g = v.folk.get('gus'); if (g && !g.gone && !S.gus.retired) out.push('Gus still in'); if (v.walker) out.push('a gate customer'); if (v.trip) out.push(`the car (${v.trip.kind || 'trip'}, ${v.trip.phase})`);
      if (!v.ownerOff()) { const o = v.owner; out.push(`the owner (${(D.closing.night || {}).st || '-'}, ${(D.closing.night || {}).kind || '-'}) at ${at(o.o.position)}; office ${!!v.officeOpenNow}, card ${!!v.cardOpen}, path ${o.autoPath ? o.autoPath.length + ' to (' + o.autoPath.map(q => f1(q[0]) + ',' + f1(q[1])).join(' ') + ')' : '-'}, stepTo ${o.stepTo ? f1(o.stepTo[0]) + ',' + f1(o.stepTo[1]) : '-'}, lock ${o.lock || 0}, carrying ${o.stack.length}${o.cart ? ' + trolley' : ''}, visible ${o.o.visible}`); } for (const [nm, V] of [['lorry', v.truck], ['flatbed', v.sup], ['dock 2 lorry', v.truckB]]) if (V && ['arrive', 'leave'].includes(V.state)) out.push(`${nm} ${V.state}`);
      W.add('lateShut', `the gates shut by the 120 s fail-safe; still out: ${out.join('; ') || 'nothing listed'}`); }
    // vehicles mid-route that do not move
    const vs = [['the lorry', v.truck, v.M.truck, V => ['arrive', 'leave'].includes(V.state)], ['the flatbed', v.sup, v.M.flat, V => ['arrive', 'leave'].includes(V.state)], ['dock 2\'s lorry', v.truckB, v.M.truck2, V => V && ['arrive', 'leave'].includes(V.state)], ['the car', v.CARs, v.M.car, () => v.trip && ['out', 'back', 'park'].includes(v.trip.phase)]];
    for (const [name, V, m, on] of vs) { if (!m || !V) continue; const r = W.veh[name] ||= { x:0, z:0, still:0, flag:false }; const p = m.position;
      if (on(V) && Math.hypot(p.x - r.x, p.z - r.z) < .002) { r.still += dt; if (r.still > 30 && !r.flag) { r.flag = true; W.add('vehicleStuck', `${name} (${V.state || v.trip.phase}) stopped 30 s at ${at(p)}, waiting for ${V.queueFor ? (V.queueFor.state || V.queueFor) : 'people or the gate'}`); } } else { r.still = 0; r.flag = false; } r.x = p.x; r.z = p.z; }
    // build 0.58: no progress. Somebody (or a forklift) with somewhere to go more than 1.5 m off who stays inside a 1 m circle
    // for 45 s, whatever they do meanwhile (re-planning, stepping aside and back, backing off and coming on again): the face-offs
    // the 'stuck' rule above cannot see, since nobody in them stands perfectly still
    { const who = [...v.staffObj.values()].map(c => [(c.st && c.st.name) || '?', c, c.path && c.path.length ? c.path[c.path.length - 1] : null]).concat([...v.folk.values()].map(c => [c.folk || 'visitor', c, c.path && c.path.length ? c.path[c.path.length - 1] : null]));
      for (const f of [v.fork, v.fork8]) if (f && f.o && f.o.visible && f.state !== 'park') who.push([f === v.fork ? 'the forklift' : 'the beam forklift', f, f.path && f.path.length ? f.path[f.path.length - 1] : null]);
      const np = W.np ||= new Map(), near = p => [...v.staffObj.values(), ...(v.owner ? [v.owner] : [])].filter(o => o && o.o && o.o.visible && Math.hypot(o.o.position.x - p.x, o.o.position.z - p.z) < 3).map(o => `${o === v.owner ? 'owner' : o.st.name}:${o.state || '-'}@${at(o.o.position)}${o.path && o.path.length ? '>' + o.path.length : ''}`).join(' ');
      for (const [name, c, g] of who) { if (!c.o || !c.o.visible || c.gone || c.seated || c.seated8 || c.lunch || shut) { np.delete(c); continue; } const p = c.o.position; let r = np.get(c);
        if (!r || Math.hypot(p.x - r.x, p.z - r.z) > 1.0) { r = { x:p.x, z:p.z, t:0, far:false, sts:new Set(), flag:false }; np.set(c, r); }
        const mv = r.lx != null && Math.hypot(p.x - r.lx, p.z - r.lz) > .003; r.lx = p.x; r.lz = p.z;   /* only time spent on the move counts: standing at a post with an old path is not going round in circles (the 'stuck' rule has the stood-still ones) */
        if (g && Math.hypot(g[0] - p.x, g[1] - p.z) > 1.5 && mv) { r.t += dt; r.far = true; } r.sts.add(c.state || '-');
        if (r.far && r.t > 45 && !r.flag) { r.flag = true; const bb = c.blockBy; W.add('noProgress', `${name} (${[...r.sts].join('/')}) has not got anywhere in 45 s at ${at(p)}${g ? ' going to (' + f1(g[0]) + ', ' + f1(g[1]) + ')' : ''}${bb ? ', held by ' + (bb === v.owner ? 'the owner' : (bb.st && bb.st.name) || bb.folk || '?') + ' (' + (bb.state || '-') + ')' : ''}; near: ${near(p)}${v.fork.o ? '; forklift ' + v.fork.state + ' at ' + at(v.fork.o.position) : ''}`); } } }
    // nothing new after the whistle
    if (S.call && S.call !== W.lastCall) { if (closing || !v.officeHours()) W.add('afterHours', `a call from ${S.call.client} at ${hhmm()} (minute ${v.dayMin().toFixed(1)}, ${S.call.dock === 2 ? 'dock 2' : 'dock 1'}${S.call.place0 ? ', booked on a visit' : ''}${S.call.board ? ', from the board' : ''}${closing ? ', after the whistle' : ''})`); } W.lastCall = S.call;
    if (v.walker && v.walker !== W.lastWalker && closing) W.add('afterHours', `${v.walker.def.name} walks in after the whistle`); W.lastWalker = v.walker;
    if (v.truck.state === 'arrive' && W.lastTruck !== 'arrive' && closing) W.add('afterHours', 'a lorry arrives after the whistle'); W.lastTruck = v.truck.state;
    // machines with their operators; none at night
    for (const [n, on, by, spot] of v.machinesNow()) { if (!on) { W.mt[n] = 0; continue; } if (shut) W.add('machineAtNight', `${n} running with the gates shut`);
      const d = by && spot ? Math.hypot(by.o.position.x - spot[0], by.o.position.z - spot[1]) : by ? 0 : 99;
      if (d > 1.8) { W.mt[n] = (W.mt[n] || 0) + dt; if (W.mt[n] > 3 && W.mt[n] < 3 + dt * 1.5) W.add('machineNoOperator', `${n} running, ${by ? ((by.st && by.st.name) || 'the owner') + ' ' + d.toFixed(1) + ' m from it' : 'nobody on it'}`); } else W.mt[n] = 0; }
    if (shut && v.fork && v.fork.o) { const r = W.veh.fork ||= { x:v.fork.o.position.x, z:v.fork.o.position.z }; const p = v.fork.o.position; if (Math.hypot(p.x - r.x, p.z - r.z) > .05) W.add('forkliftAtNight', `the forklift moving at ${at(p)} with the gates shut (${v.fork.state})`); r.x = p.x; r.z = p.z; } else delete W.veh.fork;
  };
  // the Bible's rules, step by step
  const BB = window.__bible; W.days = {}; W.wxSeen = {}; W.info = {};
  const stockKeys = [['store'], ['timber'], ['feed'], ['pallet'], ['coils'], ['pipes'], ['tools'], ['bed'], ['wh', 'c'], ['wh', 'p'], ['wh', 't'], ['lv4', 'pallet2'], ['lv4', 'feed2'], ['l5', 'coil2'], ['l5', 'rack2'], ['l8', 'scrap'], ['l8', 'ore'], ['l8', 'bed'], ['l8', 'store']];
  const bible = dt => { const S = v.S, D = S.day || {}, lv = S.level, closing = !!D.closing, open = !closing && !v.cardOpen && !v.paused && S.tutDone;
    // 3.1 the clock: one game minute a second while the yard is open
    if (open && W.bLast && W.bLast.open && W.bLast.n === v.dayNo() && W.bLast.lv === lv) { const d = S.time - W.bLast.t; if (Math.abs(d - dt) > 1e-4 && Math.abs(d - dt * (v.speed || 1)) > 1e-4) W.add('bible:clock', `the clock moved ${d.toFixed(3)} s in a ${dt} s step`); }
    W.bLast = { open, t:S.time, n:v.dayNo(), lv };
    // 12.2 the staffing matrix
    if ((W.steps % 20) === 0) { const caps = BB.caps[Math.min(8, lv)] || {}; const have = {}; for (const st of S.staff) have[st.role] = (have[st.role] || 0) + 1;
      for (const [r, n] of Object.entries(have)) if (n > (caps[r] ?? 0)) W.add('bible:staffCap', `${n} ${r}s at Level ${lv} (the Bible allows ${caps[r] ?? 0})`); }
    // 12.3 one post per worker: no two machines run by the same person
    const by = new Map(); for (const [n, on, w] of v.machinesNow()) if (on && w) { if (by.has(w)) W.add('bible:onePost', `${(w.st && w.st.name) || 'the owner'} runs both ${by.get(w)} and ${n}`); by.set(w, n); }
    // 12.1 workers never quit (the bot never sacks anybody)
    if (W.crewN != null && S.staff.length < W.crewN) W.add('bible:neverQuit', `the crew went from ${W.crewN} to ${S.staff.length}`); W.crewN = S.staff.length;
    // 12.3 nothing vanishes or duplicates: every stock is a whole number, never below nothing or over its rack
    if ((W.steps % 10) === 0) for (const k of stockKeys) { const val = k.length === 1 ? S[k[0]] : S[k[0]] && S[k[0]][k[1]]; if (val == null) continue; if (!Number.isInteger(val) || val < 0) W.add('bible:stock', `${k.join('.')} is ${val}`); }
    if ((W.steps % 10) === 0) { if (S.pallet > v.palletCap()) W.add('bible:stock', `the pallet holds ${S.pallet} (its cap ${v.palletCap()})`); if (S.wh && v.M.wh && S.wh.c > v.whCapC()) W.add('bible:stock', `the warehouse holds ${S.wh.c} crates (cap ${v.whCapC()})`); }
    // 3.3 Friday 16:30: every posted worker has his packet before the gates are shut
    const shutNow = !!(D.closing && D.closing.shut); if (shutNow && !W.wasShut && v.isFriday() && S.tutDone) { const pd = v.payDay(), unpaid = v.payNeeded().filter(st => !(pd && pd.paid && pd.paid[st.id])); if (unpaid.length) W.add('bible:payDay', `Friday's gates shut with ${unpaid.map(st => st.name).join(', ')} unpaid`); else (W.info.payDays ||= []).push(`L${lv} day ${v.dayNo()}`); }
    W.wasShut = shutNow;
    // 3.1 lunch 12:00-12:30: the crew down tools
    const m = v.dayMin(); if (!closing && W.lastMin != null && W.lastMin < 315 && m >= 315 && S.staff.length >= 2) { const at = [...v.staffObj.values()].filter(c => c.lunch).length; (W.info.lunch ||= []).push(`L${lv} day ${v.dayNo()}: ${at}/${S.staff.length}`); if (at === 0) W.add('bible:lunch', `nobody at lunch at 12:15 (crew of ${S.staff.length})`); }
    W.lastMin = m;
    // 17.4 the weather seen, by level and the level's day
    const di = v.calDay() - (v.LV_START[lv] ?? v.calDay()); const key = lv + ':' + di; const ws = W.wxSeen[key] ||= []; for (const k of [v.wx.kind, v.wx.extra]) if (k && !ws.includes(k)) ws.push(k);
    // 6.1 the days each level takes
    (W.days[lv] ||= { from:v.dayNo(), to:v.dayNo() }).to = v.dayNo();
  };
  const snap = () => ({ crew:v.staffObj.size, folk:v.folkMap.size, order:v.S.order && v.S.order.id, card:v.cardOpen, lvl:v.S.level, kids:v.scene.children.length, nav:v.navGraph(), warm:v.warmN, closing:!!(v.S.day && v.S.day.closing), cash:Math.round(v.S.cash) });
  const what = (a, b) => [a.lvl !== b.lvl && `level ${a.lvl}→${b.lvl}`, a.crew !== b.crew && `crew ${a.crew}→${b.crew}`, a.folk !== b.folk && `folk ${a.folk}→${b.folk}`, a.order !== b.order && `order ${a.order || '-'}→${b.order || '-'}`, a.card !== b.card && `a card ${b.card ? 'opened (' + ((document.getElementById('storyBody') || {}).className || '?').replace('sheet story ', '') + ')' : 'closed'}`,
    a.kids !== b.kids && `scene ${a.kids}→${b.kids} objects`, a.nav !== b.nav && 'walking map rebuilt', a.warm !== b.warm && 'shaders warmed', a.closing !== b.closing && (b.closing ? 'the whistle' : 'the morning'), Math.abs(a.cash - b.cash) >= 500 && `cash ${a.cash}→${b.cash}`].filter(Boolean).join(', ') || 'nothing visible changed';
  /* where a slow step spends its time: the browser calls a game step can block on, timed while the step runs */
  const SPENT = {}; let inStep = false; const timeIt = (obj, key, label) => { const d = Object.getOwnPropertyDescriptor(obj, key); if (!d) return;
    if (d.set) Object.defineProperty(obj, key, { ...d, set(x){ const t = performance.now(); d.set.call(this, x); if (inStep) SPENT[label] = (SPENT[label] || 0) + performance.now() - t; } });
    else if (typeof d.value === 'function') { const f = d.value; obj[key] = function(...a){ const t = performance.now(); try { return f.apply(this, a); } finally { if (inStep) SPENT[label] = (SPENT[label] || 0) + performance.now() - t; } }; } };
  timeIt(Element.prototype, 'innerHTML', 'innerHTML'); timeIt(HTMLCanvasElement.prototype, 'toDataURL', 'toDataURL'); timeIt(Storage.prototype, 'setItem', 'save'); timeIt(HTMLElement.prototype, 'focus', 'focus');
  for (const k of ['compile', 'render']) if (v.renderer && v.renderer[k]) { const f = v.renderer[k].bind(v.renderer); v.renderer[k] = (...a) => { const t = performance.now(); try { return f(...a); } finally { if (inStep) SPENT['renderer.' + k] = (SPENT['renderer.' + k] || 0) + performance.now() - t; } }; }
  const spent = () => Object.entries(SPENT).filter(([, ms]) => ms > 20).sort((a, b) => b[1] - a[1]).map(([k, ms]) => `${k} ${Math.round(ms)} ms`).join(', ');
  v.step = dt => { const s0 = snap(); for (const k in SPENT) delete SPENT[k]; inStep = true; const t0 = performance.now(); try { orig(dt); } finally { inStep = false; } const ms = performance.now() - t0;
    if (ms > 400) { const sp = spent(); W.add('longStep', `one game step took ${Math.round(ms)} ms (a visible freeze on a phone): ${what(s0, snap())}${sp ? '; in it: ' + sp : ''}`); } try { watch(dt); bible(dt); } catch (e) { W.add('watcherError', e.message); } };
});
// once, at the start: the game's own numbers against the Bible's tables
const STATIC = await ev(B => { const v = window.__iv, out = []; const K = v.BIBLE_K();
  for (let lv = 1; lv <= 8; lv++) for (const [r, n] of Object.entries(B.caps[lv])) { const g = v.PG.roleCap(r, lv); if (g !== n) out.push(['staffCap', `roleCap(${r}, ${lv}) is ${g}, the Bible's matrix says ${n}`]); }
  for (const [k, n] of Object.entries(B.cycles)) if (K[k] !== n) out.push(['cycles', `${k} is ${K[k]} s, the Bible's roster says ${n} s`]);
  if (K.DAY_S !== B.clock.DAY_S) out.push(['clock', `a day is ${K.DAY_S} s (the Bible: ${B.clock.DAY_S})`]); if (K.PAY_MIN !== B.clock.PAY_MIN) out.push(['payDay', `pay is at minute ${K.PAY_MIN} (the Bible: 16:30, ${B.clock.PAY_MIN})`]);
  for (const [r, base] of Object.entries(B.hire)) for (let lv = 1; lv <= 8; lv++) for (let have = 0; have <= 3; have++) { const want = have === 0 && (r === 'operator' || r === 'loader') ? 0 : Math.round(base * Math.pow(1.35, Math.max(0, have - 1)) * Math.pow(1.25, lv - 1) / 10) * 10, got = v.PG.hirePrice(r, have, lv); if (got !== want) { out.push(['hirePrice', `hirePrice(${r}, ${have} held, L${lv}) is ${got}, the Bible's rule gives ${want}`]); break; } }
  return out; }, BIBLE);
console.log(`Bible tables checked against the code: ${STATIC.length ? STATIC.length + ' differences' : 'all match'}`); for (const [k, m] of STATIC) console.log('   ' + k + ': ' + m);
const LVCHK = [];
if (WX !== 'mixed') await ev(wx => window.__iv.setWx(wx === 'snow' ? 'heavysnow' : 'shower'), WX);

// the bot: one game second at a time, a player's habits; level actions when they can be afforded
const play = (secs, lv) => ev(([secs, lv]) => { const v = window.__iv, S = v.S; v.hold = true; let t = 0; if (window.__wd) window.__wd.bLast = null;   /* between two chunks the page ran on its own a moment: not the game's clock */ const A = window.__bot ||= { signT:0, done:{} };
  const once = (k, f) => { if (!A.done[lv + k]) { if (f() !== false) A.done[lv + k] = true; } };
  const at = (x, z) => v.owner.o.position.set(x, 0, z);
  while (t < secs && !S.levelUp) {
    if (v.cardOpen) { const B = document.getElementById('storyBody'), btn = B.querySelector('[data-party]') || B.querySelector('[data-gift="clock"]') || B.querySelector('[data-bye]') || B.querySelector('[data-junehire]') || B.querySelector('[data-tommy]') || B.querySelector('[data-contract]') || B.querySelector('[data-pick="now"]') || B.querySelector('[data-payacc]:not([disabled])') || B.querySelector('[data-next]') || B.querySelector('.btn.primary:not([disabled])'); if (btn) btn.click(); if (v.cardOpen) v.nextCard(); }
    if (S.call) { const c0 = S.call, fits = c0 && c0.qty * 2 <= S.store + S.timber + S.feed + S.pallet + (S.wh ? S.wh.c : 0) + 24 && ((c0.pq || 0) * 2 / 4 + (c0.tq || 0) * 2 / 6) <= S.coils + (S.level >= 5 ? 8 : 4), bulk = v.termsOk(c0) && fits && (A.calls = (A.calls || 0) + 1) % 2 === 0; v.acceptCall(bulk ? 'bulk' : undefined); v.closeOffice(); }   // an average player takes the bulk deal on every other call
    if (S.level >= 7 && S.l7 && S.l7.board.length) { const c = S.l7.board.filter(c => (c.dock === 1 ? !S.order && v.truck.state === 'away' : !S.order2 && v.truckB.state === 'away' && S.l5.mill2 >= 2)).sort((a, b) => (b.hollis ? 1 : 0) - (a.hollis ? 1 : 0) || a.hrs - b.hrs)[0]; if (c && !S.call) v.takeCard(c.cid); }
    { const w = v.walker, o = v.owner; if (o.stack.length && o.carryType && ['crate', 'pipe', 'toolbox'].includes(o.carryType)) { if (w && w.state === 'wait' && (w.def.want === o.carryType || (w.def.want === 'tool' && o.carryType === 'toolbox'))) at(w.c.o.position.x + .7, w.c.o.position.z);
      else if (!A.carryT || (A.carryT += .05) > 3) { if (!A.carryT) A.carryT = .05; else { const k = o.carryType, n = o.stack.length; if (k === 'crate') { S.pallet += n; v.syncPallet(); } else if (k === 'pipe') { S.pipes += n; v.syncPipes(); } else S.tools = (S.tools || 0) + n; v.giveCarry(o, k, 0); A.carryT = 0; } } } else A.carryT = 0; }   // goods carried for a customer who has gone go back on the stack
    { const w = v.walker; if (w && w.state === 'wait' && w.got < w.n && !v.owner.stack.length) { const k = w.def.want, have = k === 'pipe' ? S.pipes : k === 'crate' ? S.pallet : S.tools || 0, n = Math.min(have, w.n - w.got, 4); if (n > 0) { if (k === 'pipe') { S.pipes -= n; v.syncPipes(); } else if (k === 'crate') { S.pallet -= n; v.syncPallet(); } else S.tools -= n; v.giveCarry(v.owner, k === 'tool' ? 'toolbox' : k, n); at(w.c.o.position.x + .7, w.c.o.position.z); } } }   // the owner serves the gate customer
    if (S.order && !S.order.briefed) { A.briefT = (A.briefT || 0) + .05; if (A.briefT > 8) { A.briefT = 0; v.briefOrder(null); } } else A.briefT = 0;   /* a player walks over and tells the operator: about 8 s after taking the order (the window the briefing rule watches) */
    if (S.order && S.order.ready && v.truck.state === 'docked' && !v.trip) { A.signT += .05; if (A.signT > 4) { A.signT = 0; v.signOrder(v.owner); } }
    if (S.order2 && S.order2.ready && v.truckB.state === 'docked') v.signOrder2(v.owner);
    if (S.level >= 2 && !S.delivery) {   // supplies as a player reads the tally board: steel first when the bay runs low, then the biggest timber lot that fits
      const tCap = S.level >= 4 ? 48 : 24, cCap = S.level >= 5 ? 10 : 6, room = tCap - S.store, lot = [48, 24, 12].find(q => q <= room && (q < 48 || S.level >= 4));
      const sLot = [8, 4, 2].find(n => S.coils + n <= cCap && (n < 8 || S.level >= 5));
      if (S.coils <= 2 && sLot) v.orderSteel(sLot); else if (lot && S.store + S.timber < tCap * .6) v.orderTimber(lot); else if (sLot && S.coils < cCap - 3) v.orderSteel(sLot); }
    for (const f of S.faults) if (v.FAULTS && v.FAULTS[f.kind] && v.FAULTS[f.kind].svc && !f.booked) v.bookService(v.FAULTS[f.kind].svc);   // service-book reminders: book them
    if (S.cashPile > 0 && !(v.clerkOn && v.clerkOn())) { S.cash += S.cashPile; S.earned += S.cashPile; S.cashPile = 0; }
    for (const st of S.staff) if (v.S.cash > 3000 && st.xp >= 0 && v.train && st.lv < 6) { const before = st.lv; v.train(st.id); if (st.lv !== before) break; }
    for (const r of ['operator', 'loader', 'helper', 'mechanic', 'forklift']) if (S.staff.filter(s => s.role === r).length < v.capOf(r) && S.cash > (S.level <= 3 ? 500 + 300 * S.level : 4000 + 20 * S.level ** 3)) v.hire(r);   // a player fills the posts a level opens (Bert and Danny on the Wednesday)
    v.closeOffice(); for (const st of S.staff) st.posted = true;
    if (S.l5 && S.l5.acc && !S.l5.acc.paid && S.cash > S.l5.acc.total) v.payAccounts();
    // a player's habits: spare parts on the shelf from Level 3; when nothing else wants the owner, go where the hint arrow points
    if (S.level >= 3 && S.parts < 1 && S.cash > 400) v.orderParts();
    // at Levels 1-2, while an order is on the machine and nothing else needs the owner, lend a hand feeding planks (+25%)
    if (S.level <= 2 && S.order && !S.order.ready && v.sawOn && !v.trip && !v.owner.stack.length && !(v.walker && v.walker.state === 'wait')) at(v.P.feedRing[0], v.P.feedRing[1]);
    // upgrades as a player buys them: power first when the generator is short, otherwise the cheapest step on offer, keeping a cushion for pay day
    A.upT = (A.upT || 0) + .05; if (A.upT > 20) { A.upT = 0; const can = v.UPGRADES.filter(u => v.upgVisible(u) && (S.up[u.id] || 0) < v.upSteps(u)).map(u => ({ u, c:v.upCost(u) })).filter(x => S.cash > x.c * 2 + 1500 * S.level);
      const pw = can.filter(x => x.u.kind === 'power'), key = can.filter(x => S.level === 8 && ['rawstore', 'heat'].includes(x.u.id)), pick = (v.pf() < .95 && pw.length ? pw : key.length ? key : can).sort((a, b) => a.c - b.c)[0];   /* at the steel works a player buys the raw store first: a train never overflows */ if (pick) v.buyUpgrade(pick.u.id); }
    // level actions
    if (lv === 1) { once('trip', () => { if (v.trip || S.order) return false; v.startTrip('visit', 'farm'); }); }
    // the objective line: with no work on the books it points to grandad's car (Bible 5.5: nobody knows the works is open):
    // at Level 1 a player who has waited 20 s for the phone drives into town and sells, nearest customers in turn, back
    // before the whistle. (At Level 2 the phone's orders lean to pipe, which the charter wants: waiting for it is quicker.)
    if (lv === 1 && S.tutDone && !v.trip && !S.order && !S.call && !(S.book && S.book.length) && !v.cardOpen && !v.owner.stack.length && !v.owner.cart && !S.gus.party && !(S.day && S.day.closing) && v.M.car) {
      if ((A.noWork = (A.noWork || 0) + .05) > 20) { const ks = ['farm', 'bakery', 'grocer', 'hardware', 'bottling'].filter(k => !v.tooLate(v.PLACES[k])); if (ks.length) { A.noWork = 0; A.tripI = (A.tripI || 0) + 1; v.startTrip('visit', ks[A.tripI % ks.length]); } } } else A.noWork = 0;
    if (lv === 2) { once('lanes', () => v.applyRestore('lanes', false)); once('gen2', () => { if (S.cash < 700) return false; v.buyUpgrade('gen2'); }); once('wh', () => { if (S.cash < 1600) return false; v.startWhBuild(false); v.finishWh(false); }); }
    if (lv === 3) { once('mains', () => { if (S.cash < 600) return false; v.applyMains && v.applyMains(); }); if ([0, 4].includes(S.lv3.licence || 0) && S.cash >= 600 && v.licReady()) v.applyLicence();   /* failed (a breakdown open on the day): a player puts it right and books the inspector again */ once('scrap', () => { if (S.cash < 3000) return false; S.plots.scrap = { st:3 }; S.cash -= 2500; }); }
    if (lv === 4) { once('promote', () => { const op = S.staff.find(s => s.role === 'operator' && s.lv >= 5); if (!op) return false; v.promote(op.id); v.closeOffice(); const sup = v.supervisor(); if (!sup) return false; S.lv4.post = v.zoneHint(); sup.st.post = S.lv4.post; sup.state = 'toPatrol'; v.hire('operator'); v.closeOffice(); }); once('road', () => { if (S.cash < 7000) return false; S.plots.road = { st:3 }; S.cash -= 6300; v.finishPlot('road', false); }); }
    if (lv === 5) { once('shop', () => { if (S.cash < 20000) return false; S.plots.shop = { st:3 }; S.cash -= 15000; v.finishPlot('shop', false); v.startMill2Build(false); v.finishMill2(false); }); }
    if (lv === 6) { once('clerk', () => { v.hire('clerk'); v.closeOffice(); }); for (const k of ['pipe', 'tool', 'saw2']) once('refit' + k, () => { if (S.l6.refit || S.cash < v.REFIT[k].price + 5000) return false; v.orderRefit(k); }); for (const k of Object.keys(v.REFIT)) if (v.svcDue(k)) v.bookService(k); }
    if (lv === 7) {   // two supervisor zones: promote trained operators and lead each to a post (the office's Lead-to-post), Tommy takes the empty machine
      const sp = v.staffOf('supervisor'); if (sp.length < 2) { const op = S.staff.find(s => s.role === 'operator' && s.lv >= 5); if (op) { v.promote(op.id); v.closeOffice(); const all = v.staffOf('supervisor'); all.forEach((c, i) => { if (!c.st.post) { c.st.post = i ? [10, 4] : [0, 5]; if (!i) S.lv4.post = [0, 5]; c.o.position.set(...(i ? [10, 0, 4] : [0, 0, 5])); c.state = 'idle'; } }); } }
      if (v.cyrus && S.l7.siding === 1) at(...v.SURVEY_RING); }
    if (lv === 8) { once('hd', () => { if (S.cash < 26000) return false; v.applyRestore('hd', true); }); once('furn', () => { if (!S.l8.hd) return false; v.applyRestore('furnace', true); }); once('foreman', () => { if (!S.l8.joeAsked) return false; v.hire('foreman'); v.closeOffice(); }); once('store', () => { if (!S.l8.zonesShown || S.cash < 16000) return false; v.chooseStore('A'); });
      if (v.rail && v.rail.st === 'sign') at(...v.SIGN_RING); else if (S.l8.krane.st === 1 && S.cash >= S.l8.krane.price) at(...v.DAIRY_PAD); else if (S.l8.scrap + S.l8.ore < 4 && S.cash > 5000) v.buyRaw(); }
    v.step(.05); t += .05; }
  v.hold = false; const D = window.__lineT ||= {}; for (const c of v.charter()) { const k = lv + c.id; if (!(k in D) && v.lineDone(c)) D[k] = Math.round((S.time - (window.__lvT0 || 0)) / 60); }
  return { t, up:S.levelUp, at:v.charter().map(c => c.id + '@' + (D[lv + c.id] ?? '-') + (c.id === 'money' ? '' : '')), lines:v.charter().filter(c => !v.lineDone(c)).map(c => c.text + ' ' + v.lineText(c) + (c.id === 'insp' && S.l6 ? ' ' + JSON.stringify(S.l6.inspRes) + ` pal ${S.pallet}/${v.palletCap()} pipes ${S.pipes}` : '')) }; }, [secs, lv]);
const res = [];
// the start of each level, the way the tests reach it (earlier levels' buildings done)
await ev(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 600; S.orderSeq = 4; S.delivered = 4; S.sales.told = true; v.evNext = 60; v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; });
for (let lv = 1; lv <= to; lv++) {
  if (lv > 1) await ev(async ([lv, real]) => { const v = window.__iv, S = v.S; S.levelUp = true;
    if (real) { v.charterWhistle(); let n = 0;   /* the player's way (the level-up card's button): the whistle goes early (on a Friday after the pay hatch), the night passes, the level opens at 07:00 next morning */
      v.hold = true; if (window.__wd) window.__wd.bLast = null; while (S.level < lv && n < 60000) {   /* the page ran its own frames before this wait: not the game's clock */ if (v.cardOpen) v.nextCard(); v.step(.1); n++; if (n % 100 === 0 || !S.nextLevel) await new Promise(r => setTimeout(r, 0)); } v.hold = false; }   /* held: the page's own frame loop must not step the game between ours */
    if (S.level < lv) await v.startLevel(lv); while (v.cardOpen) v.nextCard(); v.closeOffice();
    if (lv === 2) { v.startMillBuild(false); v.finishMill(false); } if (lv === 3) { S.plots.north = { st:3 }; v.buyField(false); v.startPressBuild(false); v.finishPress(false); } if (lv === 4) { S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift && v.buyForklift(false); v.startSaw2Build(false); v.finishSaw2(false); } }, [lv, lv >= from]);
  if (lv < from) { await ev(lv => { const v = window.__iv, S = v.S; S.cash += [0, 5000, 12000, 30000, 70000, 150000, 300000, 700000][lv]; S.earned += 1e9; S.rep = Math.max(S.rep, 66 + lv);
    if (lv === 2) { S.restored.lanes = true; S.up.gen2 = Math.max(1, S.up.gen2 || 0); } if (lv === 3) { S.mains = { st:3, t:0 }; S.lv3.licence = 2; } }, lv); continue; }   // what an earlier level's charter left behind: lanes, Mk II, mains, licence
  if (lv === from && from > 1) await ev(lv => { const v = window.__iv, S = v.S; S.store = lv >= 4 ? 48 : 24; S.coils = lv >= 5 ? 8 : 6; v.syncStore && v.syncStore(); v.syncCoilBay && v.syncCoilBay(); }, lv);   // a works arrives at a level with its stock room full
  { const o = await ev(() => { const v = window.__iv, m = v.charter().find(c => c.id === 'money'); return { date:v.dateOf(v.calDay()), goal:m && m.need }; }); const want = BIBLE.levels[lv];
    if (o.date !== want.date) LVCHK.push(['levelDate', `Level ${lv} opens on ${o.date} (the Bible: ${want.date})`]); if (o.goal !== want.cash) LVCHK.push(['levelGoal', `Level ${lv}'s cash goal is ${o.goal} (the Bible: ${want.cash})`]); }
  const t0 = await ev(() => window.__iv.S.time); let r = null, total = 0; const cap = TARGET[lv] * 60 * 2.2;
  await ev(() => { window.__lvT0 = window.__iv.S.time; });
  let lastT = -1, frozen = 0;
  while (total < cap) { r = await play(60, lv); total += r.t; if (r.up) break;
    const st = await ev(() => { const v = window.__iv, S = v.S, D = S.day || {}; return { t:S.time + (D.closing ? D.closing.t : 0) /* the clock holds at 17:00 while the yard closes: that is not a freeze */, why:JSON.stringify({ dm:Math.round(v.dayMin()), n:v.dayNo(), Dn:D.n, closing:D.closing && { t:Math.round(D.closing.t), shut:!!D.closing.shut, card:!!D.closing.card, at:D.closing.at }, yard:v.yardEmpty(), card:v.cardOpen, story:(document.getElementById('storyBody') || {}).innerText?.slice(0, 120), party:S.gus.party, gift:S.gus.gift, retired:S.gus.retired, up:S.levelUp, trip:!!v.trip, lorry:[v.truck.state, v.truckB && v.truckB.state] }) }; });
    if (st.t === lastT) { if (++frozen === 2) { console.log(`  FROZEN at L${lv} ${Math.round(total / 60)}m: ${st.why}`); fail.push('clock frozen at L' + lv); } } else frozen = 0; lastT = st.t;
    if (process.env.SIMDBG) console.log('  ' + Math.round(total / 60) + 'm', await ev(() => { const v = window.__iv, S = v.S, o = S.order; return JSON.stringify({ o:o && { q:o.qty, pq:o.pq, tq:o.tq, br:o.briefed, rd:o.ready }, call:!!S.call, tr:v.truck.state, pipes:S.pipes, coils:S.coils, cl:S.coilLeft, cf:S.coilFeed, pOn:v.pipeOn, pr:v.pipeReason && v.pipeReason().label, sOn:v.sawOn, sr:v.sawReason && v.sawReason().label, pal:S.pallet, store:S.store, timber:S.timber, feed:S.feed, deliv:S.delivery && (S.delivery.kind || S.delivery.what || 1), sup:v.sup && v.sup.state, tb:v.trolleyBy, dm:Math.round(v.dayMin()), cl:S.day && S.day.closing ? [Math.round(S.day.closing.t), S.day.closing.shut ? 'S' : '', S.day.closing.card ? 'C' : '', v.yardEmpty() ? 'E' : ''].join('') : '', party:S.gus && S.gus.party, l8:S.l8 && S.l8.lit ? [S.l8.scrap, S.l8.ore, S.l8.dayStock ? 'S' : '', S.l8.dayOver ? 'O' : '', S.l8.trainDay, v.dayNo()].join('/') : undefined, cash:Math.round(S.cash), rep:Math.round(S.rep), card:v.cardOpen, ow:[+v.owner.o.position.x.toFixed(1), +v.owner.o.position.z.toFixed(1)], st:v.owner.stack.length, w:v.walker && v.walker.state, trip:!!v.trip, staff:S.staff.map(s => s.role[0] + (s.posted ? '' : '!')).join('') }); })); }
  const mins = Math.round(total / 60); const ok = r.up && Math.abs(mins - TARGET[lv]) <= TARGET[lv] * .2;
  console.log(`L${lv}: ${r.up ? 'charter done' : 'NOT done'} in ${mins} game min (target ${TARGET[lv]} ±20%)${r.up ? '' : ' · open: ' + r.lines.join(' · ')} · lines done at min: ${r.at.join(' ')}`); res.push({ lv, mins, up:r.up, ok });
  if (!r.up) await ev(() => { window.__iv.S.levelUp = true; });
}
for (const x of res) console.log(`pacing L${x.lv}: ${x.mins} min (target ${TARGET[x.lv]})${x.up ? '' : ' not finished'}`);
const TRACE = await ev(() => (window.__iv.trace || []).slice());
const W = await ev(() => ({ n:window.__wd.n, ev:window.__wd.ev, steps:window.__wd.steps, days:window.__wd.days, wxSeen:window.__wd.wxSeen, info:window.__wd.info }));
// the Bible's per-level checks after the run: the weather set pieces (in the game's own weather) and the level lengths
const BIBLEEND = [];
if (WX === 'mixed') for (const [lv, list] of Object.entries(BIBLE.weather)) { if (+lv > to || +lv < from) continue; const daysRun = W.days[lv] ? W.days[lv].to - W.days[lv].from + 1 : 0;
  for (const [d, kind, what] of list) { if (d >= daysRun) continue; const seen = W.wxSeen[lv + ':' + d] || []; if (!seen.includes(kind)) BIBLEEND.push(['weather', `Level ${lv}: ${what} (day ${d + 1}) did not come: that day had ${seen.join(', ') || 'nothing'}`]); } }
if (WX === 'mixed') for (const [lv, d] of Object.entries(W.days)) { const n = d.to - d.from + 1, want = BIBLE.levels[lv] && BIBLE.levels[lv].days; if (want && n > want + 3) BIBLEEND.push(['levelDays', `Level ${lv} took ${n} working days (the Bible plans ${want}; days are a target, not a limit)`]); }
// documented deviations: places the game departs from the Bible on purpose, written down (HANDOFF) with the reason.
// They are listed in the report but do not count as broken rules.
const DEVIATIONS = [[/^Level 3's cash goal is 35000 \(the Bible: 24000\)$/, 'a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target']];
const DOCUMENTED = [];
const all0 = [...STATIC.map(([k, m]) => ['bible:' + k, m]), ...LVCHK.map(([k, m]) => ['bible:' + k, m]), ...BIBLEEND.map(([k, m]) => ['bible:' + k, m])];
const all = all0.filter(([k, m]) => { const d = DEVIATIONS.find(([re]) => re.test(m)); if (d) DOCUMENTED.push([k, m, d[1]]); return !d; });
for (const [k, m] of all) { W.n[k] = (W.n[k] || 0) + 1; (W.ev[k] ||= []).push(m); }
const RULES = [['throughWall', 'Nobody walks through a wall or fence', '1.2'], ['inWall', 'Nobody stands inside a wall', '1.2'], ['outsideYard', 'The crew stay in the yard', '1.2'], ['onRoad', 'Mill Road is crossed on a zebra', '1.2'], ['stuck', 'Nobody stands stuck on the way', '1.2'], ['noProgress', 'Nobody goes round in circles on the way (no headway in 45 s)', '1.2'], ['vehicleStuck', 'No vehicle stuck mid-route', '15.2'], ['lateShut', 'The yard empties within two minutes of the whistle', '3.3'], ['faultOpen', 'No issue left open five minutes', '13.6'], ['briefFirst', 'Nobody works an order before the boss has briefed it', '4.1'], ['idleContractor', 'A contractor is on site only for his job', '1.2'], ['visitorAtNight', 'Visitors are gone when the gates shut', '3.3'], ['longStep', 'No game step long enough to freeze the screen', '22.1'], ['afterHours', 'No calls, walk-ins or lorries after the whistle', '3.3 / 5.1'], ['machineNoOperator', 'No machine runs without its operator', '13.3'], ['machineAtNight', 'No machine runs at night', '3.1'], ['forkliftAtNight', 'No forklift moves at night', '3.1'], ['height', 'Nobody floats or sinks', '19.1'], ['inForklift', 'Nobody walks through a forklift', '1.2'], ['dock2Idle', 'Dock 2 never waits on pipes in stock', '8 / 16.3'], ['badNumber', 'No bad numbers', '22.1'],
  ...Object.entries(BIBLE.sections).map(([k, sec]) => ['bible:' + k, { clock:'The clock runs a game minute a second while the yard is open', payDay:'Friday 16:30: everybody paid before the gates shut', levelDate:'Each level opens on its Bible date', levelGoal:'Each level\'s cash goal is the Bible\'s', levelDays:'Each level takes about its planned days', staffCap:'The crew never above the staffing matrix', onePost:'One post per worker', neverQuit:'Workers never quit', hirePrice:'Hire prices follow the Bible\'s rule', cycles:'Machine cycle times are the Bible\'s', stock:'Stock never below nothing, never over its rack', lunch:'The crew takes lunch at 12:00', weather:'Each level\'s weather set piece comes on its day', afterHours:'' }[k], sec]).filter(r => r[1])];
const md = [`# Watchdog report (${WX} weather, Levels ${from}-${to})`, '', `${W.steps} game steps watched.`, '', '| Rule | Bible | Result | Count |', '|---|---|---|---|'];
console.log(`\nWATCHDOG (${WX} weather): ${W.steps} steps watched`);
for (const [k, text, sec] of RULES) { const n = W.n[k] || 0; md.push(`| ${text} | ${sec} | ${n ? 'BROKEN' : 'kept'} | ${n} |`); console.log(`  ${n ? 'BROKEN' : 'kept  '}  ${text} (Bible ${sec})${n ? ': ' + n : ''}`); if (n) for (const e of W.ev[k] || []) console.log('            ' + e); }
const other = Object.keys(W.n).filter(k => !RULES.some(r => r[0] === k)); for (const k of other) { console.log(`  BROKEN  ${k}: ${W.n[k]}`); for (const e of W.ev[k]) console.log('            ' + e); }
md.push('', '## What broke, first examples', ''); for (const k of Object.keys(W.n)) { md.push(`### ${k} (${W.n[k]})`); for (const e of W.ev[k] || []) md.push('- ' + e); md.push(''); }
{ const bySite = {}; for (const t of TRACE) { const box = (t.match(/ (?:in )?([A-Za-z][A-Za-z0-9.]*) #?-?\d*$/) || [])[1] || (t.match(/in ([A-Za-z0-9.]+)/) || [])[1] || '?', k = t.split(' ')[0] + ' / ' + box; (bySite[k] ||= []).push(t); } md.push('## Moves into or across a wall, by the code that made them', '', ...(TRACE.length ? Object.entries(bySite).map(([k, a]) => `- ${k} (${a.length}): ${a.slice(0, 4).join(' | ')}`) : ['- none']), '');
  console.log(`  wall moves traced: ${TRACE.length}`); for (const [k, a] of Object.entries(bySite)) console.log(`            ${k} ${a.length}: ${a.slice(0, 3).join(' | ')}`); }
if (DOCUMENTED.length) { md.push('## Documented deviations (on purpose, not counted)', ''); console.log('  documented deviations:'); for (const [k, m, why] of DOCUMENTED) { md.push(`- ${m}: ${why}`); console.log(`            ${m} (${why})`); } md.push(''); }
md.push('## Pacing', '', WX === 'mixed' ? 'The game\'s own weather plan: judged against the Bible\'s minutes and days.' : `Forced ${WX} weather all day, every day (a stress test): times are shown, not judged.`, '', ...res.map(x => `- Level ${x.lv}: ${x.mins} game minutes (Bible target ${TARGET[x.lv]})${x.up ? '' : ', not finished'}`), '', '## Kept records', '', `- Pay days with everybody paid: ${(W.info.payDays || []).join(', ') || 'none in the run'}`, `- Crew at lunch at 12:15: ${(W.info.lunch || []).join('; ')}`, `- Issues raised: ${Object.entries(W.info.faults || {}).map(([l, k]) => l + ' ' + Object.entries(k).map(([a, b]) => a + ' ' + b).join(', ')).join('; ') || 'none'}`);
if (errs.length) { console.log('  page errors: ' + [...new Set(errs)].slice(0, 5).join(' | ')); md.push('', '## Page errors', '', ...[...new Set(errs)].slice(0, 10).map(e => '- ' + e)); }
fs.writeFileSync(path.join(out, `watchdog_${WX}.md`), md.join('\n')); fs.writeFileSync(path.join(out, `watchdog_${WX}.json`), JSON.stringify({ wx:WX, pacing:res, rules:W, errs:[...new Set(errs)] }, null, 1));
const broken = Object.keys(W.n).length; console.log(broken || errs.length ? '\nWATCHDOG: RULES BROKEN' : '\nWATCHDOG CLEAN'); await b.close(); process.exit(broken || errs.length ? 1 : 0);
