"""One immutable recording per run. Rebuild the dashboard and tables offline."""
import argparse
from datetime import datetime, timezone
import gzip
import json
import math
from pathlib import Path
from statistics import median

from audit import EN, LANES, NAMES, OUTPUT, PROFILES, check_inventory, pack, verify
from cases import digest, require

RAW = OUTPUT/"recordings"
HISTORY = OUTPUT/"history.json"
# The first release predates the four-CPU timer. Only these exact archived
# bytes may use that previous collector. Recheck bindings, answers and tools.
PRE_CLOUD = "6e7807872f4934974b4033581d5560dd3daa66cca246c75b94b9c97a40402f6f"
LABELS = {"single":"18 single-table queries", "join":"18 aggregate joins",
          "extra":"14 additional scans", "probe":"Tiny query"}
ROUTES = {
    "open8":"Existing session · 8 CPUs",
    "all8":"New process · 8 CPUs",
    "all1":"New process · 1 CPU",
    "entry8":"Public command control · 8 CPUs",
    "extra8":"Additional scans · 8 CPUs",
}


def ms(ns):
    return round(ns / 1_000_000, 6)


def percentiles(samples, key):
    ns = sorted(r[key] for r in samples)
    return [ms(median(ns)), ms(ns[math.ceil(0.95*len(ns))-1])]


def summary(bundle, latest=False):
    grouped = verify(bundle, latest)
    inv = bundle["inventory"]
    receipts = bundle["trials"]
    start = min(rs[0]["start"] for rs in receipts.values())
    end = max(rs[-1]["end"] for rs in receipts.values())
    stamp = datetime.fromtimestamp(start, timezone.utc).strftime("%Y-%m-%dT%H%M%SZ")
    seen = 0
    cold = {}
    lanes = {}
    for stem,samples in grouped.items():
        original = "open4" if stem.startswith("request") else stem
        mode,cpus,n,_ = PROFILES[bundle["schema"]][original]
        seen += sum(map(len,samples.values()))
        engines = receipts[original][0]["engines"]
        if mode == "startup":
            for (_,b,e),rs in samples.items():
                cold.setdefault(b,{})[e] = dict(open=percentiles(rs,"open_ns"), wall=percentiles(rs,"wall_ns"),
                                               rss=median(r["maxrss_kib"] for r in rs))
            continue
        queries = {}
        by_suite = {}
        for (k,_,e),rs in samples.items():
            c = inv["cases"][k]
            suite = c["suite"]
            q = queries.setdefault(k, dict(suite=suite, files=len(c["inputs"]), bytes=c["bytes"],
                                           rows=rs[0]["rows"], wall={}))
            q["wall"][e] = ms(median(r["wall_ns"] for r in rs))
            if mode != "resident":
                q.setdefault("cpu",{})[e] = median(r["cpu_us"] for r in rs)/1000
                q.setdefault("rss",{})[e] = median(r["maxrss_kib"] for r in rs)
            by_suite.setdefault(suite,set()).add(k)
        totals = {}
        for suite,keys in by_suite.items():
            rows = [queries[k] for k in sorted(keys)]
            out = {}
            for e in engines:
                win = sum(all(x["wall"][e] < x["wall"][other] for other in engines if other!=e) for x in rows)
                out[e] = dict(wall=round(sum(x["wall"][e] for x in rows),6),wins=win)
                if "cpu" in rows[0]:
                    out[e].update(cpu=round(sum(x["cpu"][e] for x in rows),6),
                                  rss=max(x["rss"][e] for x in rows))
            totals[suite] = out
        lanes[stem] = dict(cpus=cpus, rounds=n, engines=engines, totals=totals, queries=queries)
    return dict(id=stamp, start=start, end=end, checked=seen, policy=inv["policy"], images=inv["images"],
                **({"host":bundle["host"]} if "host" in bundle else {}),
                scriptBytes=sum(v["bytes"] for v in inv["support"].values()), probe=inv["cases"]["startup"]["bytes"],
                files=len(inv["files"]), bytes=sum(x["bytes"] for x in inv["files"].values()),
                startup=cold, starts=LANES["start72"][2], lanes=lanes)


def table(columns, rows):
    return "\n".join(["| " + " | ".join(columns) + " |", "|" + "---|" + "---:|"*(len(columns)-1),
                     *["| "+" | ".join(r)+" |" for r in rows]])


def matrix(head, engines, values):
    return table([head,*[NAMES[e] for e in engines]],
                 [[k,*[f(e) for e in engines]] for k,f in values])


