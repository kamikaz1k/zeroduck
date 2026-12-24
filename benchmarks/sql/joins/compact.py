"""Audit compact SQL reader sizes, correctness evidence and warm comparisons."""
from argparse import ArgumentParser
from ast import literal_eval
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"benchmarks"))
sys.path.append(str(ROOT/"tests/sql"))
from sql import report as base
from sql.joins import promotion, study
from sql.joins.profile import report as profile
from kernel_offsets import COMPACT, KERNEL, positions

OUT = ROOT/"benchmarks/results/sql-compact"
CHECKS = OUT/"checks"
PILOT = "f0be9098a105d4b6bef87c61b0bd01647e33b4393b3e6fdf53f290229b7939e2"
JOBS = (("archive","compact-control",6), ("other","compact-control",6))


def read(path):
    return json.loads(path.read_text())


def images():
    # This audit is usable without Capstone, the VM or a local ZeroLang
    # checkout. The separate build gate inspects the actual packed ELF.
    buffered = promotion.source("--buffered")
    assert sha256(buffered).hexdigest() == base.BUFFERED
    # Also verify the seven frontend proof slices that remain in place.
    assert study.local_proofs(promoted=promotion.OUT)["unchanged"] == 7
    result = {}
    for name, digest in (("decoder",base.DECODER), ("shared",base.SHARED)):
        raw = promotion.source("--"+name)
        assert COMPACT[len(raw)] == (name,digest) and sha256(raw).hexdigest() == digest
        assert raw[:96] == buffered[:96] and raw[112:57008] == buffered[112:57008]
        assert len(raw) == KERNEL + len(positions(name))*4
        for start in (96,104):
            assert int.from_bytes(raw[start:start+8],"little") == len(raw)
        result[name] = raw
    assert promotion.source() == result["shared"]
    return result


