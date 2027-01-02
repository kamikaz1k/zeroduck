"""Audit the paired SQL strategy comparison without running the guest or trusting timings."""
import argparse
import gzip
import json
from pathlib import Path
from statistics import geometric_mean, median

import audit
from adaptive import ARCHIVE, CONTROL, PINS, TWINS, orders
from cases import cases, digest, file_hash, relation, require

ROOT = audit.ROOT
DIR = ROOT / "benchmarks/results/adaptive"
REPEAT = ["regions", "adgroups", "adcount", "MobilePhoneModel", "google100",
          "report-Q14-100", "report-Q15-100", "join-taxi-multi", "join-lineitem",
          "join-small", "join-ordered-groups"]
LOCAL = ["locality-64-1", "locality-8192-1", "locality-65536-1",
         "locality-256-1", "locality-257-1", "locality-4096-2147483648"]
NOISE = ["adgroups", "google100", "report-Q14-100", "join-supplier10"]
CONFIRM = ["join-random-groups", "join-miss", "join-miss-groups"]
NARROW = ("dense-", "span131072-", "negative-", "positive-")
REFUSED = {"merge/17", "worker/10", "restart/all", "build-next/groups",
           "output-next/groups-3", "records-next/groups"}
POLICY = dict(os="Linux", arch="aarch64", kernel="6.18.15", page=4096,
              cpu_max=["800000", "100000"], memory=5 << 30,
              stamp=dict(zero=audit.ADAPTIVE, **audit.IMAGES),
              versions=dict(duck="v2.0.1 (Cyanoptera) 8d78114e90", ice="iceblood 0.5.0 (02296404)"))
PROTOTYPE = "f14fd88488a1755deb03d2bfb7f1108b25ee44dba57b271addf904af6be529f5"
EARLY_POLICY = dict(POLICY, stamp=dict(POLICY["stamp"],zero=PROTOTYPE))
EARLY = {"initial": 1, "repeat": 3, "repeat2": 3, "twins": 2}
CYCLES = {"archive": 2, "groups": 2, "joins": 2, "spacing": 2, "confirm": 8, **EARLY}
MEASURES = {"ns", "us", "rss", "outblocks", "inblocks", "rows"}


def make_oracle(folder):
    """Snapshot the selected independent Python answers and the ordered input hashes."""
    result = {}
    files = {}
    for lane in ("groups", "locality", "joins"):
        suite = json.loads((folder / (lane + ".json")).read_text())
        entries = {r["key"]: r for r in suite["cases"]}
        for key in CONTROL.get(lane, LOCAL):
            c = entries[key]
            paths = list(c["paths"])
            sql = c["sql"].replace("FROM t ", "FROM " + relation(paths) + " ")
            if "dim" in c:
                paths.append(c["dim"])
                sql = sql.replace("JOIN d ", "JOIN " + relation([c["dim"]]) + " ")
            for name in paths:
                path = folder / name
                require(file_hash(path) == suite["files"][name], "generated fixture " + name)
                files[name] = dict(sha=suite["files"][name], bytes=path.stat().st_size)
            result[key] = dict(sha=c["sha"], rows=c["rows"], sql=digest(sql.encode()),
                               inputs=paths, groups=c["groups"])
    return dict(files=files, cases=result)


def spaced():
    from controls import SPACING, cases as spacing
    for lock in (SPACING, SPACING.with_name("offsets.json")):
        doc = json.loads(lock.read_bytes())
        for c, case in zip(spacing(False,lock), doc["cases"], strict=True):
            files = doc["layouts"][case["layout"]]
            inputs = [*files["facts"], files["dimension"]]
            yield dict(check=c["key"], sha=c["sha"], sql=digest(c["sql"].encode()), rows=c["rows"],
                       files=len(inputs), bytes=sum(f["bytes"] for f in inputs))


