// Builds docs/Woodland_Empire_Game_Design_Bible_v2.0.docx from data/*.json and reports/balance.json.
// Run tools/simulate.mjs and tools/charts.mjs first (npm run bible does all three).
import { writeFileSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Doc, docx, COLORS, PAGE, runs } from './bible/lib.mjs';
import { frontMatter, contents, partA } from './bible/part_a.mjs';
import { partB, partB2 } from './bible/part_b.mjs';
import { partC } from './bible/part_c.mjs';
import { partD, partE, partF, appendices } from './bible/part_d.mjs';
import { loadData } from '../src/sim/load.mjs';

const {
  Document, Packer, Paragraph, TextRun, AlignmentType, Header, Footer, PageNumber, LevelFormat,
  BorderStyle, ShadingType,
} = docx;

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const d = loadData(join(root, 'data'));
const bal = JSON.parse(readFileSync(join(root, 'reports', 'balance.json'), 'utf8'));
const assets = (() => { try { return JSON.parse(readFileSync(join(root, 'reports', 'assets.json'), 'utf8')); } catch { return null; } })();
const figDir = join(root, 'docs', 'figures');
const meta = { version: '2.3', status: 'Baseline for production - realistic models with a quality gate', date: new Date().toISOString().slice(0, 10) };
const out = join(root, 'docs', `Woodland_Empire_Game_Design_Bible_v${meta.version}.docx`);

function content(doc) {
  frontMatter(doc, d, bal, meta);
  if (doc.tocPlan) contents(doc);
  partA(doc, d, bal);
  partB(doc, d);
  partB2(doc, d);
  partC(doc, d, bal, figDir);
  partD(doc, d, figDir, assets);
  partE(doc, d);
  partF(doc, d);
  appendices(doc, d);
  closing(doc);
}

function closing(doc) {
  doc.pageBreak();
  doc.push(new Paragraph({ spacing: { before: 2400, after: 240 }, alignment: AlignmentType.CENTER, children: [new TextRun({ text: 'Closing Vision', font: 'Arial', size: 40, bold: true, color: COLORS.green })] }));
  doc.p('**Woodland Empire should make the player proud of what they built.**', { align: AlignmentType.CENTER, run: { size: 26 } });
  doc.p('The first scene is an overgrown plot, twelve seedlings and a borrowed saw. The last is a valley known across the country: tree farms that are replanted every season, villages that trade as partners, trucks on every road, a factory full of people who are good at their jobs, and furniture with the family name on it in homes in every city. The journey from one tree to a national furniture empire is the game\'s central reward - and every number in this document exists to make that journey feel earned, never padded.', { align: AlignmentType.CENTER });
  doc.p(`Version ${meta.version} - ${meta.status}.`, { align: AlignmentType.CENTER, run: { color: COLORS.ink2, size: 18 } });
}

function cover() {
  const P = (text, o = {}) => new Paragraph({ alignment: AlignmentType.LEFT, spacing: { after: o.after ?? 120, before: o.before ?? 0, line: 240, lineRule: 'auto' }, children: [new TextRun({ text, font: 'Arial', ...o.run })] });
  return [
    new Paragraph({ spacing: { before: 1400 }, children: [] }),
    P('YOUTUBE PLAYABLES  ·  GAME DESIGN BIBLE', { run: { size: 22, bold: true, color: COLORS.honey, characterSpacing: 40 } }),
    P('WOODLAND', { run: { size: 96, bold: true, color: COLORS.green }, after: 0 }),
    P('EMPIRE', { run: { size: 96, bold: true, color: COLORS.leaf }, after: 120 }),
    new Paragraph({ spacing: { after: 360 }, border: { bottom: { style: BorderStyle.SINGLE, size: 24, color: COLORS.honey, space: 10 } }, children: [new TextRun({ text: 'From Forest to Furniture', font: 'Arial', size: 36, italics: true, color: COLORS.walnut })] }),
    P(`Version ${meta.version}  ·  Enterprise Edition`, { run: { size: 28, bold: true, color: COLORS.ink } }),
    P('16 levels  ·  data-driven economy  ·  balance-proven pacing  ·  production plan', { run: { size: 22, color: COLORS.ink2 }, after: 1400 }),
    new Paragraph({ shading: { fill: 'EEF6EC', type: ShadingType.CLEAR, color: 'auto' }, border: { left: { style: BorderStyle.SINGLE, size: 36, color: COLORS.leaf, space: 8 } }, spacing: { after: 60 }, children: runs('A colourful, hands-on forestry, trading, logistics and furniture-factory simulation. Plant a forest, trade with the villages of Sabz Vadi, build a sawmill and a factory, and grow a national furniture brand.', { size: 22 }) }),
    new Paragraph({ spacing: { before: 600 }, children: [new TextRun({ text: `${meta.status}  ·  ${meta.date}`, font: 'Arial', size: 18, color: COLORS.ink2 })] }),
    new Paragraph({ children: [new TextRun({ text: 'Supersedes v1.0. Every number table is generated from woodland-empire/data.', font: 'Arial', size: 18, color: COLORS.ink2 })] }),
  ];
}

