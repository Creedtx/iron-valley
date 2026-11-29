// Renders the bible's figures from reports/balance.json to docs/figures/*.png (SVG drawn here,
// rasterised with the pre-installed Playwright Chromium). Usage: node tools/charts.mjs
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const rows = JSON.parse(readFileSync(join(root, 'reports', 'balance.json'), 'utf8'));
const outDir = join(root, 'docs', 'figures');
mkdirSync(outDir, { recursive: true });

// Validated categorical slots (light surface); orange/aqua are below 3:1 so every line is direct-labelled
// and the bible prints the numbers as a table next to the figure.
const C = { s1: '#257de0', s2: '#f47230', s3: '#00b894', text: '#1f2328', text2: '#5b636b', grid: '#e6e8eb', band: '#eef6f0' };
const W = 800, H = 400, M = { l: 64, r: 96, t: 40, b: 48 };
const iw = W - M.l - M.r, ih = H - M.t - M.b;
const font = `font-family="Arial, Helvetica, sans-serif"`;

function frame(title, body) {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
<rect width="${W}" height="${H}" fill="#ffffff"/>
<text x="${M.l}" y="24" ${font} font-size="15" font-weight="700" fill="${C.text}">${title}</text>
${body}</svg>`;
}

// Figure 1: net profit per active minute, log scale, one series.
function netChart() {
  const vals = rows.map((r) => r.net);
  const lo = 10, hi = 100000;
  const y = (v) => M.t + ih - (Math.log10(v) - Math.log10(lo)) / (Math.log10(hi) - Math.log10(lo)) * ih;
  const bw = iw / rows.length;
  let g = '';
  for (const t of [10, 100, 1000, 10000, 100000]) {
    g += `<line x1="${M.l}" x2="${M.l + iw}" y1="${y(t)}" y2="${y(t)}" stroke="${C.grid}" stroke-width="1"/>`;
    g += `<text x="${M.l - 8}" y="${y(t) + 4}" ${font} font-size="11" fill="${C.text2}" text-anchor="end">${t.toLocaleString('en-US')}</text>`;
  }
  rows.forEach((r, i) => {
    const x = M.l + i * bw + 5, w = bw - 10, top = y(r.net), base = y(lo);
    g += `<path d="M${x},${base} V${top + 4} a4,4 0 0 1 4,-4 h${w - 8} a4,4 0 0 1 4,4 V${base} Z" fill="${C.s1}"/>`;
    g += `<text x="${x + w / 2}" y="${base + 16}" ${font} font-size="11" fill="${C.text2}" text-anchor="middle">L${r.level}</text>`;
    if ([1, 4, 8, 12, 16].includes(r.level)) g += `<text x="${x + w / 2}" y="${top - 6}" ${font} font-size="11" fill="${C.text}" text-anchor="middle">${Math.round(r.net).toLocaleString('en-US')}</text>`;
  });
  g += `<text x="${M.l}" y="${H - 8}" ${font} font-size="11" fill="${C.text2}">Coins per active minute, reference build (log scale). Each level earns roughly 1.2x to 2x the one before.</text>`;
  return frame('Net profit per active minute by level', g);
}

// Figure 2: minutes to complete each level for three player profiles against the design window.
function timeChart() {
  const lo = 10, hi = 45;
  const y = (v) => M.t + ih - (v - lo) / (hi - lo) * ih;
  const x = (i) => M.l + (i + 0.5) * (iw / rows.length);
  let g = '';
  // design window band
  let band = '';
  rows.forEach((r, i) => { band += `${i ? 'L' : 'M'}${x(i)},${y(r.window[1])} `; });
  for (let i = rows.length - 1; i >= 0; i--) band += `L${x(i)},${y(rows[i].window[0])} `;
  g += `<path d="${band}Z" fill="${C.band}"/>`;
  for (let t = 10; t <= 45; t += 5) {
    g += `<line x1="${M.l}" x2="${M.l + iw}" y1="${y(t)}" y2="${y(t)}" stroke="${C.grid}" stroke-width="1"/>`;
    g += `<text x="${M.l - 8}" y="${y(t) + 4}" ${font} font-size="11" fill="${C.text2}" text-anchor="end">${t}</text>`;
  }
  rows.forEach((r, i) => { g += `<text x="${x(i)}" y="${M.t + ih + 16}" ${font} font-size="11" fill="${C.text2}" text-anchor="middle">L${r.level}</text>`; });
  const series = [['casual', 'Casual', C.s2], ['reference', 'Reference', C.s1], ['optimiser', 'Optimiser', C.s3]];
  for (const [k, label, col] of series) {
    const pts = rows.map((r, i) => `${x(i)},${y(r.times[k])}`).join(' ');
    g += `<polyline points="${pts}" fill="none" stroke="${col}" stroke-width="2" stroke-linejoin="round"/>`;
    rows.forEach((r, i) => { g += `<circle cx="${x(i)}" cy="${y(r.times[k])}" r="4" fill="${col}" stroke="#fff" stroke-width="2"/>`; });
    const last = rows[rows.length - 1];
    g += `<text x="${x(rows.length - 1) + 10}" y="${y(last.times[k]) + 4}" ${font} font-size="12" fill="${C.text}">${label} ${last.times[k].toFixed(0)}</text>`;
  }
  // legend
  let lx = M.l + 280;
  for (const [, label, col] of series) {
    g += `<rect x="${lx}" y="14" width="12" height="12" rx="2" fill="${col}"/><text x="${lx + 18}" y="24" ${font} font-size="12" fill="${C.text}">${label}</text>`;
    lx += 100;
  }
  g += `<rect x="${lx}" y="14" width="12" height="12" rx="2" fill="${C.band}" stroke="#cfe3d5"/><text x="${lx + 18}" y="24" ${font} font-size="12" fill="${C.text}">Design window</text>`;
  g += `<text x="${M.l}" y="${H - 8}" ${font} font-size="11" fill="${C.text2}">Active minutes to finish each level (balance model). Reference must sit inside the green window.</text>`;
  return frame('Minutes per level by player profile', g);
}

const figs = { 'net_per_minute.png': netChart(), 'level_minutes.png': timeChart() };
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
for (const [name, svg] of Object.entries(figs)) {
  writeFileSync(join(outDir, name.replace('.png', '.svg')), svg);
  await page.setContent(`<html><body style="margin:0">${svg}</body></html>`);
  await page.screenshot({ path: join(outDir, name), clip: { x: 0, y: 0, width: W, height: H } });
}
await browser.close();
console.log('figures written to docs/figures/');