def reference():
    """Reuse the pinned archive manifest, row counts and SQL, plus generated oracles."""
    path = audit.OUTPUT / "recordings/2027-01-01T224528Z.json.gz"
    record = json.loads(gzip.decompress(path.read_bytes()))
    inv = record["inventory"]
    audit.check_inventory(inv, False)
    rows = {r["key"]: r["rows"] for r in record["trials"]["all8"] if r["event"] == "checked"}
    rows["startup"] = 1
    manifest = [Path("/tmp", p) if p.startswith("holdout/") else Path(p.replace("fixtures/", "local/"))
                for p in audit.known_files()]
    expected = {}
    for c in cases(Path("local"), manifest):
        k = c["key"]
        source = inv["cases"][k]
        expected[k] = dict(check=k, sha=c["sha"], sql=digest(c["sql"].encode()), rows=rows[k],
                           files=len(source["inputs"]), bytes=source["bytes"])
    require(len(expected) == 37, "missing archived SQL")
    oracle = json.loads((DIR / "oracle.json").read_text())
    selected = [*CONTROL["groups"], *LOCAL, *CONTROL["joins"]]
    require(list(oracle["cases"]) == selected, "missing strategy case")
    require({p for c in oracle["cases"].values() for p in c["inputs"]} == set(oracle["files"]),
            "missing generated fixture")
    for p, f in oracle["files"].items():
        require(audit.sha(f["sha"]) and f["bytes"] > 0, "bad fixture " + p)
    for k, c in oracle["cases"].items():
        paths = c["inputs"]
        require(audit.sha(c["sha"]) and audit.sha(c["sql"]) and paths and c["rows"] > 0,
                "bad oracle " + k)
        expected[k] = dict(check=k, sha=c["sha"], sql=c["sql"], rows=c["rows"],
                           files=len(paths), bytes=sum(oracle["files"][p]["bytes"] for p in paths))
    controls = {c["check"]:c for c in spaced()}
    require(len(controls) == 22 and not controls.keys() & expected.keys(), "spacing controls")
    return expected | controls


def read(name):
    data = gzip.decompress((DIR / (name + ".jsonl.gz")).read_bytes())
    return [json.loads(line) for line in data.splitlines()]


def startup(raw):
    inv = dict(raw[0], policy=POLICY, cases={"startup": dict(suite="probe", answer=digest(b"3,100\n"))})
    require(set(inv["images"]) == set(POLICY["stamp"]), "startup binaries")
    for k, n in dict(zero=79216, ice=32242944, duck=75508568).items():
        require(inv["images"][k] == dict(bytes=n, sha=POLICY["stamp"][k]), "startup executable " + k)
    def meta(p):
        return dict(bytes=p.stat().st_size, sha=file_hash(p))
    require(inv["files"] == {"fixtures/orders.parquet": meta(ROOT / "examples/orders.parquet")}, "probe")
    # Frozen launcher receipts from cd119ea. All subsequent startup runs
    # measure the native CLIs only. Do not repin these to today's scripts.
    original = {
        "zeroduck": (12866, "37abc68f5beb7fabd5389d3c65eba09ae773c7024c3401ca7c11364a1dc6391b"),
        "table": (5859, "4089d3033193da7f4e255a044c28f93e2bb143429e9907d22effc271f827e958"),
        "engine/repl.sh": audit.TEXT_SCRIPTS["engine/repl.sh"],
    }
    require(inv["support"] == {p: dict(bytes=n, sha=sha) for p, (n, sha) in original.items()},
            "startup script")
    trials = audit.check_lane("startup", raw[1:], inv, {"startup": ("startup", 1, 24, ("probe",))})
    require(all(r["rows"] == 1 for v in trials.values() for r in v), "startup result")
    return {mode: {metric: {e: round(median(r[metric + "_ns"] for r in trials["startup", mode, e]) / 1e6, 4)
                            for e in ("zero", "duck", "ice", "launcher")}
                   for metric in ("open", "wall")} for mode in ("fresh", "cold")}


def measurement(v, expected):
    require(set(v) == MEASURES and all(type(x) is int and x >= 0 for x in v.values()) and
            min(v["ns"], v["us"], v["rss"]) > 0 and v["rows"] == expected["rows"],
            "invalid measurement " + expected["check"])


