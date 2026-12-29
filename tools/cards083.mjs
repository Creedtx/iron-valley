// build 0.83: every card of the story at phone size (393 x 752): no words on words, no faint words, nothing wider than the card, no "undefined", and one look.
//   IV_SAVES=<folder with save_l1..l15.json> node tools/cards083.mjs <url> <outDir> <1|5|12|16> [kinds...]      with PICS=1 it leaves a picture of each card in <outDir>
import { openWorks } from './level_base.mjs';
const [url, out, lvs, ...only] = process.argv.slice(2), lv = +lvs, S = process.env.IV_SAVES;
const T = await openWorks(url, out, lv > 1 ? `${S}/save_l${lv - 1}.json` : 'new', { fast:true }), { ev, run, p, check } = T;
if (lv > 1) await T.startAt(lv); await run(3);
await p.setViewport({ width:393, height:752, deviceScaleFactor:1, isMobile:false });
{ const base = new URL('/tools/node_modules/@fontsource/', url).href, F = [['oswald','Oswald',[500,600,700]],['barlow','Barlow',[500,600,700]],['special-elite','Special Elite',[400]],['alfa-slab-one','Alfa Slab One',[400]],['roboto-slab','Roboto Slab',[500,600,700]],['roboto-mono','Roboto Mono',[500,700]]];
  await p.addStyleTag({ content:F.flatMap(([k, n, W]) => W.map(w => `@font-face{font-family:"${n}";font-weight:${w};src:url(${base}${k}/files/${k}-latin-${w}-normal.woff2) format("woff2")}`)).join('\n') + '\n.say{animation:none!important;opacity:1!important}#fps{display:none!important}' }); await p.evaluate(() => document.fonts.ready); }
const A = { 1:[{ kind:'letter' }, { kind:'person', id:'gus' }, { kind:'town' }, { kind:'advert', key:'__ad' }, { kind:'stray' }, { kind:'tommy' }, { kind:'cartip' }, { kind:'courier', level:2 }],
  5:[{ kind:'person', id:'vera' }, { kind:'login' }, { kind:'deal', id:'__plot' }, { kind:'visit', key:'__place' }, { kind:'rival', key:'__place' }, { kind:'gusnews' }, { kind:'farewell' }, { kind:'june' }, { kind:'eldon5' }, { kind:'licence', pass:true }, { kind:'skip', level:5, w0:200, w1:260 }, { kind:'wrongtimber' }],
  12:[{ kind:'letter2' }, { kind:'dolores' }, { kind:'late8' }, { kind:'doris' }, { kind:'quill' }, { kind:'rosa' }, { kind:'pelling' }, { kind:'night10' }, { kind:'ash12' }, { kind:'vale12' }, { kind:'choice12' }, { kind:'ship12' }, { kind:'telex12' }, { kind:'whit11' }, { kind:'steel11' }, { kind:'trustnell' }, { kind:'trustbus' }, { kind:'trustdeed' }, { kind:'inspect6', pass:true, res:{} }, { kind:'insp11', pass:true, rep:2, res:{} }, { kind:'siding', step:'applied' }],
  16:[{ kind:'login' }, ...['mayor13','sam13','county13','reece13','again13','pass13','cleared13','tender13','dun13','convoy13','flood13','krane13','cole14','teach14','robot14','plate14','order14','tarn14','ford14','swum14','aldous15','peg15','order15','name16','trustmatron','trustalder','trustbaby','trustedith','trusthouse','trustpicture'].map(kind => ({ kind }))] }[lv];