def validation(name, raw):
    digest = sha256(raw).hexdigest()
    def record(tag):
        r = read(CHECKS/f"{name}-{tag}.json")
        assert r["reader_sha256"] == digest and r["duckdb"] == "2.0.1"
        assert not r.get("failures") and r["pyarrow"] == "26.0.1"
        return r

    valid = rejected = closed = 0
    for seed in promotion.SEEDS:
        r = record(f"sql-{seed}")
        assert (r["seed"],r["shards"],r["valid_queries"],r["expected_rejections"]) == (seed,27,236,52)
        valid += r["valid_queries"]
        rejected += r["expected_rejections"]
    for seed in (93811,271828,514422):
        r = record(f"join-{seed}")
        assert (r["seed"],r["duckdb_queries"],r["joins"],r["closed_form"],r["expected_rejections"]) == (seed,401,400,2,87)
        valid += r["duckdb_queries"]
        rejected += r["expected_rejections"]
        closed += r["closed_form"]
    ref = read(CHECKS/"joins-codec.json")
    assert ref["reader_sha256"] == base.BUFFERED and (ref["valid"],ref["rejected"]) == (12,72)
    assert record("codec") == dict(ref,reader_sha256=digest)
    trace = (CHECKS/f"{name}-trace.log").read_text().splitlines()
    assert trace[0] == "Checking "+name and len(trace) == 5
    assert all(fragment in line for line,fragment in zip(trace[1:],
               ["65,535 shards","1643 builds","11472 pages","Fifteen SQL-to-worker"],strict=True))
    assert (CHECKS/f"{name}-profile.log").read_text().splitlines() == (
        profile.OUT/"emulation.log").read_text().splitlines()[:4]
    layout = (CHECKS/"layout.log").read_text()
    controls = 7 if name == "shared" else 5
    assert f"{name} rejected {controls} structural negative controls" in layout
    prefix, suffix = f"{name} ELF {len(raw)} bytes, ", ", SHA-256 "+digest
    counts = [literal_eval(line[len(prefix):-len(suffix)]) for line in layout.splitlines()
              if line.startswith(prefix) and line.endswith(suffix)]
    assert len(counts)==2 and counts[0]==counts[1]
    layout = counts[0]
    assert layout["checked_pairs"] == 3892 and layout["join_words"]*4 == len(raw)-KERNEL
    assert 4*sum(layout[k] for k in ("reused","forwarding","constants","unreachable")) == 82576-len(raw)
    plans = (CHECKS/f"{name}-plans.log").read_text()
    assert "800 terms" in plans and "Compound signed DISTINCT" in plans
    assert plans.count("0.parquet defined / logical / masks") == 2 and "549440" in plans
    assert plans == (CHECKS/"shared-plans.log").read_text()
    previous = read(promotion.OUT/"capabilities.json")
    assert previous["release"] == base.BUFFERED and len(previous["checks"]) == 40
    assert read(CHECKS/f"{name}-capabilities.json") == dict(previous,release=digest)

    # The compact readers physically move proved fragments. Verify original
    # claims, obligations, receipts, code bytes AND new offsets for each.
    offset = positions(name)
    saved = read(CHECKS/f"{name}-proof.json")
    earlier = read(promotion.OUT/"proofs.json")
    assert saved["sha256"] == digest and saved["zerolang"] == earlier["zerolang"] == "0.17.0"
    assert saved["elf"] == earlier["elf"] and saved["elf"]["code"] == "elf-inline-data"
    assert saved["refuted_specifications"] == earlier["refuted_specifications"]
    assert len(saved["proofs"]) == 24
    for claim, old in zip(saved["proofs"],earlier["proofs"],strict=True):
        a,b = old["pc"]
        start = old["file_offset"]
        if old["part"] != "plan":
            assert old["part"] == "kernel"
            start = KERNEL+4*offset[a]
            assert all(offset[i]==offset[a]+i-a for i in range(a,b))
        assert claim == dict(old,file_offset=start)
        assert claim["code_sha256"] == "sha256:"+sha256(raw[start:start+(b-a)*4]).hexdigest()
    extra = read(CHECKS/f"{name}-buffer.json")["proofs"]
    baseline = [p for p in read(profile.OUT/"proofs.json")["proofs"] if p["sha256"] == base.BUFFERED]
    assert len(extra) == 3
    for claim, old in zip(extra,baseline,strict=True):
        assert claim == dict(old,reader=name,sha256=digest)
        start = claim["file_offset"]
        assert claim["code_sha256"] == "sha256:"+sha256(raw[start:start+claim["bytes"]]).hexdigest()
    proofs = saved["proofs"]+extra
    assert all(p["verdict"]=="PROVED" and p["conditions"]==p["second_solver_agreed"]>0
               and not p["second_solver_ineligible"] for p in proofs)
    return dict(image=digest,bytes=len(raw),saved=82576-len(raw),valid=valid,rejected=rejected,
                closed_form=closed,codec_matches=ref["valid"],codec_rejected=ref["rejected"],
                claims=len(proofs),conditions=sum(p["conditions"] for p in proofs),
                emulated=sum(p["emulation"]["executions"] for p in saved["proofs"]),
                negative_controls=controls,layout=layout,capabilities=40,elf=saved["elf"]["code"])


def joins(folder, rounds, image=base.SHARED, *, compare=base.BUFFERED, decoder=None, suite="cases"):
    path = OUT/folder
    assert (path/"inputs.log").read_bytes() == (base.OUT/"inputs.log").read_bytes()
    assert (path/"fixtures.sha256").read_bytes() == (study.OUT/"timings/fixtures.sha256").read_bytes()
    host, pairs = [], []
    for direction in study.DIRECTIONS:
        group, pressure, statements = study.join_data(path,direction,rounds,suite=suite,
                                                      image=image,compare=compare,decoder=decoder)
        pairs.extend(group)
        host.append(pressure)
    labels = study.LABELS if suite == "cases" else {k:k.replace("-"," ") for k in statements}
    return pairs,host,labels


def compare(pairs, labels, field="sql", reference="base"):
    def totals(rows):
        return base.summarize(rows,field=field,reference=reference,labels=labels)[0]
    data, queries = base.summarize(pairs,field=field,reference=reference,labels=labels)
    data["by_direction"] = {d:totals([p for p in pairs if p.direction == d])["summed"]
                             for d in study.DIRECTIONS}
    data["queries"] = queries
    return data


