"""Audit the buffered reader, its frozen baseline and the independent controls."""
from argparse import ArgumentParser
from collections import defaultdict
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from statistics import geometric_mean, median
import json
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/"benchmarks"))
from sql import report as base
from sql.joins import study
from sql.joins.profile import report as profile

OUT = ROOT/"benchmarks/results/sql-promotion"
GUARD = "9262d7d278fd5b001cf9eff546e225a15bf18637b1a32f5dc7268fd9a7a32a9f"
ORDERS = "8c5d711d84ac1c189b69d0101a494d5a324fa38e1b81ed927798f4897e232d7e"
SEEDS = (918284, 295017, 44709, 778991, 1288339)
JOBS = (("archive", "join-baseline", 6), ("other", "join-baseline", 6),
        *study.CONTROLS[1:])


def source(*flags):
    text = subprocess.check_output(["bash", ROOT/"engine/sql/join/source.sh", *flags], text=True)
    return bytes.fromhex(" ".join(line.partition(";")[0] for line in text.splitlines()))


def diff(left, right):
    assert len(left) == len(right) == 82576
    return {i for i in range(0, len(left), 4) if left[i:i+4] != right[i:i+4]}


def binaries(guard=None):
    old = source("--bounded")
    new = source("--buffered")
    assert sha256(old).hexdigest() == base.BOUNDED
    assert sha256(new).hexdigest() == base.BUFFERED
    assert study.sha(ROOT/"examples/orders.parquet") == ORDERS
    sites = {57008+4*i for i in (778, *range(877, 892), 927, 957, *range(1018, 1023))}
    sites.add(61104+4*1251)
    assert len(sites) == 24 and diff(old, new) == sites
    if guard:
        for name, want in (("bounded", old), ("buffered", new)):
            assert (ROOT/".build/runtime-bin"/("sql-"+name)).read_bytes() == want
        raw = guard.read_bytes()
        assert study.sha(guard) == GUARD
        assert diff(new, raw) == diff(old, raw) == sites
        # s60 returns exit status 2. Every changed word must be a direct
        # backwards AArch64 B to s60. No other instruction may differ.
        target = 48816+4*60
        assert raw[target:target+12] == bytes.fromhex("400080d2 a80b80d2 010000d4")
        for offset in sites:
            word = int.from_bytes(raw[offset:offset+4], "little")
            assert word >> 26 == 5 and offset+4*(word-0x18000000) == target
    return len(sites)


def isolation(folder):
    """Audit the two-image, two-label trial, including unscored calls."""
    names = ("new-sql", "old-base", "old-sql", "new-base")
    order = ("3210", "0123", "1302", "2031", "3210")  # warm-up, then four rounds
    expected, panels = {}, {}
    for panel, manifest in (("archive", base.manifest), ("other", base.other_manifest)):
        answers, hashes = manifest()
        panels[panel] = list(answers)
        for key, digest in answers.items():
            expected[key] = f"checked {key} {hashes[key][panel]} {digest}"
    assert len(expected) == 32
    results, hosts = defaultdict(list), []
    for direction in study.DIRECTIONS:
        stem = folder/direction
        lines = stem.with_suffix(".log").read_text().splitlines()
        cases = list(expected)
        if direction == "reverse":
            cases.reverse()
        assert lines == [
            f"isolation {direction} 4", GUARD+"  guard",
            base.BUFFERED+"  a/sql", base.BOUNDED+"  a/base",
            base.BOUNDED+"  b/sql", base.BUFFERED+"  b/base",
            "join control accepted twice, diagnostic rejected", "CLOCK_MONOTONIC "+base.TIMER,
            *(expected[key] for key in cases), "complete 32"], direction
        hosts.append(base.pressure(stem))
        it = iter(base.contents(stem.with_suffix(".csv")))
        for key in cases:
            for trial, schedule in enumerate(order):
                for position, index in enumerate(schedule):
                    label = names[int(index)]
                    row = next(it)
                    us = int(row.pop("us"))
                    assert us > 0 and row == dict(case=key, round=str(trial),
                                                  position=str(position), engine=label)
                    if trial:
                        results[key, direction, label].append(us)
        assert next(it, None) is None

    def compare(keys, left=("new-sql", "new-base"), right=("old-sql", "old-base"),
                directions=study.DIRECTIONS):
        def times(key, labels):
            values = [t for d in directions for label in labels for t in results[key,d,label]]
            assert len(values) == len(directions)*len(labels)*4
            return median(values)/1000
        x = [times(k, left) for k in keys]
        y = [times(k, right) for k in keys]
        return dict(left=sum(x), right=sum(y), ratio=sum(y)/sum(x),
                    geometric=geometric_mean(b/a for a,b in zip(x,y)))

    report = dict(timed=sum(map(len, results.values())), guard_runs=64, host=hosts)
    assert report["timed"] == 1024
    for panel, keys in panels.items():
        report[panel] = dict(
            pooled=compare(keys), forward=compare(keys, directions=("forward",)),
            reverse=compare(keys, directions=("reverse",)),
            sql=compare(keys, ("new-sql",), ("old-sql",)),
            base=compare(keys, ("new-base",), ("old-base",)),
            same_new=compare(keys, ("new-sql",), ("new-base",)),
            same_old=compare(keys, ("old-sql",), ("old-base",)))
    return report


