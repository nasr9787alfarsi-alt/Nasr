// Build Harweel_Field_Presentation_Speaking_Guide.docx
// Usage: node build_speaking_guide.js <screenshots_dir s-01.jpg..> <out.docx> [pages.json]
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, ShadingType,
  AlignmentType, HeadingLevel, BorderStyle, LevelFormat, Header, Footer, PageNumber, PageBreak,
  Bookmark, InternalHyperlink, TableLayoutType, VerticalAlign,
} = require("docx");
const SLIDES = require("./speaking_guide_content.js");

const [SHOTS, OUT, PAGES] = process.argv.slice(2);
const pages = PAGES && fs.existsSync(PAGES) ? JSON.parse(fs.readFileSync(PAGES, "utf8")) : {};

const GREEN = "00875A", TEAL = "08808A", DARK = "0E3030", INK = "1F2A2A", MUTED = "5C6B6A", AMBER = "9A6500";
const SOFT = "EEF7F3", SOFT2 = "F4F7F8", LINE = "C9DAD5", WARM = "FFF6E3";
const W = 9746; // A4 content width in DXA with 0.75" margins
const AR = { ascii: "Arial", hAnsi: "Arial", cs: "Arial", eastAsia: "Arial" };
const total = SLIDES.reduce((a, s) => a + s.time, 0);
const mmss = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
const border = { style: BorderStyle.SINGLE, size: 4, color: LINE };
const borders = { top: border, bottom: border, left: border, right: border };

// ---------- paragraph helpers
const en = (text, o = {}) => new Paragraph({
  spacing: { after: o.after ?? 120, line: o.line ?? 300 },
  alignment: o.align ?? AlignmentType.LEFT,
  children: (Array.isArray(text) ? text : [text]).map((t) => typeof t === "string"
    ? new TextRun({ text: t, size: o.size ?? 24, color: o.color ?? INK, bold: o.bold, italics: o.italics })
    : new TextRun({ size: o.size ?? 24, color: o.color ?? INK, ...t })),
  ...(o.para || {}),
});
const ar = (text, o = {}) => new Paragraph({
  bidirectional: true,
  alignment: o.align ?? AlignmentType.BOTH,
  spacing: { after: o.after ?? 140, line: o.line ?? 320 },
  indent: o.indent,
  children: [new TextRun({
    text, rightToLeft: true, font: AR, size: o.size ?? 26, sizeComplexScript: o.size ?? 26,
    color: o.color ?? INK, bold: o.bold, boldComplexScript: o.bold,
  })],
  ...(o.para || {}),
});
const label = (text, color = GREEN) => new Paragraph({
  heading: HeadingLevel.HEADING_2,
  children: [new TextRun({ text, color })],
});
const arLabel = (text) => new Paragraph({
  heading: HeadingLevel.HEADING_2, bidirectional: true, alignment: AlignmentType.BOTH,
  children: [new TextRun({ text, rightToLeft: true, font: AR, color: GREEN, boldComplexScript: true,
    sizeComplexScript: 28 })],
});
const cell = (children, width, o = {}) => new TableCell({
  borders: o.borders ?? borders, width: { size: width, type: WidthType.DXA },
  shading: o.fill ? { fill: o.fill, type: ShadingType.CLEAR, color: "auto" } : undefined,
  margins: { top: o.pad ?? 90, bottom: o.pad ?? 90, left: 140, right: 140 },
  verticalAlign: o.v ?? VerticalAlign.TOP,
  children,
});
const img = (n, w, h) => new ImageRun({
  type: "jpg", data: fs.readFileSync(path.join(SHOTS, `s-${String(n).padStart(2, "0")}.jpg`)),
  transformation: { width: w, height: h },
  altText: { title: `Slide ${n}`, description: `Screenshot of original slide ${n}`, name: `slide${n}` },
});
const boxPara = (children, fill, color) => new Paragraph({
  shading: { fill, type: ShadingType.CLEAR, color: "auto" },
  border: { top: { style: BorderStyle.SINGLE, size: 6, color, space: 4 },
    bottom: { style: BorderStyle.SINGLE, size: 6, color, space: 4 },
    left: { style: BorderStyle.SINGLE, size: 6, color, space: 6 },
    right: { style: BorderStyle.SINGLE, size: 6, color, space: 6 } },
  spacing: { before: 60, after: 160, line: 300 },
  children,
});

