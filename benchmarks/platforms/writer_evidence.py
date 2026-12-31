"""Offline S01/S02 audit. No catalog, object access or writer dependencies."""

import gzip
import json
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from math import ceil
from pathlib import Path
from random import Random
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "remote_stream"))
from cases import CASES, Case
from direct_evidence import archive, inspect_nodes
from evidence import DASHBOARD, FINGERPRINTS, RESULT, check, hexword, integer
from r2_pages import digest, encode

FILE = RESULT / "iceberg.json.gz"
SCALES = (4095, 4096, 4097, 40970, 409700)
ENGINES = ("zero", "duckdb")
REPEATS = 12
RAM = 384 * 1024


def pack(base, actual, queue, suffix, reads, dest):
    def read(path):
        return json.loads(path.read_bytes())

    def proof(folder, n, run):
        pin = read(folder / f"pin-{n}")
        return dict(
            receipt=digest(encode(dict(pin, mode="emulator", run=run))),
            sha=pin["root"][0],
            seq=pin["identity"]["sequence"],
        )

    out = dict(
        scales={},
        queue=read(queue / "queue.json"),
        rewrite=read(actual / "rewrite.json"),
        matched=json.loads(gzip.decompress(reads.read_bytes())),
    )
    for n in SCALES:
        folder = base / f"pub{n}{suffix}"
        d = read(folder / "scale.json")
        for i in (n, n + 1):
            d["steps"][str(i)]["pin"] = proof(folder, i, f"{n:016x}")
        out["scales"][str(n)] = d
    for i in (81, 45):
        out["rewrite"][str(i)]["pin"] = proof(actual, i, "c000000000000000")
    result = analyze(out)
    with dest.open("xb") as f:
        f.write(gzip.compress(encode(out), mtime=0))
    return result


def percentile(ns, p=0.95):
    return round(sorted(ns)[ceil(len(ns) * p) - 1] / 1e6, 2)


def trace(q, mode):
    commits, pubs = q["commits"], q["publications"]
    check(
        q["mode"] == mode
        and q["target"] == (20 if mode == "paced" else 0)
        and q["start"] == 4097
        and len(commits) == 96
        and q["dropped"] == 19
        and 0 < q["peak_kib"] <= RAM,
        "queue inputs",
    )
    prev = 0
    for seq, c in enumerate(commits, 2):
        check(c["seq"] == seq and c["commit"] > prev, "unordered input commits")
        prev = c["commit"]
    seq = 1
    prior = 0
    writes = 0
    spent = 0
    for entry in pubs:
        s = entry["stats"]
        n = entry["seq"] - seq
        check(
            0
            < n
            == s["events"]
            == s["snapshots"]
            == s["opened"]
            == s["dirty_slots"]
            == s["data_reads"]
            and entry["visible"] >= prior + entry["service_ns"]
            and entry["service_ns"] >= s["ns"] > 0
            and s["files"] == 4096 + entry["seq"]
            and s["groups"] == s["files"],
            "missed change",
        )
        check(
            0 < s["index_writes"] < 128 and s["entries"] == n, "excess work on append"
        )
        writes += s["index_write_bytes"]
        spent += s["data_bytes"] + s["manifest_bytes"] + s["index_read_bytes"]
        prior, seq = entry["visible"], entry["seq"]
    check(seq == 97 and writes > 0, "did not converge")
    times = [next(p["visible"] for p in pubs if p["seq"] >= c["seq"]) for c in commits]
    lag = [v - c["commit"] for v, c in zip(times, commits, strict=True)]
    check(min(lag) > 0, "negative visibility")
    pending = [
        sum(v > t["commit"] >= x["commit"] for x, v in zip(commits, times, strict=True))
        for t in commits
    ]
    return dict(
        rate=round(96e9 / prev, 2),
        total=len(commits),
        skipped=q["dropped"],
        roots=len(pubs),
        p50=round(median(lag) / 1e6, 2),
        p95=percentile(lag),
        worst=round(max(lag) / 1e6, 2),
        pending=max(pending),
        write=writes,
        read=spent,
        drain=round(lag[-1] / 1e6, 2),
    )


