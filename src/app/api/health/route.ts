import { apiJson } from "@/lib/api/response";
import { dbQuery } from "@/lib/db";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

// One URL that answers "is the database reachable?" without a phone. The app
// renders nothing useful when Postgres is down, so this is the first check when
// an install opens to an empty screen.
export async function GET() {
  const startedAt = Date.now();
  try {
    await dbQuery("select 1 as ok");
    return apiJson(
      { status: "ok", database: "reachable", latencyMs: Date.now() - startedAt },
      { cache: "no-store" },
    );
  } catch (error) {
    console.error("Health check failed", error);
    return apiJson(
      { status: "degraded", database: "unreachable", latencyMs: Date.now() - startedAt },
      { status: 503, cache: "no-store" },
    );
  }
}