def verify(name, raw, ref):
    twins = name in ("twins", "confirm")
    lane = name if name in CONTROL or name == "spacing" else "archive"
    only = CONFIRM if name == "confirm" else NOISE if twins else REPEAT if name.startswith("repeat") else None
    start = dict(lane=lane, cycles=CYCLES[name], cpus=4, synthetic=False, only=only)
    images = ["baseline", "adaptive"]
    if twins:
        start.update(twins=True)
        images.extend(TWINS)
    if lane != "archive":
        images.append("general")
    if lane in ("joins", "spacing"):
        images.append("shared")
    pins = dict(PINS, adaptive=PROTOTYPE) if name in EARLY else PINS
    versions = {e:pins[TWINS.get(e,e)] for e in images}
    policy = EARLY_POLICY if name in EARLY else POLICY
    require(raw[0] == dict(start=start, engines=versions, environment=policy),
            "changed environment or executable " + name)
    engines = images + list(audit.IMAGES)
    if lane == "archive":
        keys = [k for k in list(ref)[:37] if not only or k in only]
    elif lane == "spacing":
        keys = [c["check"] for c in spaced()]
    else:
        keys = [*CONTROL[lane], *(LOCAL if lane == "groups" else []), *ARCHIVE[lane]]
    require(raw[-1] == dict(end=len(keys)), "incomplete " + name)
    cursor = 1
    for k in keys:
        status = {e:"refused" if e == "baseline" and k in REFUSED else "match" for e in engines}
        require(raw[cursor] == dict(ref[k], engines=status), "mismatched preflight " + k)
        cursor += 1
    result = {}
    for i, k in enumerate(keys):
        names = engines[1:] if k in REFUSED else engines
        rows = []
        for n, order in enumerate(orders(names, CYCLES[name], (12983 if twins else 9771)+i)):
            sample = raw[cursor]
            require(sample.get("key") == k and sample.get("trial") == n and list(sample["values"]) == order,
                    "missing trial or wrong order " + k)
            cursor += 1
            for entry in sample["values"].values():
                v = entry.copy()
                if twins or name not in EARLY:
                    require(v.pop("sha", None) == ref[k]["sha"], "answer drift " + k)
                measurement(v,ref[k])
            rows.append(sample["values"])
        result[k] = rows
    require(cursor + 1 == len(raw), "unexpected trials " + name)
    return result


def role_experiment(raw):
    """The five-image experiment compares the previous, prototype and final readers."""
    engines = dict(baseline=PINS["baseline"], adaptive=PROTOTYPE, candidate=PINS["adaptive"])
    names = [*engines,*audit.IMAGES]
    require(raw[0] == dict(environment=EARLY_POLICY, engines=engines) and raw[-1] == {"end":22},
            "incorrect probe builds")
    cases = []
    for i,(c,q) in enumerate(zip(spaced(),raw[1:-1],strict=True)):
        require(q["key"] == c["check"] and q["sha"] == c["sha"], "wrong probe case")
        for order,r in zip(orders(names,4,67254+i),q["trials"],strict=True):
            require(list(r)==order, "wrong probe order")
            for v in r.values():
                measurement(v,c)
        cases.append(q["trials"])
    summary = {}
    for metric,field,scale in (("wall","ns",1e6), ("cpu","us",1e3)):
        totals = {e:round(sum(median(r[e][field] for r in t) for t in cases)/scale,3) for e in names}
        ratios = [median(r["candidate"][field]/r["adaptive"][field] for r in t) for t in cases]
        summary[metric] = dict(ms=totals, paired_pct=round(100*(geometric_mean(ratios)-1),2),
                               lower=sum(ratio<1 for ratio in ratios))
    return summary


NAMES = dict(baseline="Previous", adaptive="ZeroDuck", general="General", shared="Shared lookup",
             duck="DuckDB", ice="Iceblood")


def stats(samples):
    # A raw process count includes DuckDB, Iceblood and diagnostic readers.
    d = {"rounds": len(samples)}
    for dst, field, scale in (("ms", "ns", 1e6), ("cpu_ms", "us", 1e3)):
        d[dst] = {e:round(median(r[e][field] for r in samples) / scale, 4)
                  for e in NAMES if e in samples[0]}
        if "baseline" in d[dst]:
            ratio = median(r["adaptive"][field] / r["baseline"][field] for r in samples)
            d["paired_" + dst + "_pct"] = round((ratio - 1) * 100, 2)
    return d


