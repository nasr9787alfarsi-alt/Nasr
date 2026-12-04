"use client";
import { useParams, useRouter } from "next/navigation";
import { toast } from "sonner";
import { RequirePermission } from "@/components/AppShell";
import { ProductForm, toProductPayload, valuesFromProduct } from "@/components/ProductForm";
import { ErrorBox, PageHeader, PageLoader } from "@/components/ui";
import { getSupabase } from "@/lib/supabase/client";
import { toAppError } from "@/lib/errors";
import { useInvalidateStock, useProduct } from "@/lib/queries";

export default function EditProductPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const invalidate = useInvalidateStock();
  const { data: product, isLoading, error } = useProduct(id);

  return (
    <RequirePermission perm="products.edit">
      {isLoading ? <PageLoader /> : error || !product ? <ErrorBox error={error ?? { message: "Not found" }} /> : (
        <div className="mx-auto max-w-4xl">
          <PageHeader title={`Edit: ${product.name}`} />
          <div className="rounded-2xl border border-slate-200 bg-white p-4 md:p-6">
            <ProductForm mode="edit" productId={product.id} initial={valuesFromProduct(product)} barcodeLocked={!!product.barcode} submitLabel="Save changes"
              onSubmit={async (v) => {
                const sb = getSupabase();
                const payload = toProductPayload(v);
                const { error } = await sb.from("products").update(payload).eq("id", product.id);
                if (error) throw toAppError(error);
                if (v.location_id !== product.location_id) {
                  const { error: e2 } = await sb.rpc("product_set_location", { p_product_id: product.id, p_location_id: v.location_id });
                  if (e2) throw toAppError(e2);
                }
                invalidate();
                toast.success("Saved");
                router.replace(`/products/${product.id}`);
              }} />
          </div>
        </div>
      )}
    </RequirePermission>
  );
}
