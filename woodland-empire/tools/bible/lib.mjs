// Small layout kit on top of docx-js for the design bible.
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const require = createRequire(import.meta.url);
const docx = require('docx');
const {
  Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType,
  HeadingLevel, BorderStyle, ImageRun, PageBreak, VerticalAlign,
} = docx;
export { docx };

export const COLORS = {
  green: '245B3A', leaf: '62B94B', forest: '246B45', honey: 'C88A45', walnut: '75472E',
  cream: 'F3E7C9', coral: 'F28A45', gold: 'F5C542', warn: 'E56B4F', teal: '347E69',
  ink: '1F2328', ink2: '5B636B', line: 'D5DCD6', zebra: 'F4F8F4', headBg: '245B3A',
};
export const PAGE = { width: 12240, height: 15840, marginX: 1008, marginY: 936 };
export const CONTENT_W = PAGE.width - 2 * PAGE.marginX; // 10224 DXA
const FONT = 'Arial';

/** Parse **bold** and _italic_ markers into runs. */
export function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|__[^_]+__)/g;
  let last = 0;
  let m;
  const s = String(text);
  while ((m = re.exec(s))) {
    if (m.index > last) out.push(new TextRun({ text: s.slice(last, m.index), font: FONT, ...base }));
    const t = m[0];
    if (t.startsWith('**')) out.push(new TextRun({ text: t.slice(2, -2), bold: true, font: FONT, ...base }));
    else out.push(new TextRun({ text: t.slice(2, -2), italics: true, font: FONT, ...base }));
    last = m.index + t.length;
  }
  if (last < s.length) out.push(new TextRun({ text: s.slice(last), font: FONT, ...base }));
  return out;
}

export class Doc {
  constructor() {
    this.body = [];
    this.ch = 0;
    this.sub = 0;
    this.listInstance = 0;
    this.toc = [];
    this.fig = 0;
    this.tab = 0;
  }
  push(...x) { this.body.push(...x); return this; }

  part(label, title, blurb) {
    this.toc.push({ level: 0, text: `${label}: ${title}` });
    this.push(new Paragraph({ children: [new PageBreak()] }));
    this.push(new Paragraph({ spacing: { before: 2400, after: 120 }, children: [new TextRun({ text: label.toUpperCase(), font: FONT, size: 24, bold: true, color: COLORS.honey, characterSpacing: 60 })] }));
    this.push(new Paragraph({ spacing: { after: 240 }, border: { bottom: { style: BorderStyle.SINGLE, size: 18, color: COLORS.leaf, space: 8 } }, children: [new TextRun({ text: title, font: FONT, size: 56, bold: true, color: COLORS.green })] }));
    if (blurb) this.push(new Paragraph({ spacing: { after: 240 }, children: runs(blurb, { size: 24, color: COLORS.ink2 }) }));
    return this;
  }