def writer(s):
    check(
        s["ns"] == s["inventory_ns"] + s["ingest_ns"] + s["page_ns"]
        and s["visible_ns"] >= s["ns"] > 0,
        "writer clock",
    )
    check(
        0 < s["peak_batch"] <= 30
        and 0 < s["max_block"] <= 16 * (1 << 20)
        and s["opened"] <= s["data_reads"]
        and 0 < s["new_groups"] == s["dictionary_groups"]
        and not s.get("fallback"),
        "changed file coverage",
    )
    check(0 < s["state_bytes"] <= 8192 * (1 << 20), "state budget")
    if "peak_kib" in s:
        integer(s["peak_kib"], 1, RAM)
    hexword(s["manifest_sha"])
    return dict(
        read=s["data_bytes"] + s["manifest_bytes"] + s["index_read_bytes"],
        data=s["data_bytes"],
        metadata=s["manifest_bytes"],
        pages=s["index_read_bytes"],
        files=s["opened"],
        readPages=s["index_reads"],
        writes=s["index_writes"],
        bytes=s["index_write_bytes"],
        lag=round(s["visible_ns"] / 1e6, 2),
        state=s["state_bytes"],
        rss=round(s.get("peak_kib", 0) / 1024, 2),
    )


def identity(p):
    integer(p["seq"], 1)
    hexword(p["sha"])
    return hexword(p["receipt"])


def analyze(out):
    scales = {}
    expect = {}
    for n in SCALES:
        d = out["scales"][str(n)]
        check(
            d["n"] == n and d["gate_kib"] == RAM and 0 < d["initial_kib"] <= RAM,
            "host budget",
        )
        scores = {}
        steps = d["steps"]
        for label, count, opened in (("base", n, n), ("append", n + 1, 1)):
            step = steps[str(count)]
            a, s = step["audit"], step["publish"]
            hexword(a["sha"])
            check(
                count
                == a["files"]
                == a["unique"]
                == a["hot"]
                == s["files"]
                == s["groups"]
                and s["data_reads"]
                == s["opened"]
                == s["events"]
                == s["entries"]
                == s["new_groups"]
                == opened
                and s["snapshots"] == 1
                and 0 < step["noop_ns"]
                and a["ns"] > 0
                and a["reads"] > 1,
                "inventory mismatch",
            )
            if label == "base":
                check(
                    a["read_bytes"] == s["index_write_bytes"]
                    and a["reads"] == s["index_writes"],
                    "incomplete independent check",
                )
            else:
                base = steps[str(n)]["pin"]
                check(
                    step["pin"]["seq"] == base["seq"] + 1
                    and step["pin"]["sha"] != base["sha"]
                    and s["dirty_slots"] == 1
                    and s["index_writes"] <= 24
                    and s["index_reads"] <= 24
                    and s["manifest_opens"] == 2,
                    "append reprocessed the lake",
                )
            scores[label] = writer(s)
            scores[label]["audit"] = a["files"]
            scores[label]["noop"] = round(step["noop_ns"] / 1e6, 2)
        scales[str(n)] = scores
        for case, k, ans in (
            ("before", -n - 1, "0,NULL"),
            ("after", -n - 1, f"1,{n + 1}"),
            ("old", -37, "1,37"),
        ):
            raw = (ans + "\n").encode()
            size = n + int(case == "after")
            expect[f"{n}/{case}"] = (
                size,
                Case(k, False).sql,
                identity(steps[str(size)]["pin"]),
                dict(bytes=len(raw), sha=sha256(raw).hexdigest(), rows=1),
            )
    rewrite = {}
    refs = archive()[1]["cell"]["cases"]
    for files, size, groups, retired, seq in (
        (81, 3646459829, 2584, 0, 1),
        (45, 3603055378, 1439, 81, 2),
    ):
        s = out["rewrite"][str(files)]
        check(
            s["pin"]["seq"] == s["sequence"] == seq
            and s["files"] == files == s["opened"]
            and s["rows"] == 1347714137
            and s["groups"] == s["new_groups"] == groups
            and s["data_bytes"] == size
            and s.get("retired", 0) == retired
            and files + retired == s["events"] == s["entries"]
            and bool(s.get("replaced_all")) == bool(retired),
            "changed CELLxGENE inputs",
        )
        rewrite[str(files)] = writer(s)
        for case in ("rare", "selective", "absent"):
            expect[f"cells-{files}/{case}"] = (
                files,
                CASES[case].sql,
                identity(s["pin"]),
                refs[case],
            )
    q = out["queue"]
    queue = {m: trace(q[m], m) for m in ("paced", "burst")}
    p = q["partial"]
    check(
        p["files"] == 4162
        and p["entries"] >= 33
        and p["retired"] == 32
        and p["opened"] == 1
        and p["moved"] <= 32
        and p["events"] == 33
        and p["index_writes"] < 128,
        "partial replacement",
    )
    queue["partial"] = writer(p)
    return dict(
        scales=scales,
        rewrite=rewrite,
        queue=queue,
        bench=paired(out["matched"], expect),
    )


