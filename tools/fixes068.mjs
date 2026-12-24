// Build 0.58 (bugs 9 and 11): the works offices across Mill Road. Level 5: Abel Thorne's Mill Road field is bought, Big
// Tom's contract is paid, his crew puts the offices up in four stages. Level 6: the offices open: the desk, the car, June,
// Priya, Harold, Margaret and Kevin move over, grandad's office corner becomes a workshop bay, the mess has its servery,
// the order board hangs in the corridor, the office salaries are on Friday's accounts.
//   node tools/fixes068.mjs <url> <outDir>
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
// a box check: nobody stands inside a collider (pad .02), and every character in the offices is on the nav graph's side of a wall
const inside = () => ev(() => { const v = window.__iv, bad = []; const who = [['owner', v.owner], ...[...v.staffObj.values()].map(c => [c.st.name, c]), ...[...v.folk.entries()]];
  for (const [n, c] of who) { if (!c || !c.o || !c.o.visible || c.ofSat || c.seated || c.seated8 || n === 'gus') continue;   /* Gus keeps an eye from his bench */ const x = c.o.position.x, z = c.o.position.z;
    for (const k of v.COLKEYS()) { const bx = v.COL.get(k); if (bx && x > bx[0] + .02 && x < bx[2] - .02 && z > bx[1] + .02 && z < bx[3] - .02 && !/lunch|eat|sit|tea|break|smoke/i.test(c.state || '')) bad.push(n + '@' + k + ':' + c.state); } } return bad; });

// Levels 1-4 quickly, then Level 5
await ev(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 300000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true; v.evNext = 1e9;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(2); v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false); v.hire('operator'); v.hire('loader'); v.hire('helper'); v.closeOffice(); v.applyRestore('hatch', false);
  S.plots.north = { st:3 }; v.buyField(false); S.levelUp = true; await v.startLevel(3); v.closeOffice(); v.startPressBuild(false); v.finishPress(false); v.hire('operator'); v.hire('mechanic'); v.hire('helper'); v.closeOffice();
  S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift && v.buyForklift(false); S.levelUp = true; await v.startLevel(4); v.closeOffice(); v.startSaw2Build(false); v.finishSaw2(false); v.hire('operator'); v.hire('loader'); v.closeOffice(); S.plots.road = { st:3 }; v.finishPlot('road', false);
  for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(5); while (v.cardOpen) v.nextCard(); v.closeOffice(); });

// --- Level 5: the field and the contract
check(await ev(() => { const v = window.__iv; return v.S.level === 5 && v.S.plots.office && v.S.plots.office.st === 0 && v.ofSt() === 0 && !v.M.office; }), 'Level 5 opens with the Mill Road field for sale and no office block');
check(await ev(() => { const v = window.__iv, nb = v.NAVOUT; return nb.some(b => b[0] <= -14 && b[2] >= 12 && b[1] >= 19 && b[1] <= 19.4); }), 'the unbought field is out of bounds for the crew (NAVOUT)');
check(await ev(() => !window.__iv.visiblePads().some(p => p.id === 'offices')), 'no offices contract pad before the field is ours');
check(await ev(() => !window.__iv.COLKEYS().some(k => /^ofWall|^ofFence/.test(k))), 'no wall or fence on the field before it is bought');
check(await ev(() => { const c = window.__iv.charter(); return c.some(x => x.id === 'offices'); }), 'the Level 5 charter asks for the offices');
await ev(() => { const v = window.__iv; v.S.plots.office = { st:3 }; v.finishPlot('office', false); });
check(await ev(() => { const k = window.__iv.COLKEYS(); return k.some(x => /^ofWall/.test(x)) && k.includes('ofFenceW') && k.includes('ofFenceE') && k.includes('ofFenceS') && k.includes('ofFlag'); }), 'bought: the dwarf wall, the fences and the flagpole are solid');
check(await ev(() => { const v = window.__iv, nb = v.NAVOUT; return !nb.some(b => b[0] < -2 && b[2] > 2 && b[1] < 22 && b[3] > 22); }), 'bought: the field is walkable inside its fence');
check(await ev(() => window.__iv.visiblePads().some(p => p.id === 'offices')), 'the offices contract pad shows on the field');
check(await ev(() => window.__iv.siteBounds()[3] > 30), 'the site bounds reach the field\'s south fence');
await ev(() => { const v = window.__iv; v.S.cash += 20000; v.startOfficeBuild(true); });
check(await ev(() => { const v = window.__iv; return v.ofSt() === 1 && !!v.M.office && !!v.M.ofBuilder && !!v.M.ofBuilder2; }), 'contract signed: slab stage, two of Big Tom\'s men walk over');
await run(140, 'v.ofSt() >= 3'); check(await ev(() => window.__iv.ofSt() >= 3), 'the frame then the walls go up (stages 2 and 3)');
check(await ev(() => window.__iv.COLKEYS().some(k => /^of_/.test(k))), 'the offices\' walls are solid as they go up');
await shot('l5_office_walls.png', [-2, 24], 1.5);
await run(260, 'v.S.l5.of.done'); check(await ev(() => window.__iv.S.l5.of.done && window.__iv.ofSt() === 4), 'topped out at stage 4');
await run(40, '!v.M.ofBuilder && !v.M.ofBuilder2');
check(await ev(() => !window.__iv.M.ofBuilder2), 'the builders leave once topped out');
check((await inside()).length === 0, 'nobody stands inside a collider in Level 5: ' + JSON.stringify(await inside()));
await shot('l5_office_done.png', [-2, 25], 1.6);

