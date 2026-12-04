"use client";
import Link from "next/link";
import { useState } from "react";
import { getSupabase } from "@/lib/supabase/client";
import { Button, ErrorBox, Field, Input } from "@/components/ui";
import { errorMessage } from "@/lib/errors";

export default function SignupPage() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [done, setDone] = useState<"confirm" | "ok" | null>(null);

  if (process.env.NEXT_PUBLIC_ALLOW_SIGNUP === "false") {
    return <p className="text-sm text-slate-600">Sign-up is disabled. Ask an admin to create your account. <Link href="/login" className="font-semibold text-brand-600">Sign in</Link></p>;
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (password.length < 8) { setError("Password must be at least 8 characters."); return; }
    setLoading(true); setError(null);
    const { data, error } = await getSupabase().auth.signUp({
      email: email.trim(), password, options: { data: { name: name.trim() }, emailRedirectTo: `${window.location.origin}/` },
    });
    setLoading(false);
    if (error) { setError(errorMessage(error)); return; }
    if (data.session) { window.location.href = "/"; return; }
    setDone("confirm");
  }

  if (done) {
    return (
      <div className="space-y-3 text-sm">
        <h1 className="text-lg font-bold">Check your email</h1>
        <p className="text-slate-600">We sent a confirmation link to <b>{email}</b>. After confirming, sign in. An admin must approve your account before you can use the system (the very first account is the admin).</p>
        <Link href="/login" className="font-semibold text-brand-600">Go to sign in</Link>
      </div>
    );
  }

  return (
    <form onSubmit={submit} className="space-y-4">
      <h1 className="text-lg font-bold">Create account</h1>
      <p className="text-xs text-slate-500">The first account becomes the administrator. Later accounts must be approved by an admin or manager.</p>
      {error && <ErrorBox error={{ message: error }} />}
      <Field label="Full name"><Input required value={name} onChange={(e) => setName(e.target.value)} autoComplete="name" /></Field>
      <Field label="Email"><Input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" /></Field>
      <Field label="Password" hint="At least 8 characters"><Input type="password" required value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="new-password" /></Field>
      <Button type="submit" block size="lg" loading={loading}>Create account</Button>
      <p className="text-center text-sm text-slate-600">Have an account? <Link className="font-semibold text-brand-600" href="/login">Sign in</Link></p>
    </form>
  );
}