def paired(data, expected):
    inspect_nodes(data["nodes"], "mirror")
    check(
        data["count"] == REPEATS
        and set(data["shared"]) == set(data["refs"]) == set(expected),
        "pair matrix",
    )
    groups = defaultdict(list)
    plans = {}
    schedule = []
    rng = Random(19102)
    # The driver starts with a fixed order. JSON keys are sorted for
    # storage, so reconstruct the insertion order from the workload.
    for rep in range(1, REPEATS + 1):
        order = list(expected)
        rng.shuffle(order)
        for key in order:
            for engine in ENGINES if rep % 2 == 0 else ENGINES[::-1]:
                schedule.append((rep, key, engine))
    seen = []
    for r in data["rows"]:
        name, engine = r["name"], r["engine"]
        seen.append((r["rep"], name, engine))
        n, sql, pin, answer = expected[name]
        common = data["shared"][name]
        opts = common["options"]
        check(
            common["codec"] == "zlib1"
            and common["sql"] == sql
            and common["snapshot"] == pin
            and common["pool"]["readers"] == r["readers"] == 4
            and common["pool"]["batch_files"] == r["batch"] == 2
            and opts["scratch_mib"] == 48
            and opts["result_mib"] == 64
            and opts["data_mib"] == 256
            and opts["reads"] == 128
            and opts["index_gets"] == 64
            and opts["index_mib"] == 4
            and r["inventory"] == n
            and r["worker"] == FINGERPRINTS[engine]
            and r["handoff"] == "direct"
            and not r["scan"]
            and not opts["scan"],
            "deployment, budget or SQL mismatch",
        )
        check(
            r["answer"] == data["refs"][name]
            and {k: r["answer"][k] for k in ("rows", "bytes", "sha")} == answer,
            "answer differs from independent oracle",
        )
        check(
            r["charged_bytes"] == r["data_bytes"]
            and r["charged_gets"] == r["data_gets"]
            and not r["retries"]
            and r["files"] <= r["inventory"]
            and r["index_gets"] > 0,
            "range accounting",
        )
        projection = [
            hexword(r["plan_sha"]),
            r["files"],
            r["groups"],
            r["index_gets"],
            r["data_gets"],
            r["index_bytes"],
            r["data_bytes"],
        ]
        check(plans.setdefault(name, projection) == projection, "unequal plans")
        traffic = r["traffic"]
        check(
            set(traffic) == ({"index", "data"} if r["data_gets"] else {"index"}),
            "unexpected storage path",
        )
        for key, v in traffic.items():
            check(
                r[key + "_bytes"] == v["rx"]
                and r[key + "_gets"] == v["get"]
                and not any(
                    v[k]
                    for k in ("put", "tx", "missing", "retries", "failed", "conflicts")
                ),
                "storage ledger",
            )
        rpc = r["rpc"]
        check(
            rpc.get("accepted_reads", 0) == r["data_gets"]
            and rpc.get("calls", 0) == r["tasks"]
            and 0 <= rpc["instances"] <= 4
            and r["host"]["free_gib"] >= 28,
            "task accounting",
        )
        if not name.startswith("cells-"):
            hits = int(not name.endswith("/before"))
            check(
                r["files"] == r["groups"] == r["data_gets"] == hits
                and r["index_gets"] <= 16,
                "point lookup widened",
            )
        groups[name, engine].append(
            (
                integer(r["ns"], 1),
                rpc.get("request_bytes", 0) + rpc.get("response_bytes", 0),
            )
        )
    check(
        seen == schedule
        and Counter(seen) == Counter(product(range(1, REPEATS + 1), expected, ENGINES)),
        "trial count or order",
    )
    cases = {}
    for name in expected:
        _, files, groups_read, ig, dg, ib, db = plans[name]
        cell = dict(
            files=files,
            groups=groups_read,
            index=ib,
            data=db,
            indexGets=ig,
            dataGets=dg,
        )
        for e in ENGINES:
            latency, transfer = zip(*groups[name, e], strict=True)
            cell[e] = dict(
                p50=round(median(latency) / 1e6, 2),
                p95=percentile(latency),
                internal=median(transfer),
                network=median(transfer) + ib + db,
            )
        cases[name] = cell
    return dict(
        cases=cases,
        timed=len(seen),
        repeats=REPEATS,
        peak=max(data["nodes"]["peak_kib"]),
    )


def summary():
    return analyze(json.loads(gzip.decompress(FILE.read_bytes())))


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--pack", type=Path, help="assemble verified raw runs under this directory"
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.pack:
        if not args.output:
            parser.error("--pack needs a fresh --output")
        p = args.pack
        pack(p, p / "real3", p / "q2", "c", p / "icec.json.gz", args.output)
        print("Verified and packed", args.output)
        raise SystemExit
    result = summary()
    check(
        json.loads(DASHBOARD.read_bytes())["icePublisher"] == result,
        "Iceberg dashboard differs",
    )
    print(
        result["bench"]["timed"],
        "matched answers, 5 physical inventories, 192 commits, 2 rewrites, no query writes",
    )
