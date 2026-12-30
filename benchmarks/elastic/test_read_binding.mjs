// In-memory contract test for the CLI's GET-only Cloudflare adapter.
// No Wrangler, database, network, deployment or production credentials.
import assert from "node:assert/strict"
import adapter from "./read.mjs"

const run = "7".repeat(16), source = "c".repeat(64), tag = '"' + "d".repeat(32) + '"'
const data = "/iceberg-a1/" + run + "/data/" + source + ".parquet"
const index = "/iceberg-a1/" + run + "/index/" + source + ".idx"
const secret = "local-fixture"
const base = {"X-Session":secret,"If-Match":tag, Range:"bytes=1-3"}
const response = { httpEtag:tag, size:4, customMetadata:{source}, body:new Uint8Array([1,2,3]) }
let object = response
const requests=[]
const env = {
  SESSION:secret, RUN:run, MODE:"test",
  OBJECTS: {
    async get(path, options) {
      requests.push({path,options})
      return object
    }
  }
}
const call = (path, headers={}, method="GET") => adapter.fetch(
  new Request("https://local.invalid"+path,{method,headers:{...base,...headers}}),env
)

assert.equal(await (await call("/ready")).text(),"test")
for (const method of ["PUT","POST","PATCH","DELETE","HEAD"]) {
  assert.equal((await call(data,{},method)).status,405)
}
for (const [path,headers,status] of [
  [data,{"X-Session":"other"},403], [data,{"If-Match":""},400],
  [data,{"If-Match":"*"},400], [data,{Range:""},416], [data,{Range:"bytes=2-1"},416],
  [data,{Range:"bytes=0-8388608"},416], [index,{Range:"bytes=0-263168"},416],
  [index,{Range:"bytes=1-1,3-4"},416], [data+"?extra",{},404],
  [data.replace(run,"b".repeat(16)),{},404], [data.replace(".parquet",".idx"),{},403],
  ["/exchange-v1/"+run+"/"+source+"/head",{},404]
]) {
  assert.equal((await call(path,headers)).status,status)
}
assert.equal(requests.length,0)
for (const path of [data,index]) {
  const res=await call(path)
  assert.equal(res.status,206)
  assert.equal(res.headers.get("Content-Range"),"bytes 1-3/4")
  assert.equal(res.headers.get("X-Source"),source)
  assert.equal(res.headers.get("ETag"),tag)
  assert.deepEqual(new Uint8Array(await res.arrayBuffer()),response.body)
  assert.deepEqual(requests.at(-1),{path:path.slice(1),
    options:{onlyIf:{etagMatches:tag.slice(1,-1)},range:{offset:1,length:3}}})
}
for (const changes of [{body:null},{httpEtag:"other"},{size:3},{customMetadata:{source:"other"}}]) {
  object={...response,...changes}
  assert.equal((await call(index)).status,412)
}
object=null
assert.equal((await call(data)).status,404)
assert.equal(requests.length,7)
console.log("R2 reader allows only pinned ranges. Invalid requests made no bucket calls.")
