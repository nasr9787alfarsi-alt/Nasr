// Workbook layout shared by the template generator, the sync engine, the
// Graph mock used in tests and the live verification script.
// Columns are located by HEADER NAME at runtime, so users may reorder columns.

export const SHEETS = {
  dashboard: "Dashboard",
  inventory: "Inventory",
  transactions: "Stock Transactions",
  newProducts: "New Products",
  lists: "Lists",
  help: "Help",
};

export const TABLES = {
  inventory: "Inventory",
  transactions: "StockTransactions",
  newProducts: "NewProducts",
};

/** Inventory (app-managed; only the threshold columns are editable). */
export const INV = {
  name: "Product Name",
  barcode: "Barcode",
  partNumber: "Part Number",
  category: "Category",
  location: "Location",
  quantity: "Current Quantity",
  minimum: "Minimum Stock Level",
  critical: "Critical Stock Level",
  unit: "Unit",
  supplier: "Supplier",
  updated: "Last Updated",
  status: "Stock Status",
  id: "Product ID",
};
export const INV_COLUMNS = Object.values(INV);
export const INV_EDITABLE = [INV.minimum, INV.critical];

/** Stock Transactions (user input + system columns). */
export const TX = {
  code: "Barcode or Part Number",
  type: "Type",
  quantity: "Quantity",
  location: "Location",
  reference: "Reference Number",
  notes: "Notes",
  date: "Transaction Date",
  submittedBy: "Submitted By",
  status: "Processing Status",
  id: "Transaction ID",
  processedAt: "Processed At",
};
export const TX_COLUMNS = Object.values(TX);
export const TX_INPUTS = [TX.code, TX.type, TX.quantity, TX.location, TX.reference, TX.notes, TX.submittedBy];

/** New Products (user input + system columns). */
export const NP = {
  name: "Product Name",
  barcode: "Barcode",
  partNumber: "Part Number",
  category: "Category",
  location: "Location",
  initialQuantity: "Initial Quantity",
  minimum: "Minimum Stock Level",
  critical: "Critical Stock Level",
  unit: "Unit",
  supplier: "Supplier",
  submittedBy: "Submitted By",
  status: "Processing Status",
  id: "Request ID",
  processedAt: "Processed At",
};
export const NP_COLUMNS = Object.values(NP);
export const NP_INPUTS = [NP.name, NP.barcode, NP.partNumber, NP.category, NP.location, NP.initialQuantity,
  NP.minimum, NP.critical, NP.unit, NP.supplier, NP.submittedBy];

export const STATUS_TEXT = {
  healthy: "Healthy",
  low: "Low",
  critical: "Critical",
  out: "Out of Stock",
};

/** Calculated "Stock Status" — Excel recomputes it instantly when thresholds change. */
export const STATUS_FORMULA =
  `=IF([@[${INV.quantity}]]<=0,"${STATUS_TEXT.out}",` +
  `IF(AND([@[${INV.critical}]]>0,[@[${INV.quantity}]]<=[@[${INV.critical}]]),"${STATUS_TEXT.critical}",` +
  `IF(AND([@[${INV.minimum}]]>0,[@[${INV.quantity}]]<=[@[${INV.minimum}]]),"${STATUS_TEXT.low}","${STATUS_TEXT.healthy}")))`;

/** Same rule in JS (mirror of stock_status() in SQL). */
export function statusText(qty, min, crit) {
  if (qty <= 0) return STATUS_TEXT.out;
  if (crit > 0 && qty <= crit) return STATUS_TEXT.critical;
  if (min > 0 && qty <= min) return STATUS_TEXT.low;
  return STATUS_TEXT.healthy;
}

export const COLORS = {
  green: "FFC6EFCE", greenText: "FF006100",
  yellow: "FFFFEB9C", yellowText: "FF9C5700",
  red: "FFFFC7CE", redText: "FF9C0006",
  grey: "FFD9D9D9", greyText: "FF404040",
  header: "FF1F2937",
};

/** Processing-status prefixes written by the sync (and coloured by CF). */
export const MARK = {
  applied: "✅",
  rejected: "❌",
  processing: "⏳",
  warning: "⚠️",
  incomplete: "✏️",
};

export const LIST_ROWS = 2000; // rows reserved on the Lists sheet for dropdowns
