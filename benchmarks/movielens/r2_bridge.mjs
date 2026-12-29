// Local-only adapter for one temporary Wrangler session. No public route,
// SQL, arbitrary path, listing or delete API. Use a private test bucket.
const reject = status => new Response(null, {status})
export default {
  async fetch(req, env) {
    if (!env.SESSION || req.headers.get("X-Session") !== env.SESSION) return reject(403)
    const u = new URL(req.url)
    if (u.pathname === "/ready" && req.method === "GET") return new Response(env.MODE)
    const census = env.STUDY === "census"
    const match = census ? /^\/(census-v1\/([a-f0-9]{64})\.(?:parquet|idx))$/.exec(u.pathname)
      : /^\/(objects\/([a-f0-9]{64})\.parquet)$/.exec(u.pathname)
      || /^\/(indexes-v1\/([a-f0-9]{64})\.zdi)$/.exec(u.pathname)
    if (!match || u.search) return reject(404)
    const [,key,sha] = match
    const headers = obj => ({"ETag":obj.httpEtag,"X-Storage":env.MODE,
      "X-Source":obj.customMetadata.source,"Cache-Control":"no-store"})
    if (req.method === "PUT") {
      const size = Number(req.headers.get("Content-Length"))
      if (census) {
        if (!Number.isSafeInteger(size) || size<1 || size>90000000 || !req.body) return reject(413)
        // Stream large bodies and require R2 to verify the content hash
        // before accepting a write. Never replace an existing object.
        const stored = await env.OBJECTS.put(key,req.body,{onlyIf:{etagDoesNotMatch:"*"},
          sha256:sha, customMetadata:{source:sha}})
        if (!stored) return reject(412)
        return new Response(null,{status:201,headers:headers(stored)})
      }
      if (!(size>0 && size<=16000000)) return reject(413)
      const bytes = await req.arrayBuffer()
      if (key.startsWith("indexes-v1/") && (size>1048576 ||
          !["ZDI1","ZDM1"].includes(new TextDecoder().decode(bytes.slice(0,4))))) return reject(422)
      const digest = new Uint8Array(await crypto.subtle.digest("SHA-256",bytes))
      if (bytes.byteLength!==size ||
          Array.from(digest,b=>b.toString(16).padStart(2,"0")).join("")!==sha) return reject(422)
      const stored = await env.OBJECTS.put(key,bytes,{onlyIf:{etagDoesNotMatch:"*"},
        customMetadata:{source:sha}})
      if (!stored) return reject(412)
      return new Response(null,{status:201,headers:headers(stored)})
    }
    if (req.method === "HEAD") {
      const obj = await env.OBJECTS.head(key)
      if (!obj) return reject(404)
      return new Response(null,{headers:{...headers(obj),"X-Size":String(obj.size)}})
    }
    if (req.method !== "GET") return reject(405)
    const m = /^bytes=(\d+)-(\d+)$/.exec(req.headers.get("Range") || "")
    const expected = req.headers.get("If-Match")
    if (!m || !expected) return reject(400)
    const offset=Number(m[1]),length=Number(m[2])-offset+1
    if (!Number.isSafeInteger(offset) || !(length>0 && length<=16000000)) return reject(416)
    const obj=await env.OBJECTS.get(key,{range:{offset,length},onlyIf:{etagMatches:expected.slice(1,-1)}})
    if (!obj) return reject(404)
    if (!obj.body || obj.httpEtag!==expected || obj.customMetadata.source!==sha) return reject(412)
    if (offset+length>obj.size) return reject(416)
    return new Response(obj.body,{status:206,headers:{...headers(obj),
      "Content-Range":`bytes ${offset}-${offset+length-1}/${obj.size}`}})
  }
}