// ---------- title page
const body = [];
body.push(new Paragraph({ spacing: { before: 1400, after: 200 }, children: [
  new TextRun({ text: "PRESENTATION SPEAKING GUIDE", bold: true, size: 26, color: GREEN, characterSpacing: 40 })] }));
body.push(new Paragraph({ spacing: { after: 120 }, children: [
  new TextRun({ text: "Harweel Field", bold: true, size: 64, color: DARK })] }));
body.push(new Paragraph({ spacing: { after: 360 }, children: [
  new TextRun({ text: "From Subsurface to Surface", size: 36, color: TEAL })] }));
body.push(ar("دليل التحدث للعرض: افهم كل شريحة بالعربي، ثم اشرحها بالإنجليزية البسيطة", { size: 30, bold: true, color: DARK, after: 480 }));
body.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 360 }, children: [img(1, 470, 264)] }));
body.push(new Table({
  width: { size: W, type: WidthType.DXA }, columnWidths: [3000, 6746],
  rows: [
    ["Based on", "Harweel_Field_Enhanced_Animated_Numbers.pptx (16 slides, unchanged)"],
    ["Total speaking time", `≈ ${Math.floor(total / 60)} min ${total % 60} sec  (target 7–9 min)`],
    ["For", "Personal preparation only — not for the audience"],
  ].map(([a, b]) => new TableRow({ children: [
    cell([en(a, { bold: true, after: 0, size: 22 })], 3000, { fill: SOFT }),
    cell([en(b, { after: 0, size: 22 })], 6746)] })),
}));

// ---------- how to use + timing plan
body.push(new Paragraph({ children: [new PageBreak()] }));
body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: false,
  children: [new Bookmark({ id: "howto", children: [new TextRun("How to use this guide")] })] }));
body.push(en("Every slide has the same six parts, in the same order:", { after: 80 }));
[["What to say in English", " — simple sentences you can say to your colleagues."],
 ["الشرح بالعربي", " — the technical idea in Arabic, so you really understand it."],
 ["What I need to understand", " — 2–4 key points. Explain these in your own words."],
 ["What to say while the animation is playing", " — what moves (and what you hear), and what to say at that moment."],
 ["Transition to the next slide", " — one sentence to move on smoothly."],
 ["Speaking time", " — how long to spend on the slide."]].forEach(([a, b]) =>
  body.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 60 },
    children: [new TextRun({ text: a, bold: true, size: 23, color: INK }), new TextRun({ text: b, size: 23, color: INK })] })));
body.push(ar("طريقة المذاكرة: اقرأ الشرح العربي أولاً حتى تفهم الفكرة. ثم اقرأ النص الإنجليزي بصوت عالٍ مرتين. بعد ذلك أغلق النص وحاول أن تشرح الشريحة بكلماتك أنت، مستعينًا فقط بقسم «What I need to understand». كل شريحة تتقدّم بنقرة واحدة، والحركات والأصوات تعمل تلقائيًا بعدها، فانتظر الحركة المهمة ثم تكلّم.", { after: 120 }));
body.push(ar("أي معلومة ليست من المصدر الأصلي مكتوب بجانبها أنها «معلومة عامة»، والنقاط التي تحتاج تأكيدًا مجمّعة في الملحق (ب) في آخر الدليل.", { after: 240, color: MUTED }));
body.push(label("Timing plan"));
let cum = 0;
const tw = [900, 6046, 1400, 1400];
body.push(new Table({
  width: { size: W, type: WidthType.DXA }, columnWidths: tw,
  rows: [new TableRow({ tableHeader: true, children: ["Slide", "Title", "Time", "Running total"].map((h, i) =>
    cell([en(h, { bold: true, color: "FFFFFF", after: 0, size: 21 })], tw[i], { fill: DARK }))}),
  ...SLIDES.map((s, k) => { cum += s.time; const f = k % 2 ? SOFT2 : undefined; return new TableRow({ children: [
    cell([en(String(s.n), { bold: true, color: GREEN, after: 0, size: 21, align: AlignmentType.CENTER, line: 240 })], tw[0], { fill: f, pad: 40 }),
    cell([en(s.title, { after: 0, size: 21, line: 240 })], tw[1], { fill: f, pad: 40 }),
    cell([en(`${s.time} sec`, { after: 0, size: 21, line: 240 })], tw[2], { fill: f, pad: 40 }),
    cell([en(mmss(cum), { after: 0, size: 21, line: 240 })], tw[3], { fill: f, pad: 40 })] }); }),
  new TableRow({ children: [cell([en("", { after: 0 })], tw[0], { fill: SOFT }),
    cell([en("TOTAL", { bold: true, after: 0, size: 21 })], tw[1], { fill: SOFT }),
    cell([en(`${total} sec`, { bold: true, after: 0, size: 21 })], tw[2], { fill: SOFT }),
    cell([en(`≈ ${mmss(total)} min`, { bold: true, color: GREEN, after: 0, size: 21 })], tw[3], { fill: SOFT })] })],
}));
body.push(en("Important technical slides (3, 7, 10, 12, 13, 14) get more time; the opening and closing slides get less.",
  { size: 20, color: MUTED, italics: true, para: { spacing: { before: 100 } } }));