def balanced():
    pairs, host, labels = joins("balanced",12,decoder=base.DECODER)
    result = dict(host=host)
    for field in ("base","decoder","sql"):
        result[field] = dict(duck=compare(pairs,labels,field,"duck"))
        if field != "base":
            result[field]["control"] = compare(pairs,labels,field)
    return result


def screening():
    data = {}
    for path,image in (("identical",base.BUFFERED),("first",PILOT),("only-decoder",base.DECODER)):
        pairs,host,labels = joins(path,6,image)
        data[path] = dict(image=image,host=host,duck=compare(pairs,labels,reference="duck"),
                          control=compare(pairs,labels))
    for suite in ("sql","join"):
        p=read(CHECKS/f"first-{suite}.json")
        assert p["reader_sha256"] == PILOT and not p["failures"]
    # No scoring of the run interrupted by an edit to the mounted script.
    log = (OUT/"interrupted/joins-reverse.log").read_text().splitlines()
    assert log[1].split()[0] == base.SHARED and "unexpected EOF" in log[-1]
    timeout = read(CHECKS/"shared-timeout.json")
    assert timeout["verdict"] == "UNKNOWN" and timeout["vcs"][0]["status"] == "timeout"
    retry = read(CHECKS/"shared-refutation.json")
    assert retry["verdict"] == "REFUTED" and retry["counterexample"]["unweakened"]
    for key in ("code_sha256","spec_sha256","hints_sha256","vc_set_sha256"):
        assert retry[key] == timeout[key]
    proofs = read(CHECKS/"shared-proof.json")
    carry, = [p for p in proofs["proofs"] if p["name"] == "carry"]
    assert carry["code_sha256"] == retry["code_sha256"] and carry["spec_sha256"] != retry["spec_sha256"]
    false, = [p for p in proofs["refuted_specifications"] if p["name"] == "carry"]
    assert false["code_sha256"] == retry["code_sha256"] and false["verdict"] == retry["verdict"]
    return data


def crossover(folder, rounds, suite="cases", *, swap=False):
    image, old, field, reference = base.SHARED, base.BUFFERED, "sql", "base"
    if swap:
        assert suite == "cases"
        image, old, field, reference = old, image, reference, field
    pairs, host, labels = joins(folder,rounds,image,compare=old,suite=suite)
    result = dict(host=host,control=compare(pairs,labels,field,reference),
                  duck=compare(pairs,labels,field,"duck"))
    if suite == "holdout":
        for shape in ("dense","gap"):
            rows = [p for p in pairs if p.case.endswith("-"+shape)]
            assert len(rows) == 6*rounds*2
            result[shape] = base.summarize(rows,reference="base",labels=labels)[0]
    return result


def worker_paths():
    record = read(CHECKS/"paths.json")
    assert record["images"] == {"buffered":base.BUFFERED,"decoder":base.DECODER,"shared":base.SHARED}
    rows = record["cases"]
    assert set(rows) == {"uniform","cutoff","compound","filtered","gap","weights","endpoints",
                         "grouped","group-cutoff","group-gaps","group-duplicates",
                         "push","keep","between","both"}
    for row in rows.values():
        assert len(bytes.fromhex(row["path_sha256"]))==32 and row["syscalls"]>0
        for key in ("shared","decoder"):
            assert 0<row["operations"]<=row[key]<=row["buffered"]
    return {key:sum(row[key] for row in rows.values()) for key in (*record["images"],"operations")}


