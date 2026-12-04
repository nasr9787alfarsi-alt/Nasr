const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle, AlignmentType, Footer, PageNumber } = require('docx');
const S = require('./script.js');
const OUT = process.argv[2] || 'script.docx';

const GREEN = 'E0480F', TEAL = '4F5A60', DARK = '121518', MUTED = '6E777C';
const FONT = 'Segoe UI';
const words = t => t.replace(/\[CLICK\]/g, '').split(/\s+/).filter(Boolean).length;
const secs = t => Math.max(25, Math.round(words(t) / 130 * 60 / 5) * 5);
const clicks = t => (t.match(/\[CLICK\]/g) || []).length;
const fmt = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;

function paraRuns(line) {
  const parts = line.split(/(\[CLICK\])/);
  const runs = [];
  parts.forEach(p => {
    if (!p) return;
    if (p === '[CLICK]') runs.push(new TextRun({ text: '▶ CLICK  ', bold: true, color: GREEN, font: FONT, size: 20 }));
    else runs.push(new TextRun({ text: p.trim() ? p.replace(/^\s+/, '') : p, font: FONT, size: 23, color: DARK }));
  });
  return runs;
}

const children = [];
children.push(new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun({ text: 'F-35 Lightning II', font: FONT })] }));
children.push(new Paragraph({ spacing: { after: 120 }, children: [new TextRun({ text: 'Presentation script · English · 17 slides · “Low Observable” edition', font: FONT, size: 24, color: TEAL })] }));

const total = S.reduce((a, x) => a + secs(x.text), 0);
const totalWords = S.reduce((a, x) => a + words(x.text), 0);
children.push(new Paragraph({ spacing: { after: 80 }, children: [
  new TextRun({ text: `Estimated speaking time: ${fmt(total)} minutes `, bold: true, font: FONT, size: 22 }),
  new TextRun({ text: `(${totalWords} words at a relaxed 130 words per minute, within the 15-minute limit).`, font: FONT, size: 22, color: MUTED }),
] }));
children.push(new Paragraph({ spacing: { after: 80 }, children: [
  new TextRun({ text: 'How to use: ', bold: true, font: FONT, size: 22 }),
  new TextRun({ text: 'most animations play by themselves when a slide opens. Where you see ', font: FONT, size: 22, color: MUTED }),
  new TextRun({ text: '▶ CLICK', bold: true, color: GREEN, font: FONT, size: 20 }),
  new TextRun({ text: ', press the clicker once to reveal the next part, then say the words that follow. After the last cue on a slide, the next click moves to the next slide. The same text is in the PowerPoint speaker notes.', font: FONT, size: 22, color: MUTED }),
] }));
children.push(new Paragraph({ border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: 'C9CFD1', space: 6 } }, spacing: { after: 200 }, children: [] }));

let elapsed = 0;
S.forEach((x, i) => {
  const sec = secs(x.text), c = clicks(x.text);
  elapsed += sec;
  children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: `Slide ${i + 1} · ${x.t}`, font: FONT })] }));
  children.push(new Paragraph({ spacing: { after: 120 }, children: [new TextRun({ text: `About ${sec} seconds${c ? ` · ${c} click${c > 1 ? 's' : ''}` : ' · no clicks'} · ends at ${fmt(elapsed)}`, font: FONT, size: 19, color: TEAL, bold: true })] }));
  x.text.split(/\n/).forEach(line => {
    if (!line.trim()) return;
    children.push(new Paragraph({ spacing: { after: 110, line: 300 }, keepLines: true, children: paraRuns(line) }));
  });
});

// timing table
children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new TextRun({ text: 'Timing at a glance', font: FONT })] }));
const W = [900, 5300, 1500, 1325];
const cell = (t, w, opt = {}) => new TableCell({ width: { size: w, type: WidthType.DXA }, shading: opt.fill ? { type: ShadingType.CLEAR, color: 'auto', fill: opt.fill } : undefined, margins: { top: 60, bottom: 60, left: 100, right: 100 },
  children: [new Paragraph({ alignment: opt.align, children: [new TextRun({ text: t, font: FONT, size: 20, bold: !!opt.bold, color: opt.color || DARK })] })] });
const rows = [new TableRow({ tableHeader: true, children: ['Slide', 'Topic', 'Time', 'Clicks'].map((t, k) => cell(t, W[k], { bold: true, fill: '121518', color: 'FFFFFF', align: k > 1 ? AlignmentType.CENTER : undefined })) })];
S.forEach((x, i) => rows.push(new TableRow({ children: [cell(String(i + 1), W[0]), cell(x.t, W[1]), cell(`${secs(x.text)} s`, W[2], { align: AlignmentType.CENTER }), cell(String(clicks(x.text)), W[3], { align: AlignmentType.CENTER })].map((c) => c) })));
rows.push(new TableRow({ children: [cell('', W[0], { fill: 'F1F2EF' }), cell('Total', W[1], { bold: true, fill: 'F1F2EF' }), cell(fmt(total) + ' min', W[2], { bold: true, fill: 'F1F2EF', align: AlignmentType.CENTER }), cell(String(S.reduce((a, x) => a + clicks(x.text), 0)), W[3], { bold: true, fill: 'F1F2EF', align: AlignmentType.CENTER })] }));
children.push(new Table({ width: { size: W.reduce((a, b) => a + b), type: WidthType.DXA }, columnWidths: W, rows }));
children.push(new Paragraph({ spacing: { before: 200 }, children: [new TextRun({ text: 'Source: Al Daheeh, “The Greatest Warplane” (Arabic). Figures checked against US GAO, US Air Force, Lockheed Martin, Pratt & Whitney and Northrop Grumman/RTX public information. Radar cross-section comparisons are published estimates; real values are classified.', font: FONT, size: 18, color: MUTED, italics: true })] }));

const doc = new Document({
  creator: 'PDO', title: 'F-35 Lightning II — Presentation Script',
  styles: {
    default: { document: { run: { font: FONT, size: 23 } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', run: { font: FONT, size: 52, bold: true, color: DARK }, paragraph: { spacing: { before: 0, after: 60 }, keepNext: true } },
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 30, bold: true, color: GREEN }, paragraph: { spacing: { before: 320, after: 40 }, keepNext: true, outlineLevel: 0 } },
    ],
  },
  sections: [{
    properties: { page: { margin: { top: 1300, bottom: 1300, left: 1300, right: 1300 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: 'F-35 Lightning II · Presentation script · page ', font: FONT, size: 16, color: MUTED }), new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16, color: MUTED })] })] }) },
    children,
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(OUT, b); console.log('written', OUT, fmt(total)); });
