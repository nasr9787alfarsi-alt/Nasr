import clsx from "clsx";
import { Package } from "lucide-react";

export function ProductImage({ src, alt, className }: { src?: string | null; alt: string; className?: string }) {
  if (!src) {
    return <div className={clsx("flex items-center justify-center rounded-xl bg-slate-100 text-slate-300", className)}><Package className="size-1/2" /></div>;
  }
  // eslint-disable-next-line @next/next/no-img-element
  return <img src={src} alt={alt} loading="lazy" className={clsx("rounded-xl bg-slate-100 object-cover", className)} />;
}
