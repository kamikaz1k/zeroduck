"use strict";
const $ = id => document.getElementById(id);
const data = JSON.parse($("data").textContent);
const entries = data.phases.flatMap(phase => phase.items.map(item => ({...item, phase})));
const byID = new Map(entries.map(x => [x.id, x]));
const byGoal = new Map(data.goals.map(x => [x.id, x]));
const states = ["verified", "partial", "open"];
const labels = {verified:"Verified", partial:"Partial", open:"Missing"};
const pages = {
  work: ["Gaps & next steps", data.headline],
  node: ["Single-node performance", "Compare ZeroDuck, DuckDB and Iceblood on the same local Parquet files, from a cold launch to repeated queries."],
  limits: ["Capacity audit", "See which queries survive larger inputs and where the indexed SQL reader still stops."],
  coverage: ["SQL coverage", "Which read queries can ZeroDuck answer today? Compare each execution path with the DuckDB baseline."],
  checks: ["Tests & proof limits", "Review the last recorded run, the readers it checked and the assumptions that still matter."],
  changes: ["Decision log", "What changed, why it mattered and which tasks it affects. Newest decisions first."]
};
const small = matchMedia("(max-width: 900px)");
const storageKey = "zeroduck.roadmap.saved.v1";
const esc = v => String(v).replace(/[<>&"']/g, c => ({"<":"&lt;",">":"&gt;","&":"&amp;",'"':"&quot;","'":"&#39;"}[c]));
const icon = (name, extra="") => `<svg class="icon ${extra}" aria-hidden="true"><use href="#i-${name}"/></svg>`;
const dateLabel = iso => new Date(iso+"T00:00:00Z").toLocaleDateString("en-GB",{timeZone:"UTC",day:"numeric",month:"short",year:"numeric"});
const badge = key => `<span class="status ${key}">${key==="verified" ? icon("check") : ""}${labels[key]}</span>`;
const code = id => `<span class="code">${id}</span>`;
const chip = id => `<a href="#${id}">${code(id)} ${esc(byID.get(id).title)}</a>`;
const chips = ids => `<div class="chips">${ids.map(chip).join("")}</div>`;
const report = (anchor, text) => `<a class="jump" href="${esc(data.report)}#${esc(anchor)}">${esc(text)} ${icon("jump")}</a>`;
const capacityReport = (study,metric,text) =>
  `<a class="jump" href="${esc(data.report)}?capacity=${esc(study)}&amp;capacityMetric=${esc(metric)}#capacityBoard">${esc(text)} ${icon("jump")}</a>`;
const list = (items, done) => `<ol class="checks">${items.map((t,i) =>
  `<li><span class="bullet" aria-hidden="true">${done ? icon("check") : i+1}</span><span>${esc(t)}</span></li>`).join("")}</ol>`;

let ephemeral = false, active, timer, smallReturn;
let saved = loadSaved();
function loadSaved(){
  try {
    const raw = JSON.parse(localStorage.getItem(storageKey) || "{}");
    return new Map(Object.entries(raw).filter(([k,v]) => byID.has(k) && typeof v === "string"));
  } catch {ephemeral = true; return new Map()}
}
function persist(){
  try {
    localStorage.setItem(storageKey, JSON.stringify(Object.fromEntries(saved)));
  } catch {ephemeral = true}
}
function privacy(){
  return ephemeral ? "Saved for this tab only. Copy your review before closing." :
    "Saved on this browser only. Notes stay private until you copy them.";
}
function toast(text){
  clearTimeout(timer);
  // Modal contents sit in the browser's top layer.
  ($("sheet").open ? $("sheet") : document.body).append($("toast"));
  $("toast").textContent=text;
  timer=setTimeout(() => $("toast").textContent="", 2400);
}
async function copy(text, confirmation){
  try {
    await navigator.clipboard.writeText(text);
    toast(confirmation);
  } catch {
    const box=$("manual").querySelector("textarea");
    box.value=text;
    $("manual").showModal();
    box.focus();
    box.select();
  }
}

// Filters travel in the fragment. Bookmarks and notes never enter a link or request.
function route(){
  const [raw, args] = location.hash.slice(1).split("?");
  const p = new URLSearchParams(args);
  const page = Object.hasOwn(pages,raw) ? raw : "work";
  const item = byID.get(raw);
  const goal = byGoal.get(p.get("goal"));
  let mode = ["gaps","verified","saved"].includes(p.get("view")) ? p.get("view") : "gaps";
  if(item && mode !== "saved") mode = item.state === "verified" ? "verified" : "gaps";
  const subset = mode==="gaps" && ["open","partial","waiting","ready"].includes(p.get("only")) ? p.get("only") : "";
  return {page, goal:goal?.id || "", mode, subset, find:(p.get("q") || "").slice(0,90), id:item?.id || ""};
}
function url(r){
  const p=new URLSearchParams();
  if(r.goal)p.set("goal",r.goal);
  if(r.mode && r.mode!=="gaps")p.set("view",r.mode);
  if(r.mode==="gaps" && r.subset)p.set("only",r.subset);
  if(r.find)p.set("q",r.find);
  return "#"+(r.id || "work")+(p.size ? "?"+p.toString() : "");
}
function setFilters(patch){
  history.replaceState(null,"",url({...route(),id:"",...patch}));
  renderList();
}
function statusMatches(item,mode){
  if(mode==="saved")return saved.has(item.id);
  return (item.state==="verified") === (mode==="verified");
}
function subsetMatches(item,subset){
  if(!subset || subset===item.state)return true;
  const waiting=item.needs?.some(id=>byID.get(id).state!=="verified") || false;
  return (subset==="waiting" && waiting) || (subset==="ready" && !waiting);
}
function matching(r){
  const words = r.find.trim().toLowerCase().split(/\s+/).filter(Boolean);
  return entries.filter(item => {
    if(r.goal && item.phase.goal !== r.goal)return false;
    if(!words.length)return true;
    const terms = [item.id,item.phase.title,item.title,item.today,...item.tasks,item.pass,
      labels[item.state],item.phase.goal, data.sources[item.source][0]];
    if(r.mode==="saved")terms.push(saved.get(item.id));
    const text=terms.join(" ").toLowerCase();
    return words.every(term=>text.includes(term));
  });
}
function goalCard(g){
  const matches=entries.filter(x=>x.phase.goal===g.id);
  const counts=states.map(k=>matches.filter(x=>x.state===k).length);
  const stats=states.map((k,i)=>
    `<span><i class="mark ${k}"></i>${counts[i]} ${labels[k].toLowerCase()}</span>`).join("");
  const blocks=states.map((k,i)=>`<i class="${k}"></i>`.repeat(counts[i])).join("");
  return `<button type="button" class="goal" data-goal="${g.id}" aria-pressed="false" title="Filter tasks by this goal">
      <span class="goalHead">${icon(g.id==="scale"?"stack":"sql")}${esc(g.title)}<span class="goalAction"></span></span>
      <span class="goalBlurb">${esc(g.summary)}</span>
      <span class="blocks" aria-hidden="true">${blocks}</span>
      <span class="goalStats">${stats}</span>
    </button>`;
}

function taskRow(x,r,selected){
  const isSaved=saved.has(x.id);
  const note=r.mode==="saved" ? saved.get(x.id) : "";
  return `<a class="task" id="row-${x.id}" href="${esc(url({...r,id:x.id}))}"${selected?' aria-current="true"':""}>
    ${code(x.id)}
    <span class="taskName">${esc(x.title)}${note?`<em>${esc(note)}</em>`:""}</span>
    ${isSaved?icon("bookmark","filled")+'<span class="sr">Saved</span>':""}
    ${x.id===data.focus?'<span class="flag">Next</span>':""}
    ${badge(x.state)}${icon("next","chev")}</a>`;
}
function renderList(){
  const r = route();
  const matches = matching(r);
  const visible = matches.filter(x=>statusMatches(x,r.mode) && subsetMatches(x,r.subset));
  for(const button of $("goals").children){
    const on=button.dataset.goal===r.goal;
    button.setAttribute("aria-pressed",on);
    button.querySelector(".goalAction").innerHTML=icon(on?"close":"next");
    button.title=on?"Show both goals":"Filter tasks by this goal";
  }
  document.querySelectorAll("[data-mode]").forEach(button=>{
    const mode=button.dataset.mode;
    button.setAttribute("aria-pressed",mode===r.mode);
    button.querySelector("span").textContent=mode===r.mode ? visible.length : matches.filter(x=>statusMatches(x,mode)).length;
  });
  if($("find").value!==r.find)$("find").value=r.find;
  $("narrow").hidden=r.mode!=="gaps";
  $("narrow").classList.toggle("filtered",!!r.subset);
  $("subset").value=r.subset;
  const hint=[r.goal ? byGoal.get(r.goal).title : "",r.subset ? $("subset").selectedOptions[0].text : "",r.find ? "Matching “"+r.find+"”" : ""].filter(Boolean);
  $("filter").innerHTML=hint.length ? `<span>${esc(hint.join(" · "))}</span><button data-reset>Clear filters</button>` : "";
  $("reviewTools").hidden=r.mode!=="saved";
  $("privacy").textContent=privacy();
  $("copyReview").hidden=!visible.length;
  $("copyReview").innerHTML=icon("copy")+"Copy review ("+visible.length+")";
  $("count").textContent=visible.length+" tasks in view";
  const item=visible.find(x=>x.id===r.id) || (!small.matches && (visible.find(x=>x.id===data.focus) || visible[0]));
  const groups=data.phases.map(phase=>{
    const rows=visible.filter(x=>x.phase===phase);
    if(!rows.length)return "";
    const next=rows.findIndex(x=>x.id===data.focus);
    if(next>0)rows.unshift(...rows.splice(next,1));
    return `<section><div class="phaseTitle">
      <span class="phaseKey">${esc(phase.order)}</span><h2>${esc(phase.title)}</h2><span class="phaseCount">${rows.length}</span>
      </div>${rows.map(x=>taskRow(x,r,x===item)).join("")}</section>`;
  });
  const noSaves= r.mode==="saved" && !saved.size;
  $("tasks").innerHTML=visible.length ? groups.join("") :
    `<div class="empty"><h2>${noSaves?"Nothing saved yet":"No tasks in this view"}</h2>
      <p>${noSaves?"Open a task and choose Save to collect it here. You can add a note and copy the list for review.":"Try a different view or clear the goal and search filters."}</p>
      <button class="linkText" data-all>Show all gaps</button></div>`;
  showDetails(item);
  return item;
}

function fileDemo(){
  return `<figure class="demo">
    <div class="row"><label for="files">How large is the file list?</label>
    <select id="files" aria-label="Files in the Iceberg snapshot">
      ${[4095,4096,4097,40970,409700].map(n=>`<option value="${n}"${n===409700?" selected":""}>${n.toLocaleString("en-US")} files</option>`).join("")}
    </select></div>
    <div id="simulation" aria-live="polite"></div>
    <figcaption class="hint">Illustration · Each tiny test file has one row group. The new writer sorts file identities on disk and reuses a buffer for up to 30 groups at a time. A bar block represents space for 256 entries.</figcaption>
  </figure>`;
}
function simulate(){
  const n=Number($("files").value);
  const row=(name,count,result,over=false)=>`<div class="mini${over?" overLimit":""}"><span>${name}</span>
    <span class="cells" aria-hidden="true">${Array.from({length:16},(_,i)=>i<count?'<i class="on"></i>':'<i></i>').join("")}</span>
    <span>${result}</span></div>`;
  const number=x=>x.toLocaleString("en-US");
  $("simulation").innerHTML=row("Original",Math.ceil(n/256),n>4096?"Stops at 4,096":number(n)+" held",n>4096)
    +row("Streaming",1,number(Math.ceil(n/30))+" batches");
}

function windowDemo(){
  return `<figure class="demo">
    <div class="row"><label for="fileRun">How does a query cross 1,024 tasks?</label>
      <select id="fileRun">
        <option value="4096">4,096 files</option>
        <option value="4097" selected>4,097 files</option>
        <option value="40970">40,970 files</option>
        <option value="409700">409,700 files</option>
        <option value="1000000">1 million files</option>
      </select></div>
    <div class="deliveryFlow"><span id="mapTasks"></span><i aria-hidden="true">→</i><b id="stageCount"></b><i aria-hidden="true">→</i><span id="stageTail"></span></div>
    <p class="hint" id="stageNote" aria-live="polite"></p>
    <div class="row"><label for="activeKeys">How many different keys reach one reducer?</label>
     <select id="activeKeys">
       <option value="50000">50,000</option>
       <option value="1000000">1 million</option>
       <option value="1572861">1,572,861</option>
       <option value="1572862">1,572,862 · One over the default</option>
       <option value="3000000">3 million</option>
       <option value="10485761" selected>10,485,761 · Stress test</option>
     </select></div>
    <div class="row"><label for="runStorage">Storage per worker</label>
     <select id="runStorage">
       <option value="0">Default · 24 MiB for counts</option>
       <option value="192">192 MiB of local disk</option>
       <option value="3072" selected>3 GiB of local disk</option>
     </select></div>
    <div class="keyGauge" aria-hidden="true"><i id="keyUsed"></i></div>
    <figcaption class="hint" id="keyNote" aria-live="polite"></figcaption>
  </figure>`;
}
function showWindows(){
  const n=Math.ceil(Number($("fileRun").value)/4), full=Math.floor((n-1)/256), rest=n-256*full;
  const f=x=>x.toLocaleString("en-US");
  $("mapTasks").textContent=f(n)+" tasks";
  $("stageCount").textContent=f(full)+" batches of 256";
  $("stageTail").textContent=rest===1?"1 last task":f(rest)+" final tasks";
  $("stageNote").textContent="Illustration with four files per task. "+(n>1024?"This exceeds the previous limit. ":"This just fit the old limit. ")+"Workers keep counts per key after each batch and drop its task records. Only the last step joins or ranks the totals.";
}
function keyMemory(){
  const n=Number($("activeKeys").value), bytes=n*16+48, storage=Number($("runStorage").value);
  const cap=storage?Math.floor(storage/6)-0.25:24, max=cap*1024*1024;
  const over=bytes>max;
  $("keyUsed").style.width=Math.min(100,100*bytes/max)+"%";
  $("keyUsed").classList.toggle("excess",over);
  const margin=Math.abs(bytes-max).toLocaleString("en-US");
  $("keyNote").textContent="One sorted list uses "+(bytes/1048576).toFixed(2)+" MiB for 16 bytes per key and a 48-byte header. "+
    (over?"This exceeds the "+cap+" MiB limit by "+margin+" bytes. The query would stop before returning rows.":margin==="0"?"This fills the entire "+cap+" MiB.":"This fits the "+cap+" MiB limit with "+margin+" bytes free.")+
    (storage?" The remaining disk space covers copies, replies and SQL scratch. These files disappear after the query.":" Try local disk to store more keys.")+
    " Other lists and the second join input share that space. A smaller batch can’t reduce the final number of keys.";
}
function operationDemo(){
  return `<figure class="demo">
   <div class="row"><label for="relOp">Why send equal keys together?</label>
    <select id="relOp"><option value="unique">Distinct count</option><option value="pairs">Join matches</option><option value="rank">Ordered rows</option></select></div>
   <div class="deliveryFlow"><span id="relLeft"></span><i aria-hidden="true">→</i><b id="relStep"></b><i aria-hidden="true">→</i><span id="relResult"></span></div>
   <figcaption class="hint" id="relReason" aria-live="polite"></figcaption>
  </figure>`;
}
function explainOp(){
  const a={
    unique:["7, 7, NULL and 7, 8","Group by key","2 values","Two workers each saw 7. Adding their local distinct counts gives 3. Counting each non-null key on its assigned worker gives the correct answer, 2."],
    pairs:["Two 7s on the left","Three 7s on the right","6 matches","Each left row matches all three right rows. Multiplying the two counts gives the exact number of matching pairs without building six rows. NULL never joins on equality."],
    rank:["1, 7, 7 and 2, 5","Merge in order","1, 2, 5","For the first three rows, concatenating two sorted lists could give 1, 7, 7. The coordinator must compare each worker’s next key before choosing the next row."]
  }[$("relOp").value];
  ["relLeft","relStep","relResult","relReason"].forEach((id,i)=>$(id).textContent=a[i]);
}
function updateDemo(){
  return `<figure class="demo">
    <div class="row"><label for="iceChange">What changed in Iceberg?</label>
     <select id="iceChange"><option value="append">One new file</option><option value="rewrite">Compact 81 files</option><option value="duplicate">A repeated alert</option></select></div>
    <div class="deliveryFlow"><span id="iceBefore"></span><i aria-hidden="true">→</i><b id="iceAction"></b><i aria-hidden="true">→</i><span id="iceAfter"></span></div>
    <figcaption class="hint" id="iceWhy" aria-live="polite"></figcaption>
  </figure>`;
}
function showUpdate(){
  const steps={
    append:["409,700 files","Read 1 new file","409,701 files","The writer copies the pages for the new file and its keys. Unchanged branches keep their old addresses."],
    rewrite:["81 files","Read 45 new files","45 files","A compaction changed every physical location. The same 1.35 billion rows now sit in larger groups. A selective query fetched 101 MB, up from 56.8 MB."],
    duplicate:["Latest pin","Verify root","Same pin","An alert tells the writer to check the catalog. When the committed snapshot already matches, the writer opens no Parquet files and creates no pages."]
  };
  const chosen=steps[$("iceChange").value];
  ["iceBefore","iceAction","iceAfter","iceWhy"].forEach((id,i)=>$(id).textContent=chosen[i]);
}
function deliveryDemo(){
  return `<figure class="demo">
    <div class="row"><label for="deliveryMode">Where does a batch run?</label>
      <select id="deliveryMode"><option value="direct">Local HTTPS · R2 pending</option><option value="r2">R2 via Mac relay</option><option value="lambda">Lambda emulator</option><option value="pod">EKS Distro pod</option><option value="disk">Attached disk · optional</option><option value="bucket">Earlier R2 checkpoints</option><option value="command">Local command</option><option value="retry">Local retry in handler</option><option value="isolated">Offline container</option></select>
    </div>
    <div class="deliveryFlow"><span>Same task</span><i aria-hidden="true">→</i><b id="deliveryWorker"></b><i aria-hidden="true">→</i><span>One result</span></div>
    <figcaption class="hint" id="deliveryHint" aria-live="polite"></figcaption>
  </figure>`;
}
function showDelivery(){
  const choice=$("deliveryMode").value;
  const [label,hint]={
    direct:["Local worker","The coordinator grants access to selected byte ranges. Each container downloads just those ranges and replies directly. Four workers took about 3.71 seconds for either engine when the local mirror limited their combined bandwidth to 32 MiB/s. Direct R2 needs a read-only key."],
    r2:["VM via pipe","The coordinator reads the index. Isolated workers read only the assigned Parquet ranges via a Mac relay and return counts over pipes. The filtered top ten took 48 R2 reads and zero writes. A lost worker can retry. A lost coordinator starts the query again."],
    disk:["VM via pipe","Workers reply directly. The coordinator also saves progress to its own disk, which a replacement can reopen. The same top ten took 48 R2 reads and zero writes."],
    bucket:["VM via R2","Earlier experiment for a replacement host without the original disk. Saving assignments, replies and progress in R2 cost 24 extra reads and 33 writes on the four-worker top ten. This requires explicit opt-in."],
    command:["Command","Verified locally. The worker gets a task ID, fetches its ranges and returns the location and checksum of its result."],
    retry:["Handler","Verified locally. The first reply was lost. The handler ran the same task again. Only the current attempt counted."],
    isolated:["Container","Verified locally. We ran 13 tasks twice without network access, once by command and once through the handler. Both returned the same bytes on every task."],
    lambda:["Lambda emulator","The coordinator reads the index and authorizes exactly the selected ranges. A local Lambda runtime downloads those bytes and replies directly. Four warm slots took 363 ms on the burst query. AWS provisioning and billing remain untested."],
    pod:["EKS Distro","One local Kubernetes node scaled from one to four pods and back. A pod died with a completed reply. Its replacement reran the task and the final count included it once. Managed EKS and machine loss remain open."]
  }[choice];
  $("deliveryWorker").textContent=label;
  $("deliveryHint").textContent=hint;
}
function queueDemo(){
  return `<figure class="demo">
    <div class="row"><label for="queuePolicy">Which waiting query gets the next opening?</label>
      <select id="queuePolicy">
        <option value="fifo">Arrival order</option>
        <option value="bounded">Two passes allowed</option>
        <option value="protected">Two passes already used</option>
      </select>
    </div>
    <div class="deliveryFlow" aria-label="Illustrative admission order" id="queueExample"></div>
    <figcaption class="hint" id="queueWhy" aria-live="polite"></figcaption>
  </figure>`;
}
function showQueue(){
  const policy=$("queuePolicy").value;
  const order=policy==="bounded"?["Lookup A","Lookup B","Large job"]:["Large job","Lookup A","Lookup B"];
  $("queueExample").innerHTML=order.map((name,i)=>i===0?`<b>${name}</b>`:`<span>${name}</span>`).join('<i aria-hidden="true">→</i>');
  $("queueWhy").textContent={
    fifo:"Three queries are already running. A large job arrived before two urgent lookups, so it starts first. Even a lookup with no matches can be late before it checks the index.",
    bounded:"Both lookups have earlier deadlines. They can each move up one place. The large job has now waited its full allowance, so the next opening goes to it.",
    protected:"Two other lookups already passed this job. Even the shortest new deadline must wait. This limits how often a job can lose its turn. No running query is interrupted."
  }[policy];
}
function scaleDemo(){
  return `<figure class="demo">
    <div class="row"><label for="quietMinutes">Demand over 20 minutes</label>
      <select id="quietMinutes">
        <option value="0">Always busy</option>
        <option value="4">4 quiet minutes</option>
        <option value="10" selected>10 quiet minutes</option>
        <option value="16">16 quiet minutes</option>
        <option value="20">Always quiet</option>
      </select></div>
    <div class="row"><label for="transitionMinutes">Time to start and to drain</label>
      <select id="transitionMinutes">
        <option value="0">Instant</option>
        <option value="1" selected>1 min each</option>
        <option value="2">2 min each</option>
      </select></div>
    <div class="capacityGrid" id="capacityGrid" aria-hidden="true"></div>
    <div class="capacityKey"><span>4 workers</span><span>1 column per minute</span></div>
    <div class="capacityLegend">
      <span><i class="on"></i>Ready</span><span><i class="start"></i>Starting</span>
      <span><i class="drain"></i>Draining</span><span><i></i>Off</span>
    </div>
    <figcaption class="hint" aria-live="polite"><strong id="capacityTotal"></strong>
      <span id="capacityCost"></span> Model only. Each row is one worker.
      The coordinator runs in both cases and is excluded.</figcaption>
  </figure>`;
}
function showCapacity(){
  const quiet=Number($("quietMinutes").value);
  const edge=quiet/2, burst=quiet>0&&quiet<20;
  $("transitionMinutes").disabled=!burst;
  const transition=burst?Number($("transitionMinutes").value):0;
  const ideal=80-3*quiet, overhead=6*transition, minutes=ideal+overhead;
  $("capacityGrid").innerHTML=Array.from({length:80},(_,i)=>{
    const minute=i%20;
    if(i<20 || (minute>=edge && minute<20-edge))return '<i class="on"></i>';
    if(minute>=edge-transition && minute<edge)return '<i class="start"></i>';
    if(minute>=20-edge && minute<20-edge+transition)return '<i class="drain"></i>';
    return '<i></i>';
  }).join("");
  $("capacityTotal").textContent=`${minutes} of 80 worker-minutes · ${(80-minutes)*100/80}% saved`;
  $("capacityCost").textContent=burst?
    `With instant changes, the pool uses ${ideal} worker-minutes. Starting three workers before the burst and letting them finish accepted work afterward adds ${overhead}.`:
    quiet===0?"All four workers stay ready throughout.":"One worker handles the whole interval.";
}
function reducerDemo(){
  return `<figure class="demo">
    <div class="row"><label for="reducerCount">Who combines a million groups?</label>
      <select id="reducerCount">
        <option value="1">One reducer</option><option value="2">Two reducers</option>
        <option value="4" selected>Four reducers</option>
      </select></div>
    <div class="row"><label for="reducerOutput">Which rows do we need?</label>
      <select id="reducerOutput"><option value="ten">Top ten</option><option value="all">All groups</option></select></div>
    <div class="deliveryFlow"><span>1,000,000 keys</span><i aria-hidden="true">→</i>
      <b id="ownerShare"></b><i aria-hidden="true">→</i><span id="finalRows"></span></div>
    <figcaption class="hint" id="reduceHint" aria-live="polite"></figcaption>
  </figure>`;
}
function showReducers(){
  const count=Number($("reducerCount").value), ten=$("reducerOutput").value==="ten";
  $("ownerShare").textContent=`${(1000000/count).toLocaleString("en-US")} per reducer`;
  $("finalRows").textContent=ten?(count===1?"10 winners":`${10*count} candidates`):"1,000,000 rows";
  $("reduceHint").textContent="Even split, rounded for illustration. Each key has one owner. "+
    (count===1?"The coordinator receives every partial count and ranks the totals.":ten?
      "Every owner sends its top ten. Anything discarded already has ten keys ahead of it. The coordinator ranks all candidates using the same tie-breaker.":
      "Each reducer returns sorted totals. The coordinator must still merge and return every row.");
}
function recoveryDemo(){
  return `<figure class="demo">
    <div class="row"><label for="recoveryStage">With disk recovery, what needs repeating?</label>
      <select id="recoveryStage"><option value="0">Before the crash</option><option value="1" selected>New owner</option><option value="2">Final answer</option></select>
    </div>
    <div class="prefixGrid" aria-hidden="true"><span>1</span><span>2</span><span>3</span><span>4</span><span>5</span><span>6</span></div>
    <figcaption class="hint" id="recoveryHint" aria-live="polite"></figcaption>
  </figure>`;
}
function showRecovery(){
  const n=Number($("recoveryStage").value);
  $("recoveryHint").closest(".demo").querySelector(".prefixGrid").dataset.step=String(n);
  $("recoveryHint").textContent=[
    "The coordinator saved six replies on its attached disk. It confirmed only the first four before we killed the process. No worker wrote to R2.",
    "The replacement locks the same directory. It trusts only the four confirmed replies after verification. It reruns 5 and 6, reading 1,440 Parquet bytes.",
    "All six count once. Replaying the finished job needs the original index and the local directory. It starts no worker VMs and reads no Parquet."
  ][n];
}
function rankDemo(){
  return `<figure class="demo">
    <div class="row"><label for="rankStage">Which key wins?</label>
      <select id="rankStage"><option value="all">Merge all counts</option><option value="first">Keep each local winner</option></select>
    </div>
    <div class="sgGrid">
      <span></span><span>Key A</span><span>Key B</span><span>Key C</span>
      <span>Worker 1</span><b>5</b><b class="sharedKey">4</b><b>0</b>
      <span>Worker 2</span><b>0</b><b class="sharedKey">4</b><b>6</b>
      <span>Total</span><b>5</b><b class="sharedKey" id="sgTotal">8</b><b>6</b>
    </div>
    <figcaption class="hint" id="sgExplanation" aria-live="polite"></figcaption>
  </figure>`;
}
function showRank(){
  const trim=$("rankStage").value==="first";
  $("sgTotal").textContent=trim?"–":"8";
  $("sgTotal").closest(".sgGrid").classList.toggle("trim",trim);
  $("sgExplanation").textContent=trim
    ? "Wrong result · C wins with 6 because both workers dropped B."
    : "Example · B comes second twice. Adding both counts first gives B the global win with 8.";
}
function detailHTML(x){
  const [path,anchor,text]=data.sources[x.source];
  const done=x.state==="verified", pinned=saved.has(x.id);
  const needs=(x.needs || []).filter(id=>byID.get(id).state!=="verified");
  const downstream=entries.filter(t=>t.needs?.includes(x.id)).map(t=>t.id);
  const next=x.id===data.focus;
  const related=needs.length?needs:downstream;
  const source=anchor ? report(anchor,text) : `<a class="jump" href="#coverage">${esc(text)} ${icon("next")}</a>`;
  return `<article class="detail">
    <div class="detailHead">
      ${code(x.id)}${badge(x.state)}
      ${next?'<span class="flag">Proposed next</span>':""}
      <div class="row">
        <button type="button" id="save" class="action" aria-pressed="${pinned}">${icon("bookmark",pinned?"filled":"")}${pinned?"Saved":"Save"}</button>
        <button type="button" id="link" class="iconButton" aria-label="Copy task link" title="Copy task link">${icon("link")}</button>
        ${small.matches?`<button type="button" id="close" class="iconButton" aria-label="Close task">${icon("close")}</button>`:""}
      </div>
    </div>
    <h2 id="detailTitle" tabindex="-1">${esc(x.title)}</h2>
    <p>${esc(x.today)}</p>
    ${["A06","S06","A14","A15","A16","A18","V06"].includes(x.id)?'<a class="jump" href="#limits">Inspect three-engine boundary tests '+icon("next")+'</a>':""}
    ${x.id==="S20"?capacityReport("burst","p95","Follow a worker through a live resize"):""}
    ${x.id==="S17"?capacityReport("small","tx","Compare the bytes sent for different task sizes"):""}
    ${x.id==="S12"?capacityReport("retry","gets","See which requests a lost reader repeats"):""}
    ${x.id==="S14"?report("computeReads","Compare 540 direct local reads"):""}
    ${x.id==="S14"?report("cpTopology","Estimate when a second host helps"):""}
    ${x.id==="S17"?report("cpMix","Compare throughput and missed deadlines"):""}
    ${x.id==="S17"?report("cpAdmission","Compare arrival order and limited priority"):""}
    ${x.id==="S19"||x.id==="S18"?report("stagedSQL","Compare large queries and network bytes"):""}
    ${x.id==="S18"?source:""}
    ${x.id==="S20"?report("cpMix","See measured results with a fixed pool"):""}
    ${["S12","V01","V02"].includes(x.id)?report("computeRecovery","Replay the Iceberg crash drill"):""}
    ${pinned?`<label class="kicker" for="note">Your review note</label>
      <textarea id="note" maxlength="1500" rows="3" placeholder="What should we decide or check?">${esc(saved.get(x.id))}</textarea>
      <p class="hint" id="where">${esc(privacy())}</p>`:""}
    ${x.id==="S01"?fileDemo():""}
    ${x.id==="S02"?updateDemo():""}
    ${x.id==="S18"?windowDemo()+operationDemo():""}
    ${x.id==="S13"?rankDemo():""}
    ${x.id==="S12"?recoveryDemo():""}
    ${x.id==="S14"?deliveryDemo():""}
    ${x.id==="S17"?queueDemo():""}
    ${x.id==="S20"?scaleDemo():""}
    ${x.id==="S19"?reducerDemo():""}
    ${needs.filter(id=>x.startWith?.[id]).map(id=>`<p>${esc(x.startWith[id])}</p>`).join("")}
    <h3 class="kicker">${done?"What we tested":"To do"}</h3>
    ${list(x.tasks,done)}
    <div class="criteria"><h3 class="kicker">${done?"Verified result":"How we’ll know it works"}</h3><p>${esc(x.pass)}</p></div>
    ${related.length?`<h3 class="kicker">${needs.length?"Needed to finish":"Enables"}</h3>${chips(related)}`:""}
    <div class="source"><code>${esc(path)}</code>${x.id==="S18"?report("distributedSQL","See earlier operator comparisons"):source}</div>
  </article>`;
}
function closeTask(){
  const id=active?.id;
  setFilters({id:""});
  if(id)$("row-"+id)?.focus({preventScroll:true});
}
function showDetails(x){
  const side=$("inspector"),sheet=$("sheet");
  const inSheet=small.matches && !!x;
  if(!inSheet && sheet.open)sheet.close();
  const dest=inSheet?sheet:side,other=inSheet?side:sheet;
  // Move the notification out before replacing the sheet's contents.
  if(sheet.contains($("toast")))document.body.append($("toast"));
  other.replaceChildren();
  if(!x){
    active=null;
    dest.replaceChildren();
    return;
  }
  const changed=active?.id!==x.id;
  active=x;
  const mode=$("deliveryMode")?.value;
  const policy=$("queuePolicy")?.value;
  const size=$("files")?.value;
  const change=$("iceChange")?.value;
  const op=$("relOp")?.value;
  const previous=new Map(["quietMinutes","transitionMinutes","reducerCount","reducerOutput","fileRun","activeKeys","runStorage"].map(id=>[id,$(id)?.value]));
  const offset=dest.scrollTop;
  dest.innerHTML=detailHTML(x);
  for(const [id,value] of previous){
    const node=$(id);
    if(!node)continue;
    if(value!==undefined)node.value=value;
    const update={quietMinutes:showCapacity,transitionMinutes:showCapacity,fileRun:showWindows,activeKeys:keyMemory,runStorage:keyMemory};
    node.addEventListener("change",update[id]||showReducers);
  }
  if($("quietMinutes"))showCapacity();
  if($("fileRun")){showWindows();keyMemory();}
  if($("relOp")){
    if(op)$("relOp").value=op;
    $("relOp").addEventListener("change",explainOp);
    explainOp();
  }
  if($("iceChange")){
    if(change)$("iceChange").value=change;
    $("iceChange").addEventListener("change",showUpdate);
    showUpdate();
  }
  if($("reducerCount"))showReducers();
  if($("deliveryMode")){
    if(mode)$("deliveryMode").value=mode;
    $("deliveryMode").addEventListener("change",showDelivery);
    showDelivery();
  }
  if($("queuePolicy")){
    if(policy)$("queuePolicy").value=policy;
    $("queuePolicy").addEventListener("change",showQueue);
    showQueue();
  }
  if($("rankStage")){
    $("rankStage").addEventListener("change",showRank);
    showRank();
  }
  if($("recoveryStage")){
    $("recoveryStage").addEventListener("change",showRecovery);
    showRecovery();
  }
  if($("files")){
    if(size)$("files").value=size;
    $("files").addEventListener("change",simulate);
    simulate();
  }
  if(!inSheet && changed)side.scrollTop=0;
  if(inSheet){
    $("close").onclick=closeTask;
    if(!sheet.open)sheet.showModal();
    if(changed)$("close").focus({preventScroll:true});
    sheet.scrollTop=changed?0:offset;
  }
  $("save").onclick=()=>toggleSave(x);
  $("link").onclick=()=>copy(location.href.split("#")[0]+"#"+x.id,"Task link copied");
  if($("note"))$("note").oninput=e=>{
    saved.set(x.id,e.target.value);
    persist();
    $("where").textContent=privacy();
    const title=$("row-"+x.id)?.querySelector(".taskName");
    if(route().mode==="saved" && title){
      let note=title.querySelector("em");
      if(!note){note=document.createElement("em");title.append(note)}
      note.textContent=e.target.value;
    }
  };
}
function toggleSave(x){
  const removing=saved.has(x.id);
  if(removing && saved.get(x.id).trim() && !confirm("Remove this task from Saved and discard your note?"))return;
  if(removing)saved.delete(x.id);
  else saved.set(x.id,"");
  persist();
  if(removing && route().mode==="saved")setFilters({});
  else {
    // Keep the selection when a note is added to an automatically displayed task.
    history.replaceState(null,"",url({...route(),id:x.id}));
    renderList();
  }
  $("save")?.focus({preventScroll:true});
  toast(removing?"Removed from Saved":(ephemeral?"Saved in this tab":"Saved on this browser"));
}
function copySaved(){
  const r=route(),rows=matching(r).filter(x=>saved.has(x.id));
  if(!rows.length)return;
  const review=rows.map(x=>{
    const note=saved.get(x.id).trim();
    return `- [${x.id}] ${x.title} (${labels[x.state]})${note?"\n  Note — "+note:""}\n  ${x.state==="verified"?"Result":"Check"} — ${x.pass}`;
  });
  copy(["ZeroDuck review · "+dateLabel(data.reviewed),...review].join("\n\n"),"Review copied");
}
$("sheet").addEventListener("cancel",e=>{e.preventDefault();closeTask()});
$("sheet").addEventListener("click",e=>{
  if(e.target===$("sheet"))closeTask();
});
$("copyReview").onclick=copySaved;
$("list").addEventListener("click",e=>{
  const view=e.target.closest("[data-mode]");
  if(view)setFilters({mode:view.dataset.mode});
  if(e.target.closest("[data-reset]"))setFilters({find:"",goal:"",subset:""});
  if(e.target.closest("[data-all]"))setFilters({find:"",mode:"gaps",goal:"",subset:""});
  const row=e.target.closest(".task");
  if(row)smallReturn=window.scrollY;
});
$("goals").addEventListener("click",e=>{
  const pick=e.target.closest("[data-goal]");
  if(pick)setFilters({goal:route().goal===pick.dataset.goal?"":pick.dataset.goal});
});
$("find").addEventListener("input",e=>setFilters({find:e.target.value}));
$("subset").addEventListener("change",e=>setFilters({subset:e.target.value}));
window.addEventListener("keydown",e=>{
  if(e.key==="/" && !e.metaKey && !e.ctrlKey && !e.altKey && !$("panel-work").hidden &&
     !document.querySelector("dialog[open]") && !["INPUT","TEXTAREA","SELECT"].includes(e.target.tagName)){
    e.preventDefault();
    $("find").focus();
  }
});
window.addEventListener("storage",e=>{
  if(!ephemeral && e.key===storageKey && document.activeElement!==$("note")){
    saved=loadSaved();
    if(!$("panel-work").hidden)renderList();
  }
});

function showLimits(){
  const b=data.boundaries, fmt=n=>n.toLocaleString("en-US"), depth=b.groups.find(x=>x.key==="depth");
  const engines=[["ZeroDuck","zero"],["DuckDB","duck"],["Iceblood","ice"]];
  const entryPoints=[["File arguments","cli"],["File list","file_list"],["Indexed SQL","zero"],...engines.slice(1)];
  const entryTotal=rows=>Object.fromEntries(["total",...entryPoints.map(x=>x[1])].map(k=>[k,rows.reduce((v,x)=>v+x[k],0)]));
  const all=entryTotal(b.readers), common=entryTotal(b.readers.filter(row=>!row.unsupported));
  const guardOptions=[...new Set(b.register.map(g=>g.reader))];
  const options=(rows)=>rows.map(x=>`<option>${esc(x)}</option>`).join("");
  $("panel-limits").innerHTML=`
    <div class="limitTitle"><h2>Which queries finished correctly?</h2>
      <label class="limitSlice">Show <select id="limitSlice">
        <option value="all">All ${b.total} queries</option>
        <option value="other">Exclude nesting tests</option>
        <option value="depth">Only nesting tests</option></select></label></div>
    <div id="limitScores" class="limitScores" aria-live="polite"></div>
    <p class="limitNote" id="scoreContext"></p>
    <details class="limitMethod"><summary>What was tested and how the budgets differ</summary>
      <p>We checked row counts and complete values on the same local Parquet inputs, including duplicate rows and NULLs. ${b.ordered} queries also checked order. A refusal is a miss. All accepted answers matched. These checks measure correctness, with no speed ranking.</p>
      <p>ZeroDuck used one Linux ARM64 CPU and reserved two 256 MiB slots for the reader and coordinator. On macOS ARM64, DuckDB 2.0.1 used one thread and 512 MiB, and Iceblood 0.5.0-dev0 used one worker with its memory flag set to 512. The Iceblood binary is pinned by hash. These settings do not ensure equal process memory.</p>
      <p>ZeroDuck and DuckDB allowed 160 MiB of local scratch, or 3,074 MiB for two forced multi-pass cases. Iceblood has no matching CLI disk ceiling. DuckDB supplied reference answers for ${b.reruns} depth refusals with the depth setting raised to 16,384. Those reruns stay outside the score.</p>
    </details>
    <div class="capacityLinks"><button data-section="guards">Explore ${b.register.length} limits</button>
      <button data-section="entryPoints">Compare readers</button><button data-section="matrix">See ${b.groups.length} test families</button></div>
    <section class="limitDemo">
      <div><div class="kicker">A06 · Worker replies</div><h2>Why one more group broke a query</h2>
      <p>Each distinct ID needs 96 bytes for its key and count in this example. Even a query returning one winner has to combine counts across workers first.</p>
      <a href="#A06" class="jump">See the fix ${icon("next")}</a></div>
      <div><label for="limitRows">Groups in one task <output id="limitCount" for="limitRows"></output></label>
      <input type="range" min="1" max="87000" value="43691" step="1" id="limitRows">
      <div class="limitChoices"><button type="button" data-n="43690">43,690</button><button type="button" data-n="43691">+1 group</button><button type="button" data-n="80000">80,000</button></div>
      <div class="limitTrack"><span id="limitFill"></span></div>
      <div id="limitOld"></div><div id="limitNow"></div>
      <small>Illustration · One batch holds up to 682 complete records.</small></div>
    </section>
    <details class="limitMethod spillExample"><summary>How can 559 KiB of input need 1.5 GiB of local disk?</summary>
      <div class="limitDemo">
        <div><div class="kicker">A16 · Measured on 8,388,609 rows</div>
        <h2>Three keys over budget</h2><p>The rows cycle through 131 keys. When the group table fills, the worker writes sorted counts to temporary disk, then starts again. With room for all keys it finishes in memory.</p>
        <a href="#A16" class="jump">Review local spill ${icon("next")}</a></div>
        <div><div class="kicker">Choose the in-memory group budget</div>
        <div class="capacityLinks">${b.passes.map((x,i)=>`<button data-run="${i}">${x.group_slots} slots</button>`).join("")}</div>
        <div id="spillMeasure" aria-live="polite"></div>
        <small>Worker file size only. All three engines agreed on every row. No object-store writes.</small></div>
      </div>
    </details>
    <details class="limitMethod frameExample"><summary>Why can a single extra byte stop a two-column query?</summary>
      <div class="limitDemo">
        <div><div class="kicker">S06 · One row with two large strings</div>
        <h2>Which fields do we need?</h2>
        <p>The worker reads at most 8 MiB at a time. The frame and the columns it decodes still share 73 MiB. The decoder rounds the frame up to a multiple of 16 bytes, then needs nine bytes per field.</p>
        <a href="#S06" class="jump">Inspect input limits ${icon("next")}</a></div>
        <div><div class="kicker">Choose a filter</div>
        <div class="capacityLinks"><button data-frame="0">One field</button><button data-frame="1">Both fields</button><button data-frame="2">Both + 1 byte</button></div>
        <div id="frameMeasure" aria-live="polite"></div>
        <small>Local files. DuckDB and Iceblood answered all three. The one-field query uses the larger file. Range totals exclude the index.</small></div>
      </div>
    </details>
    <section id="guards" class="limitBlock" tabindex="-1">
      <div class="limitTitle"><h2>What happens at the limit?</h2><span class="kicker" id="guardCount" aria-live="polite"></span></div>
      <div class="guardTools">
        <input id="guardQuery" type="search" placeholder="Search limits, readers or task IDs" aria-label="Search limits" maxlength="90">
        <select id="guardType" aria-label="Action or evidence">
          <option value="all">All actions</option><option value="recover">Automatic fallbacks</option>
          <option value="Stop">Hard stops</option><option value="Budget">Budget stops</option>
          <option value="Feature">Missing features</option><option value="Review">Needs a test</option>
          <option value="Guard">ZeroDuck tests only</option><option value="matrix">Matched queries</option></select>
        <select id="guardReader" aria-label="Reader"><option value="">All readers</option>${options(guardOptions)}</select>
      </div>
      <p class="guardHelp">Open a row for the behavior, remaining work and source. A matched query covers a particular test point. Internal guard tests cover ZeroDuck alone. Unmeasured limits come from code review.</p>
      <div id="guardRows"></div><button id="guardMore" class="limitMore" type="button"></button>
    </section>
    <section class="limitBlock" id="entryPoints" tabindex="-1">
      <h2>Which ZeroDuck reader did you use?</h2>
      <p class="limitNote">These ${all.total} checks are part of the totals above. Of these, ${common.total} share a query shape across all readers. The older programs use fixed arenas on one CPU. A memory cap equivalent to the indexed reader was unavailable.</p>
      <div class="entryGrid entryLabels"><span>Matching answers</span>${entryPoints.map(([label])=>`<span>${label}</span>`).join("")}</div>
      ${[...b.readers,{name:"All "+all.total+" cases",...all}].map(row=>`
        <div class="entryGrid"><b>${esc(row.name)}</b>
        ${entryPoints.map(([label,k])=>`<span class="${row[k]<row.total?"refused":""}"><small>${label}</small>${row.unsupported&&k==="file_list"?"Unsupported":row[k]+" / "+row.total}</span>`).join("")}</div>`).join("")}
      <p class="limitNote">Both file readers now handle 33 sums, 17 IN members and 8,192 tokens. Both refused 131,073 ranked winners. File arguments also refused a text key over 1 MiB and 65 winners for a two-key group.</p>
      <p class="limitNote">The single-node tab covers incremental local spill, parallel reduction and much wider statements. Those additional trials are separate from the 624 checks here.</p>
      <p class="limitNote">On the ${common.total} common cases, file arguments returned ${common.cli} answers and file lists returned ${common.file_list}. File lists cannot group by text or multiple keys, and have no dimension input for the six joins. All ${all.total-common.total} unsupported cases stay in the totals.</p>
      <h3 id="fileCounts" tabindex="-1">What if there are 65,536 files in the list?</h3>
      <p class="limitNote">Three additional checks repeat two physical files. Only the last two entries match, so counting both must give 7 + 7 = 14. This tests file occurrences, including duplicates. It gives no timing or distinct-file scalability estimate.</p>
      <div class="entryGrid entryLabels"><span>File entries</span>${entryPoints.map(([label])=>`<span>${label}</span>`).join("")}</div>
      ${b.files.map(row=>`<div class="entryGrid"><b>${fmt(row.n)}</b>
        ${entryPoints.map(([label,k])=>`<span class="${row[k]?"":"refused"}"><small>${label}</small>${row[k]?"14":"Declined"}</span>`).join("")}</div>`).join("")}
      <p class="limitNote">At 65,536 entries use <code>--files-from</code> if it supports the query, or use indexed SQL. At that size indexed SQL fetched ${fmt(b.files[2].index_bytes)} index bytes and ${b.files[2].data_bytes} data bytes locally. The operating system can reject long argument lists earlier.</p>
      ${b.paths?`<h3 id="pathSizes" tabindex="-1">When is it the operating system?</h3>
      <p class="limitNote">A plain file open and the two ZeroDuck file readers in Linux accepted paths up to ${fmt(b.paths.filter(x=>x.linux).at(-1).size)} bytes. On macOS a plain open, DuckDB and Iceblood succeeded through ${fmt(b.paths.filter(x=>x.mac).at(-1).size)} bytes. All declined one more byte on their own system. We varied only the repeated separators in the same path and checked the final sum. Indexed SQL reads a pin, so it has no input path in this test. The six platform checks stay outside the score.</p>`:""}
    </section>
    <section id="matrix" class="limitResults limitBlock" tabindex="-1"><div class="limitTitle"><h2>Matched local checks</h2>
      <label><input type="checkbox" id="onlyMiss"> Only gaps</label></div>
      <div class="limitRow limitLabels"><span>Tested boundary</span><span>ZeroDuck</span><span>DuckDB</span><span>Iceblood</span></div>
      <div id="limitResults"></div>
    </section>
    <div class="chips">${["A05","A06","A09","A10","A14","A15","A16","A18","S06","V06"].map(chip).join("")}</div>`;
  function update(){
    const n=Number($("limitRows").value), bytes=n*96, excess=bytes-4194304;
    $("limitCount").textContent=fmt(n);
    $("limitFill").style.width=(bytes/(87000*96)*100)+"%";
    $("limitFill").classList.toggle("over",excess>0);
    $("limitOld").textContent=excess>0 ? "Old reply exceeded 4 MiB by "+fmt(excess)+" bytes" : "Old reply fit with "+fmt(-excess)+" bytes to spare";
    $("limitNow").textContent="Now sent in "+fmt(Math.ceil(n/682))+" bounded "+(n<=682?"batch":"batches");
  }
  function scores(){
    const mode=$("limitSlice").value;
    const value=k=>mode==="all"?b[k]:mode==="depth"?depth[k]:b[k]-depth[k];
    $("limitScores").innerHTML=engines.map(([name,key])=>`
      <div><b>${name}</b><strong>${value(key)} <small>/ ${value("total")}</small></strong>
      <meter value="${value(key)}" max="${value("total")}" aria-label="${name} matching answers"></meter></div>`).join("");
    $("scoreContext").innerHTML=mode==="depth"?
      "All DuckDB and Iceblood refusals were in this family. The same depth can pass with parentheses and fail inside CASE. The totals depend on which shapes we test.":
      `<b>ZeroDuck declined ${value("total")-value("zero")-b.feature} queries at a capacity limit and ${b.feature} for unsupported SQL operations.</b> Every returned answer matched. ${mode==="all"?"All "+depth.total+" nesting tests are included. ":""}On the original ${b.base} checks, matches rose from ${b.prior} to ${b.repeat}.`;
    rows();
  }
  function rows(){
    const scope=$("limitSlice").value;
    const filtered=b.groups.filter(x=>(scope==="all"||(scope==="depth")===(x.key==="depth")) &&
      (!$("onlyMiss").checked || [x.zero,x.duck,x.ice].some(n=>n<x.total)));
    $("limitResults").innerHTML=filtered.map(x=>`<div class="limitRow" id="family-${x.key}" tabindex="-1">
      <div><a href="#${esc(x.id)}">${esc(x.name)} ${code(x.id)}</a>
      <small>${esc(x.detail)}</small>
      ${engines.map(([name])=>{
        const stopped=x.rejections[name.toLowerCase()];
        if(!stopped)return "";
        const labels=Object.entries(stopped).map(([label,n])=>esc(label)+(n>1?" × "+n:"")).join(", ");
        return x.key==="depth"?`<details><summary>${name} · ${Object.values(stopped).reduce((a,n)=>a+n,0)} refused</summary><small>${labels}</small></details>`:
          `<small class="refused">${name} stopped on ${labels}</small>`;
      }).join("")}</div>
      ${[x.zero,x.duck,x.ice].map((n,i)=>`<span class="${n===x.total?"":"refused"}"><small>${engines[i][0]}</small>${n} / ${x.total}</span>`).join("")}
    </div>`).join("") || '<p class="limitNote">Every recorded case matched.</p>';
  }
  function spill(index){
    const x=b.passes[index];
    document.querySelectorAll("[data-run]").forEach(el=>el.setAttribute("aria-pressed",String(+el.dataset.run===index)));
    $("spillMeasure").innerHTML=`<div class="spillSlots" aria-hidden="true">${Array.from({length:Math.max(x.group_slots,x.rows)},(_,i)=>`<i class="${i>=x.group_slots?"miss":i>=x.rows?"free":""}"></i>`).join("")}</div>
      <p>${x.rows} keys · <b>${x.worker_spill?(x.worker_spill/(1<<30)).toFixed(1)+" GiB":"0 bytes"}</b> on local disk<br>${fmt(x.data_bytes)} input bytes</p>`;
  }
  function showFrame(i){
    if(!b.frames){$("panel-limits").querySelector(".frameExample").hidden=true;return}
    panel.querySelectorAll("[data-frame]").forEach(el=>el.setAttribute("aria-pressed", String(+el.dataset.frame===i)));
    const test=b.frames[i], room=73*1048576-test.need;
    $("frameMeasure").innerHTML=`
      <div class="limitTrack"><span class="${room<0?"over":""}" style="width:${Math.min(100,test.need*100/(73*1048576))}%"></span></div>
      <p><b>${room<0?"Refused · "+fmt(-room)+" bytes over budget":"Matched · "+fmt(room)+" bytes free"}</b><br>
      ${fmt(test.input)} bytes in the frame<br>${fmt(test.need)} bytes including vectors<br>
      ${test.reads===null?"Stopped before data reads":fmt(test.size)+" bytes in "+test.reads+" reads"}</p>`;
  }
  function jumpTo(id){
    const node=$(id);
    node.focus({preventScroll:true});
    node.scrollIntoView({block:"start"});
  }
  let expanded=false;
  function guards(){
    const query=$("guardQuery").value.toLowerCase().trim().split(/\s+/), view=$("guardType").value,
      reader=$("guardReader").value, auto=["Stream","Spill","Rewrite","Replay","Scan"];
    const chosen=b.register.filter(g=>{
      const include=view==="all"||g.action===view||g.coverage===view||(view==="recover"&&auto.includes(g.action))||
        (view==="matrix"&&!["Guard","Review"].includes(g.coverage));
      const text=Object.values(g).join(" ").toLowerCase();
      return include&&(!reader||reader===g.reader)&&query.every(word=>text.includes(word));
    });
    $("guardCount").textContent=chosen.length+" / "+b.register.length+" limits";
    $("guardRows").innerHTML=chosen.slice(0,expanded?chosen.length:7).map(g=>{
      const measured=!["Review","Guard"].includes(g.coverage);
      const state=g.coverage==="paths"?"OS control":measured?"Matched queries":g.coverage==="Guard"?"ZeroDuck only":"Unmeasured";
      return `<details class="guard"><summary>
        <span class="guardKind ${auto.includes(g.action)?"auto":""}">${esc(g.action)}</span>
        <span><small>${esc(g.reader)} · ${esc(g.id)}</small><b>${esc(g.boundary)}</b></span>
        <span class="guardState">${state}</span>${icon("next")}</summary>
        <div><p>${esc(g.detail)}</p>
        <p class="guardSource">${esc(g.source)}</p>
        <div class="capacityLinks"><a href="#${g.id}">Review ${g.id}</a>
        ${g.coverage==="files"?'<button data-point="fileCounts">File count comparison ↗</button>':
          g.coverage==="paths"?'<button data-point="pathSizes">File path comparison ↗</button>':
          g.coverage==="spill"?'<a href="#node">Direct SQL spill results ↗</a>':
          measured?g.coverage.split(",").map(k=>`<button data-family="${k}">${esc(b.groups.find(x=>x.key===k).name)} ↗</button>`).join(""):""}</div>
        </div></details>`;
    }).join("")||'<p class="limitNote">No matches. Try a different reader or clear the search.</p>';
    $("guardMore").hidden=chosen.length<=7;
    $("guardMore").textContent=expanded?"Show fewer limits":"Show all "+chosen.length+" limits";
    $("guardRows").querySelectorAll("[data-point]").forEach(el=>el.onclick=()=>jumpTo(el.dataset.point));
    $("guardRows").querySelectorAll("[data-family]").forEach(el=>el.onclick=()=>{
      $("onlyMiss").checked=false;
      $("limitSlice").value="all";
      scores();
      jumpTo("family-"+el.dataset.family);
    });
  }
  $("onlyMiss").onchange=rows;
  $("limitSlice").onchange=scores;
  $("limitRows").oninput=update;
  $("guardMore").onclick=()=>{expanded=!expanded;guards();if(!expanded)jumpTo("guards")};
  for(const id of ["guardQuery","guardType","guardReader"])$(id).oninput=()=>{expanded=false;guards()};
  const panel=$("panel-limits");
  panel.querySelectorAll("[data-n]").forEach(el=>el.onclick=()=>{$("limitRows").value=el.dataset.n;update()});
  panel.querySelectorAll("[data-section]").forEach(el=>el.onclick=()=>jumpTo(el.dataset.section));
  panel.querySelectorAll("[data-run]").forEach(el=>el.onclick=()=>spill(+el.dataset.run));
  panel.querySelectorAll("[data-frame]").forEach(el=>el.onclick=()=>showFrame(+el.dataset.frame));
  showFrame(1);
  update();
  scores();
  guards();
  spill(0);
}

function showCoverage(){
  const tp=data.tpch, verified=new Set(tp.verified);
  const scores=[
    ["18 / 18","Selected local SQL","ZeroDuck benchmark"],
    [verified.size+" / 22","Full TPC-H queries","ZeroDuck verified"],
    ["22 / 22","SF1 reference answers","DuckDB control"]
  ];
  const matrix=data.coverage.map(([name,local,files,r2,id])=>{
    const cells=[local,files,r2,data.poolCoverage[name]].map(value=>value?`<td>${esc(value)}</td>`:
      '<td class="missing"><span aria-hidden="true">—</span><span class="sr">Unsupported</span></td>').join("");
    return `<tr data-r2="${!!r2}"><th scope="row"><a href="#${id}">${esc(name)} ${icon("next")}</a></th>${cells}</tr>`;
  });
  const batches=tp.batches.map(([title,qs,ids],i)=>{
    const nums=qs.map(q=>`<span class="${verified.has(q)?"ok":""}">Q${q}${verified.has(q)?" ✓":""}</span>`).join("");
    return `<article class="batch"><div class="row"><h3>${esc(title)}</h3><span class="letter">Batch ${String.fromCharCode(i+65)}</span></div>
      <div class="queryIDs">${nums}</div>${chips(ids)}</article>`;
  });
  $("panel-coverage").innerHTML=`
    <div class="scores">${scores.map(([n,t,d])=>`<div><strong>${n}</strong><span><b>${t}</b>${d}</span></div>`).join("")}</div>
    <section class="bench">
      <div class="benchTitle"><h2>What works where</h2>
        <label class="modeToggle"><input type="checkbox" id="onlyMissing">Unsupported on R2</label>
      </div>
      <p>Select a feature to see the related task. A dash means unsupported in that mode. Each label describes the supported subset.</p>
      <label class="matrixView">Compare
       <select id="matrixChoice"><option value="remote">Pinned R2 and the worker pool</option><option value="local">Local SQL and file streaming</option></select>
      </label>
      <table class="matrix" data-view="remote"><thead><tr><th scope="col">Feature</th><th scope="col">Local SQL</th><th scope="col">File stream</th><th scope="col">Pinned R2</th><th scope="col">Worker pool</th></tr></thead>
      <tbody>${matrix.join("")}</tbody></table>
      <p>File streams use a supplied path list. Pinned R2 is the single streaming reader. The worker pool includes the earlier three-column queries and the new analytical SQL mode. Both use dedicated Linux workers on one host. The new mode used an HTTPS mirror. ${report("sqlLab","Compare analytical queries")} ${report("distributedSQL","Earlier pool timings")}</p>
    </section>
    <section class="bench">
      <div class="benchTitle"><h2>Path to the 22 TPC-H queries</h2>${report("sqlLab","See the SQL comparisons")}</div>
      <p>Each check mark requires the original SQL and the full SF1 result. Q1 and Q6 passed locally and in the four-worker pool. Q12 also reads 1.5 million orders and passed on one core. Parameter changes and the part-key lookup are separate experiments.</p>
      <div id="batches">${batches.join("")}</div>
    </section>`;
  $("matrixChoice").onchange=e=>{
    $("panel-coverage").querySelector(".matrix").dataset.view=e.target.value;
  };
  $("onlyMissing").onchange=e=>{
    document.querySelectorAll("tr[data-r2=true]").forEach(tr=>tr.hidden=e.target.checked);
  };
}
function showChecks(){
  const box=$("panel-checks"), r=data.evidence;
  if(!r){
    box.innerHTML=`<section class="checkNote"><h2>No complete record available</h2>
      <p>The roadmap and benchmark report are available. To inspect the working tree, run <code>python3 workspace/check.py status</code> from the project folder.</p></section>`;
    return;
  }
  const fmt=n=>n.toLocaleString("en-US"), l=r.limits, t=r.tools, w=r.proofs.writer, pilot=r.retirement;
  const groupNames={audit:"Saved results & documentation",build:"Build, layout & I/O",proofs:"Local proofs & models",guest:"DuckDB & guest tests"};
  const proofNames={frontend:"Original SQL front end",joins:"Shared reader joins",buffer:"Buffer and scheduler",stream:"File list and spill",remote:"R2 planner and reader",scatter:"Worker and gatherer",exchange:"Key owners and offsets",relations:"Join and distinct arithmetic","disk-merge":"Disk merge offsets and counts",writer:"Index creation",selector:"Earlier index selector",wide:"64-bit index study"};
  const imageNames={text:"Text SQL + joins",shared:"Shared SQL + joins",stream:"File list + spill",remote:"Remote reader",planner:"Range planner",partial:"Batch worker",gather:"Final merge",route:"Key routing + ordered merge",ordered:"Ordered counts",relations:"Distributed SQL operators",external:"Merge sorted counts on disk",frontend:"Original SQL control"};
  proofNames.sparse="Sparse join lookups and group offsets";
  imageNames.sparse="SQL + sparse joins";
  proofNames.adaptive="Local SQL, sort buffers and join batch reduction";
  imageNames.adaptive="SQL + bounded grouping and joins";
  imageNames["native-cli"]="Standalone local SQL CLI";
  imageNames["external-sql"]="Raw SQL core + exact distinct spill";
  proofNames["external-sql"]="Local SQL, distinct membership and merge bounds";
  proofNames.analytics="Analytical lookup, Zstandard bounds, text groups and spill";
  Object.assign(imageNames,{"qa-bind":"Schema and SQL binder","qa-route":"Posting union","qa-exec":"Analytical scan and merge"});
  const definition=(key,text)=>`<div><dt>${esc(key)}</dt><dd>${esc(text)}</dd></div>`;
  const channels=r.tests.reduce((sum,row)=>sum+(row.apple_channels||0),0);
  const commands=r.tests.reduce((sum,row)=>sum+(row.apple_invocations||0),0);
  const groups=Object.entries(groupNames).map(([group,name])=>{
    const rows=r.tests.filter(x=>x.group===group);
    return `<details class="suite"><summary>${name}<span>${rows.length} passed</span></summary>
      <ul>${rows.map(x=>`<li><div>${esc(x.what)}${x.cases?` · ${fmt(x.cases)} cases`:""}</div><code>${esc(x.key)}</code></li>`).join("")}</ul></details>`;
  }).join("");
  box.innerHTML=`
    <section class="checkBand">
      <div><div class="kicker">Last recorded full run</div><strong>${r.tests.length} checks passed</strong>
        <p>Offline tests and saved benchmark results on a Linux ARM64 guest and its Mac host. DuckDB ${esc(t.duckdb)} was the reference. This run made no live R2 measurements.</p></div>
      <div><div class="kicker">Proof boundary</div><strong>Whole reader still open</strong>
        <p>ZeroLang checked selected instruction sequences. The whole executable check stops at embedded data at byte 976. SQL and storage behavior still need independent tests.</p></div>
    </section>
    <div class="checkGrid">
      <section><h2>What ran</h2><p>Expand a group to see the individual checks. Each short name works with <code>python3 workspace/check.py NAME</code>.</p>
        ${groups}
        ${channels?`<p><b>Apple test connections</b> · ${fmt(commands)} fresh Linux processes shared ${fmt(channels)} interactive sessions across the instrumented test groups. One session can serve many commands. Open pipes on the Mac require a separate measurement.</p>`:""}
        <p>Git base <code>${esc(r.base)}</code>${r.dirty?" plus local changes":""}. Run <code>python3 workspace/check.py status</code> to compare this record with the current checkout and any later attempts.</p>
      </section>
      <section><h2>What the proofs cover</h2>
        <p>Z3 checked ${w.conditions} conditions for index creation. Bitwuzla agreed on all ${w.conditions-w.ineligible} it could check. Two conditions relied on Z3 alone.</p>
        <details class="suite"><summary>Instruction proofs<span>By component</span></summary>
          <ul>${Object.entries(proofNames).filter(([k])=>r.proofs[k]).map(([k,name])=>{
            const p=r.proofs[k];return `<li><div>${name}<small>${p.conditions} conditions · ${p.refuted} false claims rejected</small></div><b>${p.slices} slices</b></li>`;
          }).join("")}</ul></details>
        <p>We also simulated ${r.io.stream} local and ${r.io.remote} remote I/O cases. These cover short transfers, interrupted operations and failures.</p>
        ${r.delivery?`<p>The local delivery model checked ${fmt(r.delivery.distinct)} distinct states and caught ${r.delivery.counterexample} deliberately broken rules. It covers three tasks and two attempts. Multi-host recovery is still open.</p>`:""}
        ${r.recovery?`<p>The recovery model explored ${fmt(r.recovery.distinct)} states for four tasks and two leaders. It caught ${r.recovery.counterexample} broken rules, including a late result, a duplicate and a change of snapshot. It assumes conditional writes work. It cannot prove the complete reader or guarantee progress after a crash.</p>${report("exRecovery","Replay the live R2 crash test")}`:""}
        ${r.sharing?`<p>The shared pool model checked ${fmt(r.sharing.distinct)} states and caught ${r.sharing.counterexample} broken rules. Two slots could leave three remote attempts outstanding. Keeping every uncertain slot reserved ruled that out across ${fmt(r.sharing.held)} states and can exhaust the pool.</p>${report("sharedQueue","Compare four queries in one pool")}`:""}
        ${r.ledger?`<p>The disk budget model checked ${fmt(r.ledger.distinct)} states and caught ${r.ledger.counterexample} unsafe changes. A replacement can use a free slot while another reply is still unconfirmed. This assumes one owner and atomic disk updates.</p>${report("poolLedger","Replay the two restarts")}`:""}
        ${r.confirmation?`<p>The confirmation model checked ${fmt(r.confirmation.distinct)} states and caught ${r.confirmation.counterexample} unsafe changes. An old completion can never free a newer invocation under the one-send assumption. A proxy that silently resends requests breaks this guarantee.</p>${report("cpMix","See the lost reply experiment")}`:""}
        ${r.rounds?`<p>The staged query model checked ${fmt(r.rounds.distinct)} states. It caught ${r.rounds.counterexample} unsafe changes, including counting an acknowledged batch twice, discarding its data too soon or giving a retry a fresh read budget.</p>`:""}
        ${r.peer?`<p>The two-input exchange model checked ${fmt(r.peer.distinct)} states and caught ${r.peer.counterexample} unsafe changes. With three input tasks and two reducers, the model required a receipt for every contribution, even empty ones. A separate trace finished after both a reader retry and a reducer retry.</p>${report("distributedSQL","See the measured join cases")}`:""}
        <div class="checkNote"><h3>Why a passing test can reveal a risk</h3>
          <p>The cleanup model produced ${pilot.counterexample} expected counterexamples. All ${pilot.replays} replays matched the saved outcomes, including cases where a delayed delete broke a new snapshot. Remote deletion remains disabled.</p>
          <a href="#V01">Review snapshot correctness →</a></div>
      </section>
      <section><h2>Which limit applies?</h2>
        <p>The new writer streams manifests and keeps its working inventory on disk. The original capture path has a separate file limit.</p>
        <dl>${definition("Original Iceberg capture",fmt(l.inventory_files)+" files per capture")}
          ${definition("Streaming publisher","409,700 physical files checked in one local snapshot")}
          ${l.writer_parents?definition("Iceberg manifest blocks",l.writer_block_mib+" MiB or "+fmt(l.writer_block_records)+" records per block. Up to "+fmt(l.writer_parents)+" parent steps per update.")+definition("Publisher defaults",fmt(l.writer_disk_mib)+" MiB per SQLite database. Reserve "+fmt(l.writer_reserve_mib)+" MiB of free disk."):""}
          ${definition("Directory budget",fmt(l.directory_files)+" files")}
          ${l.rpc_reply_bytes?definition("Direct worker messages",fmt(l.rpc_request_bytes)+" bytes per request, "+fmt(l.rpc_reply_bytes)+" bytes per reply, "+fmt(l.rpc_scratch_mib)+" MiB of local scratch per worker."):""}
          ${l.peer_window?definition("Dedicated pool",fmt(l.peer_window)+" tasks per batch by default, up to "+fmt(l.peer_window_cap)+". The job can repeat batches. Up to "+l.peer_map_mib+" MiB per partial and "+l.peer_held_mib+" MiB retained per reader.")+definition("Default reducer limits",l.peer_owner_mib+" MiB per reply, "+l.peer_rank_mib+" MiB final input, "+l.peer_tx_mib+" MiB reserved for exchanges including retries."):""}
          ${l.peer_disk_max_mib?definition("Optional local disk",fmt(l.peer_disk_min_mib)+" to "+fmt(l.peer_disk_max_mib)+" MiB per process. "+fmt(l.peer_block_bytes/1024)+" KiB blocks. Backpressure every "+l.peer_writeback_mib+" MiB. No object writes or recovery log."):""}
          ${definition("Reader batch",l.frame_files+" files by default, "+l.frame_max+" max")}
          ${definition("In-memory keys",fmt(l.local_keys)+" local, "+fmt(l.remote_keys)+" remote")}
          ${["native-cli","external-sql"].includes(r.defaultReader)?definition("Local SQL overflow","Exact distinct, text groups and integer counts can use private local disk. Joins retry in batches. A quota or binding refusal still stops the query."):r.defaultReader==="adaptive"?definition("Local SQL overflow","Integer grouped counts spill to local scratch. Oversized aggregate joins retry in batches. Only the final merge applies LIMIT."):""}
          ${definition("Scratch per reader",l.scratch_mib+" MiB, plus the same for the final merge")}
          ${l.scatter_readers?definition("Local workers",l.scatter_readers+" readers, "+l.batch_files+" files per task and "+l.attempts+" attempts by default")+definition("Local result traffic",l.partial_mib+" MiB per reply and "+l.exchange_mib+" MiB total accepted"):""}
          ${l.r2_workers?definition("R2 worker defaults",l.r2_workers+" VMs, "+l.r2_batch_files+" files per task and "+l.r2_attempts+" attempts")+definition("R2 worker storage",l.r2_scratch_mib+" MiB per spill area and "+l.r2_partial_mib+" MiB per decoded partial")+definition("R2 worker job",fmt(l.r2_data_mib)+" MiB of data and "+l.r2_result_mib+" MiB of CSV. No remote writes by default."):""}
          ${l.checkpoint_mib?definition("Optional local recovery",fmt(l.checkpoint_mib)+" MiB per job including up to "+l.r2_log_mib+" MiB of receipt pages. Leave "+fmt(l.checkpoint_reserve_mib)+" MiB free on the volume."):""}
          ${definition("Direct R2 data budget",fmt(l.data_reads)+" ranges or "+fmt(l.data_mib)+" MiB")}
          ${definition("Index budget",fmt(l.index_gets)+" reads or "+l.index_mib+" MiB")}
          ${definition("Direct R2 result budget",l.result_mib+" MiB")}</dl>
        <div class="chips">${chip("S01")}${chip("S02")}${chip("S18")}${chip("S19")}</div>
      </section>
      <section><h2>Reader builds</h2><p>The file size and first 12 digits of each SHA-256 identify the build used for these checks.</p>
        <dl>${Object.entries(imageNames).filter(([k])=>r.binaries[k]).map(([k,name])=>definition(name+(k===r.defaultReader?" · default":""),fmt(r.binaries[k].bytes)+" B · "+r.binaries[k].sha)).join("")}</dl>
        <details class="suite"><summary>Tool versions<span>Host</span></summary><dl>
          ${Object.entries({packer:"Packer",prover:"Prover",z3:"Z3",bitwuzla:"Bitwuzla",unicorn:"Unicorn",python:"Python",duckdb:"DuckDB"}).map(([k,name])=>definition(name,t[k])).join("")}
        </dl></details>
      </section>
    </div>`;
}

function showChanges(){
  $("panel-changes").innerHTML=`<ol class="history">${data.changes.map(c=>`
    <li><time datetime="${esc(c.date)}">${dateLabel(c.date)}</time>
      <article><span class="over">${esc(c.label)}</span><h2>${esc(c.title)}</h2>
      <p>${esc(c.why)}</p>${chips(c.items)}</article></li>`).join("")}</ol>`;
}
// Preserve the last reviewed scope across reloads. Comparing the actual tasks
// catches edits on the same day, even when their totals stay the same.
function trackReview(){
  const key = "zeroduck.roadmap.reviewed.v1";
  const {focus, goals, headline, coverage, poolCoverage, tpch, reviewed}=data;
  const items=entries.map(({phase,...item})=>({...item,stage:phase.order}));
  const latest=data.changes[0]?.title;
  const current=JSON.stringify({focus,goals,headline,items,coverage,poolCoverage,tpch,reviewed,latest});
  const raw=localStorage.getItem(key);
  if(!raw){localStorage.setItem(key,current);return}
  const before=JSON.parse(raw);
  const previous=new Map(before.items.map(t=>[t.id,t]));
  const changes=[];
  const different=(a,b)=>JSON.stringify(a)!==JSON.stringify(b);
  const link=x=>`<a href="#${x.id}">${esc(x.id+" · "+x.title)}</a>`;
  if(before.focus!==focus){
    changes.push(`The proposed next step moved from ${esc(before.focus)} to ${link(byID.get(focus))}.`);
  }
  if(before.headline!==headline || different(goals,before.goals)){
    changes.push(`The project goals were updated. <a href="#changes">Read the decision log</a>.`);
  }
  for(const item of items){
    const old=previous.get(item.id);
    if(!old){changes.push("Added "+link(item)+".");continue}
    const edits=[];
    if(item.state!==old.state)edits.push(esc(labels[old.state])+" → "+labels[item.state]);
    if(item.stage!==old.stage)edits.push("moved from "+esc(old.stage)+" to "+esc(item.stage));
    if(item.title!==old.title)edits.push("previously “"+esc(old.title)+"”");
    if(different(item.needs,old.needs))edits.push("dependencies changed");
    if(different(item.tasks,old.tasks))edits.push("task list changed");
    if(!edits.length && item.today!==old.today)edits.push("current behavior updated");
    let criteria="";
    if(item.pass!==old.pass){
      criteria=`<p><b>Before</b> · ${esc(old.pass)}</p><p><b>Now</b> · ${esc(item.pass)}</p>`;
    }
    if(edits.length || criteria)changes.push(link(item)+(edits.length?" · "+edits.join(", "):"")+criteria);
  }
  for(const old of before.items){
    if(!byID.has(old.id))changes.push("Removed "+esc(old.id+" · "+old.title)+".");
  }
  if(different(coverage,before.coverage) || different(poolCoverage,before.poolCoverage) || different(tpch,before.tpch)){
    changes.push('The <a href="#coverage">SQL coverage or TPC-H results</a> changed.');
  }
  if(before.latest!==latest)changes.push(`New decision · <a href="#changes">${esc(latest)}</a>`);
  if(!changes.length)return;
  $("since").textContent=changes.length+(changes.length===1?" change":" changes")+" since your last review";
  $("diff").innerHTML=changes.map(t=>`<li>${t}</li>`).join("");
  $("delta").hidden=false;
  $("ack").onclick=()=>{
    try{
      if(localStorage.getItem(key)===raw)localStorage.setItem(key,current);
      else {location.reload();return}
      $("delta").hidden=true;
      $("delta").open=false;
      toast("Review saved on this browser");
    }catch{toast("This browser could not save the review")}
  };
}


function navigate(){
  const r=route();
  // Keep the desktop inspector beside both the list and its last links.
  // Otherwise a long task scrolls under the fixed navigation at the bottom.
  const end=r.page==="work" && !small.matches ? $("list") : document.querySelector("main");
  end.append(document.querySelector("footer"));
  for(const name in pages){
    $("panel-"+name).hidden=name!==r.page;
    const link=$("nav-"+name);
    if(name===r.page)link.setAttribute("aria-current","page");
    else link.removeAttribute("aria-current");
  }
  const [title,description]=pages[r.page];
  $("stamp").textContent=r.page==="checks" ? (data.evidence ? "Run "+dateLabel(data.evidence.finished.slice(0,10))+" · "+data.evidence.finished.slice(11,16)+" UTC" : "No recorded run") : "Updated "+dateLabel(data.reviewed);
  document.title="ZeroDuck · "+title;
  $("title").textContent=title;
  $("headline").textContent=description;
  if(r.page==="work"){
    const item=renderList();
    if(location.hash==="#priorities"){
      $("priorities").open=true;
      $("priorities").scrollIntoView({block:"start"});
      return;
    }
    if(!r.id){window.scrollTo(0,0);return}
    if(!item)return;
    const target=$("row-"+item.id);
    if(!small.matches){
      const rect=target.getBoundingClientRect();
      const top=$("inspector").getBoundingClientRect().top;
      // Keep the selection visible, including when following a dependency far down the list.
      if(rect.top<135 || rect.bottom>innerHeight || top<0){
        const y=window.scrollY+rect.top;
        const start=window.scrollY+$("workspace").getBoundingClientRect().top;
        window.scrollTo(0,Math.max(start-86,y-176));
      }
    } else if(smallReturn===undefined){
      target.scrollIntoView({block:"center"});
    }
    smallReturn=undefined;
  }else{
    showDetails(null);
    window.scrollTo(0,0);
  }
}
$("goals").innerHTML=data.goals.map(goalCard).join("");
$("rankedTasks").innerHTML=data.priorities.map((r,i)=>{
  const disk=r.metric==="written", query=new URLSearchParams(disk?{spill:r.example}:{read:r.example,measure:r.metric});
  return `<li>
    <a class="suggested" href="#${esc(r.id)}"><span class="bullet">${i+1}</span>${esc(r.title)} ${icon("next")}</a>
    <p>${esc(r.why)}</p>
    <p><b>Target</b> ${esc(r.target)}</p>
    ${r.analytics?`<a class="jump" href="${esc(data.report)}?qa=${esc(r.example)}&amp;cost=${esc(r.metric)}#sqlLab">${esc(r.link)} ${icon("jump")}</a>`:r.capacity?capacityReport(r.capacity,r.metric,r.link):
      `<a class="jump" href="${esc(data.report)}?${esc(query.toString())}#${disk?"spillSQL":"stagedSQL"}">${esc(r.link)} ${icon("jump")}</a>`}
  </li>`;
}).join("");
$("report").href=data.report;
$("research").href=data.report+"#updates";
$("foot").textContent=(data.live?"":"Offline copy · ")+"Counts refer to tracked items. Verified results apply only to the tests described.";
showLimits();
showCoverage();
showChecks();
showChanges();
window.addEventListener("hashchange",navigate);
small.addEventListener("change",navigate);
navigate();

// A plan revision is editorial. Do not replace notes or move the selected
// task as new benchmark samples arrive. Check only the plan when visible.
if(data.live){
  try{trackReview()}catch{/* The roadmap also works when storage is disabled. */}
  const revision=document.querySelector('meta[name="revision"]').content;
  async function checkRevision(){
    if(document.hidden)return;
    const message=$("notice");
    try{
      const result=await fetch(location.pathname,{method:"HEAD",cache:"no-store"});
      if(!result.ok)throw new Error();
      const tag=result.headers.get("ETag") || "";
      message.hidden=tag.includes(revision);
      $("ack").disabled=!message.hidden;
      if(!message.hidden){
        message.innerHTML='The roadmap has changed. <button class="linkText">Refresh</button>';
        message.querySelector("button").onclick=()=>location.reload();
      }
    }catch{
      message.textContent="Unable to check for changes. Showing the last loaded roadmap.";
      message.hidden=false;
    }
  }
  setInterval(checkRevision,60000);
  document.addEventListener("visibilitychange",checkRevision);
}
