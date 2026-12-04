"use client";
import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import type { Session } from "@supabase/supabase-js";
import { getSupabase } from "./supabase/client";
import type { Profile, Role, Settings } from "./types";

interface AuthState {
  loading: boolean;
  session: Session | null;
  profile: Profile | null;
  settings: Settings | null;
  role: Role | null;
  can: (min: Role) => boolean;
  /** Configurable permission (see Permissions page). Admins have all. */
  allowed: (key: string) => boolean;
  permissions: string[];
  refresh: () => Promise<void>;
  signOut: () => Promise<void>;
}

const RANK: Record<Role, number> = { employee: 1, manager: 2, admin: 3 };
const Ctx = createContext<AuthState | null>(null);
const PROFILE_CACHE = "inv.profile";

export function AuthProvider({ children }: { children: ReactNode }) {
  const supabase = getSupabase();
  const [session, setSession] = useState<Session | null>(null);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [settings, setSettings] = useState<Settings | null>(null);
  const [permissions, setPermissions] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);

  const loadProfile = useCallback(async (s: Session | null) => {
    if (!s) { setProfile(null); setSettings(null); setPermissions([]); return; }
    try {
      const [{ data: p, error }, { data: st }, { data: perms }] = await Promise.all([
        supabase.from("profiles").select("*").eq("id", s.user.id).maybeSingle(),
        supabase.from("settings").select("company_name,currency,allow_negative_stock,employees_can_create_products,expiry_warning_days,backup_retention_days").eq("id", 1).maybeSingle(),
        supabase.rpc("my_permissions"),
      ]);
      if (error) throw error;
      setProfile(p as Profile | null);
      setSettings((st as Settings) ?? null);
      setPermissions((perms as string[] | null) ?? []);
      if (p) localStorage.setItem(PROFILE_CACHE, JSON.stringify({ p, st, perms }));
    } catch {
      // Offline: fall back to the last known profile so the app shell still works.
      const cached = localStorage.getItem(PROFILE_CACHE);
      if (cached) {
        const { p, st, perms } = JSON.parse(cached);
        if (p?.id === s.user.id) { setProfile(p); setSettings(st); setPermissions(perms ?? []); }
      }
    }
  }, [supabase]);

  useEffect(() => {
    let mounted = true;
    supabase.auth.getSession().then(async ({ data }) => {
      if (!mounted) return;
      setSession(data.session);
      await loadProfile(data.session);
      if (mounted) setLoading(false);
    });
    const { data: sub } = supabase.auth.onAuthStateChange((event, s) => {
      setSession(s);
      if (event === "SIGNED_IN" || event === "SIGNED_OUT" || event === "USER_UPDATED") loadProfile(s);
    });
    return () => { mounted = false; sub.subscription.unsubscribe(); };
  }, [supabase, loadProfile]);

  const value = useMemo<AuthState>(() => {
    const role = profile?.active ? profile.role : null;
    return {
      loading, session, profile, settings, role,
      can: (min) => !!role && RANK[role] >= RANK[min],
      allowed: (key) => role === "admin" || (!!role && permissions.includes(key)),
      permissions,
      refresh: () => loadProfile(session),
      signOut: async () => {
        localStorage.removeItem(PROFILE_CACHE);
        await supabase.auth.signOut();
        window.location.href = "/login";
      },
    };
  }, [loading, session, profile, settings, permissions, loadProfile, supabase]);

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useAuth() {
  const v = useContext(Ctx);
  if (!v) throw new Error("useAuth outside AuthProvider");
  return v;
}

/** Can the current user create products (managers, or employees if enabled)? */
export function useCanCreateProducts() {
  const { allowed } = useAuth();
  return allowed("products.create");
}
