import { requirePermission } from "@/server/guard";
import { createServiceDb } from "@/server/excel/runtime.mjs";
import { buildTemplate } from "@/server/excel/template.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

/** Download the workbook template (e.g. to upload it manually or inspect it). */
export async function GET(req: Request) {
  const g = await requirePermission(req, "excel.manage");
  if (g.error) return g.error;
  const db = createServiceDb();
  const [{ data: lists }, { data: settings }] = await Promise.all([db.rpc("excel_lists"), db.from("settings").select("company_name").eq("id", 1).single()]);
  const buf = await buildTemplate({ companyName: settings?.company_name, lists });
  return new Response(new Uint8Array(buf), { headers: {
    "Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "Content-Disposition": 'attachment; filename="Inventory Sync Template.xlsx"', "Cache-Control": "no-store" } });
}
