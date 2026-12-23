"""Cross-check the recorded proof and query evidence without a solver or datasets."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median
import csv
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROOF = ROOT / "benchmarks/results/verification"
DATA = PROOF.parent / "goal"


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return "sha256:" + sha256(data).hexdigest()


def rows(name):
    with (DATA / name).open() as f:
        return list(csv.DictReader(f))


def records(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def unpack(source):
    return bytes.fromhex(" ".join(line.partition(";")[0] for line in source.read_text().splitlines()))


def check_proofs():
    original = read(PROOF / "results.json")
    extra = read(PROOF / "fastpaths/results.json")
    assert original["zero"] == extra["zero"] == "0.17.0"
    assert original["zero_sha256"] == extra["zero_sha256"]
    for name, expected in original["harness_sha256"].items():
        assert digest((ROOT / "verification" / name).read_bytes()) == expected
    for name, expected in extra["harness"].items():
        assert digest((ROOT / name).read_bytes()) == expected

    images = {}
    for name, info in original["images"].items():
        source = ROOT / info["source"]
        raw = unpack(source)
        assert len(raw) == info["bytes"] and digest(raw) == info["sha256"] == extra["images"][name]
        assert raw[:6] == b"\x7fELF\x02\x01" and int.from_bytes(raw[24:32], "little") == 0x400078
        assert info["verify_elf"] == dict(ok=False, code="elf-stack", offset=64, invariant="stack permissions")
        images[source.name] = raw[120:]
    assert len(images) == 3 and len(images["table.hex"]) == 12155 * 4
    assert digest(unpack(ROOT / "engine/table.hex")) == "sha256:" + read(DATA / "sample48-selection.json")["v47"]

    main = original["formal"]
    receipts = records(PROOF / "receipts.jsonl")
    more = records(PROOF / "fastpaths/receipts.jsonl")
    controls = [(x["control"], x["report"]) for x in records(PROOF / "controls.jsonl")]
    for name, report in controls:
        assert main["controls"][name]["verdict"] == report["verdict"]
    assert len(controls) == len(main["controls"])
    appendix = {x["name"]: x["report"] for x in more}
    assert len(appendix) == len(more) and set(appendix) == extra["proofs"].keys() | extra["controls"].keys()
    for name, verdict in extra["controls"].items():
        assert appendix[name]["verdict"] == verdict == "REFUTED"
        controls.append((name, appendix[name]))
    refuted = [r for name, r in controls if r["verdict"] == "REFUTED"]
    assert len(refuted) == 13
    assert all(any(v["kind"] == "proof" and v["status"] == "sat" for v in r["vcs"]) for r in refuted)

    checks = main["checks"] + [dict(source="table.hex", name=name, pc=c["pc"],
                                  cases=c["cases"], proofs=[c]) for name, c in extra["proofs"].items()]
    receipts.extend(appendix[name] for name in extra["proofs"])
    assert len(checks) == 32 and len(receipts) == 34
    shared, positions = set(), set()
    totals = Counter()
    for check in checks:
        source = check["source"]
        totals["spec_cases"] += check["cases"]
        if check["pc"] is None:
            code = unpack(ROOT / "kernels" / source)
        else:
            start, end = check["pc"]
            code = images[source][4*start:4*end]
            assert len(code) == 4*(end-start) > 0
            if source == "table.hex":
                assert all(image[4*start:4*end] == code for image in images.values())
                shared.add((start, end))
                positions.update(range(start, end))
        for summary in check["proofs"]:
            r = receipts.pop(0)
            assert r["ok"] and r["verdict"] == "PROVED" and r["target"] == "linux-aarch64"
            assert r["code_sha256"] == digest(code) and r["insn_count"]*4 == r["code_bytes"] == len(code)
            for key in ("profile", "spec_sha256", "hints_sha256", "vc_set_sha256", "solved_query_set_sha256"):
                assert summary[key] == r[key]
            vcs = r["vcs"]
            assert len(vcs) == summary["conditions"]
            assert (vcs[0]["kind"], vcs[0]["status"]) == ("non_vacuity", "sat")
            assert all((v["kind"], v["status"]) == ("proof", "unsat") for v in vcs[1:])
            totals["proof_conditions"] += len(vcs)-1
            totals["memory_conditions"] += sum(v["name"].startswith("vc_mem_") for v in vcs)
            if check["name"] == "suffix":
                assert r["solver"] == "bitwuzla" and len(vcs) == 21
                assert summary["independent_z3"] == [{k: v[k] for k in ("name", "status", "sha256")} for v in vcs]
            else:
                assert r["crosscheck"]["enabled"] and r["crosscheck"]["disagreed"] == 0
                assert r["crosscheck"]["agreed"] == summary["second_solver_agreed"]
                assert r["crosscheck"]["ineligible"] == summary["second_solver_ineligible"]
    assert not receipts and len(shared) == 21 and len(positions) == 197
    assert totals == dict(spec_cases=4957, proof_conditions=263, memory_conditions=144)
    assert (original["emulation"]["totals"]["executions"] +
            sum(v["executions"] for v in extra["emulation"]["results"].values())) == 8966
    print("Checked 34 positive receipts, 13 refutations, 197 shared instruction positions and 3 recorded ELF refusals.")


def check_studies():
    census = [x for x in rows("id-rows.csv") if x["column"] == "AdvEngineID"]
    assert all(int(x["rows"]) == int(x["present"]) == int(x["repeated"]) + int(x["packed"]) for x in census)
    counts = [sum(int(x[col]) for x in census) for col in ("rows", "repeated", "runs", "packed")]
    assert counts == [99_997_497, 97_801_924, 168_524, 2_195_573]
    replay = read(HERE/"replay.json")
    with (HERE/"queries.csv").open() as f:
        assert replay["duckdb_no_pushdown_no_page_index"] == [x["case"] for x in csv.DictReader(f)]
    assert replay["files_checked"] == 140 and replay["arrow"]["rows"] == counts[0]
    assert replay["arrow_answers"] == ["adcount", "adgroups", "google100"]
    assert replay["arrow"]["url_nulls"] == replay["arrow"]["ad_nulls"] == replay["arrow"]["indexed_chunks"] == 0
    for filename, candidate, cases in [
        ("mask-panel.csv", "id-mask", {"adgroups": (16958.5, 3018, 6), "adcount": (19482.5, 3640, 6)}),
        ("combined44-pair.csv", "combined44", {"report-Q9-100": (913, 335, 6), "report-Q14-100": (1385, 608, 5)}),
    ]:
        for key, expected in cases.items():
            pairs = defaultdict(dict)
            for r in rows(filename):
                if r["case"] == key and r["round"] != "0":
                    i, engine = int(r["round"]), r["engine"]
                    assert engine not in pairs[i]
                    pairs[i][engine] = int(r["us"])
            assert sorted(pairs) == list(range(1, 7))
            a, b = [median(r[k] for r in pairs.values()) for k in ("table", candidate)]
            if filename == "combined44-pair.csv":
                a, b = round(a/1000), round(b/1000)
            assert (a, b, sum(r[candidate] < r["table"] for r in pairs.values())) == expected
    assert any(x["case"] == "Q14-100" and int(x["groups"]) == 6_019_102 for x in rows("v44-pairs.csv"))
    print("Checked dictionary census, four change comparisons, replay inventory and grouped output count.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    check_proofs()
    check_studies()