  h1(title) {
    this.ch += 1; this.sub = 0;
    const t = `${this.ch}. ${title}`;
    this.toc.push({ level: 1, text: t });
    this.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: t })] }));
    return this;
  }
  h1u(title) { // unnumbered (front matter, appendices)
    this.toc.push({ level: 1, text: title });
    this.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: title })] }));
    return this;
  }
  h2(title) {
    this.sub += 1;
    this.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: this.ch ? `${this.ch}.${this.sub} ${title}` : title })] }));
    return this;
  }
  h3(title) { this.push(new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun({ text: title })] })); return this; }

  p(text, opts = {}) {
    this.push(new Paragraph({ spacing: { after: 120 }, alignment: opts.align, keepNext: opts.keepNext, children: runs(text, opts.run || {}) }));
    return this;
  }
  note(text) { return this.p(text, { run: { size: 18, color: COLORS.ink2, italics: true } }); }

  bullets(items, level = 0) {
    for (const it of items) {
      if (Array.isArray(it)) { this.bullets(it, level + 1); continue; }
      this.push(new Paragraph({ numbering: { reference: 'bullets', level }, spacing: { after: 60 }, children: runs(it) }));
    }
    return this;
  }
  /** Numbered list that always restarts at 1 (v1.0 carried numbering across sections). */
  numbers(items) {
    this.listInstance += 1;
    for (const it of items) this.push(new Paragraph({ numbering: { reference: 'numbers', level: 0, instance: this.listInstance }, spacing: { after: 60 }, children: runs(it) }));
    return this;
  }
  checks(items) {
    for (const it of items) this.push(new Paragraph({ spacing: { after: 60 }, indent: { left: 360, hanging: 360 }, children: [new TextRun({ text: '☐  ', font: 'Segoe UI Symbol' }), ...runs(it)] }));
    return this;
  }

  /** widths: relative numbers; scaled to the content width. */
  table(headers, rows, widths, opts = {}) {
    const n = headers.length;
    const rel = widths || Array(n).fill(1);
    const total = rel.reduce((a, b) => a + b, 0);
    const cols = rel.map((w) => Math.floor((w / total) * CONTENT_W));
    cols[cols.length - 1] += CONTENT_W - cols.reduce((a, b) => a + b, 0);
    const size = opts.size || 18;
    const border = { style: BorderStyle.SINGLE, size: 4, color: COLORS.line };
    const borders = { top: border, bottom: border, left: border, right: border };
    const cell = (txt, i, head, zebra) => new TableCell({
      width: { size: cols[i], type: WidthType.DXA },
      borders,
      verticalAlign: VerticalAlign.CENTER,
      shading: head ? { fill: opts.headFill || COLORS.headBg, type: ShadingType.CLEAR, color: 'auto' } : (zebra ? { fill: COLORS.zebra, type: ShadingType.CLEAR, color: 'auto' } : undefined),
      margins: { top: 50, bottom: 50, left: 90, right: 90 },
      children: String(txt ?? '').split('\n').map((line) => new Paragraph({
        alignment: (opts.align && opts.align[i]) || AlignmentType.LEFT,
        children: runs(line, head ? { bold: true, color: 'FFFFFF', size } : { size }),
      })),
    });
    const trs = [new TableRow({ tableHeader: true, cantSplit: true, children: headers.map((h, i) => cell(h, i, true)) })];
    rows.forEach((r, ri) => trs.push(new TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, i, false, ri % 2 === 1)) })));
    if (opts.caption) this.tab += 1;
    if (opts.caption) this.push(new Paragraph({ keepNext: true, spacing: { before: 120, after: 60 }, children: [new TextRun({ text: `Table ${this.tab}. `, bold: true, font: FONT, size: 18, color: COLORS.green }), ...runs(opts.caption, { size: 18, color: COLORS.ink2 })] }));
    this.push(new Table({ width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: cols, rows: trs }));
    this.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
    return this;
  }

  /** Key/value table (two columns, first column shaded). */
  kv(pairs, widths = [1, 3]) {
    const total = widths[0] + widths[1];
    const c0 = Math.floor((widths[0] / total) * CONTENT_W), c1 = CONTENT_W - c0;
    const border = { style: BorderStyle.SINGLE, size: 4, color: COLORS.line };
    const borders = { top: border, bottom: border, left: border, right: border };
    const rows = pairs.map(([k, v]) => new TableRow({ cantSplit: true, children: [
      new TableCell({ width: { size: c0, type: WidthType.DXA }, borders, shading: { fill: 'E8F1EA', type: ShadingType.CLEAR, color: 'auto' }, margins: { top: 50, bottom: 50, left: 90, right: 90 }, children: [new Paragraph({ children: runs(k, { bold: true, size: 18, color: COLORS.green }) })] }),
      new TableCell({ width: { size: c1, type: WidthType.DXA }, borders, margins: { top: 50, bottom: 50, left: 90, right: 90 }, children: String(v).split('\n').map((l) => new Paragraph({ children: runs(l, { size: 18 }) })) }),
    ] }));
    this.push(new Table({ width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: [c0, c1], rows }));
    this.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
    return this;
  }

  callout(title, text, color = COLORS.leaf, fill = 'EEF6EC') {
    const border = { style: BorderStyle.SINGLE, size: 4, color: fill };
    const lines = Array.isArray(text) ? text : [text];
    this.push(new Table({ width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: [CONTENT_W], rows: [new TableRow({ cantSplit: true, children: [new TableCell({
      width: { size: CONTENT_W, type: WidthType.DXA },
      borders: { top: border, bottom: border, right: border, left: { style: BorderStyle.SINGLE, size: 36, color } },
      shading: { fill, type: ShadingType.CLEAR, color: 'auto' },
      margins: { top: 100, bottom: 100, left: 180, right: 180 },
      children: [new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: title, bold: true, font: FONT, size: 20, color: COLORS.green })] }),
        ...lines.map((l) => new Paragraph({ spacing: { after: 40 }, children: runs(l, { size: 19 }) }))],
    })] })] }));
    this.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
    return this;
  }

  code(lines) {
    for (const [i, l] of lines.entries()) {
      this.push(new Paragraph({
        shading: { fill: 'F3F4F2', type: ShadingType.CLEAR, color: 'auto' },
        spacing: { after: 0, before: i === 0 ? 60 : 0 },
        children: [new TextRun({ text: l.length ? l : ' ', font: 'Courier New', size: 16, color: COLORS.ink })],
      }));
    }
    this.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
    return this;
  }

  figure(path, caption, w = 660, h = 330) {
    this.fig += 1;
    this.push(new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120 }, children: [new ImageRun({ type: 'png', data: readFileSync(path), transformation: { width: w, height: h }, altText: { title: caption, description: caption, name: `figure${this.fig}` } })] }));
    this.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: `Figure ${this.fig}. `, bold: true, font: FONT, size: 18, color: COLORS.green }), ...runs(caption, { size: 18, color: COLORS.ink2 })] }));
    return this;
  }
  /** Several images side by side in one figure (each w x h pixels). */
  figures(paths, caption, w = 300, h = 300) {
    this.fig += 1;
    const kids = [];
    paths.forEach((p, i) => {
      if (i) kids.push(new TextRun({ text: '   ' }));
      kids.push(new ImageRun({ type: 'png', data: readFileSync(p), transformation: { width: w, height: h }, altText: { title: caption, description: caption, name: `figure${this.fig}_${i}` } }));
    });
    this.push(new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120 }, children: kids }));
    this.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: `Figure ${this.fig}. `, bold: true, font: FONT, size: 18, color: COLORS.green }), ...runs(caption, { size: 18, color: COLORS.ink2 })] }));
    return this;
  }
  pageBreak() { this.push(new Paragraph({ children: [new PageBreak()] })); return this; }
}

export const fmt = (n) => Math.round(n).toLocaleString('en-US');
export const fmt1 = (n) => (Math.round(n * 10) / 10).toLocaleString('en-US', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
export const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
