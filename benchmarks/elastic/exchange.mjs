// Host-only Wrangler adapter. Inputs are strictly read-only, accessed by
// pinned conditional ranges. Only an individual job head can change.
const fail = status => new Response(null, {status})
const sha = /^[a-f0-9]{64}$/
const tag = /^"[a-f0-9]{32}"$/
const max = {job:16384, head:16384, page:65536, task:1000000, part:8388645}
export default {
  async fetch(req, env) {
    if (!env.SESSION || req.headers.get("X-Session") !== env.SESSION) return fail(403)
    const u = new URL(req.url)
    if (u.pathname === "/ready" && req.method === "GET") return new Response(env.MODE)
    if (!/^[a-f0-9]{16}$/.test(env.RUN) || u.search) return fail(404)
    const key = u.pathname.slice(1)
    const input = /^iceberg-a1\/([a-f0-9]{16})\/(index|data)\/([a-f0-9]{64})\.(idx|parquet)$/.exec(key)
    const work = /^exchange-v1\/([a-f0-9]{16})\/([a-f0-9]{64})\/(?:(job|head)|(page|part|task)\/([a-f0-9]{64}))$/.exec(key)
    if (!(input || work) || (input || work)[1] !== env.RUN) return fail(404)
    const headers = o => ({"ETag":o.httpEtag,"X-Size":String(o.size),
      "X-Storage":env.MODE,"X-Source":o.customMetadata.source,"Cache-Control":"no-store"})
    const expected = req.headers.get("If-Match")
    if (expected && !tag.test(expected)) return fail(400)
    if (input) {
      if (req.method !== "GET" || !expected) return fail(403)
      const index = input[2] === "index"
      if (index !== (input[4] === "idx")) return fail(403)
      const m = /^bytes=(\d+)-(\d+)$/.exec(req.headers.get("Range") || "")
      if (!m) return fail(416)
      const offset = Number(m[1]), length = Number(m[2])+1-offset
      if (!Number.isSafeInteger(offset) || !(length>0 && length<=(index?263168:8388608))) return fail(416)
      const obj = await env.OBJECTS.get(key,{onlyIf:{etagMatches:expected.slice(1,-1)},range:{offset,length}})
      if (!obj) return fail(404)
      if (!obj.body || obj.httpEtag!==expected || offset+length>obj.size) return fail(412)
      const h=headers(obj)
      h["Content-Range"]="bytes "+m[1]+"-"+m[2]+"/"+obj.size
      return new Response(obj.body,{status:206,headers:h})
    }
    const kind = work[3] || work[4]
    const digest = kind==="job" ? work[2] : work[5]
    if (req.headers.has("Range")) return fail(400)
    if (req.method==="PUT") {
      if (expected && kind!=="head") return fail(403)
      const size=Number(req.headers.get("Content-Length")), sum=req.headers.get("X-SHA256")
      if (!sha.test(sum) || (digest && digest!==sum)) return fail(422)
      if (!Number.isSafeInteger(size) || size<1 || size>max[kind] || !req.body) return fail(413)
      const onlyIf=expected ? {etagMatches:expected.slice(1,-1)} : {etagDoesNotMatch:"*"}
      const obj=await env.OBJECTS.put(key,req.body,{onlyIf,sha256:sum,customMetadata:{source:sum}})
      return obj ? new Response(null,{status:201,headers:headers(obj)}) : fail(412)
    }
    if (req.method!=="GET" || expected) return fail(405)
    const obj=await env.OBJECTS.get(key)
    if (!obj) return fail(404)
    if (obj.size>max[kind] || (digest && obj.customMetadata.source!==digest)) return fail(422)
    return new Response(obj.body,{headers:headers(obj)})
  }
}
