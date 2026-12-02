// Fresh-game probe: who stands in the yard (crew, visitors, contractors) from the first morning and into Level 2.
//   node watchdog/fresh_probe.mjs <url>
import { createRequire } from 'node:module';   // the libraries live in tools/ (cd tools && npm install)
const requireTools = createRequire(new URL('../tools/package.json', import.meta.url)), pc = requireTools('puppeteer-core'), puppeteer = pc.default || pc;
import fs from 'node:fs'; import path from 'node:path';
const [url, mode] = process.argv.slice(2);
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:600000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, '../tools/node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
const snap = label => p.evaluate(label => { const v = window.__iv, S = v.S, f = n => +n.toFixed(1), out = [];
  for (const [k, c] of v.folkMap) if (c && c.o && c.o.visible && !c.gone) out.push(`folk:${k}@${f(c.o.position.x)},${f(c.o.position.z)}`);
  for (const k of Object.keys(v.M)) { const b = v.M[k]; if (b && b.st && b.st.role === 'contractor' && b.o && b.o.visible) out.push(`contractor:${k}(${b.state})@${f(b.o.position.x)},${f(b.o.position.z)}`); }
  for (const c of v.staffObj.values()) if (c.o.visible && !c.gone) out.push(`crew:${c.st.name}/${c.st.role}(${c.state})@${f(c.o.position.x)},${f(c.o.position.z)}`);
  return `${label} L${S.level} day ${v.dayNo()} ${Math.round(v.dayMin())}m tut ${S.tutDone} wh ${S.lv2 && S.lv2.wh} mill ${S.lv2 && S.lv2.mill}\n   ` + out.join('\n   '); }, label);
console.log(await snap('loaded'));
await p.evaluate(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); });
console.log(await snap('cards closed'));
await p.evaluate(() => { const v = window.__iv, S = v.S; S.tutDone = true; S.tut = 99; S.letter = true; v.hold = true; for (let i = 0; i < 600; i++) { if (v.cardOpen) v.nextCard(); v.step(.1); } v.hold = false; });
console.log(await snap('60 s into Level 1'));
await p.evaluate(async () => { const v = window.__iv, S = v.S; v.hold = true; S.levelUp = true; v.charterWhistle(); let n = 0; while (S.level < 2 && n++ < 20000) { if (v.cardOpen) v.nextCard(); v.step(.1); if (n % 200 === 0) await new Promise(r => setTimeout(r, 0)); } while (v.cardOpen) v.nextCard(); v.hold = false; });
console.log(await snap('Level 2, first morning'));
const OUT = process.argv[3]; if (OUT) { fs.mkdirSync(OUT, { recursive:true });
  for (const [name, at, eye] of [['l2_overview', [5, 0], [0, 38, 26]], ['l2_backfence', [12, -10], [0, 10, 12]], ['l2_whplot', [18.7, -4.3], [-4, 9, 9]]]) {
    const url = await p.evaluate(([at, eye]) => { const v = window.__iv, T = v.THREE, cam = new T.PerspectiveCamera(45, 390 / 844, .1, 300); cam.position.set(at[0] + eye[0], eye[1], at[1] + eye[2]); cam.lookAt(at[0], 0, at[1]); v.renderer.render(v.scene, cam); return v.renderer.domElement.toDataURL('image/png'); }, [at, eye]);
    fs.writeFileSync(path.join(OUT, name + '.png'), Buffer.from(url.split(',')[1], 'base64')); } }
await p.evaluate(() => { const v = window.__iv; v.hold = true; for (let i = 0; i < 600; i++) { if (v.cardOpen) v.nextCard(); v.step(.1); } v.hold = false; });
console.log(await snap('60 s into Level 2'));
// Level 2: the player pays for the pipe machine at its pad; follow the contractor until he has gone
await p.evaluate(() => { window.__iv.S.cash += 5000; window.__iv.startMillBuild(true); });
for (let k = 0; k < 8; k++) { await p.evaluate(() => { const v = window.__iv; v.hold = true; for (let i = 0; i < 250; i++) { if (v.cardOpen) v.nextCard(); v.step(.1); } v.hold = false; }); console.log(await snap(`mill bought +${(k + 1) * 25} s`)); }
await b.close();
