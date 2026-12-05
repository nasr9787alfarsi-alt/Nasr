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

## 12a. Stores, accountability and Oman time

* **Stores** are the top-level locations (Locations page → *Add store*); racks and shelves sit inside them.
* **Access:** everyone can *see* stock in every store. Stock can only be added, removed, transferred, counted or undone in the
  stores a user is assigned to.
  * Admins assign stores on the Users page (*Stores*). Managers can assign stores to employees.
  * *All stores* is for supervisors.
  * Users who existed before the upgrade keep access to all stores until an admin restricts them.
  * This is enforced inside PostgreSQL for every stock change, not only in the UI.
* **Simple flow:** open the app → scan → ADD / REMOVE → quantity → confirm. The app records the signed-in user, the **server
  time** and the active store (top bar), and picks the shelf inside that store.
* **Item page:** *Last activity* (who last added / removed, quantity, store, Oman time) and *Stock by store*.
* **Time:** all timestamps are the server's. They are displayed in **Oman time (Asia/Muscat)** on every device, whatever the
  phone's clock or time zone. Override with `NEXT_PUBLIC_TIME_ZONE` if needed.
* **History** (`stock_movements`) is append-only: rows can never be edited or deleted. Mistakes are corrected with *Undo*,
  which adds a reversing movement.

## 13. Tests

```bash
npm run typecheck      # TypeScript
npm test               # unit tests (barcode rules)
npm run test:barcode   # 88 decode checks: 7 symbologies × camera-like distortions
npm run test:db        # SQL checks (core, advanced, stores & access, Excel input gate) + 8 concurrency checks
npm run test:excel     # Excel: 54 report-workbook checks + 77 legacy input-sheet checks, real PostgreSQL + Graph MOCK
npm run test:e2e       # browser E2E: login, camera scan, remove, quick scan, offline sync, permissions, create, duplicates,
                       # dashboard charts, stock-take, permission matrix, recommendations, Excel & backups pages,
                       # store access, technician flow on a phone in another time zone (Oman time shown),
                       # photo search: reference photos, search from the Products page, identification requests, security
npm run test:all       # everything
npm run test:vision    # photo pipeline: validation, GPS/metadata stripping, private storage, signed links, indexing, search
npm run vision:eval -- <manifest.json> --configs all   # accuracy measurement on a photo set (section 18.6)
npm run excel:verify-live   # against your REAL Microsoft 365 tenant (Entra app env vars) — section 16.7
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
├── scripts/vision-*.mjs      photo-search model download + indexing worker
├── src/server/vision/        photo validation (sharp), embedding (DINOv2 ONNX), storage + indexing
└── tests/                    unit, barcode, db (SQL + concurrency), excel (sync engine), e2e
```

## 15. Ready for later

The schema already separates *locations* (multi-warehouse = several top-level warehouse locations), *suppliers*, *restock orders/items* (purchase orders) and an immutable movement ledger with typed movements — sales, customers, invoices or POS can be added as new movement sources without changing how stock works. Notifications are rows in a table, so WhatsApp/e-mail delivery can be added with a Supabase Edge Function or database webhook on `notifications` inserts.

---

## 16. Microsoft Excel workbook (central report)

> **Status:** implemented and covered by automated tests against a Microsoft Graph **mock** (54 reporting + 77 legacy-input
> checks) and a dry run of the live script. It is **not production-ready until `npm run excel:verify-live` passes against
> your real Microsoft 365 tenant** (16.7). Until then treat Excel as *implemented, not verified on Microsoft 365*.

### 16.1 How it works

```
 Technician's phone ──scan → ADD/REMOVE──► Supabase (ONLY source of truth) ──one way──► Excel in SharePoint (report)
                                            user, server time, store             sync engine (server, Entra app)
```

* **All stock movements happen in the app.** Technicians never type stock into Excel. The workbook is a **read-only report**,
  shared as *view only* in SharePoint.
