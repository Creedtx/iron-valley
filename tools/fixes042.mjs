// build 0.40b, from the watchdog's Level 4-5 run: Ada Finch and Vera walk back across Ada's plot to her shop at the
// whistle and are out again in the morning; Priya goes home at the whistle (she no longer comes down to the desk at
// night); and a tools chest or trolley bought where somebody stands has him step out of its way.
//   node tools/fixes042.mjs <url> <outDir>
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
const ev = (f, a) => p.evaluate(f, a);
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
const shotAt = async (name, at, eye) => { const url = await ev(([at, eye]) => { const v = window.__iv, T = v.THREE; const cam = new T.PerspectiveCamera(36, 900 / 1100, .05, 300); cam.position.set(at[0] + eye[0], eye[1], at[1] + eye[2]); cam.lookAt(at[0], eye[3] || 0, at[1]); v.renderer.render(v.scene, cam); return v.renderer.domElement.toDataURL('image/png'); }, [at, eye]);
  fs.writeFileSync(path.join(out, name + '.png'), Buffer.from(url.split(',')[1], 'base64')); };
await ev(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 300000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true; v.evNext = 1e9;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(2); v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false); v.hire('operator'); v.hire('loader'); v.closeOffice();
  S.plots.north = { st:3 }; v.buyField(false); S.levelUp = true; await v.startLevel(3); v.closeOffice(); v.startPressBuild(false); v.finishPress(false); v.hire('operator'); v.hire('mechanic'); v.closeOffice();
  S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift(false); S.levelUp = true; await v.startLevel(4); v.closeOffice(); v.startSaw2Build(false); v.finishSaw2(false); v.hire('operator'); v.hire('loader'); v.closeOffice(); S.plots.road = { st:3 }; v.finishPlot('road', false);
  for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(5); while (v.cardOpen) v.nextCard(); v.closeOffice();
  while (v.cardOpen) v.nextCard(); v.closeOffice(); S.l5.wing = 2; v.finishWing(false); v.placeFolk(); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.hold = true; S.evNext = 1e9; });
check(await ev(() => { const v = window.__iv; return v.S.level === 5 && v.S.plots.shop.st === 0 && !!v.folk.get('ada') && !!v.folk.get('vera') && !!v.folk.get('priya'); }), 'Level 5 with Ada\'s plot not yet sold: Ada, Vera and Priya are about');
// the owner sits at his desk through the whistle: Priya used to come down to him at night
const night = await ev(() => { const v = window.__iv, S = v.S, o = v.owner.o.position, desk = () => { o.set(v.P.deskRing[0] + .4, 0, v.P.deskRing[1] + .8); v.owner.stepTo = null; v.owner.autoPath = null; };
  const vis = id => { const c = v.folk.get(id); return !!c && c.o.visible; }; desk(); v.step(.05); const day = { ada:vis('ada'), vera:vis('vera'), priya:vis('priya') };
  S.time = v.dayNo() * v.DAY_S + v.DAY_S - 4; let i = 0; for (; i < 6000; i++) { if (v.cardOpen) v.nextCard(); desk(); v.step(.05); if (S.day.closing && S.day.closing.shut) break; }
  const shut = { ada:vis('ada'), vera:vis('vera'), priya:vis('priya'), steps:i, shut:!!(S.day.closing && S.day.closing.shut) };
  let seen = []; for (let k = 0; k < 400; k++) { if (v.cardOpen) v.nextCard(); desk(); v.step(.05); if (!S.day.closing) break; for (const id of ['ada', 'vera', 'priya']) if (vis(id) && !seen.includes(id)) seen.push(id); }
  return { day, shut, seenAtNight:seen }; });
check(night.day.ada && night.day.vera && night.day.priya, `by day: Ada and Vera on the plot, Priya down at the owner's desk (${JSON.stringify(night.day)})`);
check(night.shut.shut && !night.shut.ada && !night.shut.vera && !night.shut.priya && !night.seenAtNight.length, `the gates shut with nobody of theirs in sight: Ada and Vera home in the shop, Priya gone home (${JSON.stringify(night)})`);
// the morning: out again to their spots once the gates are open
const morn = await ev(() => { const v = window.__iv, S = v.S; let i = 0; for (; i < 20000 && S.day.closing; i++) { if (v.cardOpen) v.nextCard(); v.step(.1); } while (v.cardOpen) v.nextCard(); v.closeOffice();
  for (let k = 0; k < 400; k++) { if (v.cardOpen) v.nextCard(); v.step(.05); }
  const at = id => { const c = v.folk.get(id); return c && { vis:c.o.visible, d:+Math.hypot(c.o.position.x - c.home[0], c.o.position.z - c.home[1]).toFixed(2), st:c.nb && c.nb.st }; };
  return { morning:!S.day.closing, ada:at('ada'), vera:at('vera') }; });
check(morn.morning && morn.ada.vis && morn.vera.vis && morn.ada.d < .1 && morn.vera.d < .1, `in the morning they walk back out to their spots (${JSON.stringify(morn)})`);
// the plot changes hands without the office (the watchdog's bot sets it): they are gone, never left standing in dock 2's yard
const sold = await ev(() => { const v = window.__iv, S = v.S; S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.closeOffice(); for (let k = 0; k < 10; k++) v.step(.05); return { ada:!!v.folk.get('ada'), vera:!!v.folk.get('vera') }; });
check(!sold.ada && !sold.vera, `once the plot is sold Ada and Vera are gone (${JSON.stringify(sold)})`);
// a tools trolley bought where a worker stands: he steps out of its way
const tro = await ev(() => { const v = window.__iv, S = v.S; S.up.tools = 2; S.cash += 1e5; const c = [...v.staffObj.values()][0], cx = v.P.bench[0] - 1.4, cz = v.P.bench[1] + 1.9; c.o.position.set(cx, 0, cz); c.path = null;
  v.buyUpgrade('tools'); v.closeOffice(); const b = v.COL.get('upgTools3'), q = c.o.position; const inside = !!b && q.x > b[0] - .27 && q.x < b[2] + .27 && q.z > b[1] - .27 && q.z < b[3] + .27; return { tools:S.up.tools, box:b, at:[+q.x.toFixed(2), +q.z.toFixed(2)], inside }; });
check(tro.tools === 3 && !!tro.box && !tro.inside, `a tools trolley bought where a worker stands: he steps out of its way (${JSON.stringify(tro)})`);
check(errs.length === 0, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
console.log(fail.length ? `\n${fail.length} FAILED` : '\nALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
