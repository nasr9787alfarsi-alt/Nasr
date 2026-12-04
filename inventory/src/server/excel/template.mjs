// Generates the Excel workbook the sync connects to: a read-only REPORTING
// workbook (dashboard, inventory, stock by store, low & out of stock,
// transaction history). The legacy input sheets (Stock Transactions, New
// Products, Lists) are only included when an admin has turned Excel input on.
// Microsoft Graph cannot create conditional formatting or data validation,
// so they are baked into this template, which is uploaded to OneDrive /
// SharePoint once during setup.
import ExcelJS from "exceljs";
import {
  SHEETS, TABLES, INV, INV_COLUMNS, INV_EDITABLE, TX, TX_COLUMNS, NP, NP_COLUMNS, COLORS, MARK, LIST_ROWS, STATUS_TEXT,
  SUM, SBS, LOW, HIST, REPORT_COLUMNS,
} from "./layout.mjs";

const MAX_ROWS = 5000; // rows covered by validation / formatting rules
const colLetter = (i) => {
  let s = "", n = i + 1;
  while (n > 0) { const m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); }
  return s;
};
const col = (columns, name) => colLetter(columns.indexOf(name));

const fill = (argb) => ({ type: "pattern", pattern: "solid", fgColor: { argb }, bgColor: { argb } });
const dxf = (bg, fg) => ({ fill: fill(bg), font: { color: { argb: fg } } });

function header(ws, columns, { editable = [], system = [] } = {}) {
  ws.getRow(1).height = 30;
  columns.forEach((name, i) => {
    const c = ws.getCell(1, i + 1);
    c.font = { bold: true, color: { argb: "FFFFFFFF" } };
    c.alignment = { vertical: "middle", wrapText: true };
    c.fill = fill(editable.includes(name) ? "FF2563EB" : system.includes(name) ? "FF6B7280" : COLORS.header);
  });
}

function statusRules(ws, range) {
  ws.addConditionalFormatting({
    ref: range,
    rules: [
      { type: "containsText", operator: "containsText", text: MARK.applied, style: dxf(COLORS.green, COLORS.greenText), priority: 1 },
      { type: "containsText", operator: "containsText", text: MARK.rejected, style: dxf(COLORS.red, COLORS.redText), priority: 2 },
      { type: "containsText", operator: "containsText", text: MARK.warning, style: dxf(COLORS.yellow, COLORS.yellowText), priority: 3 },
      { type: "containsText", operator: "containsText", text: MARK.incomplete, style: dxf(COLORS.yellow, COLORS.yellowText), priority: 4 },
      { type: "containsText", operator: "containsText", text: MARK.processing, style: dxf(COLORS.grey, COLORS.greyText), priority: 5 },
    ],
  });
}

/** Colours a "Stock Status" text column: green / yellow / red / dark red. */
function stockStatusRules(ws, range) {
  ws.addConditionalFormatting({
    ref: range,
    rules: [
      { type: "containsText", operator: "containsText", text: STATUS_TEXT.out, style: dxf(COLORS.darkRed, COLORS.darkRedText), priority: 1 },
      { type: "containsText", operator: "containsText", text: STATUS_TEXT.critical, style: dxf(COLORS.red, COLORS.redText), priority: 2 },
      { type: "containsText", operator: "containsText", text: STATUS_TEXT.low, style: dxf(COLORS.yellow, COLORS.yellowText), priority: 3 },
      { type: "containsText", operator: "containsText", text: STATUS_TEXT.healthy, style: dxf(COLORS.green, COLORS.greenText), priority: 4 },
    ],
  });
}

/** A report table that only the app writes to. */
function reportTable(ws, name, columns, { ref = "A1", widths = {}, text = [], theme = "TableStyleLight1" } = {}) {
  ws.addTable({
    name, ref, headerRow: true, totalsRow: false,
    style: { theme, showRowStripes: true },
    columns: columns.map((n) => ({ name: n, filterButton: true })),
    rows: [columns.map(() => null)],
  });
  const first = ws.getCell(ref);
  const r0 = Number(first.row), c0 = Number(first.col);
  columns.forEach((n, i) => {
    const c = ws.getCell(r0, c0 + i);
    c.font = { bold: true, color: { argb: "FFFFFFFF" } };
    c.alignment = { vertical: "middle", wrapText: true };
    c.fill = fill(COLORS.header);
    ws.getColumn(c0 + i).width = widths[n] ?? 14;
    if (text.includes(n)) ws.getColumn(c0 + i).numFmt = "@";
  });
  ws.getRow(r0).height = 30;
  return { r0, c0 };
}

