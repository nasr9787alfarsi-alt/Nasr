"use client";
import Link from "next/link";
import { Suspense, useState } from "react";
import { useSearchParams } from "next/navigation";
import { getSupabase } from "@/lib/supabase/client";
import { Button, ErrorBox, Field, Input } from "@/components/ui";
import { errorMessage } from "@/lib/errors";

function LoginForm() {
  const params = useSearchParams();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true); setError(null);
    const { error } = await getSupabase().auth.signInWithPassword({ email: email.trim(), password });
    if (error) {
      setError(/invalid/i.test(error.message) ? "Wrong email or password." : errorMessage(error));
      setLoading(false);
      return;
    }
    const next = params.get("next");
    window.location.href = next && next.startsWith("/") && !next.startsWith("//") ? next : "/";
  }

  return (
    <form onSubmit={submit} className="space-y-4">
      <h1 className="text-lg font-bold">Sign in</h1>
      {error && <ErrorBox error={{ message: error }} />}
      <Field label="Email"><Input type="email" autoComplete="email" required value={email} onChange={(e) => setEmail(e.target.value)} /></Field>
      <Field label="Password"><Input type="password" autoComplete="current-password" required value={password} onChange={(e) => setPassword(e.target.value)} /></Field>
      <Button type="submit" block size="lg" loading={loading}>Sign in</Button>
      {process.env.NEXT_PUBLIC_ALLOW_SIGNUP !== "false" && (
        <p className="text-center text-sm text-slate-600">New here? <Link className="font-semibold text-brand-600" href="/signup">Create an account</Link></p>
      )}
    </form>
  );
}

export default function LoginPage() {
  return <Suspense><LoginForm /></Suspense>;
}
