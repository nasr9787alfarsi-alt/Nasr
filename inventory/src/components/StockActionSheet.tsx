"use client";
import { useEffect, useMemo, useState } from "react";
import { toast } from "sonner";
import { ArrowRight, CheckCircle2, CloudOff } from "lucide-react";
import { useAuth } from "@/lib/auth";
import { newRequestId } from "@/lib/format";
import { useInvalidateStock, useLocations, useStockLevels } from "@/lib/queries";
import { useActiveStore } from "@/lib/stores";
import { stockAdd, stockAdjust, stockRemove, stockTransfer } from "@/lib/stock";
import { enqueue } from "@/lib/offline";
import type { AppError } from "@/lib/errors";
import type { MovementResult, Product } from "@/lib/types";
import { LocationSelect } from "./LocationSelect";
import { Button, ErrorBox, Field, Input, QtyStepper, Select, Sheet, Textarea } from "./ui";

export type StockAction = "add" | "remove" | "transfer" | "adjust";
type ProductLike = Pick<Product, "id" | "name" | "current_stock" | "minimum_stock" | "location_id" | "unit"> & { location_label?: string | null };

const TITLES: Record<StockAction, string> = { add: "Add stock", remove: "Remove stock", transfer: "Transfer", adjust: "Stock adjustment" };

