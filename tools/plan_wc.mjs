// Build 0.56 plan for approval: where the works' toilets go (the user: "I can't see toilets in the map"). The real
// Level 2 yard from above with the proposed spots drawn on it and a legend under the map.
//   node tools/plan_wc.mjs <url> <out.png>
import puppeteer from 'puppeteer-core'; import fs from 'node:fs'; import path from 'node:path';
const [url, out] = process.argv.slice(2); fs.mkdirSync(path.dirname(out), { recursive:true });
const C = { build:'#e2a72c', route:'#ff7a3a', alt:'#5aa8ff' };
const PLAN = { title:'Toilets for the works (Level 1 on): for approval', view:[2.5, -4.2, -5.5], items:[
  [1, 'RECOMMENDED. Toilet lean-to on the workshop\'s west gable: brick, a sloping corrugated roof, two WCs with their own doors (GENTS and LADIES: the women on the crew need their own, as the Factories Act 1961 required), a cold-water basin, a vent pipe and a WC plate. From Level 1, in the HD look.', 'build', [-13.0, -8.7, -12.0, -6.0]],
  [2, 'The way in: from the yard down the side of the workshop, past the water butt; 0.9 m clear past the doors, so the Level 8 back gate path stays open.', 'route', [-13.9, -8.7, -13.0, -2.6]],
  [3, 'ALTERNATIVE. A free-standing brick block behind the generator (2.6 x 2.0 m, doors facing the yard), reached by the gap between the workshop and the generator; next to the fuel tank and the engine\'s noise.', 'alt', [3.0, -10.8, 5.6, -8.8]] ],
  notes:['The crew use it at lunch and before they knock off, so the work goes at the same pace.', 'Nothing else in the yard moves.'] };
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:900000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:1500, height:1500, deviceScaleFactor:1 }); await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/'; if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) }); if (u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 20', { timeout:300000 });
await p.evaluate(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 1e6; v.evNext = 1e9; v.setWx('clear');
  v.applyRestore('yard', false); S.levelUp = true; await v.startLevel(2); v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false);
  while (v.cardOpen) v.nextCard(); v.owner.o.visible = false; for (const c of v.staffObj.values()) c.o.visible = false; });
await p.evaluate(() => { for (const id of ['hud', 'ticket', 'ticket2', 'callc', 'callEdge', 'card', 'prompt', 'officeBtn', 'toasts', 'joy', 'vignette', 'labels', 'dock', 'fps', 'guideEdge']) { const e = document.getElementById(id); if (e) e.style.display = 'none'; } });
await p.evaluate(([z, x, zz]) => { const v = window.__iv; v.camZoom = z; v.camLock = [x, zz]; }, PLAN.view);
await new Promise(r => setTimeout(r, 3000));
await p.evaluate(([P, C]) => { const v = window.__iv, c = document.createElement('canvas'); c.width = innerWidth; c.height = innerHeight; c.style.cssText = 'position:fixed;inset:0;pointer-events:none;z-index:99'; document.body.appendChild(c);
  const x = c.getContext('2d'), V = new v.Box3().min.constructor, pr = (a, bz) => { const q = new V(a, 0, bz).project(v.cam); return [(q.x + 1) / 2 * innerWidth, (1 - q.y) / 2 * innerHeight]; };
  const legH = 330, mapH = innerHeight - legH;
  for (const [n, , kind, r] of P.items) { const col = C[kind], q = [pr(r[0], r[1]), pr(r[2], r[1]), pr(r[2], r[3]), pr(r[0], r[3])];
    x.beginPath(); x.moveTo(...q[0]); for (const t of q.slice(1)) x.lineTo(...t); x.closePath(); x.fillStyle = col + '66'; x.fill(); x.lineWidth = 4; x.strokeStyle = col; x.setLineDash(kind === 'route' ? [10, 6] : []); x.stroke(); x.setLineDash([]);
    const cx = (q[0][0] + q[2][0]) / 2, cy = (q[0][1] + q[2][1]) / 2; x.beginPath(); x.arc(cx, cy, 17, 0, 7); x.fillStyle = '#1f2512'; x.fill(); x.lineWidth = 3; x.strokeStyle = col; x.stroke();
    x.fillStyle = '#ece2c6'; x.font = 'bold 17px Georgia'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(String(n), cx, cy + 1); }
  // landmarks
  x.font = 'bold 15px Georgia'; x.textAlign = 'center'; x.textBaseline = 'middle';
  for (const [t, a, bz] of [['WORKSHOP', -5, -7.5], ['GENERATOR', 5.3, -6.4], ['CRATE MACHINE', -.4, 2.9], ['PIPE MILL', 6.4, 1.3], ['WAREHOUSE', 18.7, -7.7], ['WEST FENCE', -14.6, -7]]) { const q = pr(a, bz); const w = x.measureText(t).width + 14; x.fillStyle = 'rgba(20,24,12,.78)'; x.fillRect(q[0] - w / 2, q[1] - 12, w, 24); x.fillStyle = '#f3e6c4'; x.fillText(t, q[0], q[1]); }
  x.textAlign = 'left'; x.textBaseline = 'alphabetic';
  x.fillStyle = 'rgba(31,37,18,.94)'; x.fillRect(16, 16, 700, 46); x.strokeStyle = '#e2b54a'; x.lineWidth = 2; x.strokeRect(16, 16, 700, 46); x.fillStyle = '#ece2c6'; x.font = 'bold 22px Georgia'; x.fillText(P.title, 30, 47);
  // legend under the map
  x.fillStyle = '#1f2512'; x.fillRect(0, mapH, innerWidth, legH); x.fillStyle = '#e2b54a'; x.fillRect(0, mapH, innerWidth, 3);
  const wrap = (t, mx) => { const w = t.split(' '), lines = []; let l = ''; for (const s of w) { if (x.measureText(l + s).width > mx) { lines.push(l.trim()); l = ''; } l += s + ' '; } lines.push(l.trim()); return lines; };
  let y = mapH + 34; x.font = '16px Georgia';
  for (const [n, t, kind] of P.items) { x.beginPath(); x.arc(34, y - 6, 13, 0, 7); x.fillStyle = C[kind]; x.fill(); x.fillStyle = '#1f2512'; x.font = 'bold 14px Georgia'; x.textAlign = 'center'; x.fillText(String(n), 34, y - 1); x.textAlign = 'left'; x.font = '16px Georgia'; x.fillStyle = '#ece2c6';
    for (const l of wrap(t, innerWidth - 90)) { x.fillText(l, 60, y); y += 22; } y += 10; }
  x.fillStyle = '#cfc39f'; x.font = 'italic 16px Georgia'; for (const t of P.notes) { x.fillText(t, 60, y); y += 22; } }, [PLAN, C]);
await new Promise(r => setTimeout(r, 300)); await p.screenshot({ path:out });
await b.close(); console.log('plan', out);