def validation():
    cases = rejected = 0
    for seed in SEEDS:
        record = json.loads((OUT/f"single-{seed}.json").read_text())
        assert record["reader_sha256"] == base.BUFFERED and record["seed"] == seed
        assert record["duckdb"] == "2.0.1" and not record["failures"] and record["shards"] == 27
        assert (record["valid_queries"], record["expected_rejections"]) == (236, 52)
        cases += record["valid_queries"]
        rejected += record["expected_rejections"]
    for seed in (93811, 271828):
        record = json.loads((profile.OUT/f"buffered-policy-{seed}.json").read_text())
        assert record["reader_sha256"] == base.BUFFERED and record["seed"] == seed
        assert record["duckdb"] == "2.0.1" and not record["failures"]
        assert (record["joins"], record["closed_form"], record["expected_rejections"]) == (400, 2, 87)
    assert (OUT/"emulation.log").read_bytes() == (profile.OUT/"emulation.log").read_bytes()
    study.validation()
    study.check_join_cli()
    for log in ("cli.log", "join-cli.log"):
        previous = (study.OUT/log).read_text()
        assert previous.count(base.BOUNDED) == 1
        assert (OUT/log).read_text() == previous.replace(base.BOUNDED, base.BUFFERED)
    previous = json.loads((study.OUT/"capabilities.json").read_text())
    assert previous["release"] == base.BOUNDED and len(previous["checks"]) == 40
    assert json.loads((OUT/"capabilities.json").read_text()) == dict(previous, release=base.BUFFERED)
    proof = study.local_proofs(promoted=OUT)
    records = json.loads((profile.OUT/"proofs.json").read_text())["proofs"]
    extra = [p for p in records if p["sha256"] == base.BUFFERED]
    assert [p["name"] for p in extra] == ["schedule", "append", "literal_step"]
    assert all(p["verdict"]=="PROVED" and p["conditions"]==p["second_solver_agreed"]>0
               and not p["second_solver_ineligible"] for p in extra)
    return dict(seeds=len(SEEDS), matched=cases, rejected=rejected, cli=132, capabilities=40, proof=proof,
                extra_claims=len(extra), extra_conditions=sum(p["conditions"] for p in extra))