function build(tocPlan) {
  const doc = new Doc();
  doc.tocPlan = tocPlan;
  content(doc);
  return doc;
}

// Pass 1 collects headings for the contents list; pass 2 renders with it.
const pass1 = build(null);
const doc = build(pass1.toc);

const H = (level, size, color, before, after) => ({
  run: { font: 'Arial', size, bold: true, color },
  paragraph: { spacing: { before, after }, keepNext: true, keepLines: true, outlineLevel: level },
});

const document = new Document({
  creator: 'Woodland Empire design team',
  title: `Woodland Empire - Game Design Bible v${meta.version}`,
  description: 'Enterprise game design bible for Woodland Empire (YouTube Playables)',
  styles: {
    default: {
      document: { run: { font: 'Arial', size: 21, color: COLORS.ink }, paragraph: { spacing: { line: 276, lineRule: 'auto' } } },
      heading1: H(0, 34, COLORS.green, 360, 160),
      heading2: H(1, 26, COLORS.forest, 240, 100),
      heading3: H(2, 22, COLORS.walnut, 180, 80),
    },
  },
  numbering: {
    config: [
      { reference: 'bullets', levels: [
        { level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 240 } } } },
        { level: 1, format: LevelFormat.BULLET, text: '–', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 240 } } } },
      ] },
      { reference: 'numbers', levels: [
        { level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 300 } } } },
      ] },
    ],
  },
  sections: [
    {
      properties: { page: { size: { width: PAGE.width, height: PAGE.height }, margin: { top: PAGE.marginY, bottom: PAGE.marginY, left: PAGE.marginX, right: PAGE.marginX } } },
      children: cover(),
    },
    {
      properties: { page: { size: { width: PAGE.width, height: PAGE.height }, margin: { top: PAGE.marginY + 200, bottom: PAGE.marginY, left: PAGE.marginX, right: PAGE.marginX }, pageNumbers: { start: 2 } } },
      headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: COLORS.line, space: 4 } }, children: [new TextRun({ text: 'WOODLAND EMPIRE', font: 'Arial', size: 16, bold: true, color: COLORS.green }), new TextRun({ text: `   Game Design Bible v${meta.version}`, font: 'Arial', size: 16, color: COLORS.ink2 })] })] }) },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: 'Internal design document  ·  Page ', font: 'Arial', size: 16, color: COLORS.ink2 }), new TextRun({ children: [PageNumber.CURRENT], font: 'Arial', size: 16, color: COLORS.ink2 }), new TextRun({ text: ' of ', font: 'Arial', size: 16, color: COLORS.ink2 }), new TextRun({ children: [PageNumber.TOTAL_PAGES], font: 'Arial', size: 16, color: COLORS.ink2 })] })] }) },
      children: doc.body,
    },
  ],
});

writeFileSync(out, await Packer.toBuffer(document));
console.log(`wrote ${out} (${doc.ch} chapters, ${doc.tab} numbered tables, ${doc.fig} figures)`);