* **Sheets:** *Dashboard* (totals, healthy / low / critical / out counts, stock per store) · *Inventory* (every item, total
  quantity, thresholds, colour status, **Last Added** and **Last Removed** — who · quantity · store · Oman time) · *Stock by
  Store* · *Low & Out of Stock* (most urgent first, with where stock is still available) · *Transaction History* (every movement
  ever, append-only) · *Help* (English + Arabic).
* **Colours:** 🟢 healthy · 🟡 low (≤ minimum) · 🔴 critical (≤ critical) · dark red = out of stock.
* **Times:** server time of each movement, written as text `yyyy-mm-dd hh:mm` in **Oman time (Asia/Muscat)**. A phone's own
  clock is only shown in *Recorded Offline At* for actions done offline.
* **Reliability:**
  * Every movement nudges the worker → the workbook is updated within seconds.
  * *Transaction History* is keyed by **Movement ID**. Before appending, the engine checks the sheet's ID column against the
    database. Appends are never blindly retried (a lost response could otherwise duplicate rows). Missing, extra, copied or
    edited rows are repaired from the first difference.
  * If Microsoft is unreachable or the credentials fail, the app keeps working. The cycle backs off (15 s → 10 min), notifies
    admins, and the next healthy cycle **catches up everything** from the database.
  * A full verification runs every 5 minutes (also on *Sync now*).
  * Report tables are rewritten only when their content changes.
  * Idle cycles make **no** Microsoft call.
  * Quantities typed into Excel are restored from the database and never become movements.
* **Excel input (legacy, off by default):** the old *Stock Transactions / New Products* input sheets exist only if an **admin**
  turns *Excel input* on (Excel page). While it is off, the database rejects any Excel row without touching stock, and the
  `excel.submit` permission is no longer granted to anyone by default.

### 16.2 Microsoft Entra app registration (secure, no user tokens)

Use an **application** registration with **client credentials**. No user signs in, and nobody handles access tokens. The
secret lives only in the server's environment variables, never in the repository or the database.

1. <https://entra.microsoft.com> → *App registrations* → *New registration* → name "Inventory report sync", *Accounts in this
   organizational directory only*. Note the **Application (client) ID** and **Directory (tenant) ID**.
2. *Certificates & secrets* → *New client secret* (e.g. 12 months). Copy the value **straight into the server's environment
   variable** `MS_CLIENT_SECRET`. Put a reminder in your calendar to rotate it before it expires.
3. *API permissions* → *Microsoft Graph* → **Application permissions** → **`Sites.Selected`** → *Grant admin consent*.
   (`Sites.Selected` gives the app access to **no** site until you grant one explicitly. Avoid `Files.ReadWrite.All`, which
   would cover every file in the tenant.)
4. Grant the app **write** access to the one SharePoint site that will hold the workbook (a SharePoint / Global admin does this
   once, e.g. in Graph Explorer signed in as admin):
   ```http
   GET https://graph.microsoft.com/v1.0/sites/<tenant>.sharepoint.com:/sites/<site>        → copy "id"
   POST https://graph.microsoft.com/v1.0/sites/<site-id>/permissions
   { "roles": ["write"], "grantedToIdentities": [{ "application": { "id": "<client-id>", "displayName": "Inventory report sync" } }] }
   ```
5. Server env vars:
   `MS_AUTH_MODE=app`, `MS_TENANT_ID=<tenant id>`, `MS_CLIENT_ID=<client id>`, `MS_CLIENT_SECRET=<secret>`,
   `MS_SHAREPOINT_SITE=https://<tenant>.sharepoint.com/sites/<site>` (optional `MS_SHAREPOINT_LIBRARY`, default *Documents*),
   `MS_WORKBOOK_PATH=Inventory/Inventory Report.xlsx`.
   `MS_DRIVE_ID` still works instead of the site URL.
