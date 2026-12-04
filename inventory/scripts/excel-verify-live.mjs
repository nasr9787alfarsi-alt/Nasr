#!/usr/bin/env node
// Verifies the Excel sync against a REAL Microsoft 365 / OneDrive workbook.
// Needs a Microsoft Graph access token with Files.ReadWrite (e.g. from Graph
// Explorer: https://developer.microsoft.com/graph/graph-explorer → Access token):
//
//   MS_GRAPH_ACCESS_TOKEN=eyJ0… npm run excel:verify-live
//
// It starts a throwaway PostgreSQL with all migrations + test data, creates a
// workbook "Inventory Sync Tests/Inventory Sync live test <time>.xlsx" in that
// account's OneDrive, and runs add/remove/reject/edit/new-product/concurrency/
// failure-recovery scenarios through the real sync engine. Your production
// database is never touched.
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const r = spawnSync("bash", [path.join(root, "tests/excel/run.sh")], {
  stdio: "inherit",
  env: { ...process.env, EXCEL_TEST_FILE: path.join(root, "tests/excel/live.test.mjs"), EXCEL_TEST_PGPORT: "55435", EXCEL_TEST_API: "54332" },
});
process.exit(r.status ?? 1);