def total(rows):
    engines = ["baseline", "adaptive", "duck", "ice"]
    return dict(queries=len(rows),
                ms={e:round(sum(r["ms"][e] for r in rows), 3) for e in engines},
                ratio={e:round(geometric_mean(r["ms"][e] / r["ms"]["adaptive"] for r in rows), 4)
                       for e in engines})


def compare_cycles(trials):
    # Flag a possible slowdown for inspection only if it recurs across
    # both independent launch rotations on both clocks. Keep all rows.
    flagged = []
    for name, rows in trials.items():
        if name == "startup" or "baseline" not in rows[0]:
            continue
        split = len(rows)//2
        first,second = stats(rows[:split]),stats(rows[split:])
        if all(half[m] > 4 for m in ("paired_ms_pct","paired_cpu_ms_pct") for half in (first,second)):
            flagged.append(name)
    return flagged


def copies(rows):
    """Compare two copies of each image on equal footing. Keep every observation."""
    def summarize(metric, scale):
        pairs = [("baseline","baseline2"), ("adaptive","adaptive2")]
        def values(row, pair):
            return [row[x][metric] for x in pair]
        # Fold the two samples from a given binary using their geometric mean
        # within each round before comparing binaries. Equal relative effects
        # in opposite directions cancel, independent of which runs earlier.
        ratios = [geometric_mean(values(r,pairs[1])) / geometric_mean(values(r,pairs[0])) for r in rows]
        gaps = {a:round(median((max(values(r,(a,b))) / min(values(r,(a,b))) - 1) * 100
                               for r in rows), 2) for a,b in pairs}
        times = {a:round(median(r[e][metric] for r in rows for e in (a,b)) / scale, 4)
                 for a,b in pairs}
        times.update({a:round(median(r[a][metric] for r in rows) / scale, 4) for a in audit.IMAGES})
        return dict(times=times, paired_pct=round(100*(median(ratios)-1),2), identical_gap_pct=gaps)
    return dict(rounds=len(rows), wall=summarize("ns",1e6), cpu=summarize("us",1e3))


def calculate():
    ref = reference()
    all_trials = {lane:verify(lane, read(lane), ref) for lane in CYCLES}
    lanes = {name:{k: stats(rows) for k, rows in cases.items()} for name, cases in all_trials.items()
             if name not in EARLY and name != "confirm"}
    twin_checks = {k:copies(rows) for k,rows in all_trials["twins"].items()}
    confirmation = {k:copies(rows) for k,rows in all_trials["confirm"].items()}
    counts = sum(len(r) for lane in all_trials.values() for trials in lane.values() for r in trials)
    # Keep the fixed 36-query comparison independent of follow-up selection.
    arch = lanes["archive"]
    totals = {suite:total([v for k,v in arch.items() if k != "startup" and
                          (suite == "all" or k.startswith("join-") == (suite == "join"))])
              for suite in ("single", "join", "all")}
    follow = {k:stats(all_trials["repeat"][k] + all_trials["repeat2"][k]) for k in REPEAT}
    initial = {k:stats(r) for k,r in all_trials["initial"].items()}
    selected = {k for k,v in initial.items() if v["ms"]["adaptive"] > 1.04*v["ms"]["baseline"]}
    require(selected | {"adcount","adgroups"} == set(REPEAT), "initial follow-up selection changed")
    diagnostics = dict(reader=PROTOTYPE, initial=initial, follow=follow, copies=twin_checks,
                       experiment=role_experiment(read("role")))
    review = {lane:compare_cycles(all_trials[lane]) for lane in lanes}
    return dict(reader=PINS["adaptive"], policy=POLICY, processes=counts+22*40*5+192, review=review,
                confirmation=confirmation,
                startup=startup(read("startup")),totals=totals,lanes=lanes,diagnostics=diagnostics)