// ---------- table of contents (clickable; page numbers filled from a first render)
body.push(new Paragraph({ children: [new PageBreak()] }));
body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("Table of contents")] }));
const tocRows = [["howto", "", "How to use this guide · Timing plan"],
  ...SLIDES.map((s) => [`slide${s.n}`, `Slide ${s.n}`, s.title]),
  ["appA", "", "Appendix A — Pronunciation and numbers"], ["appB", "", "Appendix B — Points to check before presenting"]];
const cw = [1300, 7346, 1100];
body.push(new Table({
  width: { size: W, type: WidthType.DXA }, columnWidths: cw,
  rows: tocRows.map(([id, a, b], k) => new TableRow({ children: [
    cell([en(a, { bold: true, color: GREEN, after: 0, size: 22 })], cw[0], { borders: { top: { style: BorderStyle.NONE },
      left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE }, bottom: border } }),
    cell([new Paragraph({ children: [new InternalHyperlink({ anchor: id, children: [
      new TextRun({ text: b, size: 22, color: INK })] })] })], cw[1], { borders: { top: { style: BorderStyle.NONE },
      left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE }, bottom: border } }),
    cell([en(String(pages[id] ?? "–"), { after: 0, size: 22, align: AlignmentType.RIGHT })], cw[2], { borders: {
      top: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE }, bottom: border } }),
  ] })),
}));
body.push(en("Tip: click a title to jump to that slide. In Word you can also open View → Navigation Pane.",
  { size: 20, color: MUTED, italics: true, para: { spacing: { before: 120 } } }));

// ---------- one section per slide
cum = 0;
for (const s of SLIDES) {
  cum += s.time;
  body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true,
    children: [new Bookmark({ id: `slide${s.n}`, children: [new TextRun(`Slide ${s.n} — ${s.title}`)] })] }));
  body.push(new Table({
    width: { size: W, type: WidthType.DXA }, columnWidths: [4500, 5246],
    rows: [new TableRow({ children: [
      cell([new Paragraph({ children: [img(s.n, 285, 160)] })], 4500, { borders: { top: { style: BorderStyle.NONE },
        bottom: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE } } }),
      cell([
        en("SPEAKING TIME", { bold: true, color: GREEN, size: 18, after: 0 }),
        en(`${s.time} seconds`, { bold: true, size: 32, color: DARK, after: 40 }),
        en(`Running total: ${mmss(cum)} of ${mmss(total)}`, { size: 20, color: MUTED, after: 140 }),
        en("MAIN MESSAGE", { bold: true, color: GREEN, size: 18, after: 0 }),
        en(s.main ?? s.points[0][0], { size: 22, after: 0 }),
      ], 5246, { fill: SOFT, v: VerticalAlign.CENTER }),
    ] })],
  }));
  body.push(en(`Original slide ${s.n} (final state of the slide)`, { size: 17, color: MUTED, italics: true, after: 160 }));

  body.push(label("What to say in English:"));
  s.say.forEach((p) => body.push(en(p, { size: 25, line: 320, after: 140 })));

  body.push(arLabel("الشرح بالعربي:"));
  s.ar.forEach((p) => body.push(ar(p)));

  body.push(label("What I need to understand:"));
  s.points.forEach(([e, a]) => {
    body.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 20, line: 290 },
      children: [new TextRun({ text: e, bold: true, size: 23, color: INK })] }));
    body.push(ar(a, { size: 23, color: MUTED, after: 100, para: { indent: { right: 360 } } }));
  });

  body.push(label("What to say while the animation is playing:"));
  const aw = [4700, 5046];
  body.push(new Table({
    width: { size: W, type: WidthType.DXA }, columnWidths: aw,
    rows: [new TableRow({ tableHeader: true, children: [
      cell([en("What the audience sees (and hears)", { bold: true, color: "FFFFFF", after: 0, size: 21 })], aw[0], { fill: TEAL }),
      cell([en("What you say or do", { bold: true, color: "FFFFFF", after: 0, size: 21 })], aw[1], { fill: TEAL })] }),
    ...s.anim.map(([a, b], k) => new TableRow({ cantSplit: true, children: [
      cell([en(`${k + 1}. ${a}`, { size: 21, after: 0, line: 280 })], aw[0], { fill: k % 2 ? SOFT2 : undefined }),
      cell([en(b, { size: 21, after: 0, line: 280, italics: b.startsWith("“"), color: b.startsWith("“") ? GREEN : INK })],
        aw[1], { fill: k % 2 ? SOFT2 : undefined })] }))],
  }));

  body.push(label("Transition to the next slide:", AMBER));
  body.push(boxPara([new TextRun({ text: s.next ? `“${s.next}”` : "End of the presentation — open the floor for questions.",
    bold: true, italics: !!s.next, size: 24, color: INK })], WARM, "E5C27A"));

  body.push(label("Speaking time:"));
  body.push(en([{ text: `About ${s.time} seconds`, bold: true }, { text: `  ·  running total ${mmss(cum)}` , color: MUTED }],
    { after: 120 }));
  if (s.flag) {
    body.push(boxPara([new TextRun({ text: "Check before presenting: ", bold: true, size: 20, color: AMBER }),
      new TextRun({ text: s.flag, size: 20, color: INK })], "FBF3E4", "E5C27A"));
  }
}