6. In SharePoint, share the workbook with technicians and supervisors as **Can view**. Only the app writes to it.

*(Delegated mode — an admin signs in with a Microsoft account from the Excel page — still exists for personal OneDrive, but app
mode is the recommended production setup.)*

### 16.3 Set it up

1. Apply all migrations up to `…000008_excel_reporting.sql`. Set the env vars above plus `SUPABASE_SERVICE_ROLE_KEY`,
   `APP_URL` and `CRON_SECRET`, then deploy.
2. Run `npm run excel:verify-live` once on the server (16.7). It must pass before you rely on the workbook.
3. Sign in as admin → **Excel workbook** → *Create report workbook*. It is created in the SharePoint library and filled with the
   complete inventory and history.
4. Keep the worker running (16.4).

### 16.4 Keeping it running

Run `node --env-file=.env.local scripts/excel-worker.mjs` as a service (systemd / pm2 / container). It polls every 15 s and reacts
at once to the nudge every movement sends. Several copies are safe (a database lease allows one cycle at a time).
Alternatively, a scheduler can call `GET /api/excel/sync` with `Authorization: Bearer $CRON_SECRET` every minute.

### 16.5 Security notes

* Credentials are server-only. Graph access is limited to one SharePoint site (`Sites.Selected`).
* The sync engine's database functions are `service_role`-only.
* Only admins can turn Excel input on (`excel_set_inbox`, audited).
* Users see sync status only with `excel.manage`.
* The workbook is not an input. Edits in it are reverted or ignored, so SharePoint "view only" sharing is the access control
  for reading; the app's per-user store permissions are the access control for changing stock.

### 16.6 Troubleshooting

| Symptom | What to do |
|---|---|
| "Microsoft authorization failed" | Secret expired or consent / site grant removed → new secret in the env var, restart, *Sync now*. Missed movements are caught up automatically. |
| "Workbook not found" | It was deleted or moved → *Create a new workbook* (it receives the full history). |
| A sheet or table renamed / deleted | Logged as a layout issue → *Create a new workbook*. |
| History looks wrong | *Sync now* runs a full check and repairs it from the database. |

### 16.7 Verifying against your real Microsoft 365 tenant

Run this on the server that has the env vars (it does not touch your Supabase project; it uses a throw-away local PostgreSQL):

```bash
node --env-file=.env.local scripts/excel-verify-live.mjs
```

It signs in with the Entra app, resolves the SharePoint site, creates
`Inventory Report Tests/Inventory report live test <time>.xlsx`, and checks:
* real Excel recognises the tables, and its formulas (Stock Status, Dashboard) calculate;
* barcodes stay text, and Oman times read back unchanged;
* app movements are appended to history exactly once, with Last Added / Removed;
* stock by store, low / out of stock and store summary;
* a typed quantity is reverted, and a duplicated history row is repaired;
* 600-movement volume, two concurrent workers, and invalid-credential failure followed by catch-up.

The workbook is kept for inspection. **Only when this prints `LIVE EXCEL VERIFICATION PASSED` is the Excel integration verified
on Microsoft 365.**

---

## 17. Backups & scheduled jobs

* `GET /api/cron/daily` (Bearer `CRON_SECRET`; scheduled in `vercel.json` at 02:17 UTC) — full backup of all business tables to the private `backups` storage bucket as gzipped JSON, deletes backups older than *Settings → Keep backups for* (the newest 3 are always kept), runs the expiry scan and trims the Excel sync log to 30 days.
* *Backups* page (admin / `backups.manage`): history, **Back up now**, download (short-lived signed link, audited).
* Restore: the file contains every row of every table (`{"tables": {"products": [...], ...}}`); load it into a fresh project with the migrations applied (`COPY`/`insert` per table in the listed order). Supabase's own daily database backups (paid plans) remain the primary disaster-recovery path; these files are an independent, portable copy.

---

## 18. Search by photo (visual product search)