const listRef = (letter) => `${SHEETS.lists}!$${letter}$2:$${letter}$${LIST_ROWS + 1}`;

/**
 * @param {{ companyName?: string, inbox?: boolean, lists?: { locations?: string[], categories?: string[], units?: string[], suppliers?: string[], users?: string[] } }} opts
 * @returns {Promise<Buffer>}
 */
export async function buildTemplate(opts = {}) {
  const wb = new ExcelJS.Workbook();
  wb.creator = "Inventory Management System";
  wb.created = new Date();
  wb.calcProperties = { fullCalcOnLoad: true };

  const inbox = opts.inbox === true;
  // ---------------------------------------------------------------- Dashboard
  const dash = wb.addWorksheet(SHEETS.dashboard, { properties: { tabColor: { argb: "FF2563EB" } }, views: [{ showGridLines: false }] });
  dash.getColumn(1).width = 4; dash.getColumn(2).width = 34; dash.getColumn(3).width = 18; dash.getColumn(4).width = 18; dash.getColumn(5).width = 26;
  dash.getCell("B2").value = `${opts.companyName ?? "Inventory"} — Stock Dashboard`;
  dash.getCell("B2").font = { bold: true, size: 18 };
  dash.getCell("B3").value = "Report only — updated automatically by the inventory app. Stock is changed in the app (scan → ADD / REMOVE), never in this workbook. Times are Oman time.";
  dash.getCell("B3").font = { italic: true, color: { argb: "FF6B7280" } };
  const kpis = [
    ["Total products", `COUNTA(${TABLES.inventory}[${INV.id}])`, null],
    ["Total quantity (all stores)", `SUM(${TABLES.inventory}[${INV.quantity}])`, null],
    ["Healthy", `COUNTIF(${TABLES.inventory}[${INV.status}],"${STATUS_TEXT.healthy}")`, [COLORS.green, COLORS.greenText]],
    ["Low stock", `COUNTIF(${TABLES.inventory}[${INV.status}],"${STATUS_TEXT.low}")`, [COLORS.yellow, COLORS.yellowText]],
    ["Critical stock", `COUNTIF(${TABLES.inventory}[${INV.status}],"${STATUS_TEXT.critical}")`, [COLORS.red, COLORS.redText]],
    ["Out of stock", `COUNTIF(${TABLES.inventory}[${INV.status}],"${STATUS_TEXT.out}")`, [COLORS.darkRed, COLORS.darkRedText]],
    ...(inbox ? [
      ["Excel rows applied", `COUNTIF(${TABLES.transactions}[${TX.status}],"${MARK.applied}*")`, null],
      ["Excel rows rejected", `COUNTIF(${TABLES.transactions}[${TX.status}],"${MARK.rejected}*")`, null],
    ] : []),
  ];
  kpis.forEach(([label, formula, colors], i) => {
    const r = 5 + i;
    dash.getCell(`B${r}`).value = label;
    dash.getCell(`B${r}`).font = { bold: true, color: colors ? { argb: colors[1] } : undefined };
    const v = dash.getCell(`C${r}`);
    v.value = { formula };
    v.font = { bold: true, size: 14, color: colors ? { argb: colors[1] } : undefined };
    v.alignment = { horizontal: "right" };
    if (colors) { v.fill = fill(colors[0]); dash.getCell(`B${r}`).fill = fill(colors[0]); }
  });
  dash.getCell("B15").value = "Last updated by the app (Oman time):";
  dash.getCell("C15").value = "—";
  dash.getCell("B17").value = "Stock per store";
  dash.getCell("B17").font = { bold: true, size: 13 };
  reportTable(dash, TABLES.storeSummary, REPORT_COLUMNS.storeSummary, { ref: "B18",
    widths: { [SUM.store]: 34, [SUM.items]: 18, [SUM.quantity]: 18, [SUM.lastMovement]: 26 } });

  // ---------------------------------------------------------------- Inventory
  const inv = wb.addWorksheet(SHEETS.inventory, { properties: { tabColor: { argb: "FF16A34A" } }, views: [{ state: "frozen", ySplit: 1, xSplit: 1 }] });
  inv.addTable({
    name: TABLES.inventory, ref: "A1", headerRow: true, totalsRow: false,
    style: { theme: "TableStyleLight1", showRowStripes: false },
    columns: INV_COLUMNS.map((name) => ({ name, filterButton: true })),
    rows: [INV_COLUMNS.map(() => null)],
  });
  header(inv, INV_COLUMNS, { editable: INV_EDITABLE, system: [INV.id] });
  const widths = { [INV.name]: 34, [INV.barcode]: 17, [INV.partNumber]: 16, [INV.category]: 16, [INV.location]: 30, [INV.quantity]: 11,
    [INV.minimum]: 11, [INV.critical]: 11, [INV.unit]: 8, [INV.supplier]: 20, [INV.updated]: 18, [INV.status]: 14, [INV.lastAdded]: 44, [INV.lastRemoved]: 44, [INV.id]: 38 };
  INV_COLUMNS.forEach((n, i) => { inv.getColumn(i + 1).width = widths[n] ?? 14; });
  for (const n of [INV.barcode, INV.partNumber, INV.id]) inv.getColumn(INV_COLUMNS.indexOf(n) + 1).numFmt = "@";
  for (const n of [INV.quantity, INV.minimum, INV.critical]) inv.getColumn(INV_COLUMNS.indexOf(n) + 1).numFmt = "0";
  const q = col(INV_COLUMNS, INV.quantity), mn = col(INV_COLUMNS, INV.minimum), cr = col(INV_COLUMNS, INV.critical), id = col(INV_COLUMNS, INV.id);
  const last = colLetter(INV_COLUMNS.length - 1);
  inv.addConditionalFormatting({
    ref: `A2:${last}${MAX_ROWS}`,
    rules: [
      { type: "expression", priority: 1, stopIfTrue: true, formulae: [`AND($${id}2<>"",$${q}2<=0)`], style: dxf(COLORS.darkRed, COLORS.darkRedText) },
      { type: "expression", priority: 2, stopIfTrue: true, formulae: [`AND($${id}2<>"",$${cr}2>0,$${q}2<=$${cr}2)`], style: dxf(COLORS.red, COLORS.redText) },
      { type: "expression", priority: 3, stopIfTrue: true, formulae: [`AND($${id}2<>"",$${mn}2>0,$${q}2<=$${mn}2)`], style: dxf(COLORS.yellow, COLORS.yellowText) },
      { type: "expression", priority: 4, stopIfTrue: true, formulae: [`$${id}2<>""`], style: dxf(COLORS.green, COLORS.greenText) },
    ],
  });
  for (const n of [INV.minimum, INV.critical]) {
    inv.dataValidations.add(`${col(INV_COLUMNS, n)}2:${col(INV_COLUMNS, n)}${MAX_ROWS}`, {
      type: "whole", operator: "between", formulae: [0, 1000000], allowBlank: false, showErrorMessage: true, errorStyle: "stop",
      errorTitle: "Invalid level", error: "Enter a whole number from 0 upwards.",
      showInputMessage: true, promptTitle: n, prompt: "Editable here. Synced to the app within seconds.",
    });
  }
  inv.getCell(1, INV_COLUMNS.indexOf(INV.quantity) + 1).note = "Read-only. Total of all stores. Stock is changed only in the app.";
  inv.getCell(1, INV_COLUMNS.indexOf(INV.lastAdded) + 1).note = "Who last added stock: name · quantity · store · date and time (Oman).";
  inv.getCell(1, INV_COLUMNS.indexOf(INV.lastRemoved) + 1).note = "Who last removed stock: name · quantity · store · date and time (Oman).";
  inv.getCell(1, INV_COLUMNS.indexOf(INV.status) + 1).note = "Calculated: Out of Stock ≤ 0, Critical ≤ critical level, Low ≤ minimum level, otherwise Healthy.";

  // ------------------------------------------------------------ Stock by Store
  const sbs = wb.addWorksheet(SHEETS.storeStock, { properties: { tabColor: { argb: "FF0EA5E9" } }, views: [{ state: "frozen", ySplit: 1 }] });
  reportTable(sbs, TABLES.storeStock, REPORT_COLUMNS.storeStock, { text: [SBS.barcode, SBS.partNumber],
    widths: { [SBS.store]: 24, [SBS.name]: 34, [SBS.barcode]: 17, [SBS.partNumber]: 16, [SBS.category]: 16, [SBS.quantity]: 12, [SBS.unit]: 8, [SBS.total]: 12, [SBS.status]: 14 } });
  { const c = col(REPORT_COLUMNS.storeStock, SBS.status); stockStatusRules(sbs, `${c}2:${c}${MAX_ROWS * 4}`); }

  // -------------------------------------------------------- Low & Out of Stock
  const low = wb.addWorksheet(SHEETS.lowStock, { properties: { tabColor: { argb: "FFDC2626" } }, views: [{ state: "frozen", ySplit: 1 }] });
  reportTable(low, TABLES.lowStock, REPORT_COLUMNS.lowStock, { text: [LOW.barcode, LOW.partNumber],
    widths: { [LOW.status]: 14, [LOW.name]: 34, [LOW.barcode]: 17, [LOW.partNumber]: 16, [LOW.quantity]: 12, [LOW.minimum]: 11, [LOW.critical]: 11,
      [LOW.unit]: 8, [LOW.stores]: 36, [LOW.lastRemoved]: 44 } });
  { const c = col(REPORT_COLUMNS.lowStock, LOW.status); stockStatusRules(low, `${c}2:${c}${MAX_ROWS}`); }

  // ------------------------------------------------------- Transaction History
  const hist = wb.addWorksheet(SHEETS.history, { properties: { tabColor: { argb: "FF475569" } }, views: [{ state: "frozen", ySplit: 1 }] });
  reportTable(hist, TABLES.history, REPORT_COLUMNS.history, { text: [HIST.barcode, HIST.partNumber, HIST.reference],
    widths: { [HIST.id]: 11, [HIST.at]: 17, [HIST.type]: 10, [HIST.name]: 30, [HIST.barcode]: 16, [HIST.partNumber]: 14, [HIST.quantity]: 9,
      [HIST.change]: 9, [HIST.before]: 9, [HIST.after]: 9, [HIST.unit]: 7, [HIST.fromStore]: 18, [HIST.fromLocation]: 28, [HIST.toStore]: 18,
      [HIST.toLocation]: 28, [HIST.user]: 18, [HIST.reference]: 16, [HIST.notes]: 30, [HIST.source]: 11, [HIST.offline]: 18, [HIST.undoOf]: 12 } });
  {
    const c = col(REPORT_COLUMNS.history, HIST.change);
    hist.addConditionalFormatting({ ref: `${c}2:${c}1048576`, rules: [
      { type: "cellIs", operator: "greaterThan", formulae: [0], style: dxf(COLORS.green, COLORS.greenText), priority: 1 },
      { type: "cellIs", operator: "lessThan", formulae: [0], style: dxf(COLORS.red, COLORS.redText), priority: 2 },
    ] });
    hist.getCell(1, REPORT_COLUMNS.history.indexOf(HIST.at) + 1).note = "Server time of the movement, shown in Oman time (Asia/Muscat).";
    hist.getCell(1, REPORT_COLUMNS.history.indexOf(HIST.offline) + 1).note = "Only for actions done offline on a phone: when the technician did it. The official time is Date & Time.";
  }

  if (inbox) {
  // ------------------------------------------------------- Stock Transactions
  const tx = wb.addWorksheet(SHEETS.transactions, { properties: { tabColor: { argb: "FFF59E0B" } }, views: [{ state: "frozen", ySplit: 1 }] });
  tx.addTable({
    name: TABLES.transactions, ref: "A1", headerRow: true, totalsRow: false,
    style: { theme: "TableStyleLight9", showRowStripes: true },
    columns: TX_COLUMNS.map((name) => ({ name, filterButton: true })),
    rows: [TX_COLUMNS.map(() => null)],
  });
  header(tx, TX_COLUMNS, { system: [TX.status, TX.id, TX.processedAt] });
  const txw = { [TX.code]: 24, [TX.type]: 10, [TX.quantity]: 10, [TX.location]: 30, [TX.reference]: 18, [TX.notes]: 28, [TX.date]: 17,
    [TX.submittedBy]: 26, [TX.status]: 48, [TX.id]: 38, [TX.processedAt]: 18 };
  TX_COLUMNS.forEach((n, i) => { tx.getColumn(i + 1).width = txw[n] ?? 14; });
  for (const n of [TX.code, TX.reference, TX.id]) tx.getColumn(TX_COLUMNS.indexOf(n) + 1).numFmt = "@";
  tx.getColumn(TX_COLUMNS.indexOf(TX.date) + 1).numFmt = "yyyy-mm-dd hh:mm";
  const tr = (n) => `${col(TX_COLUMNS, n)}2:${col(TX_COLUMNS, n)}${MAX_ROWS}`;
  tx.dataValidations.add(tr(TX.type), { type: "list", allowBlank: true, formulae: ['"ADD,REMOVE"'], showErrorMessage: true, errorStyle: "stop",
    errorTitle: "Invalid type", error: "Type must be ADD or REMOVE." });
  tx.dataValidations.add(tr(TX.quantity), { type: "whole", operator: "between", formulae: [1, 1000000], allowBlank: true, showErrorMessage: true,
    errorStyle: "stop", errorTitle: "Invalid quantity", error: "Quantity must be a whole number of at least 1." });
  tx.dataValidations.add(tr(TX.location), { type: "list", allowBlank: true, formulae: [listRef("A")], showErrorMessage: true, errorStyle: "warning",
    errorTitle: "Unknown location", error: "Choose a location from the list (leave empty for the product's default location)." });
  tx.dataValidations.add(tr(TX.submittedBy), { type: "list", allowBlank: true, formulae: [listRef("F")], showErrorMessage: true, errorStyle: "warning",
    errorTitle: "Unknown user", error: "Use the email you sign in to the inventory app with." });
  tx.dataValidations.add(tr(TX.date), { type: "date", operator: "greaterThan", formulae: [new Date(2000, 0, 1)], allowBlank: true, showErrorMessage: true,
    errorStyle: "warning", errorTitle: "Invalid date", error: "Enter a date (leave empty to use the processing time)." });
  statusRules(tx, tr(TX.status));
  tx.getCell(1, TX_COLUMNS.indexOf(TX.code) + 1).note = "Barcode (EAN-13, UPC…), part number or SKU of an existing product.";
  tx.getCell(1, TX_COLUMNS.indexOf(TX.status) + 1).note = "Written by the sync. ✅ applied, ❌ rejected (fix the row, then clear Transaction ID to resubmit).";
  tx.getCell(1, TX_COLUMNS.indexOf(TX.id) + 1).note = "Written by the sync. Guarantees each row is applied exactly once. Do not copy or edit.";

  // ------------------------------------------------------------- New Products
  const np = wb.addWorksheet(SHEETS.newProducts, { properties: { tabColor: { argb: "FF7C3AED" } }, views: [{ state: "frozen", ySplit: 1 }] });
  np.addTable({
    name: TABLES.newProducts, ref: "A1", headerRow: true, totalsRow: false,
    style: { theme: "TableStyleLight12", showRowStripes: true },
    columns: NP_COLUMNS.map((name) => ({ name, filterButton: true })),
    rows: [NP_COLUMNS.map(() => null)],
  });
  header(np, NP_COLUMNS, { system: [NP.status, NP.id, NP.processedAt] });
  NP_COLUMNS.forEach((n, i) => { np.getColumn(i + 1).width = n === NP.status ? 48 : n === NP.id ? 38 : n === NP.name ? 30 : 16; });
  for (const n of [NP.barcode, NP.partNumber, NP.id]) np.getColumn(NP_COLUMNS.indexOf(n) + 1).numFmt = "@";
  const nr = (n) => `${col(NP_COLUMNS, n)}2:${col(NP_COLUMNS, n)}${MAX_ROWS}`;
  np.dataValidations.add(nr(NP.category), { type: "list", allowBlank: true, formulae: [listRef("B")], showErrorMessage: true, errorStyle: "stop",
    errorTitle: "Unknown category", error: "Choose a category from the list." });
  np.dataValidations.add(nr(NP.location), { type: "list", allowBlank: true, formulae: [listRef("A")], showErrorMessage: true, errorStyle: "stop",
    errorTitle: "Unknown location", error: "Choose a location from the list." });
  np.dataValidations.add(nr(NP.unit), { type: "list", allowBlank: true, formulae: [listRef("C")], showErrorMessage: true, errorStyle: "warning",
    errorTitle: "Unit", error: "Choose a unit from the list or type a new one." });
  np.dataValidations.add(nr(NP.supplier), { type: "list", allowBlank: true, formulae: [listRef("E")], showErrorMessage: true, errorStyle: "stop",
    errorTitle: "Unknown supplier", error: "Choose a supplier from the list (add new suppliers in the app)." });
  np.dataValidations.add(nr(NP.submittedBy), { type: "list", allowBlank: true, formulae: [listRef("F")], showErrorMessage: true, errorStyle: "warning",
    errorTitle: "Unknown user", error: "Use the email you sign in to the inventory app with." });
  for (const n of [NP.initialQuantity, NP.minimum, NP.critical]) {
    np.dataValidations.add(nr(n), { type: "whole", operator: "between", formulae: [0, 1000000], allowBlank: true, showErrorMessage: true,
      errorStyle: "stop", errorTitle: "Invalid number", error: "Enter a whole number from 0 upwards." });
  }
  statusRules(np, nr(NP.status));

  // -------------------------------------------------------------------- Lists
  const lists = wb.addWorksheet(SHEETS.lists, { state: "hidden" });
  ["Locations", "Categories", "Units", "Types", "Suppliers", "Users"].forEach((h, i) => {
    lists.getCell(1, i + 1).value = h; lists.getCell(1, i + 1).font = { bold: true }; lists.getColumn(i + 1).width = 36;
  });
  const L = opts.lists ?? {};
  const put = (c, values = []) => values.slice(0, LIST_ROWS).forEach((v, i) => { lists.getCell(i + 2, c).value = v; });
  put(1, L.locations); put(2, L.categories); put(3, L.units ?? ["pcs", "box", "set", "m", "kg", "l", "pack", "roll", "pair"]);
  put(4, ["ADD", "REMOVE"]); put(5, L.suppliers); put(6, L.users);

  }

  // --------------------------------------------------------------------- Help
  const help = wb.addWorksheet(SHEETS.help, { views: [{ showGridLines: false }] });
  help.getColumn(1).width = 120;
  [
    ["Inventory workbook — how to read it", true],
    ["", false],
    ["This workbook is a REPORT. The inventory app (database) is the only source of truth and updates it automatically.", false],
    ["Stock is added or removed ONLY in the app: open the app → scan the barcode → ADD or REMOVE → quantity → confirm.", false],
    ["The app records who did it, the server time and the store automatically. Changes typed into this workbook are not used.", false],
    ["", false],
    ["Sheets", true],
    ["Dashboard — totals, number of healthy / low / critical / out-of-stock items, and stock per store.", false],
    ["Inventory — every item with its total quantity, thresholds, status and who last added / removed it (name · quantity · store · time).", false],
    ["Stock by Store — quantity of each item in each store.", false],
    ["Low & Out of Stock — items to reorder, most urgent first, with where stock is still available.", false],
    ["Transaction History — every stock movement ever made, newest at the bottom. It is append-only and never deleted.", false],
    ["", false],
    ["Colours", true],
    ["Green = healthy · Yellow = low (at or below minimum) · Red = critical (at or below critical level) · Dark red = out of stock.", false],
    ["All dates and times are Oman time (Asia/Muscat).", false],
    ["", false],
    ["طريقة القراءة (عربي)", true],
    ["هذا الملف تقرير فقط ويتم تحديثه تلقائيًا من تطبيق المخزون. قاعدة البيانات هي المصدر الوحيد للبيانات.", false],
    ["إضافة أو سحب المخزون تتم من التطبيق فقط: افتح التطبيق ← امسح الباركود ← إضافة أو سحب ← الكمية ← تأكيد.", false],
    ["يسجل التطبيق اسم المستخدم ووقت الخادم والمخزن تلقائيًا. أي تعديل يُكتب في هذا الملف لا يُستخدم.", false],
    ["الألوان: أخضر = جيد، أصفر = منخفض، أحمر = حرج، أحمر داكن = نفد المخزون. جميع الأوقات بتوقيت عُمان.", false],
    ...(inbox ? [
      ["", false],
      ["Excel input (turned on by an admin)", true],
      ["The 'Stock Transactions' and 'New Products' sheets are accepted while an admin keeps Excel input turned on. Each row is validated and applied once; the result appears in 'Processing Status'.", false],
    ] : []),
  ].forEach(([t, bold], i) => {
    const c = help.getCell(i + 1, 1);
    c.value = t; c.font = { bold, size: bold ? 13 : 11 }; c.alignment = { wrapText: true };
  });

  return Buffer.from(await wb.xlsx.writeBuffer());
}