def dashboard(d):
    """Small, reproducible subset embedded in the live and exported plans."""
    panels = {name: row["ms"] for name, row in d["totals"].items()}
    for label,narrow,size in (("compact",True,8), ("wide",False,14)):
        group = [row for k,row in d["lanes"]["spacing"].items() if k.startswith(NARROW)==narrow]
        require(len(group)==size, "changed key spacing workload")
        panels[label] = {e:round(sum(q["ms"][e] for q in group),3) for e in NAMES}
    for lane, keys in {"groups": ("adgroups", "stride-4294967296/10", "merge/17", "worker/10"),
                       "joins": ("join-supplier10", "join-nation10", "join-taxi-groups", "build-cap/groups",
                                 "build-next/groups", "output-next/groups-3", "records-next/groups")}.items():
        for k in keys:
            panels[k] = d["lanes"][lane][k]["ms"]
    for metric, values in d["startup"]["cold"].items():
        panels[metric] = values
    return panels


def markdown(d):
    lines = [
        "# Direct SQL performance on Linux ARM64",
        "",
        "All values are median milliseconds to a complete answer unless labelled otherwise. "
        "The 36 original queries use 16 rounds each. Earlier diagnostic runs stay separate. "
        "The [method and limitations](README.md) cover the controls, preflight and CPU budgets.",
        "",
        "## Original workload",
        "",
        "| Sum of medians | Previous | ZeroDuck | DuckDB | Iceblood |",
        "|---|---:|---:|---:|---:|",
    ]
    for suite, label in (("single","18 single tables"), ("join","18 joins"), ("all","All 36")):
        row = d["totals"][suite]["ms"]
        lines.append("| " + label + " | " + " | ".join(f"{v:,.2f}" for v in row.values()) + " |")
    flags = [f"{lane} / {case}" for lane,names in d["review"].items() for case in names]
    lines.extend(["", "For each timed query that the previous reader could answer, we checked "
                  "whether both cycles of the balanced schedule showed over 4% higher paired "
                  "median elapsed and CPU time. This is a review threshold. Smaller or less "
                  "consistent changes can still matter.",
                  "", "Cases to review include " + ", ".join(flags) + "." if flags else
                  "No query crossed that threshold on both clocks in both rotations."])
    lines += ["", "## Follow-up on missed matches", "",
              "Each of 96 balanced rounds includes two byte-identical copies per ZeroDuck build "
              "and one run of each reference. Times pool both copies. Paired changes compare "
              "their geometric means within each round, then take the median across rounds. "
              "Positive means slower. The last two columns measure the median elapsed gap "
              "between copies of the same build. These trials stay separate from the original 36.",
              "", "| Query | Previous | ZeroDuck | DuckDB | Iceblood | Paired wall | Paired CPU | Previous gap | ZeroDuck gap |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key, sample in d["confirmation"].items():
        m = sample["wall"]
        cells = [key, *(f"{n:,.3f}" for n in m["times"].values()), f"{m['paired_pct']:+.2f}%",
                 f"{sample['cpu']['paired_pct']:+.2f}%", *(f"{n:.2f}%" for n in m["identical_gap_pct"].values())]
        lines.append("| " + " | ".join(cells) + " |")
    lines.extend(["", "## Cold start and first answer", "",
                  "One CPU and 24 fresh processes per cell. Startup ends at the first Parquet open. "
                  "First answer includes process exit. Linux page residency was checked before each launch.",
                  "", "| Probe | ZeroDuck | DuckDB | Iceblood | ZeroDuck shell |",
                  "|---|---:|---:|---:|---:|"])
    for temp, probe in d["startup"].items():
        for metric, times in probe.items():
            label = ("Cold" if temp == "cold" else "Resident pages") + (" startup" if metric == "open" else " first answer")
            lines.append("| " + label + " | " + " | ".join(f"{v:.3f}" for v in times.values()) + " |")
    for lane, title in (("groups", "Grouped counts"), ("joins", "Join strategies"),
                        ("spacing", "Original key spacing controls"),
                        ("archive", "Original queries and launch probe"), ("follow", "Earlier prototype diagnostics")):
        if lane == "follow":
            rows = d["diagnostics"]["follow"]
            lines += ["", "## " + title, "",
                      "The following tables compare the previous reader with the first adaptive prototype, "
                      "before moving the plan load out of the probe loop. The final build is measured above. "
                      "Two additional 24-round runs covered initial slowdowns and two controls. "
                      "The last two columns show the median within-round change in ZeroDuck elapsed "
                      "and CPU time relative to the previous reader. Positive means slower."]
        else:
            rows = d["lanes"][lane]
            lines += ["", "## " + title, ""]
            lines.append("Paired columns show the median within-round change relative to the previous reader. "
                         "Positive means slower.")
            if lane in ("groups", "joins"):
                lines.append("Refused means the prior reader returned status 2 and no rows. "
                             "Only successful cases are timed.")
        names = [e for e in NAMES if e in next(iter(rows.values()))["ms"]]
        columns = ["Query", "Rounds"] + ["Prototype" if lane=="follow" and e=="adaptive" else NAMES[e] for e in names]
        columns += ["Paired wall", "Paired CPU"]
        lines.extend(["", "| " + " | ".join(columns) + " |", "|---|" + "---:|" * (len(columns) - 1)])
        for key, vals in rows.items():
            row = [key, str(vals["rounds"])]
            row.extend(f"{vals['ms'][e]:,.3f}" if e in vals["ms"] else "refused" for e in names)
            if "baseline" in vals["ms"]:
                row += [f"{vals['paired_' + col + '_pct']:+.2f}%" for col in ("ms", "cpu_ms")]
            else:
                row += ["—", "—"]
            lines.append("| " + " | ".join(row) + " |")
    lines += ["", "## How much do identical binaries vary?", "",
              "Each of 24 rounds includes two independent copies of each ZeroDuck build plus one run "
              "of each reference. Times pool both copies. Change compares the two builds using the "
              "geometric mean within each round and reports the median change. Positive means slower. "
              "Each gap is the median excess of the slower copy over the faster byte-identical copy. "
              "It describes variability, not a confidence bound.", "",
              "| Query | Previous | Prototype | DuckDB | Iceblood | Change | Previous gap | Prototype gap |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k, sample in d["diagnostics"]["copies"].items():
        m = sample["wall"]
        cells = [k, *(f"{n:,.3f}" for n in m["times"].values()), f"{m['paired_pct']:+.2f}%",
                 *(f"{n:.2f}%" for n in m["identical_gap_pct"].values())]
        lines.append("| " + " | ".join(cells) + " |")
    lines += ["", "## Moving the plan load out of the fact loop", "",
              "Forty rounds for all 22 key-spacing cases. Sum of per-query medians in milliseconds. "
              "Change is the geometric mean of median within-round final/prototype ratios, minus one.",
              "", "| Time | Previous | Prototype | Final | DuckDB | Iceblood | Change | Final lower |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for metric,m in d["diagnostics"]["experiment"].items():
        cells = [metric.title(), *(f"{n:,.3f}" for n in m["ms"].values()),
                 f"{m['paired_pct']:+.2f}%", f"{m['lower']} / 22"]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def outputs():
    data = calculate()
    return {DIR/"summary.json":json.dumps(data, indent=2) + "\n", DIR/"timings.md":markdown(data)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="refresh summary and tables after validation")
    parser.add_argument("--oracle", type=Path, help="folder with generated groups, locality and joins fixtures")
    args = parser.parse_args()
    if args.oracle:
        canonical = json.dumps(make_oracle(args.oracle), indent=2) + "\n"
        if args.write:
            (DIR/"oracle.json").write_text(canonical)
        else:
            require((DIR/"oracle.json").read_text() == canonical, "changed generated SQL cases")
    for path, content in outputs().items():
        if args.write:
            path.write_text(content)
        else:
            require(path.read_text() == content, "stale " + path.name)
    print("Verified strategy controls, 22 key layouts and queries, 36 archived queries, "
          "two repeats, identical copies, 96-round join follow-up and 192 startup samples.")


if __name__ == "__main__":
    main()