await ev(() => { const v = window.__iv; v.renderer.render = () => {}; while (v.cardOpen) v.nextCard(); v.closeOffice && v.closeOffice(); v.hold = true; });
let n = 0; const faults = [], looks = new Map();
for (const c of A.filter(c => !only.length || only.includes(c.kind))) {
  const open = await ev(c => { const v = window.__iv, f = o => Object.keys(o || {}); if (c.key === '__ad') c.key = f(v.ADS)[0] || 'sign'; if (c.key === '__place') c.key = f(v.PLACES)[0]; if (c.id === '__plot') c.id = f(v.PLOTS)[0];
    try { while (v.cardOpen) v.nextCard(); v.story(c); } catch (e) { return 'it breaks: ' + e.message.slice(0, 90); } return document.getElementById('story').hidden ? 'no card' : ''; }, c);
  await ev(async () => { await new Promise(r => setTimeout(r, 120)); await document.fonts.ready; await new Promise(r => setTimeout(r, 60)); });
  const r = open || await ev(() => { const B = document.getElementById('storyBody');
    // words on words: every pair of text boxes in the card that are not one in the other
    const bad = [], R = []; const w = document.createTreeWalker(B, NodeFilter.SHOW_TEXT); while (w.nextNode()) { const n = w.currentNode; if (!n.textContent.trim() || n.parentElement.closest('.calwall,svg')) continue; const g = document.createRange(); g.selectNodeContents(n); for (const q of g.getClientRects()) if (q.width > 2 && q.height > 2) R.push([n, q]); }
    for (let i = 0; i < R.length; i++) for (let j = i + 1; j < R.length; j++) if (R[i][0] !== R[j][0]) { const a = R[i][1], b = R[j][1], x = Math.min(a.right, b.right) - Math.max(a.left, b.left), y = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top); if (x > 2 && y > 3) bad.push(R[i][0].textContent.trim().slice(0, 22) + ' / ' + R[j][0].textContent.trim().slice(0, 22)); }
    const L = c => { const m = (c.match(/[\d.]+/g) || [0, 0, 0]).map(Number); if (m.length > 3 && m[3] < .5) return null; const f = m.slice(0, 3).map(x => (x /= 255) <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
    const low = new Set(); for (const [n] of R) { let e = n.parentElement, bg = null; const fg = L(getComputedStyle(e).color); for (let q = e; q && bg === null; q = q.parentElement) { const s = getComputedStyle(q); if (s.backgroundImage !== 'none') { const m = s.backgroundImage.match(/linear-gradient[^]*?(rgba?\([^)]*\))/); if (m && L(m[1]) !== null) { bg = L(m[1]); break; } } bg = L(s.backgroundColor); } if (bg === null || fg === null) continue; const k = (Math.max(fg, bg) + .05) / (Math.min(fg, bg) + .05); if (k < 4) low.add(`${k.toFixed(1)} ${n.textContent.trim().slice(0, 20)}`); }
    const f = getComputedStyle(B), paper = /letter|courier|licence|day/.test(B.className), box = B.getBoundingClientRect(), wide = [...B.querySelectorAll('*')].filter(e => !e.closest('.calwall,svg') && (q => q.width && (q.right > box.right + .5 || q.left < box.left - .5))(e.getBoundingClientRect())).map(e => e.tagName + '.' + e.className).slice(0, 2);
    const look = paper ? '' : `${f.fontFamily.split(',')[0]} ${f.borderTopColor} ${f.borderTopWidth}`, odd = (B.innerText.match(/undefined|NaN|null|\[object/) || [])[0];
    const small = [...B.querySelectorAll('button')].filter(b => b.offsetHeight < 34).map(b => b.innerText.slice(0, 20));
    return { bad:[...new Set(bad)].slice(0, 3), low:[...low].slice(0, 5), wide, odd, small, look }; });
  const name = c.kind + (c.id ? ' ' + c.id : ''); if (typeof r === 'string') { check(false, `${name}: ${r}`); continue; } n++; if (r.look) looks.set(r.look, name);
  for (const [k, t] of [['bad', 'words on words'], ['low', 'faint words'], ['wide', 'wider than the card'], ['small', 'a small button']]) if (r[k].length) faults.push(`${name}: ${t}: ${r[k].join(' | ')}`); if (r.odd) faults.push(`${name}: "${r.odd}"`);
  if (process.env.PICS) await p.screenshot({ path:`${out}/card_${lv}_${c.kind}.png` });
}
check(!faults.length, `Level ${lv}: ${n} cards can be read as they are${faults.length ? ': ' + faults.slice(0, 12).join(' ; ') : ''}`); check(looks.size === 1, `and they are one family: ${[...looks.keys()].join(' ; ')}`);
{ const F = await ev(() => { const v = window.__iv, P = Object.entries(v.PEOPLE).filter(([, p]) => !p.crest); return { n:P.length, bad:P.filter(([, p]) => !['skin', 'shirt'].every(k => /^#[0-9a-f]{6}$/i.test(p[k] || ''))).map(([k]) => k) }; });
  check(!F.bad.length, `${F.n} people have a face with its colours${F.bad.length ? ': not ' + F.bad.join(', ') : ''}`); }
await T.done();
