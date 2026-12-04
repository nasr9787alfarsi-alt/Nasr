#!/usr/bin/env node
// Verifies the Excel report workbook against a REAL Microsoft 365 tenant.
// Run it on the server that holds the credentials (never paste them in chat
// or commit them):
//
//   node --env-file=.env.local scripts/excel-verify-live.mjs
//
// Needs MS_AUTH_MODE=app, MS_TENANT_ID, MS_CLIENT_ID, MS_CLIENT_SECRET and
// MS_SHAREPOINT_SITE (or MS_DRIVE_ID) — see README section 16.2. It starts a
// throw-away PostgreSQL with all migrations + test data, creates a workbook
// "Inventory Report Tests/Inventory report live test <time>.xlsx" in the
// SharePoint library and runs the scenarios in tests/excel/live.test.mjs
// through the real sync engine. Your production database is never touched.
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const r = spawnSync("bash", [path.join(root, "tests/excel/run.sh")], {
  stdio: "inherit",
  env: { ...process.env, EXCEL_TEST_FILE: path.join(root, "tests/excel/live.test.mjs"), EXCEL_TEST_PGPORT: "55435", EXCEL_TEST_API: "54332" },
});
process.exit(r.status ?? 1);