// ---------- appendix A
body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true,
  children: [new Bookmark({ id: "appA", children: [new TextRun("Appendix A — Pronunciation and numbers")] })] }));
const PRON = [["Harweel", "har-WEEL", "هرويل"], ["Zalzala", "ZAL-za-la", "زلزلة"], ["Sakhiya", "SAKH-ya", "سخية"],
  ["Dafiq", "DA-fiq", "دفق"], ["Rabab", "ra-BAB", "الرباب"], ["Marmul", "mar-MOOL", "مرمول"], ["Raysut", "ray-SOOT", "ريسوت"],
  ["Salalah", "sa-LAA-la", "صلالة"], ["Reservoir", "REZ-er-vwar", "مكمن"], ["Hydrogen sulphide", "HY-dro-jen SUL-fide", "كبريتيد الهيدروجين"],
  ["H₂S", "aitch-two-ess", "H₂S"], ["psi", "pee-ess-eye", "رطل لكل بوصة مربعة"], ["Condensate", "KON-den-sate", "مكثفات"],
  ["Viscosity", "vis-KOS-i-tee", "لزوجة"], ["Precambrian", "pree-KAM-bree-an", "ما قبل الكامبري"],
  ["Cambrian", "KAM-bree-an", "الكامبري"], ["Ediacaran", "ee-dee-AK-a-ran", "الإدياكاري"], ["Integrated", "IN-ti-gray-tid", "متكامل"]];
const pw = [2900, 3446, 3400];
body.push(new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: pw,
  rows: [new TableRow({ tableHeader: true, children: ["Word", "Say it like", "بالعربي"].map((h, i) =>
    cell([i === 2 ? ar(h, { bold: true, color: "FFFFFF", after: 0, size: 22 }) : en(h, { bold: true, color: "FFFFFF", after: 0, size: 21 })], pw[i], { fill: TEAL }))}),
  ...PRON.map(([a, b, c], k) => new TableRow({ children: [
    cell([en(a, { bold: true, after: 0, size: 22 })], pw[0], { fill: k % 2 ? SOFT2 : undefined }),
    cell([en(b, { after: 0, size: 22, color: GREEN })], pw[1], { fill: k % 2 ? SOFT2 : undefined }),
    cell([ar(c, { after: 0, size: 22 })], pw[2], { fill: k % 2 ? SOFT2 : undefined })] }))] }));
body.push(en("Capital letters show the stressed part of the word.", { size: 20, color: MUTED, italics: true,
  para: { spacing: { before: 100, after: 240 } } }));
