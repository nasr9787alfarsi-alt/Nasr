export const metadata = { title: "Setup required" };

export default function SetupPage() {
  const configured = Boolean(process.env.NEXT_PUBLIC_SUPABASE_URL && process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY);
  return (
    <div className="mx-auto max-w-xl p-6">
      <h1 className="text-2xl font-bold">Setup required</h1>
      {configured ? (
        <p className="mt-3 text-slate-600">Supabase is configured. <a className="font-semibold text-brand-600" href="/login">Go to sign in</a>.</p>
      ) : (
        <ol className="mt-4 list-decimal space-y-2 pl-5 text-slate-700">
          <li>Create a Supabase project and run the SQL files in <code>supabase/migrations</code> (see README).</li>
          <li>Copy <code>.env.example</code> to <code>.env.local</code> and fill in <code>NEXT_PUBLIC_SUPABASE_URL</code> and <code>NEXT_PUBLIC_SUPABASE_ANON_KEY</code>.</li>
          <li>Restart the app (<code>npm run dev</code>) and open it again.</li>
        </ol>
      )}
    </div>
  );
}
