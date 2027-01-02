"use strict";
(() => {
  const data=window.ZeroBench;
  if (!data || data.schema!==1 || !data.apple.length || !data.controls.length) return;
  const el=id=>document.getElementById(id);
  const text=(id,s)=>{el(id).textContent=s};
  const html=(id,s)=>{el(id).innerHTML=s};
  const esc=s=>String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
  const fmt=(n,d=0)=>n.toLocaleString("en-US",{minimumFractionDigits:d,maximumFractionDigits:d});
  const label={zero:"ZeroDuck",launcher:"./zeroduck",duck:"DuckDB",ice:"Iceblood"};
  const engines=["zero","duck","ice"], all=["zero","launcher","duck","ice"];
  const key=(e,short=false)=>`<span class="key" data-e="${e}">${short&&e==="launcher"?"Shell":label[e]}</span>`;
  const brand=e=>`<span class="label">${label[e]}</span>`;
  const policy=r=>r.host?"GitHub · "+r.host.model:"Apple Silicon · VM";
  const stamp=t=>new Date(t*1000).toISOString().slice(0,16).replace("T"," ")+" UTC";
  const repo="https://github.com/kamikaz1k/zeroduck";
  const receipt=r=>repo+"/blob/master/benchmarks/results/"+(r.host?"hosted":"single_node")+"/recordings/"+r.id+".json.gz";
  const job=h=>repo+"/actions/runs/"+h.run+"/attempts/"+h.attempt;
  const link=(url,title)=>`<a href="${esc(url)}">${esc(title)} ↗</a>`;
  const list=[...data.hosted.slice().reverse(),...data.apple.slice().reverse()];
  const opts=(id,choices,value)=>{
    const box=el(id);
    box.replaceChildren(...choices.map(([k,t])=>new Option(t,k)));
    if (choices.some(([k])=>k===value)) box.value=value;
  };
  const current=()=>list.find(r=>r.id===el("run").value);
  const capacity=r=>r.host?4:8;
  const modes=r=>{
    const cpus=capacity(r);
    const group=[["entry"+cpus,"Shell + native"],["all"+cpus,"Native · "+cpus+" CPUs"],["all1","Native · 1 CPU"]];
    if (r.host) group.push(["request1","Session · request 1"]);
    group.push(["open"+cpus,"Session · request 2"]);
    if (r.host) group.push(["request3","Session · request 3"],["request4","Session · request 4"]);
    return group;
  };
  const want = new URLSearchParams(location.search);
  let suite="single", alt="join";
  function pick(id,value) {
    const buttons=Array.from(el(id).querySelectorAll("button"));
    const active=buttons.find(b=>b.value===value) || buttons[0];
    buttons.forEach(b=>b.setAttribute("aria-pressed",String(b===active)));
    return active.value;
  }
  function sync() {
    const params = new URLSearchParams();
    for(const [k,v] of Object.entries({run:el("run").value,suite,mode:el("mode").value,metric:el("metric").value,
            probe:el("probe").value,size:el("size").value,alt,q:el("control-query").value,
            test:el("check-run").value,sort:el("sort").value,trend:el("trend").value,repeat:el("repeat-suite").value})) params.set(k,v);
    if (/^https?:$/.test(location.protocol)) history.replaceState(null,"","?"+params+location.hash);
  }
  function setModes(value) {
    const r=current(),c=capacity(r);
    const choices=suite==="extra"?[["extra"+c,"Native · "+c+" CPUs"]]:modes(r);
    opts("mode",choices,value?.replace(/^(entry|all|open)[48]$/,"$1"+c));
    el("mode").disabled=choices.length===1;
  }
  function milestones() {
    const r=current(), [state,k]=el("probe").value.split("-");
    const title=(a,b)=>`<div class="legend"><span>Engine</span><span>${a}</span><span>${b}</span></div>`;
    const row=(e,x,y,w)=>`<div class="row" data-e="${e}" style="--pct:${w}%">${brand(e)}<span>${x}</span><span>${y}</span></div>`;
    const times=e=>r.startup[state][e][k];
    const slow=Math.max(...all.map(e=>times(e)[0]));
    text("start-title", (state==="cold"?"Cold":"Cached")+(k==="open"?" startup":" first answer"));
    html("times",title("Median · ms","P95 · ms")+all.map(e=>row(e,...times(e).map(x=>fmt(x,3)),100*times(e)[0]/slow)).join(""));
    const target=k==="open"?"the first observed Parquet open":"process exit after the answer";
    const pages=state==="cold"?"no pages":"all pages";
    text("cold-note",`${r.starts} launches per engine on one CPU, from fork to ${target}. Linux reported ${pages} resident for the private executable, any launcher scripts and the ${r.probe}-byte file. Shared libraries and host caches may be warm.`);
    const sizes=e=>r.images[e][el("size").value],max=Math.max(...engines.map(sizes));
    html("sizes",title("Bytes","vs ZeroDuck")+engines.map(e=>row(e,fmt(sizes(e)),fmt(sizes(e)/sizes("zero"),e==="zero"?0:1)+"×",100*sizes(e)/max)).join(""));
    const sizeNote={bytes:"These are the files used for timing.",stripped:"A stripped copy removes optional symbols.",gzip:"Compressed for transfer. The executable must be unpacked to run.",executable:"Executable segments can include padding and data. Their size does not count executed instructions.",load:"Only file bytes mapped by ELF load segments are counted."};
    text("size-note",sizeNote[el("size").value]+` The three ZeroDuck launch scripts add ${fmt(r.scriptBytes)} bytes before compression. Excludes shared libraries and the separate remote reader. The release CLIs cover more SQL.`);
  }
  function mainChart() {
    const r=current(), m=el("mode").value, lane=r.lanes[m], entry=lane.engines.includes("launcher");
    const session=m.startsWith("open")||m.startsWith("request");
    for (const o of el("metric").options) o.disabled=session&&o.value!=="wall";
    if (session) el("metric").value="wall";
    const metric=el("metric").value, rss=metric==="rss";
    const cost=el("sort").querySelector('[value=cost]');
    cost.disabled=!entry||rss;
    if(cost.disabled&&el("sort").value==="cost") el("sort").value="default";
    const ids=entry?all:engines;
    const rows=Object.entries(lane.queries).filter(([,v])=>v.suite===suite);
    const total=e=>lane.totals[suite][e][metric];
    const unit=rss?"MiB":metric==="cpu"?"CPU s":"s", divisor=rss?1024:1000;
    const max=Math.max(...ids.map(total));
    const title={wall:"Elapsed time",cpu:"CPU time",rss:"Max RSS"};
    text("time-title",title[metric]+" · "+(rss?"highest median":"sum of medians"));
    text("rounds",lane.rounds+" rounds · "+lane.cpus+" CPU"+(lane.cpus>1?"s":"")+" · lower is better");
    const val=e=>total(e)/divisor;
    const bars=ids.map(e=>{
      const marks=rss?"":rows.map(([k,q],i)=>`<i title="${esc(k)} · ${fmt(q[metric][e],2)} ms" data-part="${i}" style="width:${100*q[metric][e]/total(e)}%"></i>`).join("");
      return `<div class="line" data-e="${e}">${brand(e)}<div class="track" aria-hidden="true"><span class="meter" style="--pct:${total(e)/max*100}%">${marks}</span></div><div class="num">${fmt(val(e),rss?1:3)}<small> ${unit}</small></div></div>`;
    }).join("");
    html("bars",bars+`<div class="axis" aria-hidden="true"><span>${[0,1,2,3,4].map(x=>"<b>"+(x?fmt(x*max/divisor/4,rss?0:2):"0")+"</b>").join("")}</span></div>`);
    let caption;
    if(rss) {
      caption="Peak RSS is the largest per-query median reported by Linux wait4. Separate worker processes can make total memory use higher.";
    } else if(entry) {
      const delta=(val("launcher")-val("zero"));
      const winner=val("launcher")<val("ice")?"ahead of":"behind";
      caption=`The public command took <strong>${fmt(Math.abs(delta),3)} ${unit} ${delta>=0?"more":"less"}</strong> than the direct ZeroDuck binary, putting it ${winner} Iceblood on this suite.`;
    } else {
      const fastest=ids.slice().sort((a,b)=>val(a)-val(b))[0];
      const wins=rows.filter(([,q])=>ids.every(e=>e===fastest||q[metric][e]>q[metric][fastest])).length;
      caption=`<strong>${label[fastest]}</strong> had the lowest total and led on <strong>${wins} of ${rows.length}</strong> individual queries. Each segment represents one query.`;
    }
    const first=`${rows.length} queries · ${entry?"New processes with absolute paths. The striped row includes the ZeroDuck shell. Each segment is a query.":session?"A new session per query and round. Each request uses the same SQL and data. ZeroDuck starts a native process for each request.":"Fresh processes with CSV. Direct ZeroDuck timings bypass the shell."}`;
    function restore() {
      el("bars").classList.remove("highlight");
      html("insight",`<span>${caption}</span><a href="#controls">Test other layouts ↓</a>`);
    }
    restore();
    el("bars").onpointerover=event=>{
      const part=event.target.dataset.part;
      if(part===undefined)return;
      const [name,q]=rows[part];
      el("bars").classList.add("highlight");
      for(const item of el("bars").querySelectorAll("i")) item.classList.toggle("active",item.dataset.part===part);
      html("insight",`<span><strong>${esc(name)}</strong> · ${ids.map(e=>label[e]+" "+fmt(q[metric][e],2)+" ms").join(" · ")}</span>`);
    };
    el("bars").onpointerleave=restore;
    el("bars").onclick=event=>{
      const i=event.target.dataset.part;
      if(i!==undefined) {
        const button=el("q-"+i);
        if(button.getAttribute("aria-expanded")==="false")button.click();
        button.focus({preventScroll:true});
        button.scrollIntoView({block:"center"});
      }
    };
    text("window",first);
    text("break-note",`${el("mode").selectedOptions[0].text} · ${title[metric]} in ${rss?"MiB":"ms"}. Bold marks the lowest median per row. Select a name for SQL, files and output rows. The list of fact files is shown as t and the dimension as d.`);
    const by=el("sort").value;
    const score=q=>by==="loss"?q[metric].zero-Math.min(q[metric].duck,q[metric].ice):by==="cost"?q[metric].launcher-q[metric].zero:q[metric].zero;
    let ordered=rows.map(([k,q],i)=>({k,q,i}));
    if(by!=="default")ordered.sort((a,b)=>score(b.q)-score(a.q));
    const body=ordered.map(({k,q,i})=>{
      const [origin,sql]=data.queries[k];
      const vals=ids.map(e=>q[metric][e]/(rss?1024:1));
      return `<tr class="expand"><th scope="row"><button type="button" id="q-${i}" aria-expanded="false" aria-controls="sql-${i}">${esc(k)}</button></th>${cells(ids,vals,rss?1:2)}</tr>
        <tr id="sql-${i}" class="expanded" hidden><td colspan="${ids.length+1}"><span class="small">${esc(origin)} · ${q.files} files · ${fmt(q.bytes/2**20,1)} MiB on disk · ${fmt(q.rows)} output row${q.rows===1?"":"s"}</span><pre>${esc(sql)}</pre></td></tr>`;
    }).join("");
    html("details",table(ids,title[metric]+" · "+(rss?"MiB":"ms"),body));
  }
  function cells(ids,values,precision) {
    const best=Math.min(...values);
    return ids.map((e,i)=>`<td data-e="${e}" class="${values[i]===best?"best":""}">${fmt(values[i],precision)}</td>`).join("");
  }
  function table(ids,label,body) {
    return `<table class="adapt" style="--engines:${ids.length}"><thead><tr><th scope="col">${esc(label)}</th>${ids.map(e=>'<th scope="col">'+key(e,true)+'</th>').join("")}</tr></thead><tbody>${body}</tbody></table>`;
  }
  function altModes(value) {
    const list=alt==="spacing"?data.spacing:data.controls;
    opts("check-run",list.slice().reverse().map(r=>[String(r.start),r.host.model+" · "+stamp(r.start).slice(0,16)]),el("check-run").value||want.get("test"));
    opts("control-query",alt==="single"?[
      ["high","Power ≥ 1 kW"],["distinct-watts","Distinct watt readings"],["distinct-date","Distinct dates"],["contains","Timestamp contains 2009"]
    ]:[["scalar","Scalar aggregate"],["group","Group by band"]],value);
  }
  function controls() {
    const spacing=alt==="spacing";
    const run=(spacing?data.spacing:data.controls).find(r=>String(r.start)===el("check-run").value);
    const name=el("control-query").value;
    const cases=run.cases.filter(c=>c.key.split("/")[1]===name);
    const names={"dense-16":"Consecutive keys","span131072-16":"Span 131,072","span131073-16":"Span 131,073",
      "sparse-15":"Sparse · 15 files","sparse-16":"Sparse · 16 files","sparse-17":"Sparse · 17 files","skew-16":"Skew + duplicates",
      "snappy-plain":"Snappy · plain","snappy-dict":"Snappy · dictionary","zstd-plain":"Zstandard · plain","zstd-dict":"Zstandard · dictionary"};
    if(spacing) Object.assign(names,{"sparse-16":"Stride 65,537","stride3-16":"Stride 3","stride257-16":"Stride 257",
      "stride65535-16":"Stride 65,535","sorted-16":"Random keys, sorted","random-16":"Random keys, shuffled"});
    const rows=cases.map(c=>{
      const layout=c.key.split("/")[0];
      const values=c.wall?cells(engines,engines.map(e=>c.wall[e]),2):engines.map(e=>`<td>${esc(c.failures[e]?.state||"Unmeasured")}</td>`).join("");
      return `<tr><th scope="row">${esc(names[layout]||layout)}</th>${values}</tr>`;
    });
    html("control-grid",table(engines,"Median · ms",rows.join("")));
    const summary=spacing?
      "Follow-up on a separate VM. Same 16 files by row boundaries, same answers and 65,537 keys. We remapped both sides of the join. A stride of 65,537 means neighboring keys differ by that amount. See how it compares with random keys.":
      alt==="single"?
      `<a href="https://doi.org/10.24432/C58K54">UCI household power</a> · 2,075,259 readings in eight files per layout, including 25,979 missing values. We changed the codec and dictionary settings while preserving every row.`:
      "1,048,576 fact rows and 65,537 dimension keys. Span is the distance from the lowest to the highest key, plus one. The first six layouts preserve the matches. The last adds skew and duplicates.";
    html("control-explanation",summary);
    el("model").hidden=!spacing;
    if(spacing) html("mapping",["random-16","sparse-16"].map(k=>{
      const item=data.buckets.layouts[k], width=100*item.starts/data.buckets.keys;
      return '<div class="mapping"><span>'+names[k]+'</span><div><i style="width:'+width+'%"></i></div><b>'+fmt(item.starts)+'</b></div>';
    }).join(""));
    html("control-sql",`<code class="sql">${esc(cases[0].sql)}</code>`);
    const matched=run.cases.filter(c=>c.wall).length;
    html("control-note",`Independent run · ${esc(run.host.model)} · four CPUs · 5 GiB · 12 fresh launches per engine · native CSV, including startup. ${matched} of ${run.cases.length} cases matched the independent answers. ${link(job(run.host),"Workflow run")} · ${link(repo+"/tree/master/benchmarks/results/holdout","Full results")}`);
  }
  function repetition(){
    const r=current();
    el("repeat-suite").disabled=el("repeat-detail").hidden=!r.host;
    if(!r.host){
      text("repeat-note","The Apple guest recorded only request two. Select a GitHub recording at the top to compare all four requests.");
      text("repeat-grid","");
      return;
    }
    const selected=el("repeat-suite").value;
    const suites=selected==="both"?["single","join"]:[selected];
    const rows=["request1","open4","request3","request4"].map((m,i)=>{
      const lane=r.lanes[m];
      const totals=engines.map(e=>suites.reduce((sum,s)=>sum+lane.totals[s][e].wall,0)/1000);
      return `<tr><th scope="row">Request ${i+1}</th>${cells(engines,totals,3)}</tr>`;
    });
    text("repeat-note",`${policy(r)} · ${r.lanes.open4.rounds} rounds · Sum of query medians in seconds. The fastest time on each request is highlighted.`);
    html("repeat-grid",table(engines,"Same session · s",rows.join("")));
  }
  function trend() {
    const selected=el("trend").value;
    const ids=selected==="public"?["launcher","duck","ice"]:engines;
    const unit=selected==="footprint"?"bytes":selected==="start"?"ms":"s";
    function value(r,e) {
      if(selected==="start") return r.startup.cold[e].open[0];
      if(selected==="footprint") return r.images[e].bytes;
      const mode=(selected==="public"||selected==="native"?"entry":"open")+capacity(r);
      return r.lanes[mode].totals[selected==="joins"?"join":"single"][e].wall/1000;
    }
    const groups=new Map();
    list.forEach(r=>{
      const group=policy(r)+" · "+capacity(r)+" CPUs";
      if(!groups.has(group)) groups.set(group,[]);
      groups.get(group).push(r);
    });
    html("log",[...groups].map(([name,series])=>{
      const rows=series.map(r=>`<tr><th scope="row"><button type="button" data-run="${r.id}">${stamp(r.start)}</button>
       <div class="data">${r.images.zero.sha.slice(0,8)} · ${fmt(r.checked)} checked</div></th>${cells(ids,ids.map(e=>value(r,e)),unit==="bytes"?0:3)}</tr>`);
      return `<h3>${esc(name)}</h3>`+table(ids,"UTC recording · "+unit,rows.join(""));
    }).join(""));
  }
  function display(value) {
    const r=current(), host=r.host;
    text("spec",`${r.host?r.host.model+" · ":""}${capacity(r)} CPUs · 5 GiB · ${fmt(r.files)} files · ${fmt(r.bytes/2**30,2)} GiB on disk`);
    setModes(value);
    milestones();
    repetition();
    mainChart();
    text("budget",`${policy(r)}, Linux ${r.policy.kernel}. Engines run one at a time under the same CPU affinity and 5 GiB memory limit. DuckDB gets a 3 GiB setting, Iceblood gets --memory 3072 and ZeroDuck uses fixed buffers.`);
    text("versions",`ZeroDuck text ${r.images.zero.sha.slice(0,8)} · DuckDB ${r.policy.versions.duck} · ${r.policy.versions.ice}. ${fmt(r.checked)} checked timings including the five-row probe.`);
    const folder=host?"hosted":"single_node";
    html("evidence",[
      host?link(job(host),"GitHub run"):link(repo+"/tree/master/benchmarks/results/single_node","Apple guest report"),
      link(repo+"/tree/master/benchmarks/"+folder,"Reproduce"),
      link(receipt(r),"Raw measurements"),link(repo+"/blob/master/benchmarks/results/"+folder+"/history.json","History JSON"),
      link(repo+"/blob/master/benchmarks/results/sql/archive.tsv","Original scan SQL")].join(""));
  }
  opts("run",list.map(r=>[r.id,(r.host?"GitHub":"Apple VM")+" · "+stamp(r.start).slice(0,16)]),want.get("run"));
  for(const id of ["metric","sort","probe","size","trend","repeat-suite"]) {
    if([...el(id).options].some(o=>o.value===want.get(id))) el(id).value=want.get(id);
  }
  suite=pick("suite",want.get("suite")||suite);
  alt=pick("alt",want.get("alt")||alt);
  altModes(want.get("q"));
  display(want.get("mode"));
  trend();
  controls();
  el("details").addEventListener("click",event=>{
    const b=event.target.closest("button");
    if(!b)return;
    const was=b.getAttribute("aria-expanded")==="true";
    b.setAttribute("aria-expanded",String(!was));
    el(b.getAttribute("aria-controls")).hidden=was;
  });
  el("log").addEventListener("click",event=>{
    const b=event.target.closest("button");
    if(!b)return;
    el("run").value=b.dataset.run;
    const t=el("trend").value;
    suite=pick("suite",t==="joins"?"join":"single");
    const principal=t==="native"||t==="public";
    el("metric").value="wall";
    el("probe").value="cold-open";el("size").value="bytes";
    display(principal?"entry8":"open8");
    const top=(t==="start"||t==="footprint")?"startup":"queries";
    location.hash=top;sync();
    el(top).scrollIntoView();
  });
  for(const id of ["suite","alt"]) el(id).addEventListener("click",event=>{
    const b=event.target.closest("button");
    if(!b)return;
    if(id==="suite"){
      suite=pick(id,b.value);setModes(el("mode").value);mainChart();
    }else{
      alt=pick(id,b.value);altModes();controls();
    }
    sync();
  });
  const actions={run:()=>display(el("mode").value),mode:mainChart,sort:mainChart,metric:mainChart,
    probe:milestones,size:milestones,trend,"repeat-suite":repetition,"control-query":controls,"check-run":controls};
  for(const [id,apply] of Object.entries(actions))el(id).addEventListener("change",()=>{apply();sync()});
  el("fallback").hidden=true;
  el("study").hidden=false;
})();
