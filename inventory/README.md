# Inventory — Warehouse Inventory Management with Barcode Scanning

A production-ready inventory system for a store or warehouse, built mobile-first:
scan a real product barcode (EAN-13, EAN-8, UPC-A, UPC-E, Code 128, Code 39, QR) with the
phone camera, see the stock instantly, and add / remove / transfer with two taps.
Every change is transaction-safe, attributed to a user and written to an append-only audit log.

> **ملخص بالعربية:** نظام مخزون حقيقي (ليس Demo) يعمل من الجوال والكمبيوتر. يقرأ الباركود التجاري
> (خصوصًا EAN-13) بكاميرا الجوال على iPhone وAndroid، ويسجل كل عملية إضافة/إخراج/نقل باسم المستخدم
> ووقتها في قاعدة بيانات PostgreSQL (Supabase). عمليات المخزون تتم داخل قاعدة البيانات نفسها
> بقفل للصف ومفتاح منع التكرار، فلا يمكن أن يصبح المخزون سالبًا ولا يمكن تسجيل نفس المسح مرتين.
> خطوات التشغيل بالتفصيل في الأقسام 2 إلى 9 أدناه.
> **ربط Microsoft Excel (القسم 16):** مزامنة باتجاهين مع ملف Excel في OneDrive/SharePoint — إضافة وصرف المخزون وإنشاء
> المنتجات بكتابة صفوف في Excel، وكل صف يتحول إلى حركة مخزون موثقة باسم المستخدم ولا يُطبَّق أكثر من مرة. قاعدة البيانات
> تبقى المصدر الأساسي للحقيقة، والكميات في Excel لا تُعدَّل مباشرة.

---

## 1. What you get

| Area | Features |
|---|---|
| **Scanner** | Live camera scanner with scan frame, beep + vibration + green flash, torch & zoom (when the phone supports it), camera switch, *scan from photo* fallback, manual input (also works with USB/Bluetooth scanners). Native `BarcodeDetector` on Android Chrome, **ZXing-C++ WebAssembly** on iPhone Safari / everything else (self-hosted, works offline). Check-digit validation and double-read confirmation for 1D codes. |
| **Scan workflow** | Product found → big **ADD STOCK / REMOVE / TRANSFER / VIEW DETAILS** buttons. Unknown barcode → **UNKNOWN BARCODE → CREATE PRODUCT** with the barcode pre-filled and locked. |
| **Quick Scan mode** | Pick REMOVE or ADD and a quantity, then scan item after item. The same label is only counted again after it has *left the camera view* — holding the phone still never double-counts. Per-scan **Undo**. |
| **Products** | Image (camera upload, compressed on device), name, SKU, barcode (+ type), category, location, min stock, purchase/selling price, supplier, unit, notes. Status 🟢 In Stock / 🟡 Low Stock / 🔴 Out of Stock. Duplicate barcode detection ("This barcode already belongs to …"). Archive instead of delete when history exists. |
| **Locations** | Tree: Warehouse → Rack → Shelf → Bin. Stock is tracked **per location**, so transfers are real. *Quick setup* creates e.g. Racks A–D × Shelves 01–05 in one click. |
| **Stock movements** | INITIAL / ADD / REMOVE / TRANSFER / ADJUST / RECEIVE with before → after, user, time, from/to, reason, notes. Filters: today / week / month / custom, by action, by user, search. |
| **Alerts** | Low/out-of-stock notifications created when a product *crosses* the threshold (no spam), bell badge, dashboard warning, restock list. |
| **Restock / purchasing** | Draft → Ordered → Received / Cancelled. Partial deliveries. Receiving updates stock automatically (RECEIVE movements). |
| **Reports & export** | Inventory, Low Stock (with suggested order qty), Movements, Product Activity (most removed today / 7 / 30 days), Inventory Value (by category). **CSV, Excel (.xlsx), PDF** (print-to-PDF, Arabic-safe). |
| **Labels** | Print barcode labels (50×30, 40×25, 70×40, A4 3×8). Manufacturer barcodes are printed unchanged; products without one get an internal Code 128 (or QR). |
| **Users** | Admin / Manager / Employee with database-enforced permissions. Self sign-up → pending approval, or admin creates accounts. |
| **Audit log** | Append-only. "Ahmed removed 2 units from Samsung Cable — before 25, after 23". Also product, user, location, settings changes with before/after values. |
| **PWA** | Installable ("Add to Home Screen"), app shell cached, offline queue for add/remove. |
| **Microsoft Excel sync** | Two-way sync with an Excel workbook in OneDrive / SharePoint (Microsoft Graph). Staff add/remove stock and create products by typing rows in Excel; every row becomes a normal, validated, audited stock movement. App changes appear in Excel within seconds. Colour-coded Inventory sheet + Dashboard. Section 16. |
| **Dashboard & analytics** | KPIs (products, units, low / critical / out, expiring), stock-health bar, units in/out chart, most-used products, status by category — filterable by location, category and period. |
| **Stock levels** | Minimum **and critical** level per product: 🟢 Healthy / 🟡 Low / 🔴 Critical / ⚫ Out of stock. Alerts when a product crosses into a worse status. |
| **Restock recommendations** | Usage-based (avg/day over 14–90 days), days of stock left, already-on-order quantities; one click creates draft orders per supplier. |
| **Stock-takes** | Cycle counts per location/category, by scanning or typing, blind counts, review differences, apply as audited adjustments. |
| **Part numbers & expiry** | Search and scan by barcode, SKU **or part number**; expiry dates with warnings N days ahead. |
| **Roles & permissions** | 19 fine-grained permissions, configurable per role by the admin (Permissions page) and enforced in the database. |
| **Backups** | Nightly full backup (gzipped JSON) to private storage with retention; manual backup & download. Section 17. |

