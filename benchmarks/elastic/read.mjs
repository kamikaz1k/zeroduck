// Reader binding. The only bucket operation is a pinned GET.
const fail = status => new Response(null, {status})
export default {
  async fetch(req, env) {
    if (!env.SESSION || req.headers.get("X-Session") !== env.SESSION) return fail(403)
    if (req.method !== "GET") return fail(405)
    const u = new URL(req.url)
    if (u.pathname === "/ready") return new Response(env.MODE)
    const m = /^\/iceberg-a1\/([a-f0-9]{16})\/(index|data)\/([a-f0-9]{64})\.(idx|parquet)$/.exec(u.pathname)
    if (!m || u.search || m[1] !== env.RUN) return fail(404)
    const index = m[2] === "index"
    if (index !== (m[4] === "idx")) return fail(403)
    const tag = req.headers.get("If-Match")
    if (!/^"[0-9a-f]{32}"$/.test(tag || "")) return fail(400)
    const range = /^bytes=(\d+)-(\d+)$/.exec(req.headers.get("Range") || "")
    if (!range) return fail(416)
    const offset = Number(range[1]), end = Number(range[2]), length = end-offset+1
    if (!Number.isSafeInteger(offset) || !Number.isSafeInteger(end) ||
        !(length > 0 && length <= (index ? 263168 : 8388608))) return fail(416)
    const obj = await env.OBJECTS.get(u.pathname.slice(1), {
      onlyIf:{etagMatches:tag.slice(1,-1)}, range:{offset,length}
    })
    if (!obj) return fail(404)
    if (!obj.body || obj.httpEtag !== tag || end >= obj.size || obj.customMetadata.source !== m[3]) return fail(412)
    return new Response(obj.body,{status:206,headers:{
      "ETag":obj.httpEtag, "X-Size":String(obj.size), "X-Storage":env.MODE,
      "X-Source":m[3], "Cache-Control":"no-store",
      "Content-Range":"bytes "+offset+"-"+end+"/"+obj.size
    }})
  }
}
