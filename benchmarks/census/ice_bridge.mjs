// Private, local Wrangler session. Only legacy Census reads and one new
// study namespace. No delete, listing, deployment, or arbitrary paths.
const fail = status => new Response(null, {status})
const hash = /^[a-f0-9]{64}$/
const tag = /^"[0-9a-f]{32}"$/
export default {
  async fetch(req, env) {
    if (!env.SESSION || req.headers.get("X-Session") !== env.SESSION) return fail(403)
    const u = new URL(req.url)
    if (u.pathname === "/ready" && req.method === "GET") return new Response(env.MODE)
    if (!/^[0-9a-f]{16}$/.test(env.RUN) || u.search) return fail(404)
    const key = u.pathname.slice(1)
    const legacy = /^census-v1\/([a-f0-9]{64})\.parquet$/.exec(key)
    const prefix = "iceberg-a1/" + env.RUN + "/"
    const name = key.startsWith(prefix) ? key.slice(prefix.length) : ""
    const data = /^data\/([a-f0-9]{64})\.parquet$/.exec(name)
    const metadata = /^metadata\/[a-zA-Z0-9_-]{1,128}\.(avro|metadata\.json)$/.test(name)
    const segment = /^index\/([a-f0-9]{64})\.idx$/.exec(name)
    const root = /^(index|pages|staged|queue|(parts|bundles)\/[0-9]{1,4})\/[0-9]{1,20}\.json$/.test(name)
    const catalog = name === "current.json"
    // Only the experiment's small coordination record permits takeover.
    // Snapshot roots, postings and all Parquet objects remain create-only.
    const fence = /^fence\/[0-9]{1,4}\/[0-9]{1,20}\.json$/.test(name)
    if (!(legacy || data || metadata || segment || root || catalog || fence)) return fail(404)
    const headers = obj => ({"ETag":obj.httpEtag,"X-Size":String(obj.size),
      "X-Storage":env.MODE,"X-Source":obj.customMetadata.source,"Cache-Control":"no-store"})
    const expected = req.headers.get("If-Match")
    if (expected && !tag.test(expected)) return fail(400)
    if (req.method === "PUT") {
      if (legacy || (expected && !catalog && !fence)) return fail(403)
      const size = Number(req.headers.get("Content-Length"))
      const sha = req.headers.get("X-SHA256")
      if (!hash.test(sha) || (data && data[1] !== sha) || (segment && segment[1] !== sha)) return fail(422)
      if (!Number.isSafeInteger(size) || size < 1 || size > (data ? 98000000 : catalog || fence ? 2048 : 16000000) || !req.body) return fail(413)
      const onlyIf = expected ? {etagMatches:expected.slice(1,-1)} : {etagDoesNotMatch:"*"}
      const obj = await env.OBJECTS.put(key,req.body,{onlyIf,sha256:sha,customMetadata:{source:sha}})
      return obj ? new Response(null,{status:201,headers:headers(obj)}) : fail(412)
    }
    if (req.method === "HEAD") {
      const obj=await env.OBJECTS.head(key)
      return obj ? new Response(null,{headers:headers(obj)}) : fail(404)
    }
    if (req.method !== "GET") return fail(405)
    const m=/^bytes=(\d+)-(\d+)$/.exec(req.headers.get("Range")||"")
    if (!m && (data || legacy || req.headers.has("Range"))) return fail(400)
    let range
    if (m) {
      const offset=Number(m[1]), length=Number(m[2])+1-offset
      if (!Number.isSafeInteger(offset) || !(length>0 && length<=16000000) || !expected) return fail(416)
      range={offset,length}
    }
    const opts={}
    if (range) opts.range=range
    if (expected) opts.onlyIf={etagMatches:expected.slice(1,-1)}
    const obj=await env.OBJECTS.get(key,opts)
    if (!obj) return fail(404)
    if (!obj.body || (expected && obj.httpEtag !== expected)) return fail(412)
    const h=headers(obj)
    if (m) {
      if (Number(m[2]) >= obj.size) return fail(416)
      h["Content-Range"]="bytes "+m[1]+"-"+m[2]+"/"+obj.size
    }
    return new Response(obj.body,{status:m?206:200,headers:h})
  }
}
