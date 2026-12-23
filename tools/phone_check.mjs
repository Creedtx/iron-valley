// Checks the offline phone copy (dist/phone) as Termux serves it: phone viewport, every outside request blocked.
// node tools/phone_check.mjs <url> <outDir> [save]: with a saved game (a localStorage dump) it opens that one
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, out, save] = process.argv.slice(2); fs.mkdirSync(out, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:600000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:390, height:844, deviceScaleFactor:2, isMobile:true, hasTouch:true });
await p.setRequestInterception(true); const outside = [];
p.on('request', r => { if (!/^(http:\/\/localhost|data:|blob:)/.test(r.url())) { outside.push(r.url()); return r.abort(); } r.continue(); });
p.on('response', r => { if (r.status() >= 400) console.log('HTTP', r.status(), r.url()); });
const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
await p.evaluateOnNewDocument(s => { try { localStorage.clear(); for (const [k, v] of Object.entries(s ? JSON.parse(s) : {})) localStorage.setItem(k, v); } catch(e){} }, save ? fs.readFileSync(save, 'utf8') : '');
await p.goto(url, { waitUntil:'domcontentloaded' });
const ok = await p.waitForFunction('document.querySelector("canvas") && window.__iv && window.__iv.frames > 10', { timeout:300000 }).then(() => true).catch(() => false);
await new Promise(r => setTimeout(r, 4000)); await p.screenshot({ path:path.join(out, 'phone_boot.png') });
const fonts = await p.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family).join(', '));
const at = await p.evaluate(() => { const v = window.__iv, S = v.S; return { level:S.level, cash:Math.round(S.cash), tarns:S.l14 && S.l14.tarns, plant2:!!(v.L13 && v.L13.built), level14:!!(v.L14 && v.L14.built), level15:!!(v.L15 && v.L15.built) }; }).catch(e => String(e));
console.log(JSON.stringify({ booted:ok, at, outsideRequests:outside, fontsLoaded:fonts, errors:errs.slice(0, 5) }, null, 1)); await b.close();
