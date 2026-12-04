"use client";
import { useState } from "react";
import { Keyboard, Search } from "lucide-react";
import { guessFormat } from "@/lib/barcode";
import { Button, Input } from "./ui";

export function ManualBarcodeInput({ onSubmit, autoFocus }: { onSubmit: (code: string, format: string) => void; autoFocus?: boolean }) {
  const [code, setCode] = useState("");
  return (
    <form className="flex gap-2" onSubmit={(e) => {
      e.preventDefault();
      const c = code.trim();
      if (!c) return;
      onSubmit(c, guessFormat(c));
      setCode("");
    }}>
      <div className="relative flex-1">
        <Keyboard className="pointer-events-none absolute left-3 top-1/2 size-5 -translate-y-1/2 text-slate-400" />
        {/* Also works with USB/Bluetooth barcode scanners (they type + Enter). */}
        <Input value={code} onChange={(e) => setCode(e.target.value)} placeholder="Type barcode or SKU" className="h-12 pl-10 font-mono"
          inputMode="text" autoComplete="off" autoCorrect="off" spellCheck={false} autoFocus={autoFocus} aria-label="Manual barcode input" />
      </div>
      <Button type="submit" size="lg" className="h-12" icon={<Search className="size-5" />} aria-label="Look up">Find</Button>
    </form>
  );
}
