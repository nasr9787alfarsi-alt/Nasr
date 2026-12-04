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

Create a Supabase project, then apply the four SQL files in `supabase/migrations/` **in order**:

1. `20261204000001_schema.sql` — tables, views, triggers, audit
2. `20261204000002_stock_functions.sql` — transaction-safe stock functions, search, reports
3. `20261204000003_security.sql` — Row Level Security + privileges
4. `20261204000004_storage.sql` — `product-images` storage bucket + policies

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
npm run test:e2e       # browser E2E: login, camera scan, remove, quick scan, offline sync, permissions, create, duplicates
npm run test:all       # everything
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
│   ├── components/scanner/   BarcodeScanner (camera, ROI decoding, feedback, torch/zoom)
│   ├── components/           UI kit, stock action sheet, product form, tables…
│   └── lib/                  barcode engine, Supabase clients, queries, stock ops, offline queue, export
├── public/sw.js              service worker (app shell cache)
└── tests/                    unit, barcode, db (SQL + concurrency), e2e
```

## 15. Ready for later

The schema already separates *locations* (multi-warehouse = several top-level warehouse locations), *suppliers*, *restock orders/items* (purchase orders) and an immutable movement ledger with typed movements — sales, customers, invoices or POS can be added as new movement sources without changing how stock works. Notifications are rows in a table, so WhatsApp/e-mail delivery can be added with a Supabase Edge Function or database webhook on `notifications` inserts.
