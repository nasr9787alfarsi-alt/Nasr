const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle, AlignmentType, Footer, PageNumber } = require('docx');
const S = require('./script.js');
const ANIM = JSON.parse(fs.readFileSync(process.argv[2]));
const OUT = process.argv[3];
const ACC = '00B477', DARK = '1E1E1E', MUTED = '6B6B6B', FONT = 'Segoe UI';
const words = t => t.replace(/\[CLICK\]|\[PAUSE\]/g, '').split(/\s+/).filter(Boolean).length;
const secs = x => Math.round(words(x.text) / 130 * 60 + (x.pause || 0));
const clicks = t => (t.match(/\[CLICK\]/g) || []).length;
const fmt = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
const TR = { morph: 'Morph', fade: 'Fade', fadeBlack: 'Fade through black' };
const OPEN = ['smile', 'duel', 'doctrine', 'radar', 'ghost', 'helm_a', 'distance'];
const trDesc = (i, x) => {
  const t = ANIM[i + 1].transition;
  if (x.hub !== undefined) return 'Morph: back to the Mission Map; the jet marker advances to the next stop';
  if (OPEN.includes(x.id)) return 'Morph + whoosh: the chapter panel on the map zooms to fill the screen';
  if (/^evo/.test(x.id)) return 'Morph: the carousel slides to the next aircraft';
  if (/^asm_/.test(x.id)) return 'Morph: the 3D parts move (assemble / explode)';
  return TR[t];
};
const runs = line => line.split(/(\[CLICK\]|\[PAUSE\])/).filter(Boolean).map(p => p === '[CLICK]'
  ? new TextRun({ text: '▶ CLICK  ', bold: true, color: ACC, font: FONT, size: 20 })
  : p === '[PAUSE]' ? new TextRun({ text: '❚❚ PAUSE (2–3 s)  ', bold: true, color: '089AA2', font: FONT, size: 20 })
  : new TextRun({ text: p.replace(/^\s+/, ''), font: FONT, size: 23, color: DARK }));
const total = S.reduce((a, x) => a + secs(x), 0), totalWords = S.reduce((a, x) => a + words(x.text), 0), totalClicks = S.reduce((a, x) => a + clicks(x.text), 0);
const P = (t, o = {}) => new Paragraph({ spacing: { after: 80 }, children: [new TextRun(Object.assign({ text: t, font: FONT, size: 21, color: MUTED }, o))] });
const ch = [];
ch.push(new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun({ text: 'The Distance', font: 'Georgia' })] }));
ch.push(P('Presenter script · the F-35 and a century of air war · after the Al Daheeh documentary (Arabic)', { size: 24, color: ACC }));
ch.push(P(`${S.length} slides · ${totalWords} spoken words · about ${fmt(total)} minutes at 130 words a minute, including the pauses shown · ${totalClicks} click cues`, { bold: true, color: DARK }));
ch.push(P('How to use it: animations without a ▶ CLICK cue play by themselves. At each ▶ CLICK, press the clicker once, then say the words that follow. After the last cue, the next click moves to the next slide. The same words are in the PowerPoint speaker notes.'));
ch.push(P('Navigation: the Mission Map appears before every chapter. Click anywhere to continue in order, or click a chapter panel or a top-menu item to jump to that chapter. On chapter slides, “◂ MISSION MAP” (bottom left) jumps to the next map. In the carousel (slides 6–10), « Previous / Next » move between aircraft. Sound effects (impact, radar ping, whoosh, mechanical, HUD) play by themselves with their animations.'));
ch.push(new Paragraph({ border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: 'DDDDDD', space: 6 } }, spacing: { after: 200 }, children: [] }));
let el = 0;
S.forEach((x, i) => {
  const sec = secs(x), c = clicks(x.text); el += sec;
  ch.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: `Slide ${i + 1} · ${x.t}`, font: 'Georgia' })] }));
  ch.push(P(`Transition in: ${trDesc(i, x)}  ·  about ${sec} s  ·  ${c ? c + ' click' + (c > 1 ? 's' : '') : 'no clicks'}  ·  ends at ${fmt(el)}`, { size: 19, color: ACC, bold: true }));
  if (x.pause) ch.push(P(`Includes about ${x.pause} s of deliberate pause while the animation plays.`, { size: 18, italics: true }));
  x.text.split(/\n/).forEach(l => { if (l.trim()) ch.push(new Paragraph({ spacing: { after: 110, line: 300 }, keepLines: true, children: runs(l) })); });
});
ch.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new TextRun({ text: 'Timing at a glance', font: 'Georgia' })] }));
const Wd = [700, 4200, 2600, 900, 900];
const cell = (t, w, o = {}) => new TableCell({ width: { size: w, type: WidthType.DXA }, shading: o.fill ? { type: ShadingType.CLEAR, color: 'auto', fill: o.fill } : undefined, margins: { top: 50, bottom: 50, left: 90, right: 90 }, children: [new Paragraph({ alignment: o.align, children: [new TextRun({ text: t, font: FONT, size: 19, bold: !!o.bold, color: o.color || DARK })] })] });
const rows = [new TableRow({ tableHeader: true, children: ['#', 'Slide', 'Transition', 'Time', 'Clicks'].map((t, k) => cell(t, Wd[k], { bold: true, fill: '2B2118', color: 'FFFFFF' })) })];
S.forEach((x, i) => rows.push(new TableRow({ children: [cell(String(i + 1), Wd[0]), cell(x.t, Wd[1]), cell(TR[ANIM[i + 1].transition], Wd[2]), cell(secs(x) + ' s', Wd[3], { align: AlignmentType.RIGHT }), cell(String(clicks(x.text)), Wd[4], { align: AlignmentType.CENTER })] })));
rows.push(new TableRow({ children: [cell('', Wd[0], { fill: 'F1EBDD' }), cell('Total', Wd[1], { bold: true, fill: 'F1EBDD' }), cell('', Wd[2], { fill: 'F1EBDD' }), cell(fmt(total), Wd[3], { bold: true, fill: 'F1EBDD', align: AlignmentType.RIGHT }), cell(String(totalClicks), Wd[4], { bold: true, fill: 'F1EBDD', align: AlignmentType.CENTER })] }));
ch.push(new Table({ width: { size: Wd.reduce((a, b) => a + b), type: WidthType.DXA }, columnWidths: Wd, rows }));
ch.push(P('Timing is estimated from the actual word count at 130 words a minute, plus the pauses listed. Rehearse once with a timer: most speakers land within ±1 minute of this.', { italics: true, size: 18 }));
const doc = new Document({
  creator: 'PDO', title: 'The Distance: presenter script',
  styles: { default: { document: { run: { font: FONT, size: 23 } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', run: { font: 'Georgia', size: 56, color: DARK }, paragraph: { spacing: { after: 60 } } },
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Georgia', size: 30, color: DARK }, paragraph: { spacing: { before: 300, after: 40 }, keepNext: true, outlineLevel: 0 } }] },
  sections: [{ properties: { page: { margin: { top: 1200, bottom: 1200, left: 1250, right: 1250 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: 'The Distance · presenter script · page ', font: FONT, size: 16, color: MUTED }), new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16, color: MUTED })] })] }) },
    children: ch }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(OUT, b); console.log('written', OUT, fmt(total), totalWords, totalClicks); });