Technicians take a photo (or pick one from the gallery) and get the products whose **reference photos look most similar**, with part number, manufacturer / model, stock per store and a *Strong / Possible / Weak match* label. It is reached from the camera button in the Products search bar, the *Photo Search* menu item, or `/visual-search`.

> Photo search finds items that **look alike**. It is not identification: breakers of 16 A and 20 A look the same. The result always shows the part number and reminds the technician to **check the label** before taking stock. Barcode scanning and text search are unchanged and remain the reliable way to identify an item.

### 18.1 How it works
1. Each product can have up to 12 **reference photos** (front, side, label, installed…). Managers and users with *Edit products* add them on the product page or in the product form; the form saves the product first and uploads the photos in the background.
2. The app server checks each photo (real file type from its content; JPEG/PNG/WebP; ≤ 10 MB; ≤ 40 MP), applies the camera rotation, and **re-encodes it, which removes all metadata (GPS position, camera serial, time, owner)**. It stores a 1280 px copy and a 320 px thumbnail in the **private** `product-images` bucket.
3. Right after the upload response, the server computes a 384-number "visual fingerprint" with **DINOv2-small** (Meta, Apache-2.0; 8-bit ONNX, 24 MB) on the CPU and stores it in Postgres (**pgvector**). Nothing is sent to an outside AI service.
4. A search photo is shrunk on the phone (~800 px, ~100 KB), fingerprinted on the server, compared with all reference photos (cosine similarity, HNSW index), grouped per product, and returned best first. **The search photo is not stored.**
5. If nothing fits, the technician can **send the photo for identification**. Storekeepers see it under *Photo requests*, pick the right product and (by default) add the photo as a new reference photo, so the next search finds it.

### 18.2 Install (each server)
```bash
npm install                 # .npmrc skips the GPU (CUDA) download of onnxruntime
npm run vision:model        # downloads the pinned model (24 MB) from Hugging Face, checks SHA-256
```
The database needs the **pgvector** extension (enabled by the migration; on Supabase it is built in; on your own PostgreSQL install `postgresql-16-pgvector` or equivalent). Apply `supabase/migrations/20261205000009_visual_search.sql`.

Photos are indexed immediately after upload. Anything missed (server restarted, model installed later) is picked up by the daily job (`/api/cron/daily`), by `GET /api/vision/index` with `Bearer CRON_SECRET`, or by the worker:
```bash
node --env-file=.env.local scripts/vision-worker.mjs           # keeps running (or --once from cron)
node --env-file=.env.local scripts/vision-worker.mjs --reindex # after changing model settings
```
Existing product photos from the old public bucket are converted automatically: the migration turns their public links into private paths and the worker re-encodes them (metadata removed) and indexes them.

### 18.3 Security
* `product-images` is **private**; the migration removes every storage policy for it (including the old *public read*). Browsers cannot list, read or write it.
* Photos are shown through **signed links that expire after 10 minutes** (`IMAGE_URL_TTL_SECONDS`). The server signs a path only if the user's own database session can see the photo record (row-level security: active staff for product photos; identification photos only for the sender and product editors).
* Upload / delete / reorder: server routes require the **Edit products** permission (checked in the database), plus the server validates the file content. Technicians can search and view.
* `products.image_url` can no longer be set by a browser (database trigger); it always points to the first reference photo.
* Deleted photos and products: their files are queued (`image_trash`) and removed from storage; identification photos are deleted 90 days after the request is closed.
* Search and uploads are rate-limited per user.

### 18.4 Hosting and resources (not tied to any provider)
Runs inside the normal Next.js Node server (any Linux/Windows/macOS host, VM or container, `next start`). Needs Node 20+, ~350 MB disk for `node_modules` of onnxruntime + sharp, 24 MB for the model, **~150 MB extra RAM** while the model is loaded (measured: 38 → 180 MB process memory), and **no GPU**. Serverless hosts work if the function bundle may include native modules (~250 MB) — a small always-on server or container is the simpler choice. Storage: ~250 KB per reference photo (large + thumbnail); 2,000 products × 3 photos ≈ 1.5 GB. Database: ~2 KB per photo vector.