def controls(folder, jobs=JOBS, image=base.BUFFERED, *, repeat=None):
    """Optionally pool two complete direct campaigns before taking medians."""
    again = {} if repeat is None else {key:(stats,rows)
        for key,stats,rows in study.control_results(repeat,jobs,image)}
    results = {}
    for label, data, pairs in study.control_results(folder, jobs, image):
        if repeat is not None:
            assert label.endswith(("-lists","-pairs"))
            second, more = again.pop(label)
            # A full-list pass is keyed by (run, round). Give repetitions
            # distinct names so calls from two passes cannot be combined.
            pairs = [replace(p,run=f"{n}-{p.direction}")
                     for n,group in enumerate((pairs,more),1) for p in group]
            labels = base.EXPANDED if label.startswith("archive-") else base.ALTERNATE
            pooled = base.pass_totals(pairs,labels=labels) if label.endswith("-lists") else base.stats(pairs)
            pooled["host"] = data["host"]+second["host"]
            pooled["campaigns"] = [data,second]
            data = pooled
        results[label] = data
        if label.endswith("-lists"):
            continue
        parts = defaultdict(list)
        for p in pairs:
            parts[p.direction if repeat is None else p.run].append(p)
        data["runs"] = {key:base.stats(part) for key,part in parts.items()}
        if repeat is not None:
            # Keep each direction's medians separate for a sensitivity
            # check. Pooling noisy runs can leave the range of both.
            def separate(runs):
                return sum(row["d"] for row in runs)/sum(row["z"] for row in runs)
            data["separate"] = separate(data["runs"].values())
            for n,trial in enumerate(data["campaigns"],1):
                trial["separate"] = separate([data["runs"][f"{n}-{d}"] for d in study.DIRECTIONS])
        if label.endswith(("-join-baseline","-compact-control")):
            data["duck_over_old"] = base.stats(pairs, field="base")
            data["baseline_directions"] = {key:base.stats(part, reference="base")["summed"]
                                           for key,part in parts.items()}
            continue
        data["queries"] = base.summarize(pairs)[1]
        runs = [base.summarize(part)[1] for part in parts.values()]
        data["series"] = {case:[r[case]["r"] for r in runs] for case in data["queries"]}
        data["cuts"] = {engine+" first":base.stats([p for p in pairs if p.order.startswith(engine)])
                        for engine in ("sql","duck")}
        if label == "archive-pairs":
            data["cuts"]["without Q21"] = base.stats([p for p in pairs if p.case != "google100"])
            for line in (base.OUT/"archive.tsv").read_text().splitlines():
                name, q, files = line.split("\t")
                data["queries"][name].update(statement=re.sub(r"\[.*?\]", "[…]", q), files=len(files.split()))
        else:
            for line in base.OTHER.read_text().splitlines():
                name, _, q = line.split("\t")
                data["queries"][name].update(statement=q.replace(" FROM t", " FROM read_parquet([…])"), files=8)
    assert not again
    return results


def snapshot():
    # Reuse the independently timed join panel only after checking exact
    # executable, input, statement and answer identities in each direction.
    changed = binaries()
    joins = study.timed_joins(profile.OUT/"repeat", image=base.BUFFERED)
    matched = profile.campaign("policy")
    assert matched["image"] == base.BUFFERED and matched["previous"] == base.BOUNDED
    info = dict(image=base.BUFFERED, baseline=base.BOUNDED, duck=base.DUCK,
                changed=changed, checks=validation(), isolation=isolation(OUT/"isolation"),
                controls=controls(OUT/"controls"), joins=joins,
                matched=matched["relative"])
    return info


def audit(write=False):
    data = snapshot()
    path = OUT/"summary.json"
    if write:
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n")
    assert data == json.loads(path.read_text())
    for key, stats in data["controls"].items():
        if "passes" in stats:
            print(key, round(stats["median"], 4), "x DuckDB, median of", stats["passes"], "passes")
        else:
            print(key, round(stats["summed"], 4), "x DuckDB, summed medians across", stats["pairs"], "pairs")
    print("Join repeat", round(data["joins"]["summary"]["summed"], 4),
          "x DuckDB, matched previous/default", round(data["matched"]["summed"], 4))
    print("Buffered and bounded readers are distinct, both packed to 82,576 bytes")
    return data


def main():
    if not __debug__:
        raise SystemExit("Run without -O to check the evidence")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--guard", type=Path, help="check a test-only reader before execution")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.guard:
        print(f"Verified all {binaries(args.guard)} guard branches and both reader identities")
        return
    audit(args.write)


if __name__ == "__main__":
    main()