// --- Level 6: the offices open
await ev(async () => { const v = window.__iv, S = v.S; S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.startMill2Build(false); v.finishMill2(false); v.hire('operator'); v.hire('loader'); v.hire('mechanic'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.gus.retired = true; S.perks.freeClerk = true; S.shipped = 1990;
  S.levelUp = true; await v.startLevel(6); v.closeOffice(); });
check(await ev(() => { const v = window.__iv; return v.S.level === 6 && v.ofOpen() && v.M.ofOpened; }), 'Level 6: the offices are open');
check(await ev(() => { const v = window.__iv; return Math.abs(v.P.desk[0] - .5) < .01 && Math.abs(v.P.desk[1] - 24.2) < .01; }), 'the owner\'s desk is in the M.D.\'s office');
check(await ev(() => { const v = window.__iv; return Math.abs(v.M.car.position.x - 10.3) < .05 && Math.abs(v.M.car.position.z - 24.6) < .05 && Math.abs(v.M.car.rotation.y - Math.PI / 2) < .01; }), 'the car is parked nose-out in the M.D.\'s bay');
check(await ev(() => { const v = window.__iv; return !v.M.wsDesk.visible && !v.COLKEYS().includes('wsDesk') && v.COLKEYS().includes('wsLathe') && v.COLKEYS().includes('wsRack') && v.COLKEYS().includes('wsWeld'); }), 'grandad\'s office corner is a workshop bay: lathe, parts rack, welding bench');
await ev(() => { const v = window.__iv; v.applyRestore('canteen', false); });
check(await ev(() => { const v = window.__iv, b = v.COL.get('canteen'); return b && b[0] > -12 && b[2] < -11 && b[1] > -7 && b[3] < -4; }), 'the works canteen is a servery in the mess (no canteen over the road)');
check(await ev(() => !window.__iv.COLKEYS().some(k => /booth/i.test(k))), 'no clerk\'s booth over the road');
// office hours: everyone at their seat
await ev(() => { const v = window.__iv; v.S.time = v.dayNo() * 600 + 60; });
await run(60, "['june','priya','harold','margaret','kevin'].every(id => { const c = id === 'june' ? v.clerkChar() : v.folk.get(id); return c && (c.ofSat || c.state === 'desk'); })");
const seats = await ev(() => { const v = window.__iv; return ['priya', 'harold', 'margaret', 'kevin'].map(id => { const c = v.folk.get(id); return c ? [id, c.state, +c.o.position.x.toFixed(2), +c.o.position.z.toFixed(2), !!c.ofSat] : [id, 'missing']; }); });
console.log('  seats:', JSON.stringify(seats));
for (const [id, st, x, z] of seats) { const s = await ev(id => window.__iv.OF_SEATS[id] && window.__iv.OF_SEATS[id].seat, id); check(s && Math.hypot(x - s[0], z - s[1]) < .25, `${id} sits at the office seat (${st})`); }
await ev(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); v.hire('clerk'); v.closeOffice(); });
await run(120, "v.clerkChar() && v.clerkChar().state === 'desk'");
check(await ev(() => { const v = window.__iv, c = v.clerkChar(), s = v.OF_SEATS.june.seat; return c && c.state === 'desk' && Math.hypot(c.o.position.x - s[0], c.o.position.z - s[1]) < .3; }), 'June walks over the zebra to her desk in the general office');
check((await inside()).length === 0, 'nobody stands inside a collider in Level 6: ' + JSON.stringify(await inside()));
await ev(() => { const v = window.__iv; v.owner.o.position.set(-1.3, 0, 27.3); v.owner.autoPath = null; v.owner.stepTo = null; });
await shot('l6_office_inside.png', [-2, 26.3], 1.0);
// the takings run from the office
await ev(() => { const v = window.__iv; v.S.cashPile = 900; window.__c0 = v.S.cash; });
await ev(() => { window.__each = v => { const c = v.clerkChar(); if (c && (!window.__ls || window.__ls !== c.state)) { window.__ls = c.state; (window.__jd ||= []).push([c.state, +c.o.position.x.toFixed(1), +c.o.position.z.toFixed(1), v.S.cashPile, v.dayMin() | 0]); } }; });
await run(160, 'S.cashPile === 0 && v.clerkChar().state === "desk"'); console.log('  june:', JSON.stringify(await ev(() => window.__jd))); await ev(() => { window.__each = null; });
check(await ev(() => { const v = window.__iv, c = v.clerkChar(); return v.S.l6.ledger.some(e => /takings/.test(e.what) && e.by === 'June Finch' && e.amt === 900) && c.state === 'desk'; }), 'June fetches the dock takings and walks back to her desk');
// Kevin's tea round
await ev(() => { const v = window.__iv; v.S.time = v.dayNo() * 600 + 205; window.__tea = 0; window.__each = v => { const k = v.folk.get('kevin'); if (k && k.of && k.of.st === 'tea') window.__tea++; }; });
await run(150, 'window.__tea > 20 && v.folk.get("kevin").of.st === "seat"');
check(await ev(() => window.__tea > 20), 'Kevin goes round with the tea tray at 10:30');
await ev(() => { window.__each = null; });
// the car: out from the bay and back
const before = await ev(() => window.__iv.S.sales.trips);
await ev(() => { const v = window.__iv; v.S.time = v.dayNo() * 600 + 120; v.owner.o.position.set(...v.P.carDoor); v.startTrip('place', Object.keys(v.PLACES)[0]); });
await run(60, "v.trip && v.trip.phase === 'away'"); check(await ev(() => window.__iv.trip && window.__iv.trip.phase === 'away'), 'the car drives out of the office bay onto Mill Road');
await ev(() => { const v = window.__iv; if (v.trip) { v.trip.phase = 'home'; v.trip.t = 1e3; } });
await run(90, '!v.trip'); check(await ev(() => { const v = window.__iv; return !v.trip && Math.abs(v.M.car.position.x - 10.3) < .05 && Math.abs(v.M.car.position.z - 24.6) < .05 && Math.abs(v.M.car.rotation.y - Math.PI / 2) < .01; }), 'and reverses back into the bay, nose out');
check(await ev(() => { const v = window.__iv, o = v.owner.o.position; return Math.hypot(o.x - 9.15, o.z - 25.0) < .3 || (v.owner.stepTo && Math.hypot(v.owner.stepTo[0] - 8.25, v.owner.stepTo[1] - 25.0) < .1); }), 'the owner steps out of the driver\'s door on the west side');
// the accounts
check(await ev(() => { const a = window.__iv.weekAccounts(); return a.office === window.__iv.OF_SAL && a.total >= a.office; }), 'the office salaries are on Friday\'s accounts');
await shot('l6_office_front.png', [3, 22], 1.3);
check(errs.length === 0, 'no page errors: ' + errs.slice(0, 4).join(' | '));
console.log(fail.length ? `\n${fail.length} FAILED` : '\nALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
