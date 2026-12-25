"""Reconcile full-SQL join timings, controls and the statement-level tests."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"benchmarks"))
from sql import report as base
# This study and the profiles that import it are the frozen bounded stage.
from sql.report import BOUNDED as JOINS
from sql.joins import holdout, placements

HERE = Path(__file__).resolve().parent
OUT = ROOT/"benchmarks/results/sql-joins"
PILOT = "c3bc8a7933fd436250e6bcd67aa4f275fbc7229f4b01c0d413e1b87165b7e024"
HASH = "9b88e08388274d090a4a820833ec273673d2317ac58956bc5340b92f92e20ea2"
RANGE = "851ee2571a7ea8a817bee6600331033ef38bf0408b5d238367ee0370f2827be6"
REDUCED = "c3de02e0817694775e30a4c2fbfeec966a4154c246a031c4a60ec74a38bec3b9"
ATTRIBUTE = "48d78b447d26cf94d296fe2d54472790deebef2a5d5046cc8cba05a8bfeb7de7"
DENSE = ("taxi", "lineitem", "clickbench", "supplier1", "supplier10", "small", "random", "ordered", "miss")
GROUPED = ("lineitem-groups", "nation1", "nation10", "small-groups", "random-groups", "ordered-groups", "miss-groups")
LABELS = {
    "taxi": "Taxi · unique keys",
    "taxi-multi": "Taxi · duplicate keys",
    "taxi-groups": "Taxi · duplicate keys by group",
    "lineitem": "Lineitem · filtered",
    "lineitem-groups": "Lineitem · by group",
    "clickbench": "ClickBench · 100 shards",
    "supplier1": "TPC-H · 10k suppliers",
    "nation1": "TPC-H · 10k by nation",
    "supplier10": "TPC-H · 100k suppliers",
    "nation10": "TPC-H · 100k by nation",
    "small": "256 keys · random",
    "small-groups": "256 keys · random by group",
    "random": "131,072 keys · random",
    "random-groups": "131,072 keys · random by group",
    "ordered": "131,072 keys · sorted",
    "ordered-groups": "131,072 keys · sorted by group",
    "miss": "131,072 keys · half miss",
    "miss-groups": "131,072 keys · half miss by group",
}
DIRECTIONS = ("forward", "reverse")
CONTROLS = (("archive", "join-control", 6), ("archive", "pairs", 8), ("archive", "lists", 6),
            ("other", "pairs", 8), ("other", "lists", 6))


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def join_data(folder, direction, rounds, *, suite="cases", image=JOINS, compare=False, decoder=None,
              host_stats=base.pressure):
    stem = folder/f"joins-{direction}"
    log = stem.with_suffix(".log").read_text().splitlines()
    assert log[0] == f"SQL joins {direction} {rounds}"
    assert log[1].split()[0] == image and log[1].endswith("/reader")
    assert log[2] == base.DUCK+"  ./duckdb"
    if suite != "cases":
        manifest = folder/(suite+".tsv")
        assert manifest.read_text() == {"holdout":holdout, "placements":placements}[suite].manifest()
        assert log[3].split()[0] == sha(manifest) and log[3].endswith("/"+manifest.name)
    else:
        assert log[3] == sha(HERE/"cases.tsv")+"  /scripts/sql/joins/cases.tsv"
    assert log[4].split()[0] == sha(folder/"fixtures.sha256") and log[4].endswith("/fixtures.sha256")
    if compare:
        assert log[5].split()[0] == compare and log[5].endswith("/base")
        del log[5]
    if decoder:
        assert compare and suite == "cases"
        assert log[5].split()[0] == decoder and log[5].endswith("/decoder")
        del log[5]
    assert log[5] == "v2.0.1 (Cyanoptera) 8d78114e90" and log[6] == "CLOCK_MONOTONIC "+base.TIMER
    statements = {}
    for row in (HERE/"cases.tsv").read_text().splitlines():
        case, facts, dim, sql = row.split("\t")
        assert sql.startswith("SELECT ") and sql.endswith(";") and re.search(r" JOIN d( s)? ON ", sql)
        assert case not in statements and re.fullmatch("[a-z0-9]+", facts+dim)
        statements[case] = sql
    answers = dict(line.split() for line in (HERE/"answers.txt").read_text().splitlines())
    assert list(statements) == list(answers) == list(LABELS)
    assert answers["ordered"] == answers["random"] and answers["ordered-groups"] == answers["random-groups"]
    assert answers["taxi"] != answers["taxi-multi"]
    sources = set()
    for line in (OUT/"tpch.log").read_text().splitlines():
        if line.startswith("source "):
            _, sf, values, digest = line.split()
            assert base.digest(values+"\n") == digest == answers["supplier"+sf]
            assert int(values.split(",")[0]) == {"1": 6001215, "10": 59986052}[sf]
            sources.add(sf)
    assert sources == {"1", "10"}
    if suite == "placements":
        statements = {name:sql for name, _, _, sql in placements.variants()}
        answers = {name:answers[name.split(".")[0]] for name in statements}
    if suite == "holdout":
        original = answers
        statements = {name:sql for name, _, _, sql in holdout.variants()}
        answers = dict(line.split() for line in (HERE/"holdout-answers.txt").read_text().splitlines())
        assert list(answers) == list(statements) and len(answers)==12
        assert all(answers[key+"-dense"] == original[orig] for key,orig in (
            ("random-total","random"), ("random-attribute","random-groups"),
            ("supplier-total","supplier10"), ("supplier-attribute","nation10")))
        assert all(answers[name] != answers[name.replace("-gap","-dense")]
                   for name in answers if name.endswith("-gap"))
    names = list(statements)
    if direction == "reverse":
        names.reverse()
    expected = []
    for case in names:
        assert re.fullmatch("[0-9a-f]{64}", answers[case])
        expected.extend((f"text {case} {base.digest(statements[case])}  -", f"answer {case} {answers[case]}"))
    assert log[7:] == expected + [f"verified {len(names)} statements"]
    rows = base.contents(stem.with_suffix(".csv"))
    if decoder:
        orders, engines, warm = base.DIAGNOSTIC, ("sql","duck","base","decoder"), "1023"
        base.audit_crossover(orders)
        assert rounds % len(orders) == 0
    elif compare:
        assert rounds % 6 == 0
        orders, engines, warm = ("012", "120", "201", "021", "210", "102"), ("sql","duck","base"), "102"
    else:
        orders, engines, warm = ("01", "10"), ("sql", "duck"), "10"
    pairs = base.schedule(rows, names, orders, engines, direction, rounds, "pairs", stem, initial=warm)
    return pairs, host_stats(stem), statements


def timed_joins(folder, rounds=12, image=JOINS, compare=False, affected=DENSE):
    assert (folder/"inputs.log").read_bytes() == (base.OUT/"inputs.log").read_bytes()
    assert (folder/"fixtures.sha256").read_bytes() == (OUT/"timings/fixtures.sha256").read_bytes()
    files = (folder/"fixtures.sha256").read_text().splitlines()
    assert len(files) == 60 and len({r.split()[1] for r in files}) == 60
    assert all(re.fullmatch(r"[0-9a-f]{64}  [a-z0-9\-]+\.parquet", r) for r in files)
    runs, host, pairs = [], [], []
    for direction in DIRECTIONS:
        observed, pressure, statements = join_data(folder, direction, rounds, image=image, compare=compare)
        runs.append(base.summarize(observed, labels=LABELS)[0])
        host.append(pressure)
        pairs.extend(observed)
    summary, queries = base.summarize(pairs, labels=LABELS)
    for case, row in queries.items():
        row["sql"] = statements[case]
    data = dict(image=image, summary=summary, queries=queries, runs=runs, host=host)
    for start, end, key in [(0, 6, "projected"), (6, 10, "supplier"), (10, 18, "scale"),
                            (0, 10, "without_scale")]:
        names = list(LABELS)[start:end]
        data[key] = base.summarize([p for p in pairs if p.case in names], labels=LABELS)[0]
    for first in ("sql", "duck"):
        data[first+"_first"] = base.summarize([p for p in pairs if p.order.startswith(first)], labels=LABELS)[0]
    if compare:
        data["baseline"] = compare
        data["previous_over_current"], data["speedups"] = base.summarize(pairs, reference="base", labels=LABELS)
        assert set(affected) < LABELS.keys()
        data["affected"] = list(affected)
        for eligible in (True, False):
            selected = [p for p in pairs if (p.case in affected) == eligible]
            data["eligible" if eligible else "fallback"] = dict(
                previous_over_current=base.summarize(selected, reference="base", labels=LABELS)[0],
                duck_over_current=base.summarize(selected, labels=LABELS)[0],
                duck_over_previous=base.summarize(selected, field="base", labels=LABELS)[0])
        data["affected_by_order"] = {order:base.summarize(
            [p for p in pairs if p.case in affected and p.order==order], reference="base", labels=LABELS)[0]["summed"]
            for order in sorted({p.order for p in pairs})}
    return data


def placement_study(folder, rounds=6, image=JOINS, compare=False):
    assert (folder/"inputs.log").read_bytes() == (base.OUT/"inputs.log").read_bytes()
    assert (folder/"fixtures.sha256").read_bytes() == (OUT/"timings/fixtures.sha256").read_bytes()
    pairs, host = [], []
    for direction in DIRECTIONS:
        observed, pressure, statements = join_data(folder, direction, rounds, suite="placements", image=image, compare=compare)
        host.append(pressure)
        pairs.extend(observed)
    labels = {case:LABELS[case.partition(".")[0]] for case in statements}
    data = dict(image=image, baseline=compare, host=host, variants={})
    for side in placements.SIDES:
        subset = [p for p in pairs if p.case.endswith("."+side)]
        summary, queries = base.summarize(subset, labels=labels)
        assert len(queries) == 6
        data["variants"][side] = dict(summary=summary, queries=queries)
        if compare:
            data["variants"][side]["previous"] = base.summarize(subset, field="base", labels=labels)[1]
    return data


def extra_cases(folder, rounds=6, image=JOINS, compare=HASH):
    assert (folder/"inputs.log").read_bytes() == (base.OUT/"inputs.log").read_bytes()
    assert (folder/"fixtures.sha256").read_bytes() == (OUT/"timings/fixtures.sha256").read_bytes()
    pairs, host = [], []
    for direction in DIRECTIONS:
        observed, pressure, statements = join_data(folder, direction, rounds, suite="holdout", image=image, compare=compare)
        host.append(pressure)
        pairs.extend(observed)
    labels = {name:name.replace("-"," ") for name in statements}
    data = dict(image=image, baseline=compare, host=host)
    for shape in ("dense","gap"):
        selected = [p for p in pairs if p.case.endswith("-"+shape)]
        summary, queries = base.summarize(selected, labels=labels)
        relative, previous = base.summarize(selected, reference="base", labels=labels)
        assert len(queries)==6
        for case, row in queries.items():
            row["sql"] = statements[case]
        by_order = {order:base.summarize([p for p in selected if p.order==order],
                                         reference="base", labels=labels)[0]["summed"]
                    for order in sorted({p.order for p in selected})}
        assert len(by_order)==6
        data[shape] = dict(summary=summary, queries=queries, previous_over_current=relative,
                           speedups=previous, by_order=by_order)
    return data


def control_results(folder, jobs, image):
    assert (folder/"inputs.log").read_bytes() == (base.OUT/"inputs.log").read_bytes()
    for panel, design, rounds in jobs:
        answers, hashes = (base.manifest if panel == "archive" else base.other_manifest)()
        label = panel+"-"+design
        pairs, host = [], []
        for direction in DIRECTIONS:
            stem = folder/(label+"-"+direction)
            pairs.extend(base.read(stem, panel, design, direction, rounds, image, answers, hashes))
            host.append(base.pressure(stem))
        if design == "lists":
            data = base.pass_totals(pairs, labels=answers)
        else:
            data = base.summarize(pairs)[0]
        if design in ("join-control","join-baseline","compact-control"):
            data["old_over_new"] = base.summarize(pairs, reference="base")[0]
            data["old_over_new_orders"] = {order:base.summarize(
                [p for p in pairs if p.order == order], reference="base")[0]["summed"]
                for order in sorted({p.order for p in pairs})}
        data["host"] = host
        yield label, data, pairs


def controls(folder, jobs=CONTROLS, image=JOINS):
    return {label:data for label, data, _ in control_results(folder, jobs, image)}


def validation():
    reports = {}
    for name in ("single", "joins", "second-seed"):
        record = json.loads((OUT/(name+".json")).read_text())
        assert record["duckdb"] == "2.0.1" and record["reader_sha256"] == JOINS and not record["failures"]
        if name == "single":
            assert record["valid_queries"] == 236 and record["expected_rejections"] == 52
        else:
            assert record["duckdb_queries"] == 401 and record["joins"] == 400
            assert record["closed_form"] == 2
            assert record["expected_rejections"] == 87
        reports[name] = record
    assert (reports["joins"]["seed"], reports["second-seed"]["seed"]) == (93811, 371)
    lines = (OUT/"cli.log").read_text().splitlines()
    assert len(lines) == 38 and lines[0] == f"reader {JOINS}  -"
    assert lines[-1] == "verified 36 one-shot queries and 36 REPL queries"
    answers, hashes = base.manifest()
    for i, name in enumerate(answers):
        for j, mode in enumerate(("bound", "archive")):
            key, shards, digest, text = lines[2*i+1+j].split()
            assert name == key and digest == answers[key] and int(shards) in (8, 12, 100)
            # The public launcher canonicalizes taxi file paths on Linux.
            if mode == "archive" and key == "taxi":
                original = (base.OUT/"archive.tsv").read_text().splitlines()[0].split("\t")[1]
                assert text == base.digest(original.replace("'taxi/", "'/store/parquet/taxi/"))
            else:
                assert text == hashes[key][mode]
    return reports


def check_join_cli():
    lines = (OUT/"join-cli.log").read_text().splitlines()
    assert lines[0] == f"reader {JOINS}  -"
    assert lines[1] == "fixtures "+sha(OUT/"timings/fixtures.sha256")+"  -"
    expected = []
    counts = dict(taxi=12, lineitem=12, hits=100, sf1=10, sf10=10, random256=8,
                  random131072=8, ordered131072=8, miss131072=8)
    for file, answers in ((HERE/"cases.tsv", HERE/"answers.txt"),(OUT/"holdout/holdout.tsv", HERE/"holdout-answers.txt")):
        pinned = dict(line.split() for line in answers.read_text().splitlines())
        for row in file.read_text().splitlines():
            name, fact, _, sql = row.split("\t")
            expected.append(f"{name} {counts[fact]} {pinned.pop(name)} {base.digest(sql)}")
        assert not pinned
    assert len(expected)==30 and lines[2:-1]==expected
    assert lines[-1]=="verified 30 one-shot joins and 30 REPL joins"
    return dict(queries=len(expected), outputs=2*len(expected))


def local_proofs(*, previous=False, promoted=None):
    assert not (previous and promoted)
    flags = ["--buffered"] if promoted else ["--attribute"] if previous else ["--bounded"]
    text = subprocess.check_output(["bash", ROOT/"engine/sql/join/source.sh", *flags], text=True)
    raw = bytes.fromhex(" ".join(line.partition(";")[0] for line in text.splitlines()))
    path = (promoted or OUT)/("grouped-proofs.json" if previous else "proofs.json")
    evidence = json.loads(path.read_text())
    image = base.BUFFERED if promoted else ATTRIBUTE if previous else JOINS
    assert sha256(raw).hexdigest() == evidence["sha256"] == image
    assert evidence["zerolang"] == "0.17.0" and evidence["elf"]["code"] == "elf-inline-data"
    assert evidence["elf"]["offset"] == 976 and not evidence["elf"]["ok"]
    locations = {"argv": [760,763], "projection": [792,796], "probe": [4864,4868],
                 "rows": [4832,4834], "defined": [4835,4836], "carry": [4840,4842],
                 "extrema": [4842,4847], "to_worker": [4817,4819], "to_build": [4858,4860],
                 "default_1950": [1950,1951], "default_2963": [2963,2964], "output_count": [2163,2165],
                 "endpoints": [5034,5038], "membership": [5101,5104],
                 "filtered_membership": [5085,5093], "resume": [5052,5059], "accumulate": [5153,5165],
                 "attribute_probe": [5232,5236], "compact": [5242,5245], "measure_ref": [5252,5254],
                 "group_slot": [4945,4947]}
    if not previous:
        locations.update(span=[5040,5042], restart=[5349,5351], map_index=[5352,5354])
    records = evidence["proofs"]
    assert len(records) == len(locations) and {r["name"]: r["pc"] for r in records} == locations
    for r in records:
        a,b = r["pc"]
        part = "plan" if r["name"] in ("argv", "projection") else "kernel"
        start = {"plan": 57008, "kernel": 61104}[part]+4*a
        assert r["part"] == part and r["file_offset"] == start
        assert "sha256:"+sha256(raw[start:start+4*(b-a)]).hexdigest() == r["code_sha256"]
        assert r["verdict"] == "PROVED" and r["conditions"] == r["second_solver_agreed"] > 1
        assert not r["second_solver_ineligible"] and r["secondary"] and r["solver"]
        e = r["emulation"]
        assert e["cases"] == e["executions"] == r["cases"] > 0 and e["exits"] == [str(b)]
        if r["name"] == "resume":
            assert r["cases"] == 20 and e["steps"] == 4*7+16*2 and e["writes"] == 4*3
        else:
            assert not e["writes"] and e["steps"] == (b-a)*r["cases"]
    wrong = evidence["refuted_specifications"]
    assert [n["name"] for n in wrong] == ["probe", "carry", "output_count"]
    for n in wrong:
        assert n["verdict"] == "REFUTED"
        assert n["code_sha256"] == next(r["code_sha256"] for r in records if r["name"] == n["name"])
    # Check that the recorded counterexamples expose the intended faults.
    wrap, lost, truncation = (n["inputs"] for n in wrong)
    assert wrap["x2"] - wrap["x17"] == (4 << 20) - 16
    assert lost["x0"] + lost["x8"] >= 1 << 64
    assert truncation == {"x20": 131073, "x25": 131072}
    # All seven earlier claims concern unchanged instruction sequences.
    # Reuse their byte identities without claiming another solver run.
    shared = json.loads((base.OUT/"release-proofs.json").read_text())["proofs"]
    assert len(shared) == 7
    for r in shared:
        a,b = r["pc"]
        assert "sha256:"+sha256(raw[48816+a*4:48816+b*4]).hexdigest() == r["code_sha256"]
    return dict(proved=len(records), conditions=sum(r["conditions"] for r in records),
                executions=sum(r["cases"] for r in records), words=sum(b-a for a,b in locations.values()),
                steps=sum(r["emulation"]["steps"] for r in records),
                unchanged=len(shared), refuted=len(wrong))


def chart():
    """The dashboard can show completed joins while separate controls run."""
    # Use identical statements and files throughout. A separate two-way
    # run supplies the headline, as in the original hash comparison.
    assert set(DENSE).isdisjoint(GROUPED)
    assert set(LABELS)-set(DENSE)-set(GROUPED) == {"taxi-multi", "taxi-groups"}
    history = dict(hash=timed_joins(OUT/"timings", image=HASH),
                   interval=timed_joins(OUT/"range", image=RANGE, compare=HASH),
                   reduce=timed_joins(OUT/"reduce", rounds=6, image=REDUCED, compare=RANGE,
                                      affected=(*DENSE,"taxi-multi")),
                   grouped=timed_joins(OUT/"grouped", image=ATTRIBUTE, compare=REDUCED, affected=GROUPED),
                   bounded=timed_joins(OUT/"bounded", compare=ATTRIBUTE, affected=GROUPED))
    data = dict(image=JOINS, joins=timed_joins(OUT/"repeat"), history=history,
                grouped_repeat=timed_joins(OUT/"final", image=ATTRIBUTE),
                extra=extra_cases(OUT/"bounded-holdout", compare=ATTRIBUTE))
    if (OUT/"bounded-controls").exists():
        data["controls"] = controls(OUT/"bounded-controls")
    return data


def audit():
    data = chart()
    assert "controls" in data
    return dict(**data, duck=base.DUCK, checks=validation(), cli=check_join_cli(),
                proof=local_proofs(),
                grouped_build=dict(extra=extra_cases(OUT/"holdout", image=ATTRIBUTE),
                                   controls=controls(OUT/"final-controls", image=ATTRIBUTE),
                                   proof=local_proofs(previous=True)),
                hash_controls=controls(OUT/"controls", image=HASH),
                placements=placement_study(OUT/"placements", image=RANGE, compare=HASH),
                placement_repeat=placement_study(OUT/"reduce-placements", image=REDUCED, compare=RANGE),
                pilot=dict(image=PILOT, controls=controls(OUT/"diagnostic", image=PILOT)))


def snapshot():
    data = audit()
    assert json.loads((OUT/"summary.json").read_text()) == data, "Refresh the join study"
    return data


def timing_table(joins):
    """Each ratio is a paired median. The time columns are independent medians."""
    lines = ["| Join | ZeroDuck ms | DuckDB ms | Paired | ZeroDuck wins |", "|---|---:|---:|---:|---:|"]
    for q in joins["queries"].values():
        lines.append(f"| {q['label']} | {q['z']:.2f} | {q['d']:.2f} | {q['r']:.3f}× | "
                     f"{q['wins']}/{q['pairs']} |")
    return "\n".join(lines)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = audit()
    if args.write:
        (OUT/"summary.json").write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n")
    assert data == snapshot()
    print(timing_table(data["joins"]))
    print(data["joins"]["summary"])