---

## 2. Architecture (and why)

```
Phone / PC browser ──► Next.js 15 app (React, Tailwind, PWA)
                          │  supabase-js (user's JWT)          ┌──────────────────────────┐
                          └─────────────────────────────────► │ Supabase                 │
                                                               │  Auth (email/password)   │
   /api/users (server, service role: create user / reset pw)  │  PostgreSQL + RLS        │
                                                               │  Storage (product images)│
                                                               └──────────────────────────┘
```

* **Next.js 15 + TypeScript + Tailwind** — one codebase for phone and desktop, deploys to Vercel in minutes.
* **Supabase (PostgreSQL + Auth + RLS + Storage)** — real database, real auth, policies enforced *in the database*, not just in the UI.
* **Stock can only change through SQL functions** (`stock_add`, `stock_remove`, `stock_transfer`, `stock_adjust`, `stock_undo`, `restock_receive`, `product_create`). They:
  1. lock the product row (`SELECT … FOR UPDATE`) → concurrent updates are serialized, no race conditions;
  2. honour an **idempotency key** (`request_id`) → double taps, retries and offline replays never apply twice;
  3. refuse negative stock (unless an admin explicitly enables it);
  4. write the `stock_movements` row and the `audit_log` row **in the same transaction**.
  The `current_stock` column is not writable by any app user (column-level privileges), and movements/audit rows can never be updated or deleted.
* **Barcode identity**: a generated `barcode_normalized` column with a unique index treats UPC-A `036000291452`, EAN-13 `0036000291452` and its UPC-E form as the same product, so duplicates are impossible.

---

## 3. Run it locally