### 18.5 Taking good reference photos
2–5 photos per product: front with the label readable, one side, one at an angle, and — for items that look identical to others — a close-up of the rating/part-number label. Plain background, good light, the part filling most of the frame. Add the technician photos from identification requests: they are the most realistic references.

### 18.6 Measured accuracy (5 Dec 2026, this container: 4 vCPU, no GPU)
Protocol: every photo of a product that has several photos is used as a search photo against the whole catalogue with that photo removed ("leave-one-out"); a hit counts when the correct product is ranked 1st (top-1) or within the first 5 (top-5). Reproduce with `npm run vision:eval -- manifest.json --configs all`.

**A. Real photos, product benchmark** — Stanford Online Products (real seller photos from different angles, backgrounds and lighting; MIT licence), 6 look-alike families (fans, kettles, lamps, toasters, coffee makers, staplers): 1,194 photos, 435 products, 998 search photos. Not electrical parts, but many near-identical products per family.

| Configuration | top-1 | top-5 | ms per photo |
|---|---|---|---|
| **8-bit, whole photo, CLS+mean (used)** | **74.1 %** | **88.4 %** | 51 |
| 8-bit, CLS token only | 72.3 % | 86.5 % | 50 |
| 8-bit, mean of patches | 73.7 % | 87.2 % | 49 |
| 8-bit, centre crop | 71.1 % | 87.2 % | 48 |
| full precision (fp32) | 74.5 % | 88.7 % | 69 |

192 of the 258 misses were a **look-alike from the same family** ranked first — the case where the label must be checked.
Label calibration from the same run: top result ≥ 0.80 → correct 92 % of the time (half of all searches); ≥ 0.60 → 79 %; below 0.60 → unreliable. Hence the defaults *Strong ≥ 0.80*, *Possible ≥ 0.60*, otherwise *Weak*.

**B. Same photos with SYNTHETIC distortions** (computer-generated, not real captures): top-1 / top-5 — rotated 25°: 66.1 / 83.2 %; dim light: 73.5 / 88.2 %; over-exposed: 69.0 / 85.5 %; warm light: 71.4 / 87.7 %; blur: 72.5 / 87.3 %; tight crop: 69.9 / 85.8 %; low-quality JPEG: 72.8 / 88.3 %; skewed perspective: 69.7 / 84.8 %.

**C. Real electrical components** (Wikimedia Commons, 33 photos: relays, RCDs, fuses, terminals, push buttons, cable glands). Only 3 items had verified multi-angle photos (6 searches) because Wikimedia limited downloads from the test machine: 4/6 top-1, 6/6 top-5. Too small to be a statistic. Both misses were the same relay shot front-with-label vs. side-in-hand, beaten by other items photographed **on the same background** — use plain, varied backgrounds for reference photos.

**Not yet measured:** your own stock, photographed by your technicians on their phones. That is the test that matters (section 18.7).

**Speed (measured):** fingerprint 50–100 ms per photo on 2 CPU threads; whole search request ~80–110 ms on the server; search upload ~100 KB.

### 18.7 Before relying on it — real-world test
1. Pick ~50 frequently used items, including look-alike sets (e.g. MCBs 6/10/16/20 A of one series, contactors with different coil voltages).
2. Add 3 reference photos each (front/label, side, angle).
3. Let two technicians take 2 new photos of each item on site (different light, in hand, in the panel).
4. Put those photos in a manifest (`{"items":[{"file":"…","product":"<part no>","family":"mcb"}]}`, reference + new photos) and run `npm run vision:eval`. Set `VISION_STRONG` / `VISION_POSSIBLE` from its calibration lines.
