// Two jobs: an admin loads the course into the knowledge base, and a student deletes their own account.
// deno-lint-ignore-file no-explicit-any
declare const Supabase: any;
const env = (k: string, d = "") => Deno.env.get(k)?.trim() || d;
const URL_ = env("SUPABASE_URL");
const pick = (name: string, old: string) => { try { const o = JSON.parse(env(name, "{}")); return o.default || Object.values(o)[0] || env(old); } catch { return env(old); } };
const SECRET = pick("SUPABASE_SECRET_KEYS", "SUPABASE_SERVICE_ROLE_KEY") as string, PUBLIC = pick("SUPABASE_PUBLISHABLE_KEYS", "SUPABASE_ANON_KEY") as string;
const ORIGINS = env("ALLOWED_ORIGINS", "https://csecoreconcepts.github.io").split(",").map((s) => s.trim());
const head = () => ({ apikey: SECRET, "Content-Type": "application/json", ...(SECRET.startsWith("ey") ? { Authorization: "Bearer " + SECRET } : {}) } as Record<string, string>);
async function db(path: string, init: RequestInit = {}, prefer = "") {
  const r = await fetch(`${URL_}/rest/v1/${path}`, { ...init, headers: { ...head(), ...(prefer ? { Prefer: prefer } : {}) } });
  if (!r.ok) throw new Error(`db ${r.status} ${(await r.text()).slice(0, 200)}`);
  const t = await r.text(); return t ? JSON.parse(t) : null;
}
let session: any;
export async function handler(req: Request): Promise<Response> {
  const o = req.headers.get("origin"), c = { "Access-Control-Allow-Origin": o && ORIGINS.includes(o) ? o : ORIGINS[0], "Vary": "Origin", "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info", "Access-Control-Allow-Methods": "POST, OPTIONS" };
  const say = (s: number, x: any) => new Response(JSON.stringify(x), { status: s, headers: { ...c, "Content-Type": "application/json" } });
  if (req.method === "OPTIONS") return new Response("ok", { headers: c });
  if (req.method !== "POST") return say(405, { error: "Use POST." });
  try {
    const auth = req.headers.get("authorization") || "", b = await req.json().catch(() => ({}));
    const ur = auth ? await fetch(`${URL_}/auth/v1/user`, { headers: { apikey: PUBLIC, Authorization: auth } }) : null, user = ur?.ok ? await ur.json() : null;
    if (!user?.id) return say(401, { error: "Please sign in first." });
    if (b.do === "delete-me") { // chats, progress and usage go with the account
      const r = await fetch(`${URL_}/auth/v1/admin/users/${user.id}`, { method: "DELETE", headers: head() });
      return r.ok ? say(200, { ok: true }) : say(500, { error: "The account could not be deleted. Please try again." });
    }
    if ((await db(`profiles?id=eq.${user.id}&select=role`))[0]?.role !== "admin") return say(403, { error: "Only an admin can do this." });
    if (b.do === "list") { // what is stored, so that only new or changed passages are sent
      const out: Record<string, string> = {};
      for (let i = 0;; i += 1000) { const r = await db(`chunks?select=id,hash&order=id&limit=1000&offset=${i}`); for (const x of r) out[x.id] = x.hash; if (r.length < 1000) break; }
      return say(200, { have: out });
    }
    if (b.do === "add") {
      const rows = (Array.isArray(b.rows) ? b.rows : []).slice(0, 8); session ??= new Supabase.ai.Session("gte-small");
      const S = (v: any, n: number) => String(v ?? "").slice(0, n);
      for (const r of rows) {
        const e = Array.from(await session.run(`${S(r.topic, 200)}. ${S(r.section, 200)}\n${S(r.body, 1500)}`, { mean_pool: true, normalize: true }));
        await db("chunks?on_conflict=id", { method: "POST", body: JSON.stringify({ id: S(r.id, 120), lesson: S(r.lesson, 60), area: S(r.area, 20), course: S(r.course, 100), topic: S(r.topic, 200), section: S(r.section, 200), url: S(r.url, 300), body: S(r.body, 6000), hash: S(r.hash, 40), embedding: JSON.stringify(e) }) }, "resolution=merge-duplicates");
      }
      return say(200, { ok: rows.length });
    }
    if (b.do === "remove") {
      const ids = (Array.isArray(b.ids) ? b.ids : []).slice(0, 100).filter((x: any) => /^[\w#.-]{1,120}$/.test(x));
      if (ids.length) await db(`chunks?id=in.(${ids.map(encodeURIComponent).join(",")})`, { method: "DELETE" });
      return say(200, { ok: ids.length });
    }
    return say(400, { error: "Unknown request." });
  } catch (e) { console.error(String(e)); return say(500, { error: "Something went wrong. Please try again." }); }
}
if (!env("CSE_TEST")) Deno.serve(handler);