Requirements: **Node.js 20+** and a free **Supabase** project (https://supabase.com).

```bash
cd inventory
npm install                 # also copies the scanner WASM into public/wasm
cp .env.example .env.local  # then fill in the values (section 5)
npm run dev                 # http://localhost:3000
```

---

## 4. Set up the database

Create a Supabase project, then apply the SQL files in `supabase/migrations/` **in order**:

1. `20261204000001_schema.sql` — tables, views, triggers, audit
2. `20261204000002_stock_functions.sql` — transaction-safe stock functions, search, reports
3. `20261204000003_security.sql` — Row Level Security + privileges
4. `20261204000004_storage.sql` — `product-images` storage bucket + policies
5. `20261204000005_advanced_inventory.sql` — permissions matrix, part numbers, critical levels, expiry, stock-takes, recommendations, analytics, backups
6. `20261204000006_excel_sync.sql` — Excel sync state, inbox, issues, engine functions

Upgrading an existing installation: apply only 5 and 6 — they keep all data and existing behaviour (the old "employees can create products" setting stays in sync with the new matrix).

**Option A — SQL Editor (easiest):** Supabase dashboard → *SQL Editor* → paste each file → *Run*.

**Option B — command line:**
```bash
# Project → Settings → Database → Connection string (URI)
export DATABASE_URL="postgresql://postgres:...@db.xxxx.supabase.co:5432/postgres"
for f in supabase/migrations/*.sql; do psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f "$f"; done
```
(Or with the Supabase CLI: `npx supabase init && npx supabase link --project-ref <ref> && npx supabase db push`.)

Default categories (Electrical, Tools, Cables, Spare Parts, Electronics, Safety, Other) are created; **no products or stock are seeded**.

**Auth settings** (dashboard → *Authentication*):
* *URL Configuration → Site URL*: your app URL (e.g. `https://inventory.example.com`, or `http://localhost:3000` while developing).
* *Providers → Email*: enabled. "Confirm email" can stay on (users confirm once) or be turned off for an internal tool.

---

## 5. Environment variables

| Variable | Where | Required | Purpose |
|---|---|---|---|
| `NEXT_PUBLIC_SUPABASE_URL` | Project → Settings → API → Project URL | ✅ | Supabase endpoint |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Project → Settings → API → `anon` `public` key | ✅ | Public client key (safe in the browser; RLS protects data) |
| `SUPABASE_SERVICE_ROLE_KEY` | Project → Settings → API → `service_role` key | optional | **Server only.** Lets admins/managers create users and reset passwords from the *Users* page. Never expose it with a `NEXT_PUBLIC_` prefix. |
| `NEXT_PUBLIC_ALLOW_SIGNUP` | — | optional (default `true`) | Show the "Create account" page. New accounts are inactive until approved. Set `false` once your team is onboarded. |
| `CRON_SECRET` | any random string ≥ 32 chars | for backups / Excel | Authenticates scheduled calls (`/api/cron/daily`, `/api/excel/sync`). Vercel Cron sends it automatically. |
| `APP_URL` | your public URL | for Excel | Microsoft sign-in redirect and change-notification webhook. |
| `MS_*`, `EXCEL_*` | see section 16 | for Excel | Microsoft Entra app and token-encryption key. |

`SUPABASE_SERVICE_ROLE_KEY` is also required for the Excel sync and backups (they run on the server).

---

## 6. Create the first admin

**The first account ever created automatically becomes an active Admin.** Every later account starts as an *inactive Employee* until an Admin/Manager approves it.

* **Via the app:** open `/signup`, create your account (confirm the email if confirmation is on), sign in.
* **Via the dashboard:** Supabase → *Authentication → Users → Add user* (tick *Auto Confirm*), then sign in to the app with that email/password.

To promote someone manually later (SQL editor):
```sql
update public.profiles set role = 'admin', active = true where email = 'someone@company.com';
```

Then: *Users* page → approve staff and set roles. *Settings* → company name, currency.

---

## 7. Add your first product

1. *Locations* → **Quick setup** (e.g. "Main Warehouse", racks `A-D`, 5 shelves).
2. Tap **SCAN** and point the camera at the product's barcode.
3. The app shows **UNKNOWN BARCODE** → **CREATE PRODUCT**. The barcode is already filled in (locked — tap the padlock only if you really need to change it).
4. Enter name, current quantity (recorded as an *INITIAL* movement), minimum stock, location, prices… → **Create product**.

Products without a manufacturer barcode: create them from *Products → Add product*, then on the product page tap **Generate internal barcode** (Code 128) and **Print label**.

---

## 8. Test the barcode scanner

* Open **Scan** on a phone (must be **HTTPS**, see section 9) and allow camera access.
* Point at any retail product — or at the barcode on a book/drink. Fill ~60–80 % of the frame width, hold steady; it beeps, vibrates (Android) and shows the product.
* Low light? Tap the ⚡ torch (Android Chrome). Blurry close-up on iPhone Pro models? Hold the phone ~15–20 cm away (the camera has a minimum focus distance).
* Camera unavailable? Use **Scan from photo** (📷 icon) or the **manual input** below the scanner (USB/Bluetooth handheld scanners also work there — they type the code + Enter).
* *Settings → Scanner* lets you force the decoder (Auto / Native / ZXing) per device for troubleshooting. The active decoder is shown in the corner of the camera view.

Automated verification (no phone needed):
```bash
npm run test:barcode   # renders EAN-13/EAN-8/UPC-A/UPC-E/Code128/Code39/QR, blurs/rotates/adds noise, decodes with the same engine
npm run test:e2e       # Chromium with a fake camera "filming" an EAN-13 label drives the real app end-to-end
```

---

## 9. Use it on your phone

Browsers only allow the camera on **HTTPS** (or `localhost`).

* **Easiest:** deploy (section 10) and open the HTTPS URL on the phone.
* **On your LAN while developing:** `npm run dev:https` (self-signed certificate) and open `https://<your-computer-ip>:3000`. Android Chrome lets you proceed past the warning; iPhone is easier with a tunnel such as `cloudflared tunnel --url http://localhost:3000` or `ngrok http 3000`, which gives you an HTTPS URL. Add that URL to Supabase *Auth → URL Configuration → Redirect URLs*.
* **Install as an app:** iPhone Safari → Share → **Add to Home Screen**. Android Chrome → ⋮ → **Install app**. It opens full-screen with its own icon; the SCAN button sits in the centre of the bottom bar.

---

## 10. Deploy to production

**Vercel (recommended):**
1. Push this repository to GitHub.
2. vercel.com → *New Project* → import the repo → **Root Directory: `inventory`**.
3. Add the environment variables from section 5 (including `SUPABASE_SERVICE_ROLE_KEY` if you want in-app user creation).
4. Deploy. Put the production URL into Supabase *Auth → URL Configuration* (Site URL + Redirect URLs).

**Any Node host / Docker / VPS:** `npm ci && npm run build && npm start` (port 3000) behind HTTPS (nginx/Caddy).

Production checklist:
* [ ] Migrations applied, first admin created.
* [ ] `NEXT_PUBLIC_ALLOW_SIGNUP=false` (or keep it and approve accounts) after onboarding.
* [ ] Supabase → *Database → Backups* (daily backups are included on paid plans; or schedule `pg_dump`).
* [ ] Settings → currency & company name.

---

## 11. Permissions

Since the advanced upgrade, permissions are **configurable** by the admin on the *Permissions* page (role × permission matrix: stock.add, stock.remove, stock.transfer, stock.adjust, stock.undo_any, products.create/edit/delete, locations.manage, suppliers.manage, restock.manage, reports.view, audit.view, stock_count.perform/manage/apply, excel.submit, excel.manage, backups.manage). Admins always have everything. The table below shows the **defaults**; Excel management, backups, adjustments, deleting products and applying stock-takes are admin-only by default.

| Action | Employee | Manager | Admin |
|---|:-:|:-:|:-:|
| Scan, view products/stock/movements/locations | ✅ | ✅ | ✅ |
| Add stock / Remove stock / Quick scan / Undo own scan (15 min) | ✅ | ✅ | ✅ |
| Create products from unknown barcode | setting | ✅ | ✅ |
| Edit products, manage locations & suppliers | | ✅ | ✅ |
| Transfer between locations | | ✅ | ✅ |
| Restock orders, receive deliveries | | ✅ | ✅ |
| Reports & export, audit log, barcode labels | | ✅ | ✅ |
| Approve / deactivate **employees** | | ✅ | ✅ |
| Manage managers & admins, change roles | | | ✅ |
| Stock adjustment (physical count, with reason) | | | ✅ |
| Delete / archive products, categories, settings | | | ✅ |

All of these are enforced by PostgreSQL (RLS policies, column privileges, role checks inside the functions) — the UI only hides what you cannot do anyway. The last active admin can never be demoted or deactivated.

---

## 12. Stock integrity & offline behaviour

* Stock never goes below zero unless *Settings → Allow negative stock* is turned on by an admin. Transfers never create negative stock regardless.
* Double click / double tap / network retry → the same `request_id` → applied once (tested with 25 simultaneous identical requests).
* Concurrent updates → row lock → exact arithmetic (tested: 60 simultaneous removals on 40 units → exactly 40 succeed, stock 0).
* **Offline:** the app shell and scanner keep working. Barcode lookups use a cached product list. **Add/Remove** actions are queued on the device with their idempotency key and sent when the connection returns; **the server re-validates each one** — if a removal is no longer possible (someone took the last unit meanwhile) it is *rejected and shown in Alerts*, never forced. Transfers, adjustments, receiving and product creation require a connection. A red banner shows when you are offline, and the top bar shows "N pending sync".

---

## 13. Tests

```bash
npm run typecheck      # TypeScript
npm test               # unit tests (barcode rules)
npm run test:barcode   # 88 decode checks: 7 symbologies × camera-like distortions
npm run test:db        # 95 SQL checks + 8 concurrency checks on a throw-away PostgreSQL
npm run test:excel     # 77 Excel-sync checks: real PostgreSQL + Graph MOCK (both directions, conflicts, loops, failures)
npm run test:e2e       # browser E2E: login, camera scan, remove, quick scan, offline sync, permissions, create, duplicates,
                       # dashboard charts, stock-take, permission matrix, recommendations, Excel & backups pages
npm run test:all       # everything
npm run excel:verify-live   # against a REAL Microsoft 365 workbook (needs MS_GRAPH_ACCESS_TOKEN) — section 16.8
```
`test:db` / `test:e2e` need PostgreSQL 15+ binaries (`initdb`, `pg_ctl`, `psql`) and `ffmpeg`; `test:e2e` also needs Playwright's Chromium. The E2E suite uses a small test-only stand-in for the Supabase HTTP API (`tests/e2e/supabase-stub-server.mjs`) backed by a real PostgreSQL with the real migrations, so RLS and stock functions run exactly as in production.

Covered: EAN-13 / EAN-8 / UPC-A / UPC-E / Code 128 / Code 39 / QR decoding; 100 − 1 = 99; 100 − 25 = 75; min 10 & stock 9 → LOW STOCK; 0 → OUT OF STOCK; duplicate barcode (incl. UPC-A vs EAN-13 form) and SKU rejected; concurrent removals; idempotent retries; employee cannot transfer/adjust/delete/manage users/read audit; inactive users see nothing; anonymous access denied; ledger invariants (`current_stock = Σ locations = Σ movements`).

---

## 14. Project structure

```
inventory/
├── supabase/migrations/      SQL: schema, stock functions, RLS, storage
├── src/
│   ├── app/(auth)/           login, signup
│   ├── app/(app)/            dashboard, scan, scan/quick, products, movements, locations,
│   │                         categories, suppliers, restock, reports, labels, alerts,
│   │                         users, audit, settings
│   ├── app/api/users/        server route (service role) for user creation / password reset
│   ├── app/api/excel/        sync, nudge, webhook, setup, connect/callback, disconnect, rebuild, template
│   ├── app/api/cron/daily/   nightly backup + expiry scan
│   ├── app/api/backups/      manual backup, signed download
│   ├── server/excel/         Graph client, auth (PKCE / client credentials, token encryption),
│   │                         workbook template, sync engine, runtime wiring
│   ├── server/backup.mjs     backup export + retention
│   ├── components/scanner/   BarcodeScanner (camera, ROI decoding, feedback, torch/zoom)
│   ├── components/           UI kit, stock action sheet, product form, tables…
│   └── lib/                  barcode engine, Supabase clients, queries, stock ops, offline queue, export
├── public/sw.js              service worker (app shell cache)
├── scripts/excel-worker.mjs  long-running sync worker (alternative to per-minute cron)
└── tests/                    unit, barcode, db (SQL + concurrency), excel (sync engine), e2e
```

## 15. Ready for later

The schema already separates *locations* (multi-warehouse = several top-level warehouse locations), *suppliers*, *restock orders/items* (purchase orders) and an immutable movement ledger with typed movements — sales, customers, invoices or POS can be added as new movement sources without changing how stock works. Notifications are rows in a table, so WhatsApp/e-mail delivery can be added with a Supabase Edge Function or database webhook on `notifications` inserts.

---

## 16. Microsoft Excel integration

> **Status:** the sync engine is covered by 77 automated checks against a Microsoft Graph **mock**, and by a
> live-verification script (`npm run excel:verify-live`) that runs the same scenarios against a **real**
> Microsoft 365 workbook. See 16.8 for the live-verification status of this release.

### 16.1 How it works

```
 Excel (OneDrive / SharePoint)                    Next.js server                     Supabase (source of truth)
 ┌───────────────────────────┐   Microsoft Graph   ┌──────────────────────┐   service role   ┌────────────────────────┐
 │ Dashboard  (KPIs, formulas)│ ◄────────────────► │ sync engine          │ ───────────────► │ excel_* tables          │
 │ Inventory  (app-managed)   │   read tables,     │  • lease (1 at a time)│   SQL functions  │ stock_add / stock_remove│
 │ Stock Transactions (inbox) │   write only       │  • claim → apply →    │   (same rules as │ product_create …        │
 │ New Products       (inbox) │   changed cells    │    write back status  │    the app)      │ stock_movements, audit  │
 │ Help, Lists (dropdowns)    │                    └──────────────────────┘                  └────────────────────────┘
 └───────────────────────────┘     triggers: app change (nudge) · Graph webhook · cron / worker · "Sync now"
```

* **Supabase stays the source of truth.** Excel is an input/output surface. Quantities in Excel are never read back as truth.
* **Excel → app:** a row in *Stock Transactions* (Barcode or Part Number, ADD/REMOVE, Quantity, Location, Reference, Notes, Submitted By) is
  1. *claimed*: a Transaction ID (UUID) is written into the row and read back to make sure it landed on that row;
  2. registered in `excel_transactions` (the UUID is also the movement's idempotency key);
  3. applied through the **same SQL functions as the app** (`stock_add` / `stock_remove`), **as the submitting user, with that user's permissions** (`excel.submit` + `stock.add`/`stock.remove`). Never negative, archived products refused, unknown codes refused;
  4. answered in the row: ✅ applied (with before → after), ❌ rejected (with the reason), ⚠️ warnings.
  A row is applied **once** — ever. Re-running, retries after a crash, copying a row with its Transaction ID, editing a processed row: none of them can apply it again (edits after processing are flagged ⚠️ and logged).
* **New Products** rows create products (`product_create`, duplicate barcode / part-number checks, initial quantity as an INITIAL movement).
* **App → Excel:** every product change bumps a version; the engine rewrites only the Inventory rows (and only the cells) that changed, adds rows for new products, removes rows of deleted ones. After a stock change in the app, the browser *nudges* the server, so Excel is updated within seconds.
* **Inventory sheet protection:** typing over *Current Quantity* (or any app-managed column) is **reverted** at the next sync and logged as an issue — stock only changes through transactions. *Minimum / Critical Stock Level* may be edited in Excel (configurable); if both sides changed, the app wins and the conflict is logged.
* **No loops:** the engine remembers exactly what it wrote; unchanged rows are never rewritten, and the Dashboard "last sync" cell is only written when something changed.
* **Failures:** Graph throttling (429) and 5xx are retried with `Retry-After`/exponential back-off. A failed cycle keeps everything pending on both sides, backs off (15 s → 10 min), raises a notification after 3 failures (or at once for an authorization failure) and resumes automatically. Rows typed while the connection was down are processed afterwards, in order.
* **Settle time:** a new row is only processed after it has been unchanged for *N* seconds (default 8) so half-typed rows are not applied; rows left incomplete for 90 s get ⚠️ "missing …".

### 16.2 Microsoft requirements

You need a **Microsoft Entra ID app registration** (free) — <https://entra.microsoft.com> → *App registrations* → *New registration*.

| | **Delegated** (recommended, simplest) | **Application** (unattended, Microsoft 365 business only) |
|---|---|---|
| Works with | personal OneDrive **and** Microsoft 365 work/school | Microsoft 365 work/school (OneDrive for Business / SharePoint) |
| Supported account types | "Accounts in any organizational directory and personal Microsoft accounts" (or your tenant only) | your tenant only |
| Redirect URI | *Web*: `https://YOUR-APP/api/excel/callback` | — |
| API permissions (Microsoft Graph) | **Delegated**: `Files.ReadWrite`, `offline_access`, `openid`, `profile`, `User.Read` | **Application**: `Files.ReadWrite.All` (or the narrower `Sites.Selected` + a grant to one site), **admin consent** |
| Secret | *Certificates & secrets* → client secret | same |
| Env | `MS_AUTH_MODE=delegated`, `MS_TENANT_ID=common` (or tenant id), `MS_CLIENT_ID`, `MS_CLIENT_SECRET`, `EXCEL_TOKEN_ENCRYPTION_KEY` | `MS_AUTH_MODE=app`, `MS_TENANT_ID`, `MS_CLIENT_ID`, `MS_CLIENT_SECRET`, `MS_DRIVE_ID` |

`EXCEL_TOKEN_ENCRYPTION_KEY`: `openssl rand -base64 32`. In delegated mode the Microsoft **refresh token is stored encrypted (AES-256-GCM)** in the database and never sent to the browser; the client secret only lives in server env vars. The connecting account should be a dedicated/service mailbox if possible — the workbook lives in its OneDrive and can be shared with staff from there.

`MS_DRIVE_ID` (app mode): Graph Explorer → `GET https://graph.microsoft.com/v1.0/sites/{host}:/sites/{site}:/drive` → `id` (or `/users/{upn}/drive`).

### 16.3 Set it up

1. Apply the migrations (`…000005_advanced_inventory.sql`, `…000006_excel_sync.sql`), set the env vars above plus `SUPABASE_SERVICE_ROLE_KEY`, `APP_URL`, `CRON_SECRET`, deploy.
2. Sign in as admin → **Excel Sync** → *Connect Microsoft account* (delegated mode) → *Create sync workbook* (choose the OneDrive path).
   The workbook is created from the template and filled with the current inventory.
3. Optional: *Run Excel rows as* — a default user for rows without *Submitted By*. Otherwise each row must carry the e-mail of an active app user with the `excel.submit` permission.
4. Share the workbook with your staff from OneDrive / SharePoint (they do **not** need app accounts to *see* it; only rows signed with an app user's e-mail are accepted).

### 16.4 Keeping it running (latency)

| Direction | Trigger | Typical delay |
|---|---|---|
| App → Excel | nudge after every stock change | **2–10 s** |
| Excel → app | Graph change notification (needs public **https** `APP_URL`; auto-created and renewed) | ~10 s – 2 min (Microsoft batches drive notifications) |
| Excel → app | polling: `npm run excel:worker` (every 15 s) **or** a scheduler calling `GET /api/excel/sync` with `Authorization: Bearer $CRON_SECRET` every minute | ≤ 1 min |
| both | *Sync now* button | immediate |

`vercel.json` contains the nightly job only, because per-minute cron jobs need a paid Vercel plan. On Vercel Pro add
`{ "path": "/api/excel/sync", "schedule": "* * * * *" }`; elsewhere run `node --env-file=.env.local scripts/excel-worker.mjs` (safe to run several copies — the database lease allows one cycle at a time) or use any external cron.

### 16.5 Using the workbook

* **Inventory** — one row per product: Product ID, name, barcode, part number, category, location, quantity, min, critical, unit, supplier, **Stock Status** (Excel formula) and last update. Colours: 🟢 healthy, 🟡 low, 🔴 critical, ⚫ out of stock (conditional formatting). Only the two level columns are editable.
* **Stock Transactions** — type a row: barcode **or** part number **or** SKU, `ADD`/`REMOVE` (also `IN`/`OUT`, `إضافة`/`صرف`), whole quantity, optional location (dropdown), reference, notes, your e-mail in *Submitted By*. Leave *Processing Status*, *Transaction ID* and *Processed At* empty. To correct a ❌ row: fix it and clear its *Transaction ID* (or use *Retry* on the Excel page).
* **New Products** — name (+ barcode / part number / category / location / initial quantity / levels / unit / supplier).
* **Dashboard** — live KPIs calculated by Excel; **Help** — instructions in English and Arabic.

### 16.6 Security notes

* Graph credentials are server-only; the refresh token is encrypted at rest; OAuth uses PKCE + `state`; the webhook verifies a random `clientState` with a constant-time compare and never trusts notification content (it only triggers a re-read).
* All engine database functions are `service_role`-only; users see sync tables only with `excel.manage`.
* **Trust boundary:** Excel cannot prove who typed a row. *Submitted By* is checked against active app users and their permissions, but anyone who can edit the workbook can type a colleague's e-mail. Share the workbook only with people you would let record stock, keep OneDrive version history on, and review the *Recent rows* tab on the Excel page / audit log (every movement is tagged `source = excel` with the row's Transaction ID).

### 16.7 Troubleshooting & recovery

| Symptom | What to do |
|---|---|
| "Microsoft authorization failed" | *Reconnect* on the Excel page (refresh token revoked/expired, password change, or consent removed). Pending rows are processed after reconnecting. |
| "Workbook not found" | It was deleted or moved. *Create a new workbook* — already-processed rows are never applied twice. |
| Inventory sheet damaged (rows deleted, sorted, columns moved) | *Repair Inventory sheet* rewrites it from the database. Tables are found by name, so renamed/moved sheets are fine; renamed **tables or headers** are reported as layout issues. |
| Row stuck at ⏳ | It was claimed but the cycle was interrupted; the next cycle finishes it (idempotent). |
| Many ❌ rows | See the *Rejected rows* tab — each has the exact reason; *Retry* after fixing. |
| Excel shows a quantity you didn't expect | The database is right; the next sync rewrites the cell. The *Sync log* shows every cycle. |

### 16.8 Verifying against a real Microsoft 365 workbook

```bash
MS_GRAPH_ACCESS_TOKEN=<Graph Explorer access token with Files.ReadWrite> npm run excel:verify-live
```
This uses a throw-away local PostgreSQL (your Supabase project is not touched), creates `Inventory Sync Tests/Inventory Sync live test <time>.xlsx` in that account's OneDrive and checks: tables recognized by Excel, Stock Status and Dashboard formulas calculated by Excel, ADD/REMOVE from Excel, negative-stock rejection, app → Excel updates, critical status, reverted quantity edits, minimum-level edits, product creation, idempotency, two concurrent workers, invalid-token failure and recovery, and ledger = Excel. The workbook is kept so you can open it.

**This release:** the live verification has **not** been completed yet. The test environment could reach Microsoft Graph, but it had no valid access token, so no real workbook was created. Treat the Excel integration as *implemented and mock-tested, not yet verified on Microsoft 365* until `npm run excel:verify-live` passes with your account.

---

## 17. Backups & scheduled jobs

* `GET /api/cron/daily` (Bearer `CRON_SECRET`; scheduled in `vercel.json` at 02:17 UTC) — full backup of all business tables to the private `backups` storage bucket as gzipped JSON, deletes backups older than *Settings → Keep backups for* (the newest 3 are always kept), runs the expiry scan and trims the Excel sync log to 30 days.
* *Backups* page (admin / `backups.manage`): history, **Back up now**, download (short-lived signed link, audited).
* Restore: the file contains every row of every table (`{"tables": {"products": [...], ...}}`); load it into a fresh project with the migrations applied (`COPY`/`insert` per table in the listed order). Supabase's own daily database backups (paid plans) remain the primary disaster-recovery path; these files are an independent, portable copy.
