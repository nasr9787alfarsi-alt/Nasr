"use client";
/**
 * Stores = top-level locations. Everyone may see every store; stock can only
 * be changed in stores the user is assigned to (enforced by the database).
 * The "active store" is the store a technician is working in on this phone:
 * picked once (automatic when they have only one) and remembered.
 */
import { useQuery } from "@tanstack/react-query";
import { useCallback, useEffect, useMemo, useState } from "react";
import { getSupabase } from "./supabase/client";
import { toAppError } from "./errors";
import type { LastActivity, Store } from "./types";

const KEY = "inv.activeStore";
const EVENT = "inv:active-store";

export function useStores(enabled = true) {
  return useQuery({
    queryKey: ["stores"], enabled, staleTime: 60_000,
    queryFn: async () => {
      const { data, error } = await getSupabase().rpc("my_stores");
      if (error) throw toAppError(error);
      return data as Store[];
    },
  });
}

export function useActiveStore() {
  const { data: stores } = useStores();
  const [saved, setSaved] = useState<string | null>(null);
  useEffect(() => {
    setSaved(localStorage.getItem(KEY));
    const on = () => setSaved(localStorage.getItem(KEY));
    window.addEventListener(EVENT, on); window.addEventListener("storage", on);
    return () => { window.removeEventListener(EVENT, on); window.removeEventListener("storage", on); };
  }, []);
  const usable = useMemo(() => (stores ?? []).filter((s) => s.can_transact), [stores]);
  const active = usable.find((s) => s.id === saved) ?? usable[0] ?? null;
  const setActive = useCallback((id: string) => {
    localStorage.setItem(KEY, id);
    window.dispatchEvent(new Event(EVENT));
  }, []);
  return { stores: stores ?? [], usable, active, setActive, loading: !stores };
}

export function useLastActivity(productId: string | undefined) {
  return useQuery({
    queryKey: ["product", productId, "last-activity"], enabled: !!productId,
    queryFn: async () => {
      const { data, error } = await getSupabase().from("product_last_activity").select("*").eq("product_id", productId!).maybeSingle();
      if (error) throw toAppError(error);
      return data as LastActivity | null;
    },
  });
}