const NUM = [["1997", "nineteen ninety-seven"], ["2004", "two thousand and four"], ["2014 / 2015", "twenty fourteen / twenty fifteen"],
  ["2019", "twenty nineteen"], ["2024", "twenty twenty-four"], ["540 million years", "five hundred and forty million years"],
  ["≈ 230 million years", "about two hundred and thirty million years"], ["14,000 psi", "fourteen thousand P-S-I"],
  ["14.7 psi", "fourteen point seven P-S-I (or: almost fifteen)"], ["≈ 950×", "about nine hundred and fifty times"],
  ["3–5 km", "three to five kilometres"], ["≈ 10% → > 30%", "about ten percent … more than thirty percent"],
  ["≈ 54 million barrels", "about fifty-four million barrels"], ["176 km", "one hundred and seventy-six kilometres"]];
const nw = [3300, 6446];
body.push(new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: nw,
  rows: [new TableRow({ tableHeader: true, children: ["On screen", "Say it like"].map((h, i) =>
    cell([en(h, { bold: true, color: "FFFFFF", after: 0, size: 21 })], nw[i], { fill: TEAL }))}),
  ...NUM.map(([a, b], k) => new TableRow({ children: [
    cell([en(a, { bold: true, after: 0, size: 22 })], nw[0], { fill: k % 2 ? SOFT2 : undefined }),
    cell([en(b, { after: 0, size: 22 })], nw[1], { fill: k % 2 ? SOFT2 : undefined })] }))] }));
body.push(ar("نصيحة: علامة ≈ تُقرأ about، والرمز psi يُقرأ حرفًا حرفًا. قل الأرقام الكبيرة ببطء، ثم توقف لحظة بعدها.",
  { para: { spacing: { before: 200 } } }));

// ---------- appendix B
body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true,
  children: [new Bookmark({ id: "appB", children: [new TextRun("Appendix B — Points to check before presenting")] })] }));
body.push(en("These details are unclear, approximate, or added as general knowledge. They are flagged so you do not "
  + "present them as confirmed facts.", { after: 160 }));
SLIDES.filter((s) => s.flag).forEach((s) => body.push(new Paragraph({ numbering: { reference: "bullets", level: 0 },
  spacing: { after: 100, line: 290 }, children: [new TextRun({ text: `Slide ${s.n}: `, bold: true, size: 22, color: AMBER }),
    new TextRun({ text: s.flag, size: 22, color: INK })] })));
body.push(label("Not in the source — do not add on stage"));
["No water injection or aquifer role is described for Harweel.", "No temperature values are given.",
 "No year is given for the Zalzala pilot test.", "The crude-oil export route is not described (only condensate via Marmul and sweet gas to the Salalah line)."]
  .forEach((t) => body.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 80 },
    children: [new TextRun({ text: t, size: 22, color: INK })] })));
body.push(ar("إذا سُئلت عن أي نقطة من هذه النقاط، قل: \"I will check and come back to you.\"", { para: { spacing: { before: 200 } } }));

// ---------- document
const doc = new Document({
  creator: "Presenter", title: "Harweel Field — Presentation Speaking Guide",
  description: "Slide-by-slide speaking guide (English script + Arabic explanation)",
  styles: {
    default: { document: { run: { font: "Calibri", size: 23 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: "Calibri", size: 36, bold: true, color: DARK },
        paragraph: { spacing: { before: 0, after: 200 }, keepNext: true, outlineLevel: 0,
          border: { bottom: { style: BorderStyle.SINGLE, size: 12, color: GREEN, space: 6 } } } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: "Calibri", size: 26, bold: true, color: GREEN },
        paragraph: { spacing: { before: 260, after: 100 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [{ reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•",
    alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 260 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1080, bottom: 1080, left: 1080, right: 1080,
      header: 500, footer: 500 } }, titlePage: true },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [
      new TextRun({ text: "Harweel Field — Presentation Speaking Guide", size: 17, color: MUTED })] })] }) },
    footers: {
      default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
        new TextRun({ children: ["Page ", PageNumber.CURRENT, " of ", PageNumber.TOTAL_PAGES], size: 18, color: MUTED })] })] }),
      first: new Footer({ children: [new Paragraph({ children: [] })] }),
    },
    children: body,
  }],
});
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(OUT, b); console.log("saved", OUT, Math.round(b.length / 1024), "KB"); });
