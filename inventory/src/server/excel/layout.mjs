// Workbook layout shared by the template generator, the sync engine, the
// Graph mock used in tests and the live verification script.
// Columns are located by HEADER NAME at runtime, so users may reorder columns.

export const SHEETS = {
  dashboard: "Dashboard",
  inventory: "Inventory",
  storeStock: "Stock by Store",
  lowStock: "Low & Out of Stock",
  history: "Transaction History",
  transactions: "Stock Transactions",
  newProducts: "New Products",
  lists: "Lists",
  help: "Help",
};

export const TABLES = {
  inventory: "Inventory",
  storeSummary: "StoreSummary",
  storeStock: "StockByStore",
  lowStock: "LowStock",
  history: "TransactionHistory",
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
  lastAdded: "Last Added",
  lastRemoved: "Last Removed",
  id: "Product ID",
};
export const INV_COLUMNS = Object.values(INV);
/** Columns added in P2: a workbook created before them still syncs without them. */
export const INV_OPTIONAL = [INV.lastAdded, INV.lastRemoved];
export const INV_EDITABLE = [INV.minimum, INV.critical];

/** Report tables (written by the app only; rewritten when their content changes). */
export const SUM = { store: "Store", items: "Items in Stock", quantity: "Total Quantity", lastMovement: "Last Movement (Oman time)" };
export const SBS = {
  store: "Store", name: "Product Name", barcode: "Barcode", partNumber: "Part Number", category: "Category",
  quantity: "Quantity in Store", unit: "Unit", total: "Total (all stores)", status: "Stock Status",
};
export const LOW = {
  status: "Stock Status", name: "Product Name", barcode: "Barcode", partNumber: "Part Number", quantity: "Total Quantity",
  minimum: "Minimum Stock Level", critical: "Critical Stock Level", unit: "Unit", stores: "Available In", lastRemoved: "Last Removed",
};
/** Transaction History: one row per stock movement, append-only, keyed by Movement ID. */
export const HIST = {
  id: "Movement ID", at: "Date & Time (Oman)", type: "Type", name: "Product Name", barcode: "Barcode", partNumber: "Part Number",
  quantity: "Quantity", change: "Change", before: "Stock Before", after: "Stock After", unit: "Unit",
  fromStore: "From Store", fromLocation: "From Location", toStore: "To Store", toLocation: "To Location",
  user: "User", reference: "Reference", notes: "Notes", source: "Source", offline: "Recorded Offline At (Oman)", undoOf: "Undo Of Movement",
};
export const REPORT_COLUMNS = {
  storeSummary: Object.values(SUM), storeStock: Object.values(SBS), lowStock: Object.values(LOW), history: Object.values(HIST),
};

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

/** Status colours: green healthy, yellow low, red critical, dark red out of stock. */
export const COLORS = {
  green: "FFC6EFCE", greenText: "FF006100",
  yellow: "FFFFEB9C", yellowText: "FF9C5700",
  red: "FFFFC7CE", redText: "FF9C0006",
  darkRed: "FFC00000", darkRedText: "FFFFFFFF",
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
