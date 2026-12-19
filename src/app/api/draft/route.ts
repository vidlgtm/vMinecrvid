import { db } from "@/db";
import { drafts } from "@/db/schema";
import { eq } from "drizzle-orm";
import { cookies } from "next/headers";
const valid = (v?: string) =>
  !!v && /^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/.test(v);
export async function GET() {
  const id = (await cookies()).get("studio")?.value;
  if (!id || !valid(id)) return Response.json(null);
  const [draft] = await db.select().from(drafts).where(eq(drafts.id, id));
  return Response.json(draft?.data ?? null);
}
export async function PUT(req: Request) {
  const raw = await req.text();
  if (raw.length > 1000000) return new Response(null, { status: 413 });
  const data = JSON.parse(raw);
  if (!Array.isArray(data?.scenes) || !data.scenes.length)
    return new Response(null, { status: 400 });
  const jar = await cookies();
  let id = jar.get("studio")?.value;
  if (!id || !valid(id)) id = crypto.randomUUID();
  await db
    .insert(drafts)
    .values({ id, data })
    .onConflictDoUpdate({ target: drafts.id, set: { data } });
  jar.set("studio", id, {
    httpOnly: true,
    sameSite: "lax",
    path: "/",
    maxAge: 31536000,
  });
  return Response.json({ saved: true });
}
