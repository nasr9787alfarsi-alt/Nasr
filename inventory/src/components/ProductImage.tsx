"use client";
import clsx from "clsx";
import { Package } from "lucide-react";
import { useImageSrc } from "@/lib/images";

/** Product photo. `src` is a private storage path (signed on demand) or a legacy URL. */
export function ProductImage({ src, alt, className }: { src?: string | null; alt: string; className?: string }) {
  const url = useImageSrc(src);
  if (!url) {
    return <div className={clsx("flex items-center justify-center rounded-xl bg-slate-100 text-slate-300", className)}><Package className="size-1/2" /></div>;
  }
  // eslint-disable-next-line @next/next/no-img-element
  return <img src={url} alt={alt} loading="lazy" referrerPolicy="no-referrer" className={clsx("rounded-xl bg-slate-100 object-cover", className)} />;
}