export function StockActionSheet({ product, action, open, onClose, onDone, defaultQty = 1 }: {
  product: ProductLike; action: StockAction; open: boolean; onClose: () => void;
  onDone?: (r: MovementResult | null) => void; defaultQty?: number;
}) {
  const { profile, settings } = useAuth();
  const invalidate = useInvalidateStock();
  const { data: levels = [] } = useStockLevels(open ? product.id : undefined);
  const [qty, setQty] = useState(defaultQty);
  const [location, setLocation] = useState<string | null>(null);
  const [toLocation, setToLocation] = useState<string | null>(null);
  const [notes, setNotes] = useState("");
  const [reason, setReason] = useState("Physical count");
  const [counted, setCounted] = useState<string>("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<AppError | null>(null);
  const [result, setResult] = useState<MovementResult | null>(null);
  // One request id per opened dialog: double taps / retries are idempotent.
  const [requestId, setRequestId] = useState(newRequestId);

  const { active, usable, setActive } = useActiveStore();
  const { data: allLocations = [] } = useLocations();
  const usableStoreIds = useMemo(() => new Set(usable.map((s) => s.id)), [usable]);
  // Only locations in stores the user may change are offered (the database enforces it too).
  const usableLocIds = useMemo(() => allLocations.filter((l) => usableStoreIds.has(l.root_id)).map((l) => l.id), [allLocations, usableStoreIds]);
  const storeLocIds = useMemo(() => allLocations.filter((l) => l.root_id === active?.id).map((l) => l.id), [allLocations, active?.id]);
  const withStock = useMemo(() => levels.filter((l) => l.quantity > 0 && (!l.location_id || usableLocIds.includes(l.location_id))), [levels, usableLocIds]);
  const storeLevels = useMemo(() => levels.filter((l) => active && l.store_id === active.id), [levels, active]);
  const storeWithStock = useMemo(() => storeLevels.filter((l) => l.quantity > 0)
    .sort((a, b) => Number(b.location_id === product.location_id) - Number(a.location_id === product.location_id) || b.quantity - a.quantity), [storeLevels, product.location_id]);
  const storeQty = storeLevels.reduce((n, l) => n + l.quantity, 0);
  const otherStores = useMemo(() => {
    const m = new Map<string, number>();
    for (const l of levels) if (l.quantity > 0 && l.store_id !== active?.id) m.set(l.store_name ?? "Unassigned", (m.get(l.store_name ?? "Unassigned") ?? 0) + l.quantity);
    return [...m];
  }, [levels, active?.id]);
  const simple = action === "add" || action === "remove";

  useEffect(() => {
    if (!open) return;
    setQty(defaultQty); setNotes(""); setError(null); setResult(null); setCounted("");
    setRequestId(newRequestId());
    setLocation(null); setToLocation(null);
  }, [open, action, product.id, defaultQty]);

  // Add / remove: the location is chosen automatically inside the active store.
  useEffect(() => {
    if (!open || !simple || !active) return;
    if (action === "add") {
      const inStore = product.location_id && storeLocIds.includes(product.location_id) ? product.location_id
        : storeLevels.find((l) => l.location_id)?.location_id ?? active.id;
      setLocation(inStore);
    } else {
      setLocation((storeWithStock.find((l) => l.quantity >= qty) ?? storeWithStock[0])?.location_id ?? null);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open, simple, action, active?.id, storeLocIds.length, levels]);

  // Sensible default source location for transfer.
  useEffect(() => {
    if (!open || location !== null || !levels.length) return;
    if (action === "transfer") {
      const primary = withStock.find((l) => l.location_id === product.location_id) ?? withStock[0];
      if (primary) setLocation(primary.location_id);
    }
  }, [open, levels, withStock, action, product.location_id, location]);

  const levelQty = (loc: string | null) => levels.find((l) => l.location_id === loc)?.quantity ?? 0;
  const adjustLoc = location ?? product.location_id;
  const adjustDelta = counted === "" ? 0 : parseInt(counted, 10) - levelQty(adjustLoc);

  const preview = (() => {
    const cur = product.current_stock;
    if (action === "add") return cur + qty;
    if (action === "remove") return cur - qty;
    if (action === "adjust") return cur + adjustDelta;
    return cur;
  })();
  // With no location picked, the database chooses one inside the active store.
  const insufficient = (action === "remove" && !settings?.allow_negative_stock && qty > (location === null ? storeQty : levelQty(location)))
    || (action === "transfer" && location !== undefined && qty > levelQty(location));

  async function confirm() {
    if (busy) return;
    setBusy(true); setError(null);
    try {
      let r: MovementResult;
      if (action === "add") r = await stockAdd({ productId: product.id, quantity: qty, locationId: location, storeId: active?.id, notes, requestId });
      else if (action === "remove") r = await stockRemove({ productId: product.id, quantity: qty, locationId: location, storeId: active?.id, notes, requestId });
      else if (action === "transfer") r = await stockTransfer({ productId: product.id, from: location, to: toLocation, quantity: qty, notes, requestId });
      else r = await stockAdjust({ productId: product.id, delta: adjustDelta, reason, locationId: adjustLoc, notes, requestId });
      setResult(r);
      invalidate();
      onDone?.(r);
      if (r.status === "out_of_stock") toast.warning(`${product.name} is now OUT OF STOCK`);
      else if (r.status === "critical_stock" && action === "remove") toast.error(`${product.name} is CRITICALLY low (${r.stock_after} left)`);
      else if (r.status === "low_stock" && action === "remove") toast.warning(`${product.name} is low on stock (${r.stock_after} left)`);
    } catch (e) {
      const err = e as AppError;
      if (err.offline && (action === "add" || action === "remove") && profile) {
        await enqueue({ kind: action, productId: product.id, quantity: qty, locationId: location, storeId: active?.id, notes, requestId,
          productName: product.name, queuedAt: new Date().toISOString(), userId: profile.id });
        toast.info("Offline — action queued. It will sync and be verified when you're back online.", { icon: <CloudOff className="size-4" /> });
        onDone?.(null);
        onClose();
      } else {
        setError(err);
      }
    } finally {
      setBusy(false);
    }
  }

  const canConfirm = !busy && (!simple || (!!active && (action === "add" || !insufficient)))
    && (action !== "transfer" || (location !== toLocation)) && (action !== "adjust" || (counted !== "" && adjustDelta !== 0 && reason.trim().length > 0));

  return (
    <Sheet open={open} onClose={onClose} title={result ? "Done" : `${TITLES[action]}`}
      footer={result ? (
        <Button block size="lg" onClick={onClose}>OK</Button>
      ) : (
        <Button block size="xl" variant={action === "remove" ? "danger" : action === "add" ? "success" : "primary"}
          loading={busy} disabled={!canConfirm} onClick={confirm}>
          {action === "transfer" ? "CONFIRM TRANSFER" : action === "adjust" ? "CONFIRM ADJUSTMENT" : `CONFIRM ${action === "add" ? "+" : "−"}${qty}`}
        </Button>
      )}>
      <div className="mb-4">
        <div className="text-lg font-bold leading-tight" dir="auto">{product.name}</div>
        <div className="text-sm text-slate-500">
          {simple && active ? <>In {active.name}: <b className="tabular text-slate-800">{storeQty}</b> {product.unit} · all stores: {product.current_stock}</>
            : <>Current stock: <b className="tabular text-slate-800">{product.current_stock}</b> {product.unit}</>}
        </div>
      </div>

      {result ? (
        <div className="flex flex-col items-center gap-3 py-4 text-center">
          <CheckCircle2 className="size-14 text-emerald-500" />
          {action === "transfer" ? (
            <p className="text-lg font-semibold">Moved {result.quantity} {product.unit}</p>
          ) : (
            <div className="flex items-center gap-3 text-4xl font-bold tabular">
              <span className="text-slate-400">{result.stock_before}</span><ArrowRight className="size-7 text-slate-400" />
              <span className={result.stock_after <= 0 ? "text-red-600" : result.stock_after <= (result.minimum_stock ?? 0) ? "text-amber-600" : "text-emerald-600"}>{result.stock_after}</span>
            </div>
          )}
          {active && simple && <p className="text-sm text-slate-500">{active.name} · recorded as {profile?.name || profile?.email}</p>}
          {result.duplicate && <p className="text-xs text-slate-500">This action had already been recorded — not applied twice.</p>}
        </div>
      ) : (
        <div className="space-y-4">
          {error && <ErrorBox error={error} />}

          {simple && (
            usable.length === 0 ? (
              <div className="rounded-xl border border-amber-300 bg-amber-50 p-3 text-sm font-semibold text-amber-900">
                You are not assigned to any store yet. Ask an admin to give you access to your store.
              </div>
            ) : (
              <div className="flex items-center gap-3 rounded-xl border border-slate-200 p-3">
                <div className="min-w-0 flex-1">
                  <div className="text-xs font-semibold uppercase text-slate-500">Store</div>
                  {usable.length > 1 ? (
                    <Select aria-label="Store" value={active?.id ?? ""} onChange={(e) => setActive(e.target.value)} className="mt-1 h-10">
                      {usable.map((st) => <option key={st.id} value={st.id}>{st.name}</option>)}
                    </Select>
                  ) : <div className="font-bold">{active?.name}</div>}
                </div>
              </div>
            )
          )}

          {action !== "adjust" && (
            <Field label="Quantity">
              <QtyStepper value={qty} onChange={setQty} />
            </Field>
          )}

          {action === "add" && active && storeLocIds.length > 1 && (
            <Field label="Put on">
              <LocationSelect value={location} onChange={(v) => setLocation(v ?? active.id)} allowEmpty={false} onlyIds={storeLocIds} />
            </Field>
          )}

          {action === "remove" && active && storeWithStock.length > 1 && (
            <Field label="Take from">
              <Select value={location ?? ""} onChange={(e) => setLocation(e.target.value || null)}>
                {storeWithStock.map((l) => <option key={l.id} value={l.location_id ?? ""}>{l.location_label} — {l.quantity}</option>)}
              </Select>
            </Field>
          )}

          {action === "remove" && active && storeQty === 0 && (
            <div className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-800">
              <b>None in {active.name}.</b>
              {otherStores.length > 0 && <> Available in: {otherStores.map(([n, q]) => `${n} (${q})`).join(", ")}.</>}
            </div>
          )}

          {action === "transfer" && (
            <>
              <Field label="From">
                <Select value={location ?? "__none"} onChange={(e) => setLocation(e.target.value === "__none" ? null : e.target.value)}>
                  {withStock.length === 0 && <option value="__none">No stock to transfer</option>}
                  {withStock.map((l) => <option key={l.id} value={l.location_id ?? "__none"}>{l.location_path ?? "Unassigned"} — {l.quantity} available</option>)}
                </Select>
              </Field>
              <Field label="To">
                <LocationSelect value={toLocation} onChange={setToLocation} emptyLabel="Unassigned" exclude={[location]} onlyIds={usableLocIds} />
              </Field>
            </>
          )}

          {action === "adjust" && (
            <>
              <Field label="Location">
                <LocationSelect value={adjustLoc} onChange={setLocation} emptyLabel="Unassigned" onlyIds={usableLocIds} />
              </Field>
              <div className="grid grid-cols-2 gap-3">
                <Field label="System stock (here)"><Input value={levelQty(adjustLoc)} disabled /></Field>
                <Field label="Physical count" required>
                  <Input inputMode="numeric" value={counted} onChange={(e) => setCounted(e.target.value.replace(/\D/g, ""))} autoFocus />
                </Field>
              </div>
              <div className="rounded-xl bg-slate-50 p-3 text-center text-sm">
                Adjustment: <b className={adjustDelta < 0 ? "text-red-600" : adjustDelta > 0 ? "text-emerald-600" : ""}>{adjustDelta > 0 ? `+${adjustDelta}` : adjustDelta}</b>
              </div>
              <Field label="Reason" required>
                <Select value={reason} onChange={(e) => setReason(e.target.value)}>
                  {["Physical count", "Damaged", "Lost / theft", "Expired", "Found", "Data entry correction", "Other"].map((r) => <option key={r}>{r}</option>)}
                </Select>
              </Field>
            </>
          )}

          <Field label="Notes (optional)">
            <Textarea rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} placeholder={action === "remove" ? "e.g. job number, customer" : ""} />
          </Field>

          {simple && active && (
            <div className="flex items-center justify-center gap-3 rounded-xl bg-slate-50 py-3 text-2xl font-bold tabular">
              <span className="text-slate-500">{storeQty}</span><ArrowRight className="size-5 text-slate-400" />
              <span className={storeQty + (action === "add" ? qty : -qty) < 0 ? "text-red-600" : "text-slate-900"}>{storeQty + (action === "add" ? qty : -qty)}</span>
              <span className="text-sm font-medium text-slate-500">in {active.name}</span>
            </div>
          )}
          {action === "adjust" && (
            <div className="flex items-center justify-center gap-3 rounded-xl bg-slate-50 py-3 text-2xl font-bold tabular">
              <span className="text-slate-500">{product.current_stock}</span><ArrowRight className="size-5 text-slate-400" />
              <span className={preview < 0 ? "text-red-600" : "text-slate-900"}>{preview}</span>
            </div>
          )}
          {insufficient && <p className="text-center text-sm font-semibold text-red-600">Not enough stock for this quantity.</p>}
        </div>
      )}
    </Sheet>
  );
}
