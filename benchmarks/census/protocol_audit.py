"""Recompute the five-goal dashboard claims from the saved study receipts.

This uses only the Python standard library and no network. A receipt is
evidence of checks performed when collecting it. It cannot re-run SQL,
establish storage integrity, or replace the proof scripts and live tests.
Timing targets are reported independently of consistency checks.
"""
from collections import Counter
from hashlib import sha256
from math import ceil, isclose, isfinite
from pathlib import Path
from statistics import median
import argparse
import json

RESULTS = Path(__file__).resolve().parents[1] / "results" / "census"
INDEXED = 2_517_820
SCAN = 3_600_295_024
REWRITE = 3_603_055_378
WORKER_BYTES = 92_911_371
COLUMNS = ("GET", "HEAD", "PUT", "rx", "tx", "failed", "retries", "miss", "joined")


class Inconsistent(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Inconsistent(message)


def matches(actual, expected):
    # Python equality alone treats a Boolean as a count and a floating
    # point value as a sequence number. Both change the recorded type.
    if isinstance(expected,dict):
        return (isinstance(actual,dict) and actual.keys()==expected.keys()
                and all(matches(actual[k],v) for k,v in expected.items()))
    if isinstance(expected,(tuple,list)):
        return (type(actual) is type(expected) and len(actual)==len(expected)
                and all(matches(a,b) for a,b in zip(actual,expected)))
    return type(actual) is type(expected) and actual==expected


def same(actual, expected, label):
    if not matches(actual,expected):
        raise Inconsistent(f"{label} differs, got {actual!r}, expected {expected!r}")


def dist(samples):
    ordered = sorted(samples)
    require(ordered and all(isfinite(v) for v in ordered), "invalid distribution")
    return dict(n=len(ordered), p50=median(ordered), p95=ordered[ceil(len(ordered)*.95)-1],
                maximum=ordered[-1])


def charges(*sources):
    c = Counter(dict.fromkeys(COLUMNS,0))
    for item in sources:
        for k in COLUMNS:
            value = item.get(k, 0)
            require(type(value) is int and value >= 0, "invalid transport meter")
            c[k] += value
    return dict(c)


def rollup(*operations):
    return charges(*(row for by_kind in operations for row in by_kind.values()))


def price(io,*,local=False):
    # Fixed operation weights in USD per million. No free tier or storage.
    # Local replay emulates calls but never incurs R2 request charges.
    if local:return 0.0
    return ((io["GET"]+io["HEAD"])*.36 + io["PUT"]*4.50) / 1e6


def completed(d, storage="R2"):
    require(d.get("at") and d.get("finished") and d["finished"] >= d["at"], "missing or unordered completion")
    if storage:
        same(d["storage"], storage, "study transport")


def catalog_model(d):
    proof={"wrong-confirmation","wrong-rejection","ambiguous-decision","lose-successful-readback"}
    possible={"direct-rejection","recovered","superseded-success","other-writer-first",
              "late-delivery","lost-request"}
    broken={"retry-conflict-means-lost","new-head-means-success","different-head-means-failure",
            "unchanged-means-failure","ignore-read-error","reused-location"}
    checks=d["conditions"]
    same((len(checks),{q["name"] for q in checks}),
         (16,proof|possible|{"broken-"+x for x in broken}),"catalog model")
    for q in checks:
        want="unsat" if q["name"] in proof else "sat"
        same((q["z3"],q["bitwuzla"],q["expected"]),(want,)*3,"catalog model outcome")
    return len(checks)


def manifest_model(d):
    safety={'preserve-membership-and-changes','leave-uncertain-open'}
    examples={'old-retirement','current-removal','live-empty-file'}
    mutants={'drop-current','allow-delete-manifest','only-row-counts',
             'ignore-existing','missing-means-zero','lying-summary'}
    rows=d['conditions']
    names=safety|examples|{'broken-'+k for k in mutants}
    same((len(rows),{x['name'] for x in rows}),(len(names),names),'manifest model')
    for x in rows:
        expect='unsat' if x['name'] in safety else 'sat'
        same((x['expected'],x['z3'],x['bitwuzla']),(expect,)*3,'manifest model result')
        require(len(bytes.fromhex(x['formula']))==32,'missing formula digest')
    return len(rows)


def regional_model(d):
    checks={'regional-coverage','safe-size-floor'}
    examples={'reuse','rebuild','skip','refusal'}
    controls={'same-length','omit-required','missing-means-empty','skip-validation',
              'include-retired','ignore-budget','count-mandatory'}
    expected=checks|{'example-'+k for k in examples}|{'broken-'+k for k in controls}
    rows=d['conditions']
    same((len(rows),{x['name'] for x in rows}),(len(expected),expected),'regional model')
    for r in rows:
        result='unsat' if r['name'] in checks else 'sat'
        same((r['expected'],r['z3'],r['bitwuzla']),(result,)*3,'regional model result')
        require(len(bytes.fromhex(r['formula']))==32,'regional formula missing')
    return len(rows)


def creation(read):
    a = read("creation-audit")
    same((a["files"], a["rows"], a["groups"], a["features"], a["positive_pairs"]),
         (107, 1_781_883_877, 3416, 22301, 50_145_208), "full decode")
    same(a["tested"], a["groups"]*a["features"], "group by key coverage")
    same((a["wrong"], a["false_negative"], a["extra"]), (0, 0, 0), "independent bit comparison")
    proofs = []
    for name, expected in (("index_creation", (13, 39, 1204)), ("index_protocol", (10, 22, 1389))):
        proof = read(name)
        rows = proof["local"]
        same((len({x["name"] for x in rows}), sum(x["conditions"] for x in rows),
              sum(x["cases"] for x in rows)), expected, name)
        control = proof["negative_control"]
        same(control["verdict"], "REFUTED", "negative control")
        target = "mark-membership" if name == "index_creation" else "mandatory-or-hit"
        original = next(x for x in rows if x["name"] == target)
        same((control["code_sha256"],control["condition"],control["refuted_by"]),
             (original["code_sha256"],"vc_entry_0_ret",["bitwuzla","z3"]), "wrong control target")
        require(control["spec_sha256"]!=original["spec_sha256"] and
                control["query_sha256"].startswith("sha256:"), "missing false specification")
        if name == "index_creation":
            same(tuple(control[k] for k in ("groups","slot","before","expected","broken")),
                 (2,1,1,3,2), "lost bit control")
        for x in rows:
            same(x["verdict"], "PROVED", "instruction contract")
            require(x["code_sha256"].startswith("sha256:") and x["spec_sha256"].startswith("sha256:"),
                    "unbound machine contract")
        proofs.append(expected[0])
    checks = read("index_publication")["conditions"]
    same((len({c["name"] for c in checks}), sum(c["name"].startswith("broken-") for c in checks)),
         (14, 7), "abstract model controls")
    for c in checks:
        verdict = "sat" if c["name"].startswith("broken-") or c["name"].endswith("-reachable") else "unsat"
        same((c["z3"], c["bitwuzla"], c["expected"]), (verdict,)*3, "model result")
    slots=read("slot-roundtrip")
    same((slots["slots"],slots["retired"],slots["retained"],slots["keys"],slots["probes"]),
         (256,52,204,261,522),"round-trip fixture")
    same(slots["slot_decisions"],4*slots["keys"]*(slots["slots"]+slots["retained"]),"slot decisions")
    require(slots["wrong_offset_differences"]>0,"ineffective slot mutation")
    bridge=read("index_membership")
    same((bridge["slots"],bridge["word_bits"]),(256,[8,32,64]),"membership format")
    expected={"byte-preserves-neighbours","merge-word-selects-slot","reader-lane-selects-slot",
              "broken-reversed-byte","broken-merge-word","broken-reader-lane"}
    same({r["name"] for r in bridge["conditions"]},expected,"membership model")
    for r in bridge["conditions"]:
        wanted="sat" if r["name"].startswith("broken-") else "unsat"
        same((r["z3"],r["bitwuzla"],r["expected"]),(wanted,)*3,"membership model outcome")
    model = read("index_lineage")["conditions"]
    states = {"added", "removed", "restored", "transient"}
    failures = {"invalid-first-action", "forget-cancelled-direction", "ignore-changed-descriptor",
                "erase-cancellation", "skip-new-group", "keep-retired-group"}
    names = ({"initial", "delta-induction"} | {s+"-reachable" for s in states} |
             {"broken-"+s for s in failures})
    same((len(model), {r["name"] for r in model}), (12, names), "delta model")
    for r in model:
        wanted = "unsat" if r["name"] in {"initial", "delta-induction"} else "sat"
        same((r["z3"], r["bitwuzla"], r["expected"]), (wanted,)*3, "delta model outcome")
    history, election = read("lineage"), read("publication")
    same((history["histories"], history["masks"], history["queries"]), (4096, 64, 262144), "lineage enumeration")
    require(min(history["queries_broken_if_additions_omitted"], history["queries_broken_if_retirements_ignored"]) > 0,
            "ineffective lineage control")
    same((election["states"], election["steps"], election["broken_precondition_rejected"]),
         (89, 1990, True), "implementation exploration")
    bounds = {}
    for n, name in ((32, "creation-after"), (512, "creation-512")):
        d = read(name)
        same(d["partitions"], n, "partition count")
        same([x["seq"] for x in d["rows"]], list(range(1, 13)), "appends")
        for row in d["rows"]:
            same((row["fallback"], row["rare"]["partitions"], row["absent"]["partitions"]),
                 (0, 1, 0), "selective routing")
        wait = d["contention"]
        require(wait["during_cold_ms"] < wait["simulated_ms"], "unrelated warm lookup blocked")
        bounds[str(n)] = max(row["rare"]["gets"] for row in d["rows"])
    return dict(bits_checked=a["tested"], fragments=sum(proofs), model_conditions=len(checks),
                catalog_conditions=catalog_model(read("index_catalog")),
                manifest_conditions=manifest_model(read("index_manifests")),
                regional_conditions=regional_model(read("index_regions")),
                format_conditions=len(bridge["conditions"]),slot_decisions=slots["slot_decisions"],
                lineage_conditions=len(model), lineages=history["histories"], decisions=history["queries"],
                transitions=election["steps"], peak_rare_requests=bounds)


def pilot(d):
    completed(d)
    same(d["kernels"], 3, "pilot isolation")
    same([r["status"] for r in d["writer"]],
         ["published", "duplicate", "interrupted-before", "published", "stale", "duplicate",
          "interrupted-after", "restored"], "publication history")
    rows = d["readers"]
    same(Counter(r["role"] for r in rows), Counter({"reader-a":12, "reader-b":12}), "reader coverage")
    same({r["sequence"] for r in rows}, {1, 2, 3, 4}, "observed snapshots")
    sql = 0
    for r in rows:
        for k in ("indexed", "scan"):
            programs = set(r.get(k, {}).get("sql", {}))
            require(not programs or programs == {"D", "Z"}, "unpaired SQL")
            sql += len(programs)
    same(sql, 84, "pilot engine invocations")
    return dict(checks=len(rows), statements=sql)


def publisher(d, seq, n):
    same(d["status"], "published", "publisher confirmation")
    b = d["build"]
    same((b["sequence"], b["staged"], b["verified_files"], b["rebuilt_files"]),
         (seq, True, n, 0), "verified staged output")
    traffic = d["traffic"]
    require(not traffic.get("dictionary") and traffic["part_root"]["PUT"] >= 1 and
            traffic["part_root"]["GET"] >= 1 and traffic["draft"]["GET"] >= 1,
            "missing root readback, draft or dictionary bypass")
    return rollup(traffic)


def readers(first, sql, seq, visible_ns, indexed):
    same((len(first), len(sql)), (2, 2), "reader pair")
    for a, b in zip(first, sql, strict=True):
        for r in (a, b):
            same((r["status"], r["sequence"]), ("current", seq), "reader version")
        require(0 < a["elapsed"] <= visible_ns <= b["elapsed"], "reader observation clock")
        same(b["index"], {}, "warm index traffic")
        same(b["groups"], a["groups"], "changed selection")
        same(set(b["indexed"]["sql"]), {"D", "Z"}, "SQL controls")
        same(b["indexed"]["volume"], indexed, "payload")
        if indexed == INDEXED:
            same((b["groups"], b["indexed"]["gets"]), (1, 1), "selected group")
            payload=charges(b["indexed"]["traffic"]["query"])
            same(payload["GET"]-payload["retries"],1,"logical SQL range")
            require(payload["rx"]>=indexed,"missing SQL data")
            if not payload["retries"]:same(payload["rx"],indexed,"physical SQL bytes")


def fresh(d, large):
    completed(d)
    same((d["large"], d["kernels"], d["mode"]), (large, 3, "fresh"), "fresh pilot")
    n = d["output_files"]
    same((d["draft"]["staged_files"], d["draft"]["rebuilt_files"]), (n, 0), "capture")
    io = publisher(d["publisher"], 2, n)
    control = d["control"]
    require(d["commit_to_ready_ns"] >= d["published_ns"] > 0, "publication clock")
    for mode in ("indexed", "scan"):
        same(set(control[mode]["sql"]), {"D", "Z"}, "full scan controls")
    readers(d["readers"], d["indexed_sql"], 2, d["commit_to_ready_ns"], control["indexed"]["volume"])
    same([x["sequence"] for x in d["old"]], [1, 1], "retained reader versions")
    same(d["restart"]["sequence"], 2, "restart version")
    if large:
        same((d["files"], n, d["rows"], d["output_groups"], d["output_bytes"]),
             (81, 45, 1_347_714_137, 1439, REWRITE), "large job")
        same((control["indexed"]["volume"], control["scan"]["volume"], control["scan"]["gets"]),
             (INDEXED, SCAN, 498), "baseline payloads")
    return dict(visible_s=d["commit_to_ready_ns"]/1e9, sql_s=max(x["elapsed"] for x in d["indexed_sql"])/1e9,
                producer_s=d["producer_ns"]/1e9, publisher=io, publisher_operations_usd=price(io))

def arm_stats(samples):
    clocks = dist(r["visible_ns"]/1e9 for r in samples)
    clocks["met"] = sum(r["visible_ns"] <= 3_000_000_000 for r in samples)
    return clocks


def handoffs(d, expected, controls, *, local=False, paired=False, original=False):
    completed(d, "local-test" if local else "R2")
    data = d["trials"]
    # The first instrumented cohort predates the explicit target fields.
    requested = d.get("requested", expected if original else None)
    control_target = d.get("control_target", controls if original else None)
    same((requested, len(data), control_target, len(d["controls"])),
         (expected, expected, controls, controls), "scheduled trials")
    n, indexed = (1, 209709) if local else (45, INDEXED)
    same((d["input_files"], d["output_files"]), (2 if local else 81, n), "rewrite inventory")
    if not local:
        same(d["output_bytes"], REWRITE, "repeated bytes")
    if not original:
        same(d["kernels"], 1 if local else 3, "reader isolation")
    if paired:
        same((d["ordering"], d["method"]), ("paired", "closed files"), "prepared comparison")
    elif not original:
        require(d.get("ordering") in ("serial","overlap"), "unknown publication order")
    if not original and not local:
        same(d["isolated"],True,"offline readers required")
    timeline = sorted(data+d["controls"], key=lambda r:r["sequence"])
    require(all(r["sequence"]==r["base"]+1 for r in timeline), "wrong parent")
    require(all(y["base"]==x["sequence"]+1 for x,y in zip(timeline,timeline[1:])),
            "absent reset or skipped trial")
    require(all(x["sequence"]<y["sequence"] for x,y in zip(data,data[1:])), "trial chronology")
    pubs, queries, stages, writes, logical = [], [], [], [], []
    for i, r in enumerate(data):
        seq = r["sequence"]
        overlap = r.get("overlap", False)
        if paired:
            same(overlap, i%4 in (1,2), "paired order")
        else:
            same(overlap, d.get("ordering","serial")=="overlap", "trial order")
        require(0 < r["publish_ns"] <= r.get("barrier_ns",r["publish_ns"]) <= r["visible_ns"], "handoff clock")
        require(0 < r["close_ns"] <= r["producer_ns"], "producer clock")
        pub = publisher(r["publisher"], seq, n)
        pubs.append(pub)
        readers(r["readers"],r["sql"],seq,r["visible_ns"],indexed)
        pre = r.get("prefetch", [])
        same(len(pre), 2 if overlap else 0, "catalog preparation")
        for one in pre:
            same((one["status"], one["sequence"], set(one["traffic"])),
                 ("prepared", seq, {"metadata","catalog"}), "premature index read")
        query = rollup(*(x["traffic"] for x in pre), *(x["index"] for x in r["readers"]))
        queries.append(query)
        stages.append(rollup(r["stage"]))
        writes.append(rollup(r["producer"]))
        logical.append(sum(io["GET"]+io["HEAD"]+io["PUT"]-io["retries"] for io in (pub,query)))
    if not paired:
        require("re-encoded" in d["method"], "producer must re-encode")
        for row in timeline:
            dedup=charges(row["producer"]["dedup"])
            same((dedup["HEAD"]-dedup["retries"],dedup["GET"],dedup["PUT"]),(n,0,0),
                 "missing immutable output check")
            if not original:
                p=row["pipeline"]
                require(d["shared_name"] and row["host_cpu_ns"]>0 and p["name_cpu_ns"]>0 and
                        p["files"]==n and row["load"]>=0,"missing producer counters")
                wall=[p[k+"_ns"] for k in ("reading","encoding","reference","upload_wait","capture_wait")]
                require(all(type(x) is int and x>=0 for x in wall) and sum(wall)<=row["close_ns"],
                        "overlapping producer timers")
                if "publisher" in row:
                    require(0<row["draft_ns"]<=row["producer_ns"]-row["close_ns"] and row["capture_ns"]>0,
                            "staging outside measured job")
                else:
                    same(wall[-1],0,"capture on control")
    actual = arm_stats(data)
    saved = d["summary"]
    for field in ("met","p50","p95","maximum"):
        same(saved[field], actual[field], "visibility "+field)
    same((saved["trials"], saved["measured"]), (expected, expected), "timed handoffs")
    same(saved["producer_p50"], median(x["producer_ns"]/1e9 for x in data), "producer median")
    out = dict(visible_s=actual, stage=charges(*stages), publisher=charges(*pubs),
               discovery=charges(*queries), producer=charges(*writes), logical_ops=sorted(set(logical)))
    # Distinguish ordinary workflow calls from the cost of repeating the
    # same experiment. These are observed categories, not a bucket invoice.
    out["validation_sql"]=rollup(*(x["indexed"]["traffic"] for r in data for x in r["sql"]))
    out["resets"]=rollup(*(r["reset"] for r in timeline))
    out["controls"]=rollup(*(r["producer"] for r in d["controls"]))
    out["additional_operations_usd"]=price(charges(out["validation_sql"],out["controls"],out["resets"]),local=local)
    out["handoff_operations_usd"]=price(charges(out["publisher"],out["discovery"]),local=local)
    out["timed_operations_usd"]=price(charges(out["publisher"],out["discovery"],out["stage"],out["producer"]),local=local)
    out["publisher_s"]=dist(r["publish_ns"]/1e9 for r in data)
    out["sql_s"]=dist(max(q["elapsed"] for q in r["sql"])/1e9 for r in data)
    out["sql_by_3s"]=sum(max(q["elapsed"] for q in r["sql"])<=3_000_000_000 for r in data)
    if original:
        require(not d.get("shared_name",False), "producer baseline requires independent names")
        out["freshness_target"]=actual["met"] >= 29
        out["reader_interval_s"]=dist((r["visible_ns"]-r["publish_ns"])/1e9 for r in data)
        out["metadata_gets"]={who:[r["producer"]["metadata"]["GET"] if who=="producer"
                                   else r["publisher"]["traffic"]["metadata"]["GET"]
                                   for r in data] for who in ("producer","publisher")}
    if controls:
        ratios=[]
        same(d["control_p50"], median(x["producer_ns"] for x in d["controls"])/1e9, "control median")
        for i,(a,b) in enumerate(zip(data[:controls],d["controls"],strict=True)):
            same(a["sequence"]-b["sequence"], 2 if not i%2 else -2, "producer pair order")
            ratios.append(100*(a["producer_ns"]/b["producer_ns"]-1))
        out.update(overheads_pct=ratios, median_overhead_pct=median(ratios),
                   producer_target=median(ratios)<5)
        out["without_one_pair"]=[median(ratios[:i]+ratios[i+1:]) for i in range(len(ratios))] if controls>1 else []
        if not original:
            def components(row):
                p=row["pipeline"]
                phases={k:p[k+"_ns"] for k in ("reading","encoding","reference","upload_wait","capture_wait")}
                phases["other"]=row["close_ns"]-sum(phases.values())
                phases["draft"]=row.get("draft_ns",0)
                phases["commit"]=row["producer_ns"]-row["close_ns"]-phases["draft"]
                return dict(phases,elapsed=row["producer_ns"],host_cpu=row["host_cpu_ns"],name_cpu=p["name_cpu_ns"],
                            capture=row.get("capture_ns",0))
            out["producer_parts_s"]={}
            for label,items in (("control",d["controls"]),("stage",data)):
                pieces=[components(r) for r in items]
                out["producer_parts_s"][label]={k:median(p[k]/1e9 for p in pieces) for k in pieces[0]}
            out["paired_parts_s"]={}
            for a,b in zip(data,d["controls"],strict=True):
                x,y=components(a),components(b)
                for k in x:out["paired_parts_s"].setdefault(k,[]).append((x[k]-y[k])/1e9)
    if paired:
        arms = {}
        for flag,label in enumerate(("serial","overlap")):
            rows=[r for r in data if r["overlap"]==bool(flag)]
            arms[label]=arm_stats(rows)
            for k in ("met","p50","p95","maximum"):
                same(d["arms"][label][k], arms[label][k], "saved arm "+k)
        pairs = [sorted(data[i:i+2],key=lambda r:r["overlap"]) for i in range(0,expected,2)]
        effects = [100*(1-b["visible_ns"]/a["visible_ns"]) for a,b in pairs]
        out.update(arms=arms, paired_reduction_pct=median(effects), wins=sum(x>0 for x in effects),
                   pair_reductions=effects,without_one_pair=[median(effects[:i]+effects[i+1:])
                                                             for i in range(len(effects))])
    return out


def bursts(d, *, local=False):
    mode = "local-test" if local else "R2"
    completed(d, mode)
    n = 4 if local else 8
    same((d["order"], d["pairs"],len(d["trials"])), ("ABBA",n//2,n), "burst count")
    indexed, scan, answer = (209709,609368,"1,61") if local else (INDEXED,SCAN,"1,1")
    first = d["trials"][0]["sequence"]
    rows = []
    for i,t in enumerate(d["trials"]):
        completed(t, mode)
        same((t["share_metadata"], t["sequence"],t["kernels"],t["large"]),
             (i%4 in (1,2), first+i*2, 1 if local else 3, not local), "burst version or transport")
        same((len(t["readers"]), len(t["retained"]), t["covered"],t["completed"]), (2,2,10,10), "burst coverage")
        same((t["max_data_bytes_per_request"],t["wait_hint_ms"],t["allowance_ms"]),
             (8<<20,3000,10000), "safety limits")
        require(0 < t["dispatch_ns"] < t["publish_ns"], "late dispatch")
        pub = publisher(t["publisher"],t["sequence"],1 if local else 45)
        waits, latency = [], []
        for reader,old in zip(t["readers"],t["retained"],strict=True):
            same(old["answer"],answer,"old pin")
            same(len(reader["queries"]), 5, "sessions per reader")
            time = reader["arrived_ns"]
            require(0<=time<=reader["admitted_ns"]<=reader["notified_ns"], "reader timeline")
            require(reader["notified_ns"]>=t["publish_ns"], "unpublished notice")
            for q in reader["queries"]:
                require("failed" not in q and reader["admitted_ns"]<=q["start_ns"]<q["done_ns"],
                        "missing or failed query")
                same((q["answer"],q["lag"],q["groups"],q["data_gets"],q["data_bytes"]),
                     (answer,False,1,1,indexed), "result or physical group")
                same((q["key"],q["fields"],q["files"]),(82 if local else 6975,3,1),"burst query")
                require(q["start_ns"] < t["publish_ns"], "query started after publication")
                require(0 < q["waited_ns"] <= q["planning_ns"] and min(q["fetch_ns"],q["sql_ns"])>0 and
                        q["planning_ns"]+q["fetch_ns"]+q["sql_ns"] <= q["ns"] <= q["done_ns"]-q["start_ns"],
                        "query time accounting")
                waits.append(q["waited_ns"]/1e6)
                latency.append(q["done_ns"]/1e6)
            body = reader["traffic"]["query"]
            require(body["GET"]>=5 and body["rx"]>=5*indexed and not body.get("joined"), "payload not independent")
        for name,values in (("complete_ms",latency),("wait_ms",waits)):
            same(t[name],dist(values),name)
        io=rollup(*(r["traffic"] for r in t["readers"]))
        if not t["share_metadata"]:
            same(io["joined"],0,"unexpected shared read on the control")
        data = sum(r["traffic"]["query"]["rx"] for r in t["readers"])
        same((t["observed"]["data_gets"],t["observed"]["data_bytes"]),(10,10*indexed), "observed early data")
        baseline=1000*indexed
        immediate=990*indexed+10*scan
        measured=990*indexed+data
        avoided=(immediate-measured)/(immediate-baseline)
        same(t["projection"],dict(fully_covered=baseline, immediate=immediate, with_wait=measured,
             avoided_fraction=avoided, observed_early_bytes=data, assumed_covered_count=990), "network projection")
        rows.append(dict(shared=t["share_metadata"],requests=io["GET"]+io["HEAD"],io=io,
                         data=data, waits=waits, latency=latency, avoided=avoided, projected=measured,
                         publisher=pub, stage=rollup(t["stage"]), producer=rollup(t["producer"]),
                         started_early=sum(q["start_ns"]<t["publish_ns"] for r in t["readers"] for q in r["queries"]),
                         arrived_early=sum(r["arrived_ns"]<t["publish_ns"] for r in t["readers"])))
    out = dict(covered=10*n, immediate=immediate, fully_covered=baseline,network_target=min(r["avoided"] for r in rows)>=.90)
    for flag,arm in enumerate(("ordinary","joined")):
        chosen=[r for r in rows if r["shared"]==bool(flag)]
        traffic=charges(*(r["io"] for r in chosen))
        out[arm]=dict(requests=dist(r["requests"] for r in chosen),traffic=traffic,
                      data=sum(r["data"] for r in chosen),operations_usd=price(traffic,local=local),
                      waited_ms=dist(t for r in chosen for t in r["waits"]),
                      finished_ms=dist(t for r in chosen for t in r["latency"]),
                      entered_before_publication=sum(r["arrived_early"] for r in chosen),
                      started_before_publication=sum(r["started_early"] for r in chosen),
                      worst_projection=max(r["projected"] for r in chosen),
                      **{field:charges(*(r[field] for r in chosen)) for field in ("publisher","producer","stage")})
    return out

def queries(d, count, large=False):
    completed(d)
    # These cases are pinned to two known inputs. Agreement between paths
    # alone would also accept a common wrong predicate or snapshot.
    fixture = ({"rare":(6975,1,1)} if large else
               {"new":(82,1,61),"retained":(13,1,134),"broad":(11022,9,188)})
    fixture["absent"]=(22301,0,0)
    keys=set(fixture)
    same((d["rows"],d["bytes"]),(1_347_714_137,REWRITE) if large else (131072,613446),"SQL input")
    population=Counter({(phase,k):n for phase,n in [("first",1),("warm",12)] for k in keys})
    same("lag" in d,count==55,"lag coverage")
    if count==55:population.update([("lag","new"),("lag","broad"),("compaction","new")])
    same(dict(Counter((r["phase"],r["case"]) for r in d["queries"])),dict(population),"SQL populations")
    indexed={"ZeroDuck native","ZeroDuck shared","DuckDB shared"}
    scans={"ZeroDuck scan","DuckDB scan"}
    same((len(d["queries"]), d["iterations"], set(d["warm"])), (count, 12, keys), "query coverage")
    for r in d["queries"]:
        same((r["key"],r["count"],r["total"]),fixture[r["case"]],"SQL fixture answer")
        if count==55:same(r["sequence"],2 if r["phase"]=="lag" else 3,"SQL pin")
        paths=r["paths"]
        same(set(paths), indexed if large else indexed|scans, "missing SQL control")
        def selection(k):
            p=paths[k]
            if r["phase"]=="warm":
                same(p["index_gets"], 0, "warm index requests")
            io=charges(p)
            require(all(type(p[x]) is int and p[x]>=0 for x in ("groups","data_gets","index_gets","data_bytes")),
                    "invalid query counters")
            require(io["PUT"]==io["tx"]==0 and io["GET"]>=p["data_gets"]+p["index_gets"]
                    and io["rx"]>=p["data_bytes"] and 0<=p["sql_ms"]<=p["ms"] and isfinite(p["ms"]),
                    "unmetered query")
            return p["data_bytes"],p["data_gets"]
        choices={selection(k) for k in indexed}
        same(len(choices),1,"independent selection volumes")
        n,calls=choices.pop()
        require((r["count"]==0) or (n>0 and calls>0), "nonempty answer without data")
        if not large:
            sizes={selection(k) for k in scans}
            same(len(sizes),1,"full scan controls")
            require(n<=sizes.pop()[0],"indexed query exceeded scan payload")
        elif r["case"]=="rare":
            same((n,calls), (INDEXED,1), "large projected read")
        if r["case"]=="absent":
            same((r["count"],n,calls),(0,0,0),"verified absence")
    for key in keys:
        rows=[q["paths"] for q in d["queries"] if q["case"]==key and q["phase"]=="warm"]
        same(len(rows),12,"warm repeats")
        same(set(d["warm"][key]),set(rows[0]),"summary paths")
        for k,stats in d["warm"][key].items():
            for col in ("ms","GET","HEAD","data_bytes","rx","index_gets"):
                same(stats[col],dist(r[k][col] for r in rows),"warm "+col)
    if "lag" in d:
        lag=d["lag"]
        for label,expected in [("no_index",(True,2,False)),("timeout",(True,2,True)),
                               ("broad",(True,4,False)),("published",(False,1,True))]:
            q=lag[label]
            same((q["lag"],q["groups"],q["wait_ms"]>0),expected,"lag decision "+label)
    return count


def prepared_head(d, inventory):
    queries(d,26,large=True)
    same((d["sequence"],d["rows"],d["bytes"]),(inventory["sequence"],1_347_714_137,REWRITE),
         "current pinned input")
    admission=d["admission_detail"]
    same(set(admission),{"catalog","metadata","part_root"},"head admission scope")
    for k,n in (("catalog",1),("metadata",1),("part_root",2)):
        same(admission[k]["GET"]-admission[k].get("retries",0),n,"head logical admission")
    same(rollup(admission),charges(d["admission"]),"head admission charges")
    for q in d["queries"]:
        for v in q["paths"].values():
            if q["phase"]=="warm":
                same((v["data_bytes"],v["data_gets"],0),(v["rx"],v["GET"],v["HEAD"]),"head repeat budget")
    return dict(cases=len(d["queries"]),sequence=d["sequence"],admission=d["admission"],
                median_ms={k:v["ms"]["p50"] for k,v in d["warm"]["rare"].items()})


def guard(d):
    tests=d["gate"]["tests"]
    same(d["sql"]["answers"],1296,"local SQL count")
    same((len(tests),len({r["name"] for r in tests}),d["gate"]["percent"]), (8,8,5), "regression controls")
    for t in tests:
        same(t["investigate"], t["shift"]>5 and t["change"]>t["floor"],"investigation flag")
    plans,answers=d["plans"],d["sql"]
    same((plans["rounds"],plans["sqlRounds"],answers["rounds"],answers["restarts"]),(160,12,72,[]),
         "fast path sample size")
    rows=[("plan S"+seq,plans["probes"][seq]["plan"],.05,960) for seq in ("1","5")]
    rows.extend((name+" "+engine,answers["cases"][name][engine],1,72)
                for name in ("rare","new","low") for engine in ("Z","D"))
    for t,(name,observed,floor,n) in zip(tests,rows,strict=True):
        same((t["name"],t["shift"],t["change"],t["floor"],observed["n"]),
             (name,observed["shift"],observed["change"],floor,n),"fast path comparison")
        same((observed["before"]["n"],observed["after"]["n"]),
             (n if floor==.05 else 2*n,n),"reference population")
    passed=not any(x["investigate"] for x in tests)
    same(d["gate"]["passed"],passed,"local gate")
    return passed


def worker_sample(r, *, local=False):
    # The original local study used four read threads per worker. On R2
    # the cap is shared. Check actual worker records as well as the label.
    n,b=r["n"],r["build"]
    counts=b["distribution"]
    same((b["workers"],len(counts),b["fan"],b["tasks"],b["groups"]),
         (n,n,4 if local else 16//n,45,1439), "worker limits and coverage")
    same((sum(x["files"] for x in counts),sum(x["groups"] for x in counts)),(45,1439),
         "worker distribution")
    require(all(0<x["ns"]<=b["ns"] for x in counts), "worker clocks")
    require(0<b["ns"]<=r["through_publication_ns"]<=r["elapsed_ns"] and
            0<r["serial_ns"]<=r["through_publication_ns"]-b["ns"], "worker timing")
    io=rollup(r["traffic"])
    require(io["GET"]>=1484 and io["HEAD"]>=45 and io["PUT"]==0 and io["rx"]>=WORKER_BYTES,
            "incomplete worker reads")
    return io


def worker_rates(d, *, local=False):
    completed(d, None)
    same((d["source"],d["files"],d["groups"],d["bytes"],d["rows"]),
         ("prepared local" if local else "R2",45,1439,REWRITE,1_347_714_137),"worker inputs")
    if not local:
        same(d["concurrency"],{"1":16,"2":16,"4":16},"equal concurrency")
    builds=d["builds"]
    same([r["n"] for r in builds],[1,2,4,2,4,1,4,1,2],"balanced worker order")
    same(len({x["proof"] for x in builds}),1,"worker receipts")
    rates={}
    for r in builds:
        same(worker_sample(r,local=local)["rx"],WORKER_BYTES,"worker bytes")
    for k in ("1","2","4"):
        rows=[r for r in builds if r["n"]==int(k)]
        t=median(x["elapsed_ns"] for x in rows)/1e9
        sample=d["summary"][k]
        require(isclose(t,sample["elapsed_s"]) and isclose(1439/t,sample["throughput"]), "worker median")
        rates[k]=1439/t
    return dict(throughput=rates,speedup=rates["4"]/rates["1"],proof=builds[0]["proof"])


def continuous(d, proof):
    completed(d, None)
    same((d["source"], d["concurrency"], d["groups"], d["bytes"], len(d["builds"])),
         ("R2", {"1":16,"4":16}, 1439, REWRITE, 12), "continuous scope")
    same([b["workers"] for b in d["blocks"]], [1,4,4,1], "continuous block order")
    rates, totals, traffic = [], Counter(), []
    for i, b in enumerate(d["blocks"]):
        rows=d["builds"][3*i:3*i+3]
        same([r["n"] for r in rows], [b["workers"]]*3, "continuous cohort")
        same(b["groups"],3*1439,"continuous group count")
        require(sum(r["elapsed_ns"] for r in rows)<=b["ns"], "block clock excluded work")
        for r in rows:
            same((r["proof"],r["build"]["groups"]),(proof,1439),"continuous output")
            traffic.append(worker_sample(r))
        rates.append(b["groups"]*1e9/b["ns"])
        totals[b["workers"]]+=b["ns"]
    speed=totals[1]/totals[4]
    return dict(blocks=rates, pairs=[rates[1]/rates[0],rates[2]/rates[3]],
                throughput={str(n):6*1439*1e9/totals[n] for n in totals},
                speedup=speed, met=speed>=2, traffic=charges(*traffic))


def slots(d, proof, *, local=False, blocks=False):
    completed(d,None)
    same((d["source"],d["files"],d["groups"],d["rows"],d["bytes"],d["concurrency"]),
         ("prepared local" if local else "R2",45,1439,1_347_714_137,REWRITE,{"1":16,"4":16}),"slot inputs")
    same("blocks" in d,blocks,"slot experiment")
    order=["AAA","BBB","CCC","CCC","BBB","AAA"] if blocks else ["ABC","BCA","CAB","CBA","ACB","BAC"]
    same(d["orders"],order,"balanced network orders")
    same(d["modes"],{"A":"one","B":"fixed","C":"shared"},"slot arms")
    same("".join(r["mode"] for r in d["builds"]),"".join(d["orders"]),"slot chronology")
    same(len(d["builds"]),18,"slot jobs")
    traffic=[]
    modes={}
    for r in d["builds"]:
        k=r["mode"]
        same((r["n"],r["build"]["shared"],r["proof"]),(1 if k=="A" else 4,k=="C",proof),"slot worker output")
        # In this comparison both the local replay and R2 use 16 slots.
        io=worker_sample(r)
        meter=r["requests"]
        same(meter["calls"],{"head":45,"footer":45,"dictionary":1439},"slot requests")
        same(set(meter["ns"]),set(meter["calls"]),"missing slot timers")
        require(all(type(t) is int and t>0 for t in meter["ns"].values()),"invalid request timers")
        require(0<meter["peak"]<=16 and sum(meter["ns"].values())<=r["build"]["ns"]*meter["peak"],
                "request capacity")
        same(io["GET"]+io["HEAD"]-io["retries"],sum(meter["calls"].values()),"slot logical work")
        same(set(r["traffic"]),{"file_head","footer","dictionary"},"slot operations")
        for name,verb,n,amount in (("file_head","HEAD",45,0),("footer","GET",45,45*65536),
                                   ("dictionary","GET",1439,89_962_251)):
            op=charges(r["traffic"][name])
            same(op[verb]-op["retries"],n,"slot input "+name)
            if not op["retries"]:same(op["rx"],amount,"slot payload "+name)
        traffic.append(io)
    for k,label in d["modes"].items():
        rows=[r for r in d["builds"] if r["mode"]==k]
        elapsed=sum(r["elapsed_ns"] for r in rows)
        building=sum(r["build"]["ns"] for r in rows)
        service=sum(sum(r["requests"]["ns"].values()) for r in rows)
        optimistic=elapsed-building+service/16
        require(0<optimistic<=elapsed,"request occupancy exceeds recorded time")
        modes[label]=dict(seconds=dist(r["elapsed_ns"]/1e9 for r in rows),throughput=6*1439*1e9/elapsed,
            worker_s=building/6e9,serial_s=sum(r["serial_ns"] for r in rows)/6e9,
            mean_occupied=service/building,mean_call_ms=service/6/1529/1e6,
            optimistic_mean_s=optimistic/6e9,optimistic_saving_pct=100*(1-optimistic/elapsed),
            peak=max(r["requests"]["peak"] for r in rows),load=dist(r["load"] for r in rows),
            traffic=charges(*(rollup(r["traffic"]) for r in rows)))
    if blocks:
        runs=d["blocks"]
        same(len(runs),6,"continuous slot blocks")
        totals=Counter()
        for i,r in enumerate(runs):
            same((r["mode"],r["groups"]),(order[i][0],4317),"continuous slot workload")
            minimum=sum(t["elapsed_ns"] for t in d["builds"][3*i:3*i+3])
            require(type(r["ns"]) is int and r["ns"]>=minimum,"missing block time")
            totals[r["mode"]]+=r["ns"]
        for k,label in d["modes"].items():
            modes[label]["block_throughput"]=8634e9/totals[k]
        # Decompose each block into worker time = service / occupancy
        # and remaining time. The equal-time call duration is a sensitivity
        # check holding occupancy and remaining work constant.
        profile=[]
        for i,block in enumerate(runs):
            samples=d["builds"][3*i:3*i+3]
            worker=sum(x["build"]["ns"] for x in samples)
            service=sum(sum(x["requests"]["ns"].values()) for x in samples)
            calls=sum(sum(x["requests"]["calls"].values()) for x in samples)
            profile.append(dict(seconds=block["ns"]/1e9,active=service/worker,
                                mean_ms=service/calls/1e6,other_s=(block["ns"]-worker)/1e9))
        pairs=[]
        for i,j in ((1,2),(4,3)):
            x,y=profile[i],profile[j]
            y["break_even_ms"]=(x["seconds"]-y["other_s"])*y["active"]*1000/(3*1529)
            pairs.append(100*(1-runs[j]["ns"]/runs[i]["ns"]))
        saved=100*(1-totals["C"]/totals["B"])
        scale=totals["A"]/totals["C"]
        return dict(modes=modes,pairs=pairs,blocks=profile,reduction_pct=saved,
                    confirmed=all(v>0 for v in pairs) and saved>=5,
                    speedup=scale,fixed=totals["A"]/totals["B"],doubled=scale>=2,
                    traffic=charges(*traffic),operations_usd=price(charges(*traffic),local=local))
    trios=[{x["mode"]:x["elapsed_ns"] for x in d["builds"][i:i+3]} for i in range(0,18,3)]
    change=[100*(1-t["C"]/t["B"]) for t in trios]
    return dict(modes=modes,paired_reduction_pct=median(change),pairs=change,wins=sum(x>0 for x in change),
                promising=median(change)>=5 and sum(x>0 for x in change)>=4,
                speedup=modes["shared"]["throughput"]/modes["one"]["throughput"],
                fixed=modes["fixed"]["throughput"]/modes["one"]["throughput"],
                traffic=charges(*traffic),operations_usd=price(charges(*traffic),local=local))


def arrivals(d, proof, *, local=False):
    completed(d, None)
    same((d["source"],d["concurrency"],d["groups"],d["bytes"]),
         ("prepared local" if local else "R2",{"4":16},1439,REWRITE),"arrival scope")
    same([(r["n"],r["proof"]) for r in d["builds"]],[(4,proof)],"arrival reference")
    worker_sample(d["builds"][0],local=local)
    same([x["interval_s"] for x in d["load"]],[60,30,10,0],"arrival intervals")
    out=[]
    for wave in d["load"]:
        rows=wave["completed"]
        same((wave["offered"],len(wave["queue"]),wave["workers"]),(5,5,4),"arrival schedule")
        require(all(type(x) is int and 0<=x<=min(3,i) for i,x in enumerate(wave["queue"])) and
                all(b<=a+1 for a,b in zip(wave["queue"],wave["queue"][1:])), "queue capacity")
        same((len(rows)+wave["rejected"],wave["queue"].count(3)),(5,wave["rejected"]),"arrival accounting")
        for row in rows:
            same(row["proof"],proof,"arrival receipt")
            require(isclose(row["wait_s"]+row["wall_s"],row["lag_s"]) and row["wait_s"]>=0, "arrival timing")
            require(min(row["worker_s"],row["serial_s"])>0 and
                    row["worker_s"]+row["serial_s"]<=row["wall_s"],"arrival service clock")
            require(row["bytes"]>=WORKER_BYTES,"incomplete worker download")
            if not local:
                same(row["io"]["rx"],row["bytes"],"per-job bytes")
                require(row["io"]["GET"]>=1484 and row["io"]["HEAD"]>=45,"per-job reads")
        lag=dist(x["lag_s"] for x in rows)
        same(wave["max_lag_s"],lag["maximum"],"worst arrival")
        r=dict(every_s=wave["interval_s"],accepted=len(rows),rejected=wave["rejected"],
               peak_outstanding=max(wave["queue"]),lag=lag)
        if not local:
            delays=wave["dispatch_delay_ns"]
            require(len(delays)==5 and all(type(x) is int and x>=0 for x in delays), "arrival dispatch")
            r["max_dispatch_ms"]=max(delays)/1e6
            io=charges(*(x["io"] for x in rows))
            same(io, charges(wave["io"]), "arrival requests")
            same(io["rx"],sum(x["bytes"] for x in rows),"arrival bytes")
            require(io["GET"]>=1484*len(rows) and io["HEAD"]>=45*len(rows) and io["PUT"]==0,
                    "missing arrival reads")
            r.update(traffic=io,operations_usd=price(io))
        out.append(r)
    return out


def races(read):
    for name in ("worker-race","worker-lists"):
        d=read(name)
        completed(d)
        same((d.get("with_lists",False),d["comparisons"]), (name=="worker-lists",11), "worker reader checks")
        same(d["race"],dict(initial_winners=1,term=2,late_seal_rejected=True,
                            before_root_unreadable=True,ack_recovered=True),"publisher takeover")
    return 22

def scale(read):
    expected={-1:(512,512),-2:(8,512),-3:(1,512),-4:(0,0),1:(1,1)}
    out={}
    for name in ("lists-large","lists-embedded"):
        d=read(name)
        completed(d,None)
        same((d["files"],d["groups"],d["partitions"]),(1953125,7812500,512),"synthetic inventory")
        require("R2" in d["scope"],"remote metadata required")
        same(d["build"]["metrics"]["lists"],30720,"packet count")
        samples=[q for q in d["cases"] if q["mode"]=="auto"]
        same(Counter(q["key"] for q in samples), Counter({k:3 for k in [*expected,0]}), "cold cases")
        previous=[q for q in d["cases"] if q["mode"]=="prior" and q["key"]==-1]
        require(len(previous)==3 and all(r.get("blocked") for r in previous),"missing broad control")
        for q in samples:
            k=q["key"]
            if k==0:
                require(q.get("blocked"),"broad query must fail visibly")
                continue
            same((q["parts"],q["groups"]),expected[k],"selected groups")
            same(q["warm_ms"]["n"],12,"warm repetitions")
            require(q["io"]["GET"] <=512 and q["io"]["rx"]<=32<<20 and q["io"]["PUT"]==0,
                    "index request or byte limit")
            if k==-1:
                same((q["lists"]["files"],q["lists"]["lists"],q["io"]["GET"]),(32693,512,512),"scattered lists")
            else:
                require(not q.get("lists"),"localized path opened lists")
            if name=="lists-embedded":
                same(q["warm"]["GET"],0,"extra index requests after first lookup")
                if k in (-3,-2,-4):
                    same(q["io"]["GET"],{-3:5,-2:33,-4:1}[k],"cold localized reads")
        scatter=[r for r in samples if r["key"]==-1]
        out[name]=dict(cold_s=dist(r["ns"]/1e9 for r in scatter),bytes=median(r["io"]["rx"] for r in scatter))
    same(out["lists-embedded"]["bytes"]-out["lists-large"]["bytes"],93,"embedded receipt size")
    sweep=read("lists-sweep")
    completed(sweep,None)
    same((len(sweep["cases"]),len(sweep["summary"])),(15,5),"sweep")
    for k,row in sweep["summary"].items():
        matches=[r for r in sweep["cases"] if f"{r['target']}/{r['fan']}"==k]
        same(len(matches),3,"rotations")
        same((median(r["ns"] for r in matches)/1e9,median(r["io"]["rx"] for r in matches)),
             (row["s"],row["rx"]),"request sweep")
        require(all(r["groups"]==512 and r["io"]["GET"]<=r["target"] and r["io"]["rx"]<=32<<20
                    for r in matches), "sweep coverage")
    return dict(**out,distributions=2,movie_cases=movie_checks(read("lists-movielens")))


def movie_checks(movies,*,regional=False):
    completed(movies,None)
    same(movies["partitions"],32 if regional else 4,"MovieLens partition count")
    if regional:
        same(movies["layout"],"regional","MovieLens directory format")
        m=movies["repack"]["metrics"]
        same((m["rebuilt"],m["reused"],m["sealed"]),(8,0,8),"MovieLens header coverage")
        require(0<m["region_packed"]<=m["region_bytes"],"MovieLens packed header bytes")
    same((movies["rows"],movies["files"],movies["groups"]),(32000204,82,489),"second distribution")
    answers=["1,6","5,28","1080,6452","102929,906725","0,NULL"]
    for r,answer in zip(movies["cases"],answers,strict=True):
        same((r["native"]["answer"],r["native_repeat"]["answer"]),(answer,answer),"MovieLens query")
        same(r["native"]["data_bytes"],r["selected"]["volume"],"MovieLens volume")
        same((r["repeated_reads"],r["native_repeat"]["index_gets"]),(0,0),"MovieLens warm reads")
        same(set(r["scan"]["sql"]),{"Z","D"},"MovieLens engines")
        same(set(r["selected"]["sql"]),{"Z","D"} if r["hits"] else set(),"MovieLens indexed engines")
    return len(answers)


def manifests(d, *, local=False, sql=False):
    """Check deltas, old-version reads and the matched histories independently of timing."""
    completed(d,"local-test" if local else "R2")
    same((d["count"],len(d["pairs"])),(12,12),"manifest pairs")
    expected = ("usual","trim")
    same(set(d["pins"]),set(expected),"manifest arms")
    paths=set()
    result={}
    for mode in expected:
        pins=d["pins"][mode]
        same((pins["versions"],pins["to_latest"]),(13,12),"old pins")
        rows=[pair[mode] for pair in d["pairs"]]
        for i,r in enumerate(rows,1):
            same((r["iteration"],r["sequence"],r["retained"]),(i,i+1,2),"manifest version")
            same(r["historical"],i-1 if mode=="usual" else 0,"historical retirements")
            same(r["manifests"]-r["historical"],3,"live lists and current retirements")
            require(r["ns"]>0 and r["delta"]["GET"]>=3,"missing commit or delta")
            require(r["commit"]["catalog"]["PUT"]>=1 and r["commit"]["metadata"]["PUT"]>=4,
                    "missing manifest writes")
        m=[r["commit"]["metadata"] for r in rows]
        result[mode]=dict(first_gets=m[0]["GET"], last_gets=m[-1]["GET"], metadata=charges(*m),
                          commit=rollup(*(r["commit"] for r in rows)), delta=charges(*(r["delta"] for r in rows)),
                          commit_ms=dist(r["ns"]/1e6 for r in rows),
                          tail_ms=dist(r["ns"]/1e6 for r in rows[6:]))
        result[mode]["commit_operations_usd"]=price(result[mode]["commit"],local=local)
    ratios=[]
    for i,p in enumerate(d["pairs"]):
        same(p["order"],list(expected[::(-1 if i%2 else 1)]),"manifest comparison order")
        a,b=p["usual"],p["trim"]
        same(a["output"],b["output"],"replacement bytes")
        require(a["output"] not in paths and len(a["output"])==64,"fixture path reused")
        paths.add(a["output"])
        ratios.append(100*(1-b["ns"]/a["ns"]))
    same(d["paired_reduction_pct"],median(ratios),"paired commit timing")
    result.update(paired_reduction_pct=median(ratios),wins=sum(x>0 for x in ratios))
    same("readers" in d,sql,"manifest SQL validation")
    if sql:
        same(set(d["readers"]),set(expected),"manifest SQL arms")
        for name,receipt in d["readers"].items():
            same(receipt["hops"],12,"catch-up distance")
            same(receipt["locations"],dict(lag=255,old=173,warm=181,published=181,bootstrap=181),
                 "committed group locations")
            queries=receipt["queries"]
            stages=["lag","published","warm","old","bootstrap"]
            same([(q["phase"],q["key"]) for q in queries],[(p,k) for p in stages for k in (7,99)],
                 "history SQL coverage")
            for q in queries:
                hit=q["key"]==7
                same(q["sequence"],1 if q["phase"]=="old" else 13,"history query version")
                same((q["count"],q["total"]),(6,491) if hit else (0,0),"rotated fixture")
                checked_paths(q,9,(9 if hit else 8) if q["phase"]=="lag" else (6 if hit else 0))
            reader=charges(receipt["reader"])
            writer=charges(receipt["writer"])
            same(reader["PUT"],0,"history reader wrote data")
            require(reader["GET"]>0 and writer["PUT"]>=3,"missing physical history test")
            result[name].update(cases=len(queries),validation_io=charges(reader,writer))
    return result


def checked_paths(q, full, selected):
    same(set(q["paths"]),{"DuckDB scan","ZeroDuck scan","DuckDB shared","ZeroDuck shared","ZeroDuck native"},
         "missing race control")
    picked=set()
    for path,r in q["paths"].items():
        groups=full if path.endswith(" scan") else selected
        same(r["groups"],groups,"wrong file group")
        require((r["data_bytes"]>0)==(r["data_gets"]>0)==bool(groups)
                and r["data_bytes"]>=0 and r["data_gets"]>=0,"inconsistent range counts")
        if not path.endswith(" scan"):
            picked.add((r["data_bytes"],r["data_gets"]))
        if q["phase"]=="warm":same(r["index_gets"],0,"warm extra request")
    same(len(picked),1,"mismatched race selections")


def catalog_ack(d, *, local=False):
    completed(d,"local-test" if local else "R2")
    same((d["hops"],d["committed_files"]),(4,5),"reconciled append history")
    outcomes=[dict(rival=rival,decision="confirmed" if rival=="alone" else "unknown",
                   attempts=[["PUT",412 if rival=="before" else 201],["GET",200]],
                   acknowledged=rival=="alone") for rival in ("alone","after","before")]
    same(d["decisions"],outcomes,"conditional write retries or outcome differs")
    stages=[("lag",i) for i in range(2,6)]+[("published",5),("warm",5),("old",1)]
    expected=[(phase,seq,k) for phase,seq in stages for k in (7,99)]
    same([(q["phase"],q["sequence"],q["key"]) for q in d["queries"]],expected,"hidden reply cases")
    for q in d["queries"]:
        n=q["sequence"]
        values={7:[11,19,50,0,2],99:[0,0,0,6,8]}[q["key"]][:n]
        hits=sum(bool(v) for v in values)
        same((q["count"],q["total"]),(hits,sum(values)),"lost or duplicated append")
        covered=n-int(q["key"]==99) if q["phase"]=="lag" else hits
        checked_paths(q,n,covered)
    meter=d["traffic"]
    same(charges(meter["reader"])["PUT"],0,"reader modified storage")
    io=charges(meter["first"],meter["other"],meter["reader"])
    require(io["failed"]>=3,"missing injected faults")
    return dict(comparisons=len(expected),versions=len({x[1] for x in stages}),
                traffic=io,operations_usd=price(io,local=local))


def competing_drafts(d, *, local=False):
    completed(d,"local-test" if local else "R2")
    winner=d["winner"]
    require(type(winner) is int and winner in (0,1),"invalid catalog winner")
    same((d["mask"],d["losing_mask"]),((1,8) if winner==0 else (8,1)),"compaction positions")
    same((d["same_parent"],d["winner_visible"],d["loser_visible"],d["staged"],d["rebuilt"]),
         (True,True,False,False,1),"losing draft must force one rebuild")
    require(d["dictionary_gets"]>=4,"missing fresh dictionaries")
    same(d["replies"],["unknown","unknown"],"unacknowledged catalog updates")
    same(len(d["attempts"]),2,"two catalog attempts")
    for i,stats in enumerate(d["attempts"]):
        io=charges(stats)
        same(io["failed"]-io["retries"],int(i!=winner),"conditional commit result")
        require(io["PUT"]>=1,"missing conditional commit")
    got=[(q["phase"],q["key"]) for q in d["queries"]]
    same(got,[(p,k) for p in ("waiting","published","old","warm") for k in (7,42,99)],"race cases")
    for q in d["queries"]:
        groups=4 if q["phase"]=="waiting" else int(q["key"]!=99)
        same(q["sequence"],1 if q["phase"]=="old" else 2,"pinned race sequence")
        same((q["count"],q["total"]),{7:(2,30),42:(2,24),99:(0,0)}[q["key"]],"race totals")
        checked_paths(q,4,groups)
    t=d["traffic"]
    incoming=charges(t["reader"])
    same(incoming["PUT"],0,"reader wrote to storage")
    io=charges(t["catalog_and_index"],*t["contestants"],incoming)
    return dict(comparisons=len(got),rebuilt=d["rebuilt"],traffic=io,operations_usd=price(io,local=local))


def cold_inventory(d, *, local=False):
    completed(d,"local-test" if local else "R2")
    h=d["history"]
    if local:
        same((d["sequence"],d["counts"][:3],h["skipped"]),(7,[2,9,65],5),"small history")
    else:
        same(d["counts"],[45,1439,1_347_714_137,REWRITE],"large history")
        require(d["sequence"]>=100,"short large history")
    require(h["checked_entries"]>=h["skipped"]>0 and h["all"]-h["skipped"]>=2,"retirement coverage")
    digest=d["inventory"]
    require(len(digest)==64 and len(bytes.fromhex(digest))==32,"bad inventory digest")
    step=d["delta"]
    same((step["added"],step["removed"],step["hops"],step["inventory"]),
         (1 if local else 45,1 if local else 81,1,digest),"historical parent delta")
    same([r["order"] for r in d["pairs"]],[["all","pruned"],["pruned","all"]]*2,"history ordering")
    out={}
    for arm in ("all","pruned"):
        cases=[r[arm] for r in d["pairs"]]
        expected=h["all"]+3-(h["skipped"] if arm=="pruned" else 0)
        for x in cases:
            same(x["inventory"],digest,"selected inventory")
            io=charges(x["io"])
            same((io["GET"]-io["retries"],io["PUT"],io["HEAD"]),(expected,0,0),"cold inventory operations")
            require(x["ns"]>0 and io["rx"]>0,"missing cold measurement")
        out[arm]=dict(logical=expected,seconds=dist(r["ns"]/1e9 for r in cases),
                      traffic=charges(*(r["io"] for r in cases)))
        out[arm]["operations_usd"]=price(out[arm]["traffic"],local=local)
    out["reduction_pct"]=median(100*(1-r["pruned"]["ns"]/r["all"]["ns"]) for r in d["pairs"])
    out["verification"]=charges(d["oracle"],step["io"])
    same(out["verification"]["PUT"],0,"read-only history")
    return out


def shape(d,inventory):
    """Cost of repeating each observed layout, with decimal TB/PB and a binary spill limit."""
    completed(d)
    same(d["scope"],"Existing file descriptions only. No Parquet reads or changes to storage.","spill study scope")
    limit=256<<20
    same(d["limit"],limit,"default spill bytes")
    same(d["after"]["inventory"],inventory["inventory"],"inventory at measured head")
    same(d["after"]["counts"],inventory["counts"],"measured head counts")
    same(sorted(d["traffic"]),["catalog","metadata"],"metadata-only sample")
    io=rollup(d["traffic"])
    same(io,charges(dict(GET=8,rx=266345)),"shape read operations")
    out=dict(traffic=io,operations_usd=price(io),limit=limit)
    for name,offset,counts in (("before",-1,[81,2584,1_347_714_137,3_646_459_829]),
                              ("after",0,[45,1439,1_347_714_137,REWRITE])):
        r=d[name]
        same(r["sequence"],inventory["sequence"]+offset,"snapshot order")
        same(r["counts"],counts,"snapshot file layout")
        require(len(r["inventory"])==64 and len(bytes.fromhex(r["inventory"]))==32,"invalid inventory hash")
        n,g,_,b=counts
        hist=r["record_sizes"]
        require(hist and all(type(v) is int and v>0 for pair in hist for v in pair),"bad histogram")
        widths=[w for w,_ in hist]
        same(widths,sorted(set(widths)),"ordered unique record lengths")
        same(sum(k for _,k in hist),n,"spilled file count")
        x=sum(w*k for w,k in hist)
        same((r["spill"],r["rejected"]),(x,x-1),"one-byte boundary")
        # Every packet describes at most 64 file slices. An indexed packet
        # comes from just one stripe of <=256 groups. A mandatory packet can
        # cover more groups, so we only use that bound for fully indexed data.
        files=(n*10**15+b-1)//b
        groups=(g*10**15+b-1)//b
        packets=(files+63)//64
        out[name]=dict(files=n,groups=g,data=b,spill=x,bytes_per_file=x/n,limit_files=limit*n//x,
                       scratch_limit_tb=limit*b/x/1e12,scratch_gb_per_pb=x*1e6/b,
                       files_per_pb=files,groups_per_pb=groups,
                       min_header_bytes_per_pb=88*packets,
                       indexed_min_header_bytes_per_pb=88*max(packets,(groups+255)//256))
    return out


def file_locations(n,key,changed=0,spread=False,*,waiting=False):
    """Rebuild expected names and offsets without importing the writer or its dependencies."""
    def path(part,slot):
        seed=b''.join(x.to_bytes(4,'little') for x in (part,slot,n))
        raw=int.from_bytes(sha256(seed).digest(),'big')
        stride=(1<<256)//n
        return f'{part*stride + raw%stride//65536*65536 + slot:064x}.parquet'
    if key==1:points=[(0,0)]
    elif key==-1:points=[(i,0) for i in range(n)]
    elif key==-2:points=[(i*n//8,j) for i in range(8) for j in range(n//8)]
    elif key==-3:points=[(0,j) for j in range(n)]
    elif key==-4:points=[]
    elif key in (-5,-6):
        m=512 if key==-5 else 128
        points=[(i,j) for i in range(0,n,max(1,n//m)) for j in range(max(1,m//n))]
    else:raise Inconsistent('unexpected scale key')
    affected={(i*n//changed,0) if spread else (0,i) for i in range(changed)}
    masks={}
    for i,j in points:
        affected_here=(i,j) in affected
        masks[path(i,j+32768*affected_here)]=8 if affected_here else 1
    if waiting:
        masks.update({path(i,j+32768):15 for i,j in affected})
    encoded=json.dumps(masks,separators=(',',':'),sort_keys=True).encode()
    return len(masks),sum(v.bit_count() for v in masks.values()),sha256(encoded).hexdigest()


def check_local_io(io):
    same(set(io),{'GET','PUT','rx','tx','detail'},'local traffic fields')
    total=charges(io)
    for row in io['detail'].values():
        require(set(row)<={'GET','PUT','rx','tx'},'non-local charge')
    same(rollup(io['detail']),total,'local traffic')
    return total


def regional_seal(info,io,sealed,*,all_headers=False):
    same(info["sealed"],sealed,"regional seal count")
    require(0<info["region_packed"]<=info["region_bytes"],"invalid header totals")
    frames=io["detail"].get("list_region",{})
    require(frames.get("rx",0)>=frames.get("tx",0)>0 and frames.get("GET",0)>=frames.get("PUT",0)>0,
            "missing region readback")
    if all_headers and not frames.get("retries"):
        same(frames["tx"],info["region_packed"],"complete regional upload")
    if not frames.get("retries"):
        same((frames["GET"],frames["rx"]),(frames["PUT"],frames["tx"]),"sealed region bytes")


def scale_change(d,profile,*,regional=False):
    completed(d,storage=None)
    same(d.get("layout","flat"),"regional" if regional else "flat","list layout")
    same(d['scope'],'Synthetic index on local disk. Logical bytes. No Parquet, Iceberg commit or R2.','local scope')
    count,n={'smoke':(2048,32),'edge':(65536,32),'large':(1953125,512),'double':(3906250,1024),
             'quad':(7812500,2048)}[profile]
    same((d['profile'],d['files'],d['groups'],d['partitions']),(profile,count,4*count,n),'fixture')
    spill=d['spill']
    limit=256<<20
    needed=130*count
    same((spill['record'],spill['bytes'],spill['limit'],spill['permitted']),
         (130,needed,limit,max(needed,limit)),'scratch bytes')
    same(d.get('default_refusal'),'initial file inventory spill limit' if needed>limit else None,'scratch refusal')
    same((spill['files'],spill['partitions'],spill['peak_files'],spill['peak_groups']),
         (count,n,ceil(count/n),4*ceil(count/n)),'scratch high water mark')
    require(0<spill['peak_handles']<=32 and spill['ns']>0,'spill did not complete')
    if 'refused' in d:
        same((profile,d['refused'],d['probes'],d['updates']),
             ('quad','list manifest size',[],[]),'writer refusal')
        require('initial' not in d and 'part_root' not in d['spent']['detail'],'partial publication')
        return dict(files=count,spill=needed,refused=d['refused'],io=check_local_io(d['spent']))
    built=d['initial']
    same((built['changed'],built['children'],built['added'],built['rebuilt'],built['retired']),
         (n,n,count,4*count,0),'initial directory')
    regions=n//4
    packets=sum(ceil((count//n+(i<count%n))/64) for i in range(n))
    same((built['lists']['lists'],built['lists']['rebuilt'],built['lists']['reused']),
         (packets,regions,0),'initial lists')
    require(0<built['lists']['manifest']<=built['lists']['raw']<=16_000_000 and built['ns']>0,
            'initial manifest bounds')
    check_local_io(built['io'])
    if regional:
        regional_seal(built['lists'],built['io'],regions,all_headers=True)
        control=d['flat_control']
        check_local_io(control['io'])
        kinds=control['io']['detail']
        require(control['ns']>0 and 'part_root' not in kinds and 'list_region' not in kinds,
                'detached comparison must not publish')
        if 'refused' in control:
            same((profile,control['refused']),('quad','list manifest size'),'flat control limit')
            require('lists' not in control and 'list_root' not in kinds and 'lists' in kinds,'unconfirmed control failure')
        else:
            flat=control['lists']
            same((flat['rebuilt'],flat['lists'],flat['routes']),
                 (regions,packets,built['lists']['routes']),'same immutable children')
            require(0<flat['manifest']<=flat['raw']<=16_000_000,'invalid flat comparison')
    keys=[1,-4,-3,-2,-1,-5]+([-6] if regional else [])
    denied=[]
    successes=native=0
    def probe(q,key,size=0,wide=False,waiting=False):
        nonlocal successes,native
        files,groups,proof=file_locations(n,key,size,wide,waiting=waiting)
        same((q['key'],q['expected'],q['proof']),(key,files,proof),'physical location oracle')
        io=check_local_io(q['cold'])
        require(0<io['GET']<=512 and 0<io['rx']<=32<<20 and io['PUT']==0,'cold index budget')
        if profile in ('double','smoke','quad') or 'native' in q:
            require('native' in q,'missing native plan')
            plan=q['native']
            same((plan['key'],plan.get('refused')),(key,q.get('refused')),'native coverage')
            cost=check_local_io(plan['cold'])
            # Local store, same pinned root and cache state, no retries.
            same(plan['cold'],q['cold'],'cold index work on identical selections')
            require(0<cost['GET']<=512 and 0<cost['rx']<=32<<20 and cost['PUT']==0,'native budget')
            if 'refused' in plan:
                same(set(plan),{'key','refused','cold'},'native partial output')
            else:
                same((plan['proof'],plan['lag'],plan['groups'],plan['payload'],plan['parts']),
                     (proof,waiting,groups,groups*INDEXED,q['partitions']),'native range plan')
                native+=1
        if 'refused' in q:
            require(key in (-1,-5) and q['refused'] in ('decoded list budget','index byte budget exceeded',
                    'index request budget exceeded','selected list inventory too large',
                    'selected region headers too large'),'unexpected refusal')
            if q['refused']=='selected region headers too large':
                require(regional and 'list_region' not in q['cold']['detail'],'late header refusal')
            # The shared test harness retains its independently computed
            # expected digest, never a selection or counts from the reader.
            same(set(q)-{'native'},{'key','expected','proof','cold','refused'},'partial answer')
            denied.append([size,wide,key,q['refused']])
            return
        if regional and key==-6 and n>32:
            require(q['cold']['detail'].get('list_region',{}).get('GET',0)>0,'missing distributed probe')
        if key in (1,-4,-3,-2) and n>=512:
            require('list_region' not in q['cold']['detail'] and 'list_root' not in q['cold']['detail'],
                    'narrow path loaded optional lists')
        same(q['groups'],groups,'selected row groups')
        same(check_local_io(q['warm']),charges(),'unexpected warm traffic')
        successes+=1
    def check_set(rows,headers,size=0,wide=False):
        same([q['key'] for q in rows],keys,'key coverage')
        for q in rows:
            probe(q,q['key'],size,wide)
            # At this width -1 hits every partition and -5 every fourth
            # partition, so each needs all 512 decoded region headers.
            if regional and profile=='quad' and q['key'] in (-1,-5):
                same(q.get('refused')=='selected region headers too large',
                     headers['region_bytes']>16_000_000,'combined regional header bound')
    check_set(d['probes'],built['lists'])
    cases=[(1,False),(8,False),(8,True)]+([(regions,True)] if regions>8 else [])
    same([(row['count'],row['wide']) for row in d['updates']],cases,'change coverage')
    result=[]
    for row in d['updates']:
        size,wide=row['count'],row['wide']
        touched=size if wide else 1
        b=row['build']
        companion=b['lists']
        same((row['partitions'],row['regions'],b['added'],b['retired'],b['changed'],b['unchanged'],
              b['rebuilt'],companion['rebuilt'],companion['reused']),
             (touched,touched,size,size,touched,n-touched,4*size,touched,regions-touched),'update coverage')
        require(0<row['ns'] and 0<companion['manifest']<=companion['raw']<=16_000_000,'update size')
        bill=check_local_io(row['io'])
        if regional:regional_seal(companion,row['io'],touched,all_headers=touched==regions)
        check_local_io(row['discovery'])
        same(row['discovery']['detail'],{'part_root':{'GET':1,'rx':built['root']}},'parent discovery')
        same(row['io']['detail']['part_root'],{'PUT':1,'tx':b['root']},'root publication')
        same(row['io']['detail']['list_root'],{'GET':2,'rx':companion['manifest']+built['lists']['manifest'],
              'PUT':1,'tx':companion['manifest']},'manifest validation')
        require('lists' in row['io']['detail'] and bill['tx']>b['root'],'unrecorded list writes')
        probe(row['lag'],-4,size,wide,True)
        check_set(row['probes'],companion,size,wide)
        probe(row['old'],1)
        result.append(dict(replaced=size,regions=touched,seconds=row['ns']/1e9,
                           reads=bill['GET']+1,writes=bill['PUT'],rx=bill['rx']+built['root'],tx=bill['tx']))
    return dict(files=count,spill=needed,manifest=built['lists']['raw'],updates=result,verified=successes,
                native_plans=native,
                refused_probes=denied,write_ratio=result[2]['tx']/result[1]['tx'])


def stored_change(d,*,local=False,regional=False):
    """Check R2 and local-store observations without the private object names."""
    completed(d,"local-test" if local else "R2")
    same(d.get("layout","flat"),"regional" if regional else "flat","stored layout")
    same(d["scope"],"Synthetic file groups. Immutable index object writes only. No Parquet data or catalog update.",
         "stored scope")
    count,n=(2048,32) if local else (1_953_125,512)
    same((d['files'],d['partitions']),(count,n),'stored update scale')
    same([r['wide'] for r in d['updates']],[False,True],'matched placements')
    def check(bill):
        kinds={'part_root','directory','repack','list_root','lists','page','postings'}
        if regional:kinds.add('list_region')
        require(set(bill['detail'])<=kinds,'unexpected payload in index study')
        io=charges(bill)
        same(io,rollup(bill['detail']),'R2 traffic')
        return io
    setup=check(d['setup'])
    if not local:
        same((setup['GET']-setup['retries'],setup['PUT'],setup['HEAD']),(1,0,0),'unexpected setup')
    conversion=charges()
    if regional:
        c=d['conversion']
        conversion=check(c['io'])
        same(sorted(c['io']['detail']),['list_region','list_root','part_root'],'metadata only conversion')
        same((c['lists']['rebuilt'],c['lists']['reused']),(0,n//4),'reused postings')
        require(c['ns']>0,'conversion duration')
        regional_seal(c['lists'],c['io'],n//4,all_headers=True)
    res=[]
    validation=[]
    for row in d['updates']:
        wide=row['wide']
        parts=8 if wide else 1
        io=check(row['io'])
        b=row['build']
        ls=b['lists']
        same((b['changed'],b['unchanged'],b['rebuilt'],b['added'],b['retired'],ls['rebuilt'],ls['reused']),
             (parts,n-parts,32,8,8,parts,n//4-parts),'stored region coverage')
        require(row['ns']>row['open_ns']>0,'root timing')
        if regional:regional_seal(ls,row['io'],parts,all_headers=parts==n//4)
        kinds=row['io']['detail']
        require(set(kinds)>={'part_root','list_root','repack','directory','postings','lists'},
                'missing build traffic')
        for phase,size in (('part_root',b['root']),('list_root',ls['manifest'])):
            m=kinds[phase]
            require(m['PUT']>=1 and m['tx']==size*m['PUT'] and m['GET']>=(1 if phase=='part_root' else 2),
                    'missing directory or readback')
        same([q['key'] for q in row['probes']],[1,-4,-3,-2,-1],'stored lookup coverage')
        cases=[row['lag'],*row['probes'],row['old']]
        denied=[]
        for j,q in enumerate(cases):
            lag=j==0
            old=j==6
            key=[-4,1,-4,-3,-2,-1,1][j]
            files,groups,proof=file_locations(n,key,0 if old else 8,wide,waiting=lag)
            same((q['key'],q['expected'],q['proof']),(key,files,proof),'moved or retained slots')
            r=check(q['cold'])
            validation.append(r)
            if key!=-1:
                require(not {'list_region','list_root'}&q['cold']['detail'].keys(),'optional reads on narrow search')
            elif regional and not local:
                require('list_region' in q['cold']['detail'],'missing regional lookup')
            require(not r['PUT'] and not r['HEAD'] and 0<r['GET']-r['retries']<=512 and
                    (r['rx']<=32<<20 or r['retries']) and q['ns']>0,'lookup budget')
            if 'refused' in q:
                require(key==-1 and 'groups' not in q and 'warm' not in q and
                        q['refused'] in ('decoded list budget','index byte budget exceeded',
                                         'index request budget exceeded','selected list inventory too large'),
                        'invalid capacity response')
                denied.append(q['refused'])
                continue
            same(q['groups'],groups,'live file counts')
            same(check(q['warm']),charges(),'duplicate downloads')
        res.append(dict(placement='spread' if wide else 'together',regions=parts,seconds=row['ns']/1e9,
                        io=io,cost=price(io,local=local),verified=len(cases)-len(denied),refused=denied))
    complete=charges(setup,conversion,*validation,*(r['io'] for r in res))
    return dict(updates=res,setup=setup,conversion=conversion,validation=charges(*validation),total=complete,
                operations_usd=price(complete,local=local))


def layout_costs(flat,split,flat_repeat,split_repeat):
    """One update and one cold read per placement. Hold the physical answer fixed."""
    arms=[(flat,flat_repeat),(split,split_repeat)]
    results=[{},{}]
    for k,(first,again) in enumerate(arms):
        original=stored_change(first,regional=bool(k))
        replay=stored_change(again,regional=bool(k))
        for j,(a,b) in enumerate(zip(first['updates'],again['updates'],strict=True)):
            same(a['build'],b['build'],'different replay writer')
            before=original['updates'][j]
            after=replay['updates'][j]
            require(not before['refused'] and not after['refused'],'incomplete layout check')
            u,v=before['io'],after['io']
            same([u[t] for t in ('GET','PUT','tx','rx')],[v[t] for t in ('GET','PUT','tx','rx')],
                 'replay changed build transfer')
            # A conditional write of an existing blob returns 412. Validate
            # every existing object by HEAD. These are charged operations.
            same((v['failed'],v['HEAD'],v['retries']),(v['PUT'],v['PUT'],0),'unmatched immutable writes')
            for x,y in zip([a['lag'],*a['probes'],a['old']],[b['lag'],*b['probes'],b['old']],strict=True):
                same((x['proof'],x['cold'],x['warm']),(y['proof'],y['cold'],y['warm']),'different replay read')
            probe=b['probes'][-1]
            q=probe['cold']
            same((probe['key'],probe['groups'],q['GET']),(-1,512,512),'matched scattered search')
            results[j]['split' if k else 'flat']=dict(
                update=v['rx']+v['tx'],outbound=v['tx'],cold=q['rx'],gets=v['GET'],puts=v['PUT'],heads=v['HEAD'],
                seconds=[before['seconds'],after['seconds']],update_usd=after['cost'])
    for j,item in enumerate(results):
        a,b=(s['updates'][j] for s in (flat,split))
        for x,y in zip([a['lag'],*a['probes'],a['old']],[b['lag'],*b['probes'],b['old']],strict=True):
            same((x['key'],x['groups'],x['proof']),(y['key'],y['groups'],y['proof']),'changed layout answer')
            if x['key']!=-1:
                same((x['cold']['GET'],x['cold']['rx']+3),(y['cold']['GET'],y['cold']['rx']),
                     'narrow path changed beyond version tag')
        f,r=item['flat'],item['split']
        saved=f['update']-r['update']
        extra=r['cold']-f['cold']
        item.update(regions=8 if j else 1,update_saved_pct=100*saved/f['update'],
                    cold_added_pct=100*extra/f['cold'],
                    crossover=ceil(saved/extra) if saved>0 and extra>0 else None)
    return results


def audit(directory=RESULTS, *, partial=False):
    fingerprints={}
    def read(label):
        data=(directory/(label+".json")).read_bytes()
        fingerprints[label]=sha256(data).hexdigest()
        return json.loads(data)

    out={"inputs":fingerprints, "scope":"Offline consistency of saved observations. No replay of data or proofs."}
    out["creation"]=creation(read)
    out["publish"]=pilot(read("live-pilot"))
    out["small"]=fresh(read("live-stage-small"),False)
    out["fresh"]=fresh(read("live-stage-large"),True)
    out["queries"]=sum(queries(read(k),n,k=="prepared-large")
                       for k,n in (("native-r2",55),("prepared-r2",52),("prepared-large",26)))
    out["fast_paths_passed"]=guard(read("read-protocol"))
    out["race_checks"]=races(read)
    out["remote"]=worker_rates(read("worker-fixed"))
    out["local"]=worker_rates(read("worker-local"),local=True)
    proof=out["remote"]["proof"]
    same(out["local"]["proof"],proof,"worker result across transports")
    out["local_arrivals"]=arrivals(read("worker-arrivals"),proof,local=True)
    out["scale"]=scale(read)
    out["local_overlap"]=handoffs(read("overlap-local"),4,0,local=True,paired=True)
    out["local_bursts"]=bursts(read("early-bursts-local"),local=True)
    remaining=[]
    for label,key,fn in (
            ("live-stage-trials","original",lambda d:handoffs(d,30,5,original=True)),
            ("early-bursts-r2","bursts",bursts),
            ("worker-arrivals-r2","remote_arrivals",lambda d:arrivals(d,proof)),
            ("worker-continuous-r2","continuous",lambda d:continuous(d,proof)),
            ("worker-slots-local","slots_local",lambda d:slots(d,proof,local=True)),
            ("worker-slots-r2","slots_remote",lambda d:slots(d,proof)),
            ("worker-blocks-local","blocks_local",lambda d:slots(d,proof,blocks=True,local=True)),
            ("worker-blocks-r2","blocks_remote",lambda d:slots(d,proof,blocks=True)),
            ("overlap-r2","overlap",lambda d:handoffs(d,24,0,paired=True)),
            ("producer-recheck","producer",lambda d:handoffs(d,6,6)),
            ("manifest-local","manifest_local",lambda d:manifests(d,local=True)),
            ("manifest-sql-local","manifest_sql_local",lambda d:manifests(d,local=True,sql=True)),
            ("manifest-r2","manifest_remote",lambda d:manifests(d,sql=True)),
            ("compactors-local","compactors_local",lambda d:competing_drafts(d,local=True)),
            ("compactors-r2","compactors_remote",competing_drafts),
            ("catalog-local","catalog_local",lambda d:catalog_ack(d,local=True)),
            ("catalog-r2","catalog_remote",catalog_ack),
            ("inventory-local","inventory_local",lambda d:cold_inventory(d,local=True)),
            ("inventory-r2","inventory_remote",cold_inventory),
            ("shape-r2","real_shapes",lambda d:shape(d,read("inventory-r2"))),
            ("prepared-head","prepared_head",lambda d:prepared_head(d,read("inventory-r2"))),
            ("change-local","change_local",lambda d:stored_change(d,local=True)),
            ("change-r2","change_remote",stored_change),
            ("change-smoke","change_smoke",lambda d:scale_change(d,"smoke")),
            ("change-edge","change_edge",lambda d:scale_change(d,"edge")),
            ("change-large","change_large",lambda d:scale_change(d,"large")),
            ("change-double","change_double",lambda d:scale_change(d,"double")),
            ("regional-smoke","regional_smoke",lambda d:scale_change(d,"smoke",regional=True)),
            ("regional-local","regional_local",lambda d:stored_change(d,local=True,regional=True)),
            ("regional-r2","regional_remote",lambda d:stored_change(d,regional=True)),
            ("flat-replay-r2","flat_repeat",stored_change),
            ("split-replay-r2","split_repeat",lambda d:stored_change(d,regional=True)),
            ("regional-quad","regional_quad",lambda d:scale_change(d,"quad",regional=True)),
            ("regional-movielens","regional_movies",lambda d:movie_checks(d,regional=True)),
            ("read-final","fast_paths_repeated",guard)):
        if partial and not (directory/(label+".json")).exists():
            remaining.append(label)
            continue
        out[key]=fn(read(label))
    if "blocks_remote" in out:
        require(out["slots_remote"]["promising"],"network trial did not qualify for confirmation")
    if "flat_repeat" in out and "split_repeat" in out:
        out["layout_comparison"]=layout_costs(*(read(name) for name in
            ("change-r2","regional-r2","flat-replay-r2","split-replay-r2")))
    out["pending"]=remaining
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path,default=RESULTS)
    p.add_argument("--partial",action="store_true",help="list unfinished R2 cohorts while collecting")
    group=p.add_mutually_exclusive_group()
    group.add_argument("--save",type=Path)
    group.add_argument("--check",type=Path)
    a=p.parse_args()
    report=audit(a.directory,partial=a.partial)
    if a.save:
        with a.save.open("x") as f:json.dump(report,f,indent=2,allow_nan=False)
    if a.check:
        generated=json.loads(json.dumps(report,allow_nan=False))
        require(matches(json.loads(a.check.read_text()),generated),"saved receipt differs from the source files")
    print("Checked",len(report["inputs"]),"files,",report["queries"],"query comparisons and",
          report["creation"]["decisions"],"lineage decisions")
    if report["pending"]:print("Still pending",", ".join(report["pending"]))
    if "original" in report:
        print("Freshness",report["original"]["visible_s"])
    if "producer" in report:
        print("Producer overhead (%)",report["producer"]["median_overhead_pct"])


if __name__ == "__main__":
    main()