def snapshot():
    checks = {name:validation(name,raw) for name,raw in images().items()}
    for log in ("cli.log","join-cli.log"):
        old = (promotion.OUT/log).read_text()
        assert old.count(base.BUFFERED) == 1
        assert (CHECKS/("shared-"+log)).read_text() == old.replace(base.BUFFERED,base.SHARED)
    demo = (CHECKS/"demo.log").read_text()
    assert "rebuilt all four readers" in demo and "three pinned blobs offline" in demo
    assert "matched DuckDB 2.0.1" in demo and "16 rejections passed" in demo
    checks["shared"]["cli"] = 132
    controls = promotion.controls(OUT/"pairs", study.CONTROLS[1:], image=base.SHARED, repeat=OUT/"pairs-repeat")
    single = promotion.controls(OUT/"single", JOBS, image=base.SHARED)
    direct = study.timed_joins(OUT/"direct",12,image=base.SHARED)
    return dict(image=base.SHARED,previous=base.BUFFERED,duck=base.DUCK,checks=checks,worker_paths=worker_paths(),
                screening=screening(),balanced=balanced(),repeat=crossover("repeat",12),
                swapped=crossover("swapped",12,swap=True),
                holdout_busy=crossover("holdout-busy",6,"holdout"),
                holdout=crossover("holdout",6,"holdout"),single=single,controls=controls,joins=direct)


def panels(data):
    return (("18 primary SQL queries","results/sql/archive.tsv",data["controls"]["archive-pairs"]),
            ("14 additional queries","sql/other.tsv",data["controls"]["other-pairs"]),
            ("18 aggregate joins","sql/joins/cases.tsv",data["joins"]["summary"]))


def headlines(data):
    """Use the exact same rounded numbers in the README and the evidence check."""
    return "\n".join(
        f"| [{title}](benchmarks/{path}) | {row['z']/1000:.3f} s | {row['d']/1000:.3f} s | "
        f"**{row['summed']:.2f}×** | {row['geometric']:.2f}× | {row['double']}/{row['count']} |"
        for title,path,row in panels(data))


def matched_table():
    """Keep run-level shifts visible alongside the matched per-call differences."""
    groups = [joins("balanced",12,decoder=base.DECODER)[0], joins("repeat",12)[0],
              joins("swapped",12,base.BUFFERED,compare=base.SHARED)[0]]
    control = joins("identical",6,base.BUFFERED)[0]
    def signed(x, spec):
        return format(x,spec).replace("-","−")
    def pct(rows):
        return signed(median(a/b for a,b in rows)-1,"+.1%")
    lines = ["| Join | Four engines | Repeat | Swapped | Shared wins | Paired ms | Paired % | Identical % |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name,label in study.LABELS.items():
        shifts, pooled = [], []
        for i, group in enumerate(groups):
            rows = [(p.base,p.sql) if i==2 else (p.sql,p.base) for p in group if p.case==name]
            assert len(rows) == 24
            pooled.extend(rows)
            shift = median(a for a,b in rows)-median(b for a,b in rows)
            shifts.append(signed(shift/1000,"+.2f"))
        same = [(p.sql,p.base) for p in control if p.case==name]
        assert len(same) == 12
        wins = sum(a<b for a,b in pooled)
        delta = signed(median(a-b for a,b in pooled)/1000,"+.2f")
        lines.append(" | ".join(["| "+label,*shifts,f"{wins}/{len(pooled)}",delta,pct(pooled),pct(same)+" |"]))
    return "\n".join(lines)


def main():
    if not __debug__:
        raise SystemExit("Run without -O to check the evidence")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="Regenerate the checked summary")
    args = parser.parse_args()
    data = snapshot()
    path = OUT/"summary.json"
    if args.write:
        path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n")
    assert data == read(path)
    print(headlines(data))
    for name, row in data["checks"].items():
        print(name, row["bytes"], "bytes,", row["valid"], "randomized matches,",
              row["claims"], "local claims,", row["elf"])
    for label,row in [*data["controls"].items(),("joins",data["joins"]["summary"])]:
        metric = "median" if "passes" in row else "summed"
        print(label, metric, round(row[metric],4), "x DuckDB")
    for label, result in [("identical",data["screening"]["identical"]),
                          ("four-way",data["balanced"]["sql"]),("repeat",data["repeat"]),
                          ("swapped",data["swapped"]),
                          ("holdout",data["holdout"])]:
        print(label, round(result["control"]["summed"],4), "x buffered")
    for label,row in data["single"].items():
        print(label, round(row["old_over_new"]["summed"],4), "x buffered")


if __name__ == "__main__":
    main()
