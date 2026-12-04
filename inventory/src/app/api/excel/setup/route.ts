import { json, requirePermission } from "@/server/guard";
import { createGraph, createServiceDb, authMode, msConfigured, syncOnce } from "@/server/excel/runtime.mjs";
import { appDriveId, createWorkbook } from "@/server/excel/setup.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
export const maxDuration = 60;

/** Creates the sync workbook in OneDrive / SharePoint from the template. */
export async function POST(req: Request) {
  const g = await requirePermission(req, "excel.manage");
  if (g.error) return g.error;
  if (!msConfigured()) return json({ error: "Microsoft credentials are not configured on the server (see README → Excel integration)." }, 501);
  const body = await req.json().catch(() => ({}));
  const path = String(body.path || process.env.MS_WORKBOOK_PATH || "Inventory/Inventory Report.xlsx").replace(/\\/g, "/");
  if (!/\.xlsx$/i.test(path) || path.includes("..")) return json({ error: "Path must end with .xlsx" }, 400);
  try {
    const db = createServiceDb();
    const graph = createGraph(db);
    const { data: settings } = await db.from("settings").select("company_name").eq("id", 1).single();
    const mode = authMode();
    let account: string | null = null;
    if (mode !== "app") {
      const me = await graph.get("/me").catch(() => null) as { userPrincipalName?: string } | null;
      account = me?.userPrincipalName ?? null;
    }
    const driveId = mode === "app" ? await appDriveId(graph) : null;
    const item = await createWorkbook({ db, graph, path, driveId, siteUrl: mode === "app" ? process.env.MS_SHAREPOINT_SITE ?? null : null,
      companyName: settings?.company_name, authMode: mode, account: account ?? (mode === "app" ? `app:${process.env.MS_CLIENT_ID}` : null) });
    await db.from("audit_log").insert({ actor_id: g.user.id, actor_name: g.user.email, action: "excel.setup", entity: "excel_connection", entity_id: "1",
      summary: `${g.user.email} created the Excel sync workbook ${item.name}`, after: { web_url: item.webUrl } });
    const result = await syncOnce("setup", { force: true });
    return json({ item: { name: item.name, webUrl: item.webUrl }, sync: result });
  } catch (e) {
    return json({ error: String((e as Error).message ?? e) }, 502);
  }
}