def result_text(history):
    x = history[-1]
    s = x["startup"]
    sizes = x["images"]
    lanes = x["lanes"]
    order = list(EN) + (["launcher"] if "launcher" in s["cold"] else [])
    lines = ["# Single-node measurements",
             f'Latest run **{x["id"]}** · {x["checked"]:,} scored answers checked. '
             f'{x["files"]} distinct local input files, {x["bytes"]/2**30:.2f} GiB in total. '
             "One Apple Silicon Mac running an eight-vCPU ARM64 Linux guest with a 5 GiB cgroup. "
             "Input size counts each file once, including all columns. Each query can read a fraction of it.",
             "[Method and rerun instructions](../../single_node/README.md) · "
             "[Raw recordings](recordings/) · [Machine-readable history](history.json)",
             "## Size",
             f'Default ZeroDuck SQL image, DuckDB {x["policy"]["versions"]["duck"]} and '
             f'{x["policy"]["versions"]["ice"]}. The two release CLIs have much broader feature sets. '
             f'The three local launch scripts add {x["scriptBytes"]:,} bytes plus system utilities. '
             "The figures exclude shared libraries, downloaded tooling and the separate indexed path.",
             matrix("Bytes",EN,[(label,lambda e,k=k:f"{sizes[e][k]:,}") for label,k in (
                 ("As run","bytes"),("Stripped copy","stripped"),("gzip -9","gzip"),
                 ("ELF load segments","load"),("Executable segments","executable"))]),
             "The executable segments can contain headers, data and padding. Their sizes do not count executed instructions.",
             "## Startup and first answer",
             f'{x["starts"]} launches per engine and cache condition on one CPU. Each cell gives median / p95 in ms. '
             f'The same filtered aggregate reads a {x["probe"]}-byte five-row Parquet file. '
             "Start ends at the first observed open of that file. Finish ends at process exit. "
             "Cold covers private executable, launcher scripts where applicable and data in the guest page cache. "
             "The OS, VM, shared libraries and host storage caches may already be warm.",
             matrix("Milestone", order, [(label,lambda e,b=b,k=k:" / ".join(f"{v:.3f}" for v in s[b][e][k]))
                    for label,b,k in (("Cold start","cold","open"),("Cold finish","cold","wall"),
                                      ("Cached start","fresh","open"),("Cached finish","fresh","wall"))]),
             "## Local SQL",
             "Each suite adds its per-query medians in seconds. Every result passed before it counted. "
             "Session times include submission and receiving the answer after one run of that query. "
             "ZeroDuck’s REPL starts a native process per statement. DuckDB stays open with CSV, "
             "Iceblood stays open with Arrow IPC. Conversion for verification happens outside the timer. "
             "The two new-process runs use CSV." +
             (" The shell control repeats the workload with absolute paths." if "entry8" in lanes else ""),
             matrix("Sum of medians (s)",EN,
                    [(f"{LABELS[suite]} · {ROUTES['all8' if stem=='extra8' else stem]}",
                      lambda e,a=a:f'{a[e]["wall"]/1000:.3f}')
                     for stem in ("open8","all8","all1","extra8") for suite,a in lanes[stem]["totals"].items()
                     if suite!="probe"]),
             *([matrix("New process · 8 CPUs (s)",order,
                    [(LABELS[k],lambda e,a=a:f'{a[e]["wall"]/1000:.3f}')
                     for k,a in lanes["entry8"]["totals"].items()])] if "entry8" in lanes else []),
             "### CPU and memory",
             "New native processes, eight CPUs. CPU time sums the per-query median user and system time "
             "including waited-for children. RSS takes the largest per-query median of Linux wait4 maximum RSS. "
             "This is a per-process high-water mark. Workers can use separate address spaces, so this is "
             "insufficient for sizing a container or estimating total working memory.",
             matrix("Metric",EN,[(f"{LABELS[k]} · {unit}",lambda e,a=a,j=j,d=d:f'{a[e][j]/d:.2f}')
                           for k,a in lanes["all8"]["totals"].items()
                           for j,d,unit in (("cpu",1000,"CPU-s"),("rss",1024,"MiB RSS"))]),
             "## History",
             "Each group is a full matched run. The earlier two-engine studies used different startup "
             "and session rules and remain separate. Cold start uses the native image. Scans and joins "
             "use open sessions on eight CPUs.",
             table(["UTC run","Engine","Bytes","Cold start (ms)","18 scans (s)","18 joins (s)"],
                   [[r["id"],NAMES[e],f'{r["images"][e]["bytes"]:,}',f'{r["startup"]["cold"][e]["open"][0]:.3f}',
                     *[f'{r["lanes"]["open8"]["totals"][suite][e]["wall"]/1000:.3f}' for suite in ("single","join")]]
                    for r in reversed(history) for e in EN]),
             "## Per-query times",
             "Each entry is the median wall time in ms. Input counts include the dimension for joins. "
             "The tiny probe is excluded from the suites."]
    for lane,title in ROUTES.items():
        if lane not in lanes:
            continue
        r = lanes[lane]
        labels = r["engines"]
        lines += [f'### {title} · {r["rounds"]} rounds',
                  table(["Query","Files",*[NAMES[e] for e in labels]],
                        [[k,str(v["files"]),*[f'{v["wall"][e]:.3f}' for e in labels]] for k,v in r["queries"].items()])]
    return "\n\n".join(lines)+"\n"


def replay():
    records = sorted(RAW.glob("*.json.gz"))
    require(records, "no benchmark recordings")
    history = []
    for p in records:
        content = p.read_bytes()
        bundle = json.loads(gzip.decompress(content))
        legacy = digest(content)==PRE_CLOUD
        if legacy:
            check_inventory(bundle["inventory"], True)
        row = summary(bundle, latest=p==records[-1] and not legacy)
        require(row["id"]+".json.gz" == p.name, "timestamp mismatch")
        row.update(receipt=digest(content))
        history.append(row)
    return history


def outputs(history):
    return {HISTORY:json.dumps(history,indent=2,ensure_ascii=False)+"\n",
            OUTPUT/"README.md":result_text(history)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--record", type=Path, metavar="DIR")
    action.add_argument("--refresh", action="store_true")
    action.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.record:
        data = pack(args.record)
        row = summary(data,latest=True)
        RAW.mkdir(parents=True,exist_ok=True)
        target = RAW/(row["id"]+".json.gz")
        content = json.dumps(data,separators=(",",":")).encode()
        with target.open("xb") as out:
            out.write(gzip.compress(content,mtime=0))
    history = replay()
    for p,text in outputs(history).items():
        if args.check:
            require(p.read_text()==text, f"out of date {p.name}")
        else:
            p.write_text(text)
    print(f'{len(history)} complete run(s). Latest {history[-1]["id"]}, {history[-1]["checked"]} verified timings.')


if __name__ == "__main__":
    main()
