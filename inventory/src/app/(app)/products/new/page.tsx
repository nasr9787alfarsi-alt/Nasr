"use client";
import { Suspense, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { toast } from "sonner";
import { RequireRole } from "@/components/AppShell";
import { ProductForm, emptyValues, toProductPayload } from "@/components/ProductForm";
import { PageHeader } from "@/components/ui";
import { useCanCreateProducts } from "@/lib/auth";
import { getSupabase } from "@/lib/supabase/client";
import { toAppError } from "@/lib/errors";
import { newRequestId } from "@/lib/format";
import { queuePhotoUploads } from "@/lib/images";
import { useInvalidateStock } from "@/lib/queries";

function NewProduct() {
  const params = useSearchParams();
  const router = useRouter();
  const invalidate = useInvalidateStock();
  const barcode = params.get("barcode") ?? "";
  const format = params.get("format") ?? "";
  const [requestId] = useState(newRequestId);

  return (
    <div className="mx-auto max-w-4xl">
      <PageHeader title="New product" subtitle={barcode ? "Barcode filled in from the scan" : undefined} />
      <div className="rounded-2xl border border-slate-200 bg-white p-4 md:p-6">
        <ProductForm mode="create" initial={emptyValues(barcode, format)} barcodeLocked={!!barcode} submitLabel="Create product"
          onSubmit={async (v, photos) => {
            const { data, error } = await getSupabase().rpc("product_create_ext", {
              p_data: { ...toProductPayload(v), location_id: v.location_id, barcode_source: "manufacturer" },
              p_initial_quantity: v.initial_quantity, p_request_id: v.initial_quantity > 0 ? requestId : null,
            });
            if (error) throw toAppError(error);
            invalidate();
            const id = (data as { product: { id: string } }).product.id;
            // Photos upload in the background; the product is already saved.
            if (photos.length) queuePhotoUploads(id, photos);
            toast.success(photos.length ? `Product created – uploading ${photos.length} photo${photos.length > 1 ? "s" : ""}…` : "Product created");
            router.replace(`/products/${id}`);
          }} />
      </div>
    </div>
  );
}

export default function NewProductPage() {
  const canCreate = useCanCreateProducts();
  if (!canCreate) return <RequireRole min="manager"><span /></RequireRole>;
  return <Suspense><NewProduct /></Suspense>;
}
