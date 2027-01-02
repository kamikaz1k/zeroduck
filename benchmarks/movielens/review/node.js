"use strict";

// The static and local review pages both read the same verified recordings.
(function singleNodeReview(){
  const root=$("panel-node"), history=[...(data.singleNode||[]),...(data.cloudNode||[])].sort((a,b)=>a.start-b.start);
  const cores=r=>r.host?4:8;
  const platform=r=>r.host?"GitHub · "+r.host.model:"Apple VM";
  if(!history.length) {
    root.innerHTML='<p>Measurements are running. Complete, answer-checked recordings will appear here.</p>';
    return;
  }
  const engines=["zero","launcher","duck","ice"];
  const names={zero:"ZeroDuck",old:"Previous reader",launcher:"./zeroduck",duck:"DuckDB",ice:"Iceblood",
    general:"General path",shared:"Shared lookup"};
  const colors={zero:"#08674b",old:"#78847e",launcher:"#538570",duck:"#b66923",ice:"#376794",
    general:"#876491",shared:"#387677"};
  const options=(items)=>Object.entries(items).map(([id,label])=>
    `<option value="${esc(id)}">${esc(label)}</option>`).join("");
  const fmt=n=>n.toLocaleString("en-US");
  const mark=e=>`<span class="snName" style="--swatch:${colors[e]}">${names[e]}</span>`;
  const probeOptions={cold:"Cold startup",finish:"Cold first answer",cached:"Cached startup",cachedWall:"Cached first answer"};
  const imageOptions={bytes:"As run",stripped:"Symbols stripped",load:"ELF load segments",executable:"Executable segments",gzip:"gzip -9"};
  const modes={open8:"Existing session · 8 CPUs",all8:"New process · 8 CPUs",all1:"New process · 1 CPU",
               entry8:"Shell vs native · 8 CPUs",extra8:"Additional scans · 8 CPUs"};
  const hostedModes={open4:"Session · request 2",request1:"Session · request 1",request3:"Session · request 3",
    request4:"Session · request 4",all4:"New process · 4 CPUs",all1:"New process · 1 CPU",
    entry4:"Shell vs native · 4 CPUs",extra4:"Additional scans · 4 CPUs"};
  const suites={single:"Single table",join:"Aggregate joins",extra:"Additional scans",probe:"Five-row query"};
  const metrics={wall:"Elapsed time",cpu:"CPU time",rss:"Max RSS"};
  const idx=history.length-1;
  const stamp=r=>dateLabel(r.id.slice(0,10))+" · "+r.id.slice(11,13)+":"+r.id.slice(13,15)+" UTC · "+platform(r);
  const control=(id,label,items)=>`<label class="snSelect"><span>${label}</span><select id="${id}">${options(items)}</select></label>`;
  const title=(n,label)=>`<div class="snTitle"><span class="kicker">${n}</span><h2>${label}</h2></div>`;
  const strategies={
    all:["All 36 original queries","The previous reader had the same answers here. A join with many unmatched keys looked slower. In 96 follow-up rounds its paired time changed by just +0.18%. The original run stays in this total."],
    single:["18 single tables","Fresh processes include parsing, binding, scanning and writing the result."],
    join:["18 aggregate joins","A short range can use direct offsets. Wide keys use a shared lookup. Duplicate labels and multiplicities determine how workers combine matches."],
    compact:["8 compact key joins","Consecutive IDs, the direct range boundary and large positive and negative offsets all fit the direct lookup. Keeping totals per group saves more than the choice of lookup."],
    wide:["14 wide key joins","Forcing shared lookup changes little here because wide keys already use it. Keeping a total per key still costs more."],
    adgroups:["ClickBench · ad engine","A small dictionary lets a worker count the IDs in bulk. The general path uses a full probe for each qualifying contribution."],
    "stride-4294967296/10":["4,096 widely spaced keys","The keys share their lowest 32 bits. Mixing the full signed integers avoids long collision chains. Iceblood is still faster here."],
    "merge/17":["Group overflow · merge","Each worker fits. Their union spills sorted counts to local disk, then combines equal keys before ranking."],
    "worker/10":["Group overflow · worker","A worker filled its table. Discard the partials and replay the immutable input once in spill mode."],
    "join-supplier10":["TPC-H · supplier join","Shared lookup forces the match through a hash table. The general path also keeps per-key state. A uniform multiplicity permits one scalar per worker."],
    "join-nation10":["TPC-H · totals by nation","Each of 100,000 suppliers belongs to one nation. Workers can update 25 nation totals directly. The general path first saves totals by supplier and combines them later."],
    "join-taxi-groups":["Taxi · duplicate matches","Duplicate dimension rows make the general path necessary. Each row must contribute to the right label."],
    "build-cap/groups":["Join · 131,072 keys","The build fits exactly. The key count alone does not require a replay."],
    "build-next/groups":["Join · 131,073 keys","Run disjoint windows of the dimension. The fact table is probed again for each window. The 23 output labels fit without scratch."],
    "records-next/groups":["Join · 1,048,577 rows","This duplicate-heavy dimension exceeds the build log. The result has only two groups, including NULL."],
    "output-next/groups-3":["Join · 131,073 labels + NULL","One key matches many output labels. One extra group forces an external merge of complete aggregate records before LIMIT 3. This is a costly case for ZeroDuck."],
    open:["Cold · time to first open","One CPU. The clock stops at the first Parquet open. Includes process launch and CLI settings."],
    wall:["Cold · time to first answer","One CPU. The five-row query includes CSV output and process exit. The shell adds startup overhead."]
  };
  root.innerHTML=`
    <section class="snCard" id="snStrategies">
      ${title("Direct SQL · 2 Jan","What happens when a table fills up?")}
      <p class="snSmall">Small queries keep their fast paths. Larger grouped counts can spill to local disk. Joins can reread the facts for each slice of the dimension.</p>
      <div class="snControl">${control("snStrategyCase","Compare",Object.fromEntries(Object.entries(strategies).map(([k,v])=>[k,v[0]])))}</div>
      <div id="snStrategyResults" aria-live="polite"></div>
      <details class="snMethod"><summary>What the controls change</summary>
        <p>The current reader is 79,216 bytes. Previous reader here means the 74,672-byte sparse build. The general control disables selected shortcuts. Shared lookup keeps the usual reduction and disables direct offsets.</p>
        <p>Apple ARM64 Linux guest · 5 GiB · local Parquet. Four CPUs and 16 rounds per original query. Strategy controls use 16–24 rounds. Cold measurements use one CPU and 24 rounds with executable and input pages evicted. The VM and host cache can still be warm.</p>
        <p>All 335 boundary and transformation cases matched the independent expected answers with both ZeroDuck paths, DuckDB and Iceblood. Applies to the direct local SQL subset. No object storage reads or writes.</p>
      </details>
    </section>
    <section class="snCard" id="snJoins">
      ${title("Earlier builds · 2 Jan","Do widely spaced IDs slow us down?")}
      <div class="snControl">${control("snJoinSuite","Workload",{
        wide:"14 wide-key joins",fast:"8 narrow-range controls",archive:"18 original joins"
      })}</div>
      <div id="snJoinResults" aria-live="polite"></div>
      <details class="snMethod"><summary>What changed and what still fails</summary>
        <p>One shared table answers whether each ID matches. Where possible workers now keep one total per result group. A new hash also separates keys that collided when IDs followed a regular pattern.</p>
        <p>All three engines matched 180 queries with changed IDs, files, schemas and encodings. Both earlier ZeroDuck readers refused 131,073 distinct dimension keys. The current reader, DuckDB and Iceblood return the answer.</p>
        <p>Apple ARM64 Linux guest · 4 CPUs · 5 GiB. Each bar sums query medians over 24 fresh native processes per query with warm files. All results checked. Includes SQL parsing and output. Excludes the shell, repeated session requests and remote storage.</p>
      </details>
    </section>
    <p class="snSmall">The recordings below show earlier builds, including the 74,204-byte text reader. The first panel above includes the new cold start measurements.</p>
    <div class="snContext"><p id="snEnvironment"></p>
      ${control("snRun","Recording · UTC",history.map(r=>r.id.slice(0,10)+" "+r.id.slice(11,13)+":"+r.id.slice(13,15)+(r.host?" · GitHub":" · Apple")))}</div>
    <p class="snSmall"><a href="https://kamikaz1k.github.io/zeroduck/benchmarks.html">Public benchmark explorer</a> · <a href="https://kamikaz1k.github.io/zeroduck/benchmarks.html#controls">New data and sparse joins</a>. Each machine has its own baseline.</p>
    <div class="snPair">
      <section class="snCard">
        ${title("01","Startup latency")}
        <div class="snControl">${control("snStart","Milestone",probeOptions)}</div>
        <div id="snStarts" aria-live="polite"></div>
      </section>
      <section class="snCard">
        ${title("02","Binary size")}
        <div class="snControl">${control("snSize","File measure",imageOptions)}</div>
        <div id="snSizes" aria-live="polite"></div>
      </section>
    </div>
    <section class="snCard snQueries">
      ${title("03","Query performance")}
      <div class="snControl">${control("snMode","Execution",modes)}
        ${control("snSuite","Workload",suites)}${control("snMetric","Measure",metrics)}</div>
      <div id="snResults" aria-live="polite"></div>
      <div class="snCommand"><p id="snOutcome"></p><button id="snCompare" type="button">Show command times</button></div>
      <details id="snDetail"><summary>Inspect individual queries</summary>
        <div class="snControl">${control("snOrder","Order",{"suite":"Suite order","slow":"Slowest ZeroDuck first","loss":"Largest gap to fastest first"})}</div>
        <div id="snTable"></div></details>
    </section>
    <section class="snCard snHistory">
      ${title("04","Measurement history")}
      <p class="snSmall">${history.length===1?"First matched baseline. Future runs will appear alongside it.":fmt(history.length)+" matched runs, newest first."} Older two-engine tests used different session rules.</p>
      <div id="snLog"></div>
    </section>
    <details class="snMethod"><summary>What the comparison covers</summary>
      <p>One ARM64 Linux host per recording. GitHub uses four CPUs and the Apple guest uses eight. Engines take turns under the same CPU affinity and 5 GiB guest memory limit. DuckDB gets a 3 GiB setting and Iceblood uses <code>--memory 3072</code>. ZeroDuck uses its own fixed buffers. Actual resident memory differs.</p>
      <p>Each timed answer must match the saved result, including every returned group. The same local Parquet inputs are used throughout. The reader accepts a subset of SQL and pre-bound file lists. The other CLIs have broader feature sets and resolve file lists in SQL.</p>
      <p>Startup includes launching the process, CLI settings and any work before the first observed Parquet open. The first answer includes shutdown. Cold applies to the executable, input and relevant launcher scripts in Linux. System libraries, VM and host storage may be warm.</p>
      <p>The native image handles direct local SQL. Separate streaming and indexed readers, their Python hosts and remote object storage are outside these numbers. No object storage requests were needed.</p>
    </details>`;
  const current=()=>history[Number($("snRun").value)];
  $("snRun").value=String(idx);
  const bars=(column,values,extra,unit,display,secondary,order=engines)=>{
    const ids=order.filter(e=>Object.hasOwn(values,e));
    const top=Math.max(...ids.map(e=>values[e]));
    return `<div class="snBars ${secondary?"snBarsExtra":""}">
      <div class="snRow kicker"><span>Engine</span><span>${column}</span>${secondary?"<span>"+secondary+"</span>":""}</div>
      ${ids.map(e=>`<div class="snRow">${mark(e)}<b>${display(values[e])}${unit}</b>
        ${secondary?`<span>${extra(e)}</span>`:""}
        <i aria-hidden="true"><em style="width:${values[e]/top*100}%;background:${colors[e]}"></em></i></div>`).join("")}
      </div>`;
  };
  function strategyCheck(){
    const key=$("snStrategyCase").value, v=data.strategyCheck[key];
    const summary=["all","single","join","compact","wide"].includes(key), probe=["open","wall"].includes(key);
    const values={...v,zero:v.adaptive??v.zero};
    if("baseline" in v)values.old=v.baseline;
    const refused=(!probe&&!("baseline" in v))?" The previous reader returned an error and no output, so it has no time.":"";
    $("snStrategyResults").innerHTML=bars(summary?"Sum of medians":"Median",values,
      null," ms",n=>n.toLocaleString("en-US",{maximumFractionDigits:probe?3:2}),null,
      ["zero","old","general","shared","launcher","duck","ice"])+
      `<p class="snSmall">${esc(strategies[key][1]+refused)}</p>`;
  }
  $("snStrategyCase").addEventListener("change",strategyCheck);
  strategyCheck();
  function joinCheck(){
    const group=$("snJoinSuite").value, v=data.joinCheck[group];
    const note={
      wide:"Random IDs benefited even when collisions were rare. Workers had fewer totals to merge.",
      fast:"This checks consecutive IDs, the direct range limit and large positive and negative offsets.",
      archive:"The original joins stayed close overall. Iceblood still won the grouped lineitem query."
    }[group];
    const ratio=v.zero/v.new;
    $("snJoinResults").innerHTML=bars("Sum of medians",{zero:v.new,old:v.zero,duck:v.duck,ice:v.ice},
      null," ms",n=>n.toFixed(2),null,["zero","old","duck","ice"])+
      `<p class="snSmall"><b>${ratio>=2?ratio.toFixed(2)+"× faster":((1-v.new/v.zero)*100).toFixed(1)+"% less time"}</b> than the previous reader. ${note} Four CPUs, local Parquet, fresh processes.</p>`;
  }
  $("snJoinSuite").addEventListener("change",joinCheck);
  joinCheck();
  const values=(ids,fn)=>Object.fromEntries(ids.map(e=>[e,fn(e)]));
  function cold(){
    const r=current(), mode=$("snStart").value, cold=mode==="cold"||mode==="finish";
    const open=mode==="cold"||mode==="cached";
    const val=e=>r.startup[cold?"cold":"fresh"][e][open?"open":"wall"];
    $("snStarts").innerHTML=bars("Median",values(engines,e=>val(e)[0]),e=>val(e)[1].toFixed(3)+" ms"," ms",n=>n.toFixed(3),"P95")+
      `<p class="snSmall">${r.starts} runs each · one CPU · ${fmt(r.probe)}-byte file. From launch to ${open?"first observed Parquet open":"completed query and process exit"}.
      ${cold?"Linux reported zero executable and input pages resident before launch.":"The executable and data were already in the Linux page cache. Every run still launched a new process."}</p>`;
  }
  function size(){
    const r=current(), field=$("snSize").value;
    $("snSizes").innerHTML=bars("Bytes",values(Object.keys(r.images),e=>r.images[e][field]),null,"",fmt)+
      `<p class="snSmall">The native reader plus three shell scripts total <b>${fmt(r.images.zero.bytes+r.scriptBytes)} bytes</b> as run, excluding system utilities. ${field==="executable"?"Executable segments include headers and constants.":"Only the measured executables are counted in the chart."} The three engines support different amounts of SQL.</p>`;
  }
  function detail(){
    const mode=$("snMode").value, suite=$("snSuite").value, metric=$("snMetric").value;
    const lane=current().lanes[mode], engines=lane.engines;
    const rows=Object.entries(lane.queries).filter(([,v])=>v.suite===suite);
    const best=v=>Math.min(...Object.values(v[metric]));
    const gap=v=>v[metric].zero-best(v);
    const order=$("snOrder").value;
    if(order==="slow")rows.sort((a,b)=>b[1][metric].zero-a[1][metric].zero);
    if(order==="loss")rows.sort((a,b)=>gap(b[1])-gap(a[1]));
    const unit=metric==="rss"?"MiB":metric==="cpu"?"CPU-ms":"ms";
    const display=x=>metric==="rss"?(x/1024).toFixed(1):x.toFixed(3);
    $("snTable").innerHTML=`<p class="snSmall">Medians in ${unit}. Green marks the smallest value per query. File counts include join dimensions.</p>
      <div class="snScroll" tabindex="0" role="region" aria-label="Per-query medians">
      <table><thead><tr><th>Query</th><th>Files</th>${engines.map(e=>`<th>${names[e]}</th>`).join("")}</tr></thead>
      <tbody>${rows.map(([id,v])=>`<tr><th scope="row">${esc(id)}</th><td>${v.files}</td>${engines.map(e=>
        `<td class="${v[metric][e]===best(v)?"snBest":""}">${display(v[metric][e])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
  }
  function queries(){
    const r=current(), mode=$("snMode").value, lane=r.lanes[mode];
    const suite=$("snSuite"), metric=$("snMetric");
    for(const opt of suite.options) opt.hidden=opt.disabled=!Object.hasOwn(lane.totals,opt.value);
    if(!lane.totals[suite.value])suite.value=lane.totals.single?"single":"extra";
    const session=mode.startsWith("open")||mode.startsWith("request");
    if(session)metric.value="wall";
    metric.disabled=session;
    const m=metric.value, rss=m==="rss";
    const counts=lane.totals[suite.value], n=Object.values(lane.queries).filter(q=>q.suite===suite.value).length;
    const label=rss?"Max RSS":m==="cpu"?"CPU time":n===1?"Median":"Sum";
    const divisor=rss?1024:n===1?1:1000;
    const unit=rss?" MiB":n===1?" ms":" s";
    const row=values(lane.engines,e=>counts[e][m]/divisor);
    const more=session?`Request ${mode.startsWith("open")?2:mode.slice(-1)} on the same connection. ZeroDuck launches a native reader each time. DuckDB returns CSV and Iceblood uses Arrow IPC. Request one includes initialization still pending at submission.`:mode.startsWith("entry")?"All engines get absolute paths. ./zeroduck also checks and resolves every file in the shell before starting the same native reader.":"Fresh process per statement. Includes CLI setup, SQL, CSV output and exit. File caches were left alone after verification.";
    const text=rss?"Largest per-query median of the Linux process high-water mark. This can undercount memory across workers.":m==="cpu"?"User plus system CPU time summed over the per-query medians, including waited-for children.":n===1?"Time to receive one answer in an already opened session.":"Sum of per-query medians. Wins count the fastest median on each query.";
    $("snResults").innerHTML=bars(label,row,e=>counts[e].wins+" / "+n,unit,x=>x.toFixed(rss?1:3),m==="wall"&&n>1?"Wins":"")+
      `<p class="snSmall"><b>${n} ${n===1?"query":"queries"} · ${lane.rounds} repetitions each</b> · ${text} ${more}</p>`;
    detail();
  }
  function update(){
    const r=current(),v=r.policy.versions;
    const previous=$("snMode").value.replace(/^(open|all|entry|extra)[48]$/,"$1"+cores(r));
    $("snMode").innerHTML=options(r.host?hostedModes:modes);
    $("snMode").value=Object.hasOwn(r.lanes,previous)?previous:"open"+cores(r);
    const issued=r.lanes["entry"+cores(r)].totals.single;
    const seconds=e=>(issued[e].wall/1000).toFixed(2)+" s";
    $("snOutcome").innerHTML=`<b>The launcher matters.</b> In a separate ${cores(r)}-CPU run of the 18 single-table queries, <code>./zeroduck</code> took ${seconds("launcher")}. The native reader took ${seconds("zero")}, Iceblood ${seconds("ice")} and DuckDB ${seconds("duck")}. The shell checks paths one file at a time.`;
    $("snEnvironment").innerHTML=`<b>${fmt(r.checked)} timed answers verified</b> · ${r.files} files · ${(r.bytes/2**30).toFixed(2)} GiB
      <br>${esc(platform(r))} · Linux ARM64 · ${cores(r)} CPUs · ZeroDuck ${esc(r.images.zero.sha.slice(0,8))} · DuckDB ${esc(v.duck.split(" ")[0])} · Iceblood ${esc(v.ice.split(" ")[1])}`;
    cold();size();queries();
  }
  $("snLog").innerHTML=`<div class="snScroll" tabindex="0" role="region" aria-label="Baseline history"><table>
    <thead><tr><th>Recorded</th><th>Engine</th><th>Bytes</th><th>Cold start</th><th>18 scans</th><th>18 joins</th></tr></thead>
    <tbody>${history.slice().reverse().map(r=>Object.keys(r.images).map(e=>
       `<tr><th scope="row">${esc(stamp(r))}</th><td>${names[e]}</td><td>${fmt(r.images[e].bytes)}</td>
       <td>${r.startup.cold[e].open[0].toFixed(3)} ms</td>
       ${["single","join"].map(k=>`<td>${(r.lanes["open"+cores(r)].totals[k][e].wall/1000).toFixed(3)} s</td>`).join("")}</tr>`).join("")).join("")}</tbody>
    </table></div><p class="snSmall">Native binaries, median cold start and summed medians for request two. GitHub uses four CPUs and the Apple VM uses eight. Compare runs on the same hardware.</p>`;
  $("snRun").onchange=update;
  $("snCompare").onclick=()=>{
    $("snMode").value="entry"+cores(current());
    $("snSuite").value="single";
    $("snMetric").value="wall";
    queries();
    $("snDetail").open=true;
    $("snMode").focus({preventScroll:true});
    $("snMode").scrollIntoView({block:"center"});
  };
  $("snStart").onchange=cold;
  $("snSize").onchange=size;
  for(const k of ["snMode","snSuite","snMetric"])$(k).onchange=queries;
  $("snOrder").onchange=detail;
  update();
})();
