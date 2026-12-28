// THE WORKERS' BUS (build 0.74, the Ashford Trust). In the morning it sets the crew down at the works gate, drives on to its stand by the
// Trust Lodge and stays there for the day. Before the whistle it takes the Trust's people on, comes back along Mill Road, waits across the
// road from the gate, and takes everybody home. From Level 10 the late bus (build 0.75): with the day crew gone it comes back with the night
// crew, and in the morning, when it has turned round by the Trust's drive, it takes them home and comes back to its stand. On the road it is a vehicle like every other: it goes by the same rules (game.js: roadYield, HEED).
const PI = Math.PI, PHI = Math.atan(.22), TH = 66.957 * PI / 180;
export const AX_BUS = 1.95, BUS_L = { front:3.5, back:3.5, half:1.12 };   // its body on the road; whoever goes on foot keeps clear of the mirrors too:
export const BUS_ALL = { front:3.62, back:3.56, half:1.3 };
const STAND_X = 46.95, STOP_N = -2.55, STOP_S = -3.85, DOOR_N = [2.16, 13.72], DOOR_S = [-8.56, 18.5];   // where its rear axle stands on its stand and at its two stops; where people step off and on

export function makeBus(D){
  const { THREE } = D, B = { bus:true, on:false, state:'', s:0, v:0, path:null, q:[], ad:null }, S = () => D.S, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), E = D.ROAD_Z - .9;
  let IN = null, OUT = null, inStop = 0, outStop = 0, gate = 0, wide = null, n = null, slots = null, driver = null, nell = null;
  // its ways, by the line of its rear axle. The road is wider by the bridge from Level 13 on (inWide)
  function ways(){ const w = D.wide(); if (wide === w && IN) return; wide = w;
    const road = w ? D.inWide(-72, 68.4) : [{ p:[[-72, E], [68.4, E]] }];
    IN = D.samplePath([...road, { arc:[68.4, 19.5, 4.2, -PI / 2, 0] }, { p:[[72.6, 19.5], [72.6, 20.6706]] }, { arc:[68.4, 20.6706, 4.2, 0, PI / 2 - PHI] }, { p:[[69.3024, 24.7725], [65.95, 25.51]] }, { bez:true, p:[[65.95, 25.51], [56.45, 27.6], [STAND_X, 27.6]] }], AX_BUS);
    const home = w ? D.outWide(30.1464) : [{ p:[[30.1464, 16.95], [18, 16.85]] }, { p:[[18, 16.85], [-84, 16.85]] }]   /* a hand's breadth off the kerb by the crossing: its mirror brushed the lamp post there */;
    OUT = D.samplePath([{ p:[[STAND_X, 27.6], [46.25, 27.6]] }, { arc:[46.25, 19.6, 8, PI / 2, PI / 2 + TH] }, { arc:[30.1464, 26.45, 9.5, -PI / 2 + TH, -PI / 2] }, ...home], AX_BUS);
    const find = (p, x, dir, z0, z1) => { for (let i = 1; i < p.pts.length; i++) { const a = p.pts[i - 1], b = p.pts[i], xa = a.x - dir * AX_BUS, xb = b.x - dir * AX_BUS; if (Math.abs(a.z - (z0 + z1) / 2) < (z1 - z0) / 2 && (xa - x) * (xb - x) <= 0 && xa !== xb) return a.d + (b.d - a.d) * (x - xa) / (xb - xa); } return 0; };
    inStop = find(IN, STOP_N, 1, 14, 16.4); outStop = find(OUT, STOP_S, -1, 16.4, 18);
    for (gate = 0; gate < OUT.len; gate += .1) { const q = D.pathAt(OUT, gate); if (q.z - Math.sin(q.yaw) * BUS_L.front < 19.75) break; } }
  B.ways = () => { ways(); return { IN, OUT, inStop, outStop, gate }; };

  /* ------------------------------------------------------------- the bus itself */
  function build(){ if (B.o || !D.model()) return !!B.o; const o = B.o = D.model().scene.clone(true); o.name = 'works_bus'; o.userData.dyn = true; D.hdApply(o); D.shadows(o); o.add(D.blob(7.1, 2.5)); D.world.add(o); o.visible = false; D.setMesh(o);
    n = {}; for (const k of ['wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr', 'lamp_head', 'lamp_brake', 'lamp_rev', 'bu_doorA', 'bu_doorB', 'pax_0', 'pax_1', 'pax_2', 'pax_3', 'pax_4', 'pax_5']) n[k] = o.getObjectByName(k);
    const G0 = '#1f4a38', sign = (at, tex, w, h, ry, off = .012) => { const a = o.getObjectByName(at); if (!a) return; const m = D.board(tex, w, h); m.rotation.y = ry; a.add(m); m.position.set(Math.sin(ry) * off, 0, Math.cos(ry) * off); return m; };
    B.blind = sign('blind_f', D.textTex([['ASHFORD WORKS', 58, 50]], 460, 92, { bg:'#15140f', fg:'#f4e2a0' }), 1.2, .24, PI / 2);
    const side = D.textTex([['THE ASHFORD TRUST', 62, 48]], 900, 92, { bg:G0, fg:'#ecdcae' }); sign('name_n', side, 2.7, .276, PI); sign('name_s', side, 2.7, .276, 0); sign('name_r', D.textTex([['WORKS BUS', 60, 46]], 420, 88, { bg:G0, fg:'#ecdcae' }), 1.0, .21, -PI / 2);
    const crest = D.tex(128, 128, (g, w, h) => { g.fillStyle = G0; g.fillRect(0, 0, w, h); g.beginPath(); g.arc(64, 64, 52, 0, 7); g.fillStyle = '#ecdcae'; g.fill(); g.beginPath(); g.arc(64, 64, 45, 0, 7); g.fillStyle = G0; g.fill(); g.fillStyle = '#ecdcae'; g.font = '700 46px Oswald, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('AT', 64, 67); }); sign('crest_n', crest, .34, .34, PI); sign('crest_s', crest, .34, .34, 0);
    const pl = D.textTex([['IV 74 T', 52, 36]], 240, 66, { bg:'#e9e4d4', fg:'#1c1b18' }); sign('plate_f', pl, .42, .115, PI / 2); sign('plate_r', pl, .42, .115, -PI / 2);
    const seat = o.getObjectByName('driver'); driver = D.driver(); if (seat && driver) { o.add(driver.o); D.seat(driver, seat.position); } B.seat = seat;
    lamps(false); doors(0); pax(0); return true; }
  const lamp = (m, c, e) => m && D.setLamp(m, c, e), lamps = on => { if (!n) return; lamp(n.lamp_head, '#fff2c8', on ? 1.6 : 0); lamp(n.lamp_brake, '#ff2a1a', on ? .5 : 0); lamp(n.lamp_rev, '#ffffff', 0); };
  let door = 0, doorTo = 0; function doors(f){ door = f; if (n.bu_doorA) n.bu_doorA.rotation.y = f * 1.45; if (n.bu_doorB) n.bu_doorB.rotation.y = -f * 1.45; }
  function openDoor(v){ if (doorTo === v) return; doorTo = v; D.sfxAt('hiss13', B.o.position.x, B.o.position.z, .3); }
  function pax(f){ B.full = f; for (let i = 0; i < 6; i++) if (n['pax_' + i]) n['pax_' + i].visible = f * 6 > i + .01; }
  const place = () => { const q = D.pathAt(B.path, B.s); B.o.position.set(q.x, 0, q.z); B.o.rotation.y = q.yaw; };

  /* ------------------------------------------------------------- where it is in its day
     stopN: at the works gate in the morning; east: on to its stand; stand: there all day; board: the Trust's people get on; ask: waits for the road;
     west: back along Mill Road; stopS: across the road from the gate; gone: home; away: not on the map */
  // in: on its way in with the night crew (0.75)
  const DRIVES = ['in', 'east', 'west', 'gone'], ROAD = ['in', 'stopN', 'east', 'west', 'stopS', 'gone'];
  // who sits at the wheel: Joe Merrick by day, Nell Garrity in the evening
  function wheel(late){ B.late = late; if (late && !nell && B.seat) { nell = D.driver('nell'); B.o.add(nell.o); D.seat(nell, B.seat.position); } if (B.blind) { B.blind.visible = !late; if (late && !B.blind2) { B.blind2 = D.board(D.textTex([['LATE BUS', 62, 50]], 460, 92, { bg:'#15140f', fg:'#f4e2a0' }), 1.2, .24); B.blind.parent.add(B.blind2); B.blind2.position.copy(B.blind.position); B.blind2.rotation.copy(B.blind.rotation); } if (B.blind2) B.blind2.visible = late; } }
  function to(st){ B.state = st; B.t = 0; B.yieldFor = null; B.queueFor = null; B.crossSince = null; if (!B.o) return; B.o.visible = st !== 'away'; { const at = !['stand', 'board', 'away'].includes(st); if (driver) driver.o.visible = at && !B.late; if (nell) nell.o.visible = at && !!B.late; } lamps(['stopN', 'stopS', ...DRIVES].includes(st)); solid(st === 'stand' || st === 'board' || st === 'ask'); if (!['stopN', 'stopS', 'stand'].includes(st)) doorTo = 0;
    if (st === 'stopS') { B.boardT = .3; B.boarded = 0; B.rode = 0; openDoor(1); } }   // whichever way it got there: driven, or already there when the game is opened shortly before five (then its door was shut, the count to the first one on was never begun, and forty-four stood in a perfect queue till the night)
  function solid(on){ if (on === B.solid) return; B.solid = on; if (on) D.addCol([41.4, 26.4, 48.6, 28.8], 'trBus'); else D.COL.delete('trBus'); D.ground(); }
  const put = (path, s) => { B.path = path; B.s = s; B.v = 0; B.lastS = s; place(); };
  B.go = (st, s) => { ways(); wheel(false); homeward(); if (st === 'stopN' || st === 'east') put(IN, s ?? (st === 'stopN' ? inStop : 0)); else if (st === 'stand') put(OUT, 0); else if (st === 'stopS') put(OUT, outStop); to(st); };
  B.home = () => B.state === 'stand'; B.out = () => ROAD.includes(B.state);
  // on Mill Road itself, and which way (1: towards the east); the lorries, the car and the shuttle ask these
  B.dir = () => B.state === 'in' || B.state === 'stopN' || B.state === 'east' && B.o.position.z < 17.6 ? 1 : (B.state === 'west' && B.s > gate - .3) || B.state === 'stopS' || B.state === 'gone' ? -1 : 0;
  B.onRoad = () => B.dir() !== 0;
  B.westing = () => B.state === 'west' || B.state === 'stopS' || B.state === 'gone' && (B.back || B.o.position.x > -40);   /* B.back: in the morning, with the night crew: the lorries come in on the same road, so it is the bus's till it is out of the valley (0.75: they stood nose to nose) */       // the westward lane is the bus's: nobody comes towards it, no lorry pulls out across it
  B.near = () => B.state === 'west' && B.s > gate && D.T - (B.goesT ?? -9) < (B.yieldFor && B.yieldT > D.T - .4 ? 10 : 3);                                    // it comes along the road (held up by something else for three seconds, it is not waited for; while it only lets people finish crossing, it is)
  B.asks = () => B.state === 'board' || B.state === 'ask' || B.state === 'in' || (B.state === 'stopN' || B.state === 'east' && B.o.position.x < 34 && B.o.position.z < 17.6);   // no new lorry sets off for the works meanwhile
  B.holds = () => B.state === 'ask' || B.state === 'west';                                                          // a loaded lorry in its bay lets it go first; while it stands at its stop west of the gateway they leave to the east
  // is the evening's bus still going to take somebody?
  B.LATEST = 64;   // so many seconds after the whistle it leaves in any case; the last six are only for somebody who is over the road already (0.77: it shut its door on a forklift driver two steps away from it). The clocks of the evening in game.js go by this number
  B.takes = () => wake() && (B.state === 'stopS' || ['board', 'ask', 'west'].includes(B.state) && !(S().day && S().day.closing && S().day.closing.t > 42));
  B.done = () => !B.on || ['away', 'stand', ''].includes(B.state) || B.late && B.state === 'east' && B.o.position.x > 9 /* the late bus is past the gate: they can be shut behind the night crew */ || B.state === 'gone' && B.o.position.x < -11 || !S().day || !S().day.closing;                  // the gates are not shut before it has gone

  // one step along its way, braking for the end of it, slower round a bend; anybody in its way: it stops
  function drive(dt, end){ const p = B.path, o = B.o, left = end - B.s, rs = 7.2 + B.v * B.v / 7, off = B.state === 'gone';
    if (B.stuck || D.roadYield(o.position, p, B.s, Math.min(rs, 12), B) || D.jnWait(B, o)) { B.v = 0; lamp(n.lamp_brake, '#ff2a1a', 2.6); return false; }
    const y = d => D.pathAt(p, Math.min(p.len, d)).yaw, turn = (a, b) => { const d = y(b) - y(a); return Math.abs(Math.atan2(Math.sin(d), Math.cos(d))); }, bend = Math.max(turn(B.s, B.s + 2.5), turn(B.s + 3, B.s + 5.5)), top = (bend > .25 ? 3 : bend > .06 ? 4.6 : 8.5) * D.snowK(), want = off ? top : Math.min(top, Math.sqrt(4.2 * Math.max(0, left)) + .12);
    B.v += clamp(want - B.v, -4.5 * dt, 1.9 * dt); const v = Math.min(Math.max(0, B.v) * dt, Math.max(0, left)); B.s += v; if (B.v > .3) B.goesT = D.T; place();
    let d = y(B.s + 1.8) - y(B.s); d = Math.atan2(Math.sin(d), Math.cos(d)); for (const k of ['wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr']) { const w = n[k]; if (!w) continue; w.rotation.z -= v / .43; if (k[6] === 'f') w.rotation.y = clamp(d * 1.4, -.5, .5); }
    lamp(n.lamp_brake, '#ff2a1a', want < B.v + .02 && left < 9 ? 2.6 : .5); if ((B.puffT = (B.puffT || 0) - dt) <= 0) { B.puffT = B.v < 3 ? .22 : .5; const a = o.rotation.y, c = Math.cos(a), s = Math.sin(a); D.puff(o.position.x - 3.5 * c - .7 * s, .35, o.position.z + 3.5 * s - .7 * c); }
    return left < .04; }

  /* ------------------------------------------------------------- the crew */
  // the places where they wait for it, along the pavement across the road from the gate. The line runs from its door back to the zebra (and ends before it: a line across its foot kept the bus from
  // getting through the people who were waiting for it), so whoever comes over the road joins its end and passes nobody. That is why the bus stands six metres on from the crossing: with its door
  // close to it there was room for six, and the rest had to squeeze past them along the edge of the road. The few who come along the pavement from the west wait on the other side of the door
  function places(){ if (slots) return slots; slots = [[], []]; for (let i = 0; i < 26; i++) for (const z of [18.58]) for (const k of [0, 1]) { const x = DOOR_S[0] + (k ? -.58 - i * .58 : i * .58); if (x < 1.9 && D.free(x, z)) slots[k].push([x, z]); } return slots; }
  const armOf = k => B.q.reduce((n, c) => n + (c.busArm === k), 0), due = k => D.crew().filter(c => c.bus && c.busArm === k && c.leaving && !c.gone && !B.q.includes(c)).length;
  B.slot = (k, i) => { const L = places()[k]; return L[Math.min(i, L.length - 1)] || DOOR_S; };
  B.room = () => places().map(l => l.length);
  // somebody going home: over the zebra to the stop, up in the queue, and in; true while the bus has him
  B.ride = (c, dt) => { if (!c.bus) return false; if (!B.takes()) { c.bus = false; const i = B.q.indexOf(c); if (i >= 0) B.q.splice(i, 1); D.walkHome(c); return false; }
    const i = B.q.indexOf(c), p = c.o.position;
    if (i < 0) { if (p.z > 18.1 && p.z < 20.4 && Math.abs(p.x) < 24) { const L = places(), k = p.x < DOOR_S[0] - 1 ? 1 : p.x > DOOR_S[0] + 1 && armOf(0) < L[0].length - 1 ? 0 : c.busArm; if (k !== c.busArm) { c.busArm = k; D.goTo(c, ...B.slot(k, armOf(k))); } }   // over the road: the end of the line on their own side
      const t = B.slot(c.busArm, armOf(c.busArm)), d = Math.hypot(p.x - t[0], p.z - t[1]); if (D.walk(c, dt) || d < 1.3 && p.z > 18.1) { B.q.push(c); c.path = null; } return true; }
    let at = 0; for (let j = 0; j < i; j++) if (B.q[j].busArm === c.busArm) at++; const s = B.slot(c.busArm, at), d = Math.hypot(p.x - s[0], p.z - s[1]); if (d > .14) { if (!c.path || !c.path.length) { if (d > 1) D.goTo(c, ...s); else { c.path = [s.slice()]; c.goal = s.slice(); } } D.walk(c, dt); } else { c.path = null; c.play('idle'); c.faceTo([s[0] + (c.busArm ? .8 : -.8), 17], dt); } return true; };
  // a queue as it is: whoever stands nearer the door is in front, whenever they came. (By the order of coming, somebody from the far end of the line became the first, had to get past all who stood there,
  // could not, and nobody got on any more: on some evenings twenty-six of forty-four stood there till the night.)
  function order(){ const w = c => Math.abs(c.o.position.x - DOOR_S[0]); for (const k of [0, 1]) { const at = []; B.q.forEach((c, i) => { if (c.busArm === k) at.push(i); }); for (let j = 1; j < at.length; j++) { const a = B.q[at[j - 1]], b = B.q[at[j]]; if (w(b) < w(a) - .35) { B.q[at[j - 1]] = b; B.q[at[j]] = a; } } } }
  B.join = c => { if (!B.takes()) return false; c.bus = true; c.busArm = c.o.position.z > 18.1 && c.o.position.x < DOOR_S[0] ? 1 : 0; D.goTo(c, ...B.slot(c.busArm, armOf(c.busArm) + due(c.busArm))); return true; };
  // the line is full: whoever is not over the road yet waits on the pavement by the gate till there is room
  B.packed = () => B.q.length && armOf(0) + D.crew().filter(c => c.bus && !c.gone && !c.busArm && c.o.position.z > D.ROAD_Z - 1.8 && !B.q.includes(c)).length >= places()[0].length;
  B.coming = () => D.crew().filter(c => c.bus && c.leaving && !c.gone && !B.q.includes(c)).length;
  // the morning: who has just got off waits by the gate, as ever; the last of them step off while the owner looks on
  B.morning = L => { if (!B.on || !build()) return; B.come = false; B.go('stopN'); B.q.length = 0; doors(1); doorTo = 1; pax(1); const k = Math.min(L.length, Math.max(3, Math.ceil(L.length * .45))); L.slice(L.length - k).forEach((c, i) => { c.gone = true; c.o.visible = false; c.comeAt = D.T + .9 + i * .42; c.comeBy = 'bus'; }); B.offN = k; };
  B.stepOff = c => { c.o.position.set(DOOR_N[0], 0, DOOR_N[1]); D.sfxAt('tap', ...DOOR_N, .3); pax(clamp(D.crew().filter(q => q.comeAt && q.comeBy === 'bus').length / Math.max(1, B.offN || 1), 0, 1) * .8); return [[DOOR_N[0] + .5, 13.5], [4.55, 13.45], [4.55, 12.0]]; };

  /* ------------------------------------------------------------- the late bus (Level 10, build 0.75) */
  // the evening: out of sight in the west it turns round and comes in with the night crew. False: not now (the day crew's bus is still in view, or the road is not free)
  B.lateRun = () => { if (!wake() || !(B.state === 'away' || B.state === 'gone' && B.o.position.x < -45) || !D.lorryIn(B, IN)) return false; { let s = 0; while (s < IN.len && D.pathAt(IN, s).x < -44) s += .5; put(IN, s); }   /* just out of sight: the owner waits for it */ B.v = 7; wheel(true); pax(1); to('in'); return true; };
  B.atGate = () => B.late && B.state === 'stopN';
  // the night crew are on it: they step off one after another, like the day crew in the morning
  B.setDown = L => { L.forEach((c, i) => { c.comeAt = D.T + .7 + i * .34; c.comeBy = 'bus'; }); B.offN = L.length; };
  // the morning: those who worked the night wait across the road, in the line that forms there every evening. They are not on the payroll's list of who is in the yard: they stand here, and go home
  const rid = B.riders = []; let turn = false;
  function homeward(L){ for (const c of rid.splice(0)) D.drop(c); turn = !!(L && L.length); if (turn) L.forEach((st, i) => { const at = B.slot(0, i), c = D.hand(st, at[0], at[1]); c.play('idle'); c.faceNow(PI); c.mt = 3 + Math.random() * 14; rid.push(c); }); }
  B.homeward = L => { if (B.on && B.state === 'stopN' && !B.late) homeward(L); };
  B.turning = () => turn;
  function riders(dt){ const at = B.state === 'stopS' && door > .9; let k = 0;
    for (const c of rid) { const s = k ? B.slot(0, k) : at ? DOOR_S : B.slot(0, 0), p = c.o.position, d = Math.hypot(p.x - s[0], p.z - s[1]); if (d > .1) { c.path = [s.slice()]; c.goal = s.slice(); D.walk(c, dt); } else { c.path = null; c.play('idle'); c.faceTo([s[0] - (k ? .8 : 0), 17], dt); } k++; if ((c.mt -= dt) <= 0) { c.mt = 14 + Math.random() * 20; c.say = { text:D.pick(NIGHT), until:D.T + 2.8 }; } }
    if (!at) return; if ((B.boardT -= dt) > 0 || !rid.length) return; const c = rid[0], p = c.o.position; if (Math.hypot(p.x - DOOR_S[0], p.z - DOOR_S[1]) > .7) return; rid.shift(); D.drop(c); B.boardT = .4; B.rode = (B.rode || 0) + 1; B.boarded = B.t; pax(Math.min(1, B.rode / 14)); D.sfxAt('tap', ...DOOR_S, .3); }
  const NIGHT = ['Morning. Or goodnight. One of the two.', 'My bed is calling me.', 'She ran sweet as a nut all night.', 'Look, the sun is up. That is my cue.', 'Bacon first, then bed.', 'Four hours on the pipes and I still hum.'];

  function day(){ return S().day && S().day.closing; }
  // where it is when the game is opened. Whoever asks for it first wakes it: the crew of an evening that was opened again asked a moment before its first step, got no answer, and all went home on foot
  function wake(){ if (B.on) return true; if (!D.bought() || !build()) return false; B.on = true; ways(); const c = day(), m = D.dayMin(); if (B.first) { B.first = false; B.go('away'); B.come = true; } else B.go(c ? (c.shut || D.nightOn() && !D.late() ? 'away' : D.nightOn() ? 'stand' : 'stopS') : m >= 590 ? 'stopS' : 'stand'); return true; }
  B.step = dt => { if (!wake()) return;
    B.t += dt; if (Math.abs(door - doorTo) > .001) doors(door + clamp(doorTo - door, -dt * 2.4, dt * 2.4)); const c = day(), st = B.state, m = D.dayMin(); if (rid.length) { if (c) homeward(); else riders(dt); }
    if (c && c.shut && st !== 'away' && st !== 'gone' && !(B.late && (st === 'east' || st === 'stand'))) { B.q.length = 0; B.go('away'); return; }
    if (st === 'in') { if (drive(dt, inStop)) { to('stopN'); openDoor(1); B.setAt = B.t; } return; }
    if (st === 'away') { if ((B.come || B.back && (D.quiet() || m > 280)) && !c && m < 560 && D.lorryIn(B, IN)) { B.come = B.back = false; B.go('east', 0); pax(0); D.sfxAt('horn', -60, E, .5); } return; }
    if (st === 'stopN') { if (B.late && c && c.ns && c.ns.st === 'wait' && B.t < 4) return;   /* it stands at the gate: the night crew clock on this moment */ const left = D.crew().some(q => q.comeAt && q.comeBy === 'bus'); if (B.t > 2 && !left && !D.crew().some(q => !q.gone && q.o.visible && q.o.position.z > 13.1 && q.o.position.z < 14.6 && q.o.position.x > 1.6 && q.o.position.x < 2.9) || B.t > 25) { doorTo = 0; if (door < .1) to('east'); } return; }
    if (st === 'east') { if (drive(dt, IN.len)) { put(OUT, 0); to('stand'); openDoor(1); pax(0); if (!c) { D.sfxAt('horn', 45, 27.6, .4); D.arrived(!turn); } } return; }
    if (st === 'stand') { if (turn && !c) { if (!rid.length || m > 200) turn = false; else if (B.t > 3 && !D.landing()) { doorTo = 0; if (door < .1) to('ask'); } return; }   /* the Trust's people are off: round again, for the night crew */
      if (B.t > 9) doorTo = 0; if (B.late && c) return; if (c ? c.t < 20 : m >= 560 && m < 600 /* 16:20: with a few minutes to spare for whoever is on a crossing */) { B.left = D.aboard(); to('board'); openDoor(1); } return; }
    if (st === 'board') { B.left = D.aboard(); if (B.left <= 0 && B.t > 1.5 || B.t > 12) { doorTo = 0; if (door < .1) { to('ask'); pax(.17); } } return; }
    if (st === 'ask') { if (c && c.t > 45) return; if (D.roadFree(B)) to('west'); return; }
    if (st === 'west') { if (B.s > gate - .25 && B.s < gate + .6 && !D.clear()) { B.v = 0; return; } if (drive(dt, outStop)) to('stopS'); return; }
    if (st === 'stopS' && turn && !c) { if (!rid.length && B.t - (B.boarded || 0) > 1 || B.t > 24) { doorTo = 0; if (door < .1) { turn = false; for (const q of rid.splice(0)) D.drop(q); B.rode = 0; B.boarded = 0; B.back = true; to('gone'); } } return; }
    if (st === 'stopS') { if (!c) return; { const L = D.crew(); if (B.q.some(q => !L.includes(q))) B.q = B.q.filter(q => L.includes(q)); } order(); if ((B.boardT -= dt) <= 0 && B.q.length) { const q = [0, 1].map(k => B.q.find(c => c.busArm === k)).find(c => c && Math.hypot(c.o.position.x - DOOR_S[0], c.o.position.z - DOOR_S[1]) < .8);   /* the first of either line, whoever is at the door */ if (q) { B.q.splice(B.q.indexOf(q), 1); q.gone = true; q.leaving = false; q.bus = false; q.o.visible = false; q.path = null; B.boardT = .34; B.boarded = B.t; B.rode = (B.rode || 0) + 1; pax(Math.min(1, .17 + B.rode / 22)); D.sfxAt('tap', ...DOOR_S, .3); } }
      const some = B.q.length || B.coming(), more = D.crew().some(q => !q.gone && !q.leaving && q.st.posted !== false && !D.nightOn()), idle = B.t - (B.boarded || 0), over = D.crew().some(q => q.bus && !q.gone && q.o.position.z > 11 && Math.abs(q.o.position.x) < 12);   /* the driver sees somebody coming over the road: he waits for them */
      if (!some && !more && B.t > 2 /* he waits for whoever is still at it, too: a loader who had put the last valves away and took his hand truck back to its place was free 40 s after the whistle, and the bus had gone at 39, after seven quiet seconds (0.77) */ || c.t > 52 && idle > 2 && !B.q.length && !over || c.t > 58 && !over || c.t > B.LATEST || D.nightOn() && !some) { for (const q of B.q.splice(0)) { q.bus = false; D.walkHome(q); } doorTo = 0; if (door < .1) { B.rode = 0; B.boarded = 0; to('gone'); } } return; }
    if (st === 'gone' && drive(dt, OUT.len)) to('away'); };
  B.paxOf = () => B.full; B.doorS = DOOR_S; B.doorN = DOOR_N; B.build = build;
  return B;
}
