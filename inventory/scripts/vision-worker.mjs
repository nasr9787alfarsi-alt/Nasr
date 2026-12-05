#!/usr/bin/env node
// Photo-search indexing worker. Normally photos are indexed right after upload;
// this worker catches anything missed (server restart, model installed later)
// and removes files of deleted photos.
//
//   node --env-file=.env.local scripts/vision-worker.mjs            # keep running
//   node --env-file=.env.local scripts/vision-worker.mjs --once     # one pass (cron)
//   node --env-file=.env.local scripts/vision-worker.mjs --reindex  # after changing model settings
import { createServiceDb } from "../src/server/db.mjs";
import { emptyTrash, indexPending, queueReindex } from "../src/server/vision/store.mjs";
import { modelTag, visionAvailable } from "../src/server/vision/embed.mjs";

const POLL_MS = Math.max(10, Number(process.env.VISION_POLL_SECONDS ?? 30)) * 1000;
const once = process.argv.includes("--once");
const log = (m) => console.log(new Date().toISOString(), m);
const db = createServiceDb();

if (!(await visionAvailable())) {
  console.error("Image-search model not installed. Run: npm run vision:model");
  process.exit(1);
}
log(`model ${modelTag()}`);
if (process.argv.includes("--reindex")) log(`queued ${await queueReindex(db)} photos for re-indexing`);

let stopping = false;
for (const sig of ["SIGINT", "SIGTERM"]) process.on(sig, () => { stopping = true; });
do {
  try {
    let total = 0;
    for (;;) {
      const r = await indexPending(db, { limit: 25, log });
      total += r.indexed;
      if (r.skipped) { log(r.skipped); break; }
      if (r.indexed + r.failed === 0 || stopping) break;
    }
    const t = await emptyTrash(db);
    if (total || t.removed) log(`indexed ${total} photo(s), removed ${t.removed} file(s)`);
  } catch (e) {
    log(`error: ${e.message}`);
  }
  if (!once && !stopping) await new Promise((r) => setTimeout(r, POLL_MS));
} while (!once && !stopping);
process.exit(0);
