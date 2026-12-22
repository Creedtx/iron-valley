// Two builds of the game played side by side with the same dice: every person, vehicle and item must be in the same place in
// both, step for step. Run it after a change that is meant to leave the levels already built exactly as they were.
//   node tools/same_play.mjs <old url> <new url> <save.json> [weekday 0-4] [minute] [steps of 1/20 s] [--ignore=a,b]
// The save is a localStorage dump (tools/sim.mjs, level_base dump). Prints the first difference, or SAME.
import puppeteer from 'puppeteer-core'; import fs from 'node:fs'; import path from 'node:path';
const args = process.argv.slice(2).filter(a => !a.startsWith('--')), ign = (process.argv.find(a => a.startsWith('--ignore=')) || '').slice(9).split(',').filter(Boolean);
const [A, B, save, wd = '1', min = '60', steps = '3000'] = args;
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:1200000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const open = async url => { const ctx = await b.createBrowserContext(), p = await ctx.newPage(); await p.setViewport({ width:320, height:400, deviceScaleFactor:1 }); await p.setRequestInterception(true);
  p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
    if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
    if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.evaluateOnNewDocument(s => { localStorage.clear(); for (const [k, q] of Object.entries(JSON.parse(s))) localStorage.setItem(k, q); Storage.prototype.setItem = function(){};
    // the dice: seeded, and thrown afresh at every step, so one more or one less throw in a step cannot shift the next
    let st = 12345; window.__seed = n => { st = (n * 2654435761 + 1013904223) >>> 0; }; Math.random = () => { st = (st + 0x6D2B79F5) >>> 0; let t = st; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    window.requestAnimationFrame = () => 0;   // no frame ever runs by itself
    let iv; Object.defineProperty(window, '__iv', { configurable:true, get:() => iv, set:v => { iv = v; let now = 0, id = 1e6; const q = []; const real = window.setTimeout; window.__real = real; window.setTimeout = (f, ms = 0) => { q.push([now + ms, ++id, f]); return id; }; const cl = window.clearTimeout; window.clearTimeout = i => { const k = q.findIndex(e => e[1] === i); if (k >= 0) q.splice(k, 1); else cl(i); };
      window.__tick = ms => { now += ms; for (;;) { const due = q.filter(e => e[0] <= now).sort((a, b) => a[0] - b[0] || a[1] - b[1])[0]; if (!due) break; q.splice(q.indexOf(due), 1); due[2](); } }; } }); }, fs.readFileSync(save, 'utf8'));
  await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner', { timeout:300000, polling:250 }); return { p, errs }; };
const [pa, pb] = await Promise.all([open(A), open(B)]);
const setup = q => q.p.evaluate(([wd, min]) => { const v = window.__iv, S = v.S, d = v.dayNo(), c = v.calDay(d); __seed(1); while (v.cardOpen) v.nextCard(); S.cal.off = c + (wd - c % 5 + 5) % 5 - d; S.time = d * 600 + min; S.day.n = d; S.day.closing = null; window.__n = 0; }, [+wd, +min]);
await Promise.all([setup(pa), setup(pb)]);
const play = (q, n) => q.p.evaluate(([n, ign]) => { const v = window.__iv, S = v.S, r = x => Math.round(x * 100) / 100; const t0 = performance.now();
  for (let i = 0; i < n; i++) { __seed(100 + ++window.__n); while (v.cardOpen) v.nextCard(); if (S.call) { if (S.call.dock === 2) { v.acceptCall2(S.call); S.call = null; } else v.acceptCall(); v.closeOffice(); } if (S.order && S.order.ready && v.truck.state === 'docked') v.signOrder(v.owner); if (S.order2 && S.order2.ready && v.truckB.state === 'docked') v.signOrder2(v.owner); __tick(50); v.step(.05); }
  const out = {}; for (const c of [...v.staffObj.values(), ...v.folk.values(), v.owner]) { const p = c.o.position; out['who ' + (c.st && c.st.id > 0 ? c.st.id + ' ' + c.st.name : c.folk || c.name || 'owner')] = [c.state || '', r(p.x), r(p.z), c.stack.length, c.o.visible].join(' '); }
  const flat = (o, k) => { for (const [n, q] of Object.entries(o)) { const key = k + n; if (['seenAt', 'errors'].includes(n) || ign.includes(key) || ign.includes(n)) continue; if (q && typeof q === 'object') flat(q, key + '.'); else out[key] = typeof q === 'number' ? r(q) : q; } }; flat(S, '');
  return { out, ms:performance.now() - t0, at:v.dayMin() }; }, [n, ign]);
let done = 0, diff = null, ma = 0, mb = 0, at = 0; const N = +steps, chunk = 200;
while (done < N && !diff) { const [x, y] = await Promise.all([play(pa, chunk), play(pb, chunk)]); done += chunk; ma += x.ms; mb += y.ms; at = x.at;
  const d = []; for (const k of new Set([...Object.keys(x.out), ...Object.keys(y.out)])) if (x.out[k] !== y.out[k]) d.push(`${k}: ${x.out[k]} | ${y.out[k]}`); if (d.length) diff = d; }
const errs = [...pa.errs.map(e => 'old: ' + e), ...pb.errs.map(e => 'new: ' + e)];
console.log(`${path.basename(save)} day ${wd} from ${min}: ${diff ? `DIFFERENT after ${done} steps (${diff.length} things)\n  ` + diff.slice(0, 14).join('\n  ') : `SAME for ${done} steps, to minute ${Math.round(at)}`}   old ${(ma / done).toFixed(2)} ms a step, new ${(mb / done).toFixed(2)}${errs.length ? '\nERRORS ' + errs.slice(0, 4).join(' | ') : ''}`);
await b.close(); process.exit(diff || errs.length ? 1 : 0);
