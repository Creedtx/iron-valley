// prints the P spots and collision boxes near given points:  node tools/col_near.mjs <url> x,z x,z ...
import puppeteer from 'puppeteer-core'; import fs from 'node:fs'; import path from 'node:path';
const [url, ...pts] = process.argv.slice(2);
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:600000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
const out = await p.evaluate(async pts => { const v = window.__iv; while (v.cardOpen) v.nextCard(); await v.previewL2Layout(); v.S.lv2.mill = 2; v.finishMill(false);
  const res = []; for (const s of pts) { const [x, z] = s.split(',').map(Number); res.push(`@ ${x},${z}`);
    for (const [k, q] of Object.entries(v.P)) if (Array.isArray(q) && typeof q[0] === 'number' && Math.hypot(q[0] - x, q[1] - z) < 1.6) res.push(`  P.${k} [${q.map(n => n.toFixed(2))}]`);
    for (const [k, q] of v.COL) if (x > q[0] - 1.2 && x < q[2] + 1.2 && z > q[1] - 1.2 && z < q[3] + 1.2) res.push(`  COL ${k} [${q.map(n => n.toFixed(2))}]`);
    v.scene.traverse(o => { if (o.name && !o.isMesh && o.parent && o.parent.parent === v.scene) { const w = new v.THREE.Vector3(); o.getWorldPosition(w); if (Math.hypot(w.x - x, w.z - z) < 1.2) res.push(`  obj ${o.name} [${w.x.toFixed(2)},${w.z.toFixed(2)}]`); } }); }
  return res; }, pts);
console.log(out.join('\n')); await b.close();
