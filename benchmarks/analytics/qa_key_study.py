"""Matched analytical SQL timings with earlier executors and DuckDB.

Use the same driver for the synthetic key panel and the unchanged SF1 panel.
Each release has its own immutable native program allow-list.
"""

import argparse
import gzip
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from statistics import median

from capacity_host import MacPacing
from exchange_wire import DUCK_SHA
from qa_join_study import PROGRAMS, ROOT, await_capacity, isolated
from qa_native import IMAGES, verify
from qa_text_study import receive, schedule
from r2_pages import check, digest, encode, hexword, integer

HERE = Path(__file__).parent
RELEASE = "45aaf3dd453ea06efcdc80da1c6e9fc0fbfcb4d1"
OLD_EXEC = "90ae11dfb743e8267381ccd104bf90a4aa300c774a9467224f8246369bea5906"
OLD_NATIVE = "6421e27878426b3be925e118eb14f563810c6ce9f389eb43444a99ccc9d89122"
TEXT = "1def0993c301f9ec2039f336a544bb0ee53ac892"
TEXT_EXEC = "31fc84fb82d15a4de505fcf1c50951ceb0825cbf6308921df919bebf8761c5dd"
TEXT_NATIVE = "06521c8e8de1c123867fb17159447d93641b43ac88f207974cce605ef6b61b55"


def payload(folder, tmp, readers="current"):
    def fetch(name, file, revision=RELEASE):
        path = tmp / name
        path.write_bytes(
            subprocess.check_output(["git", "show", f"{revision}:{file}"], cwd=ROOT)
        )
        return path

    src = fetch("exec.hex", "engine/sql/analytics/exec.hex")
    native = fetch("qa_native.py", "benchmarks/analytics/qa_native.py")
    old = tmp / "qa-exec"
    subprocess.run(
        [ROOT / ".tools/zero", "pack", "--file", src, "--out", old, "--executable"],
        check=True,
    )
    check(
        digest(old.read_bytes()) == OLD_EXEC
        and digest(native.read_bytes()) == OLD_NATIVE,
        "baseline mismatch",
    )
    verify(PROGRAMS)
    inputs = {
        "qa_key_once.py": HERE / "qa_key_once.py",
        "duckdb": ROOT / ".build/elastic/duckdb",
        "fixture.json": folder / "fixture.json",
    }
    for stem in (
        "cli",
        "native",
        "driver",
        "worker",
        "join",
        "wire",
        "index",
        "oracle",
        "join_once",
    ):
        name = f"qa_{stem}.py"
        inputs[name] = HERE / name
    inputs["r2_pages.py"] = ROOT / "benchmarks/remote_stream/r2_pages.py"
    for tag in (
        ("base", "keys", "equal") if readers == "membership" else ("base", "keys")
    ):
        for name, p in list(inputs.items()):
            if "/" not in name and name.endswith(".py"):
                inputs[tag + "/" + name] = p
        for name in IMAGES:
            inputs[tag + "/" + name] = PROGRAMS / name
    inputs["base/qa_native.py"] = native
    inputs["base/qa-exec"] = old
    if readers in ("text", "membership"):
        # Reproduce the first text release even after the IN change. The
        # SQL codec source is shared. Require an exact archived ELF match.
        stage = tmp / "text"
        stage.mkdir()
        (tmp / "join").symlink_to(ROOT / "engine/sql/join", target_is_directory=True)
        for name in ("exec.hex", "keys.hex", "executor-source.sh"):
            fetch("text/" + name, "engine/sql/analytics/" + name, TEXT)
        hexfile = stage / "combined.hex"
        hexfile.write_bytes(
            subprocess.check_output(["bash", stage / "executor-source.sh"])
        )
        image = stage / "qa-exec"
        subprocess.run(
            [
                ROOT / ".tools/zero",
                "pack",
                "--file",
                hexfile,
                "--out",
                image,
                "--executable",
            ],
            check=True,
        )
        mod = fetch("text/qa_native.py", "benchmarks/analytics/qa_native.py", TEXT)
        check(
            digest(image.read_bytes()) == TEXT_EXEC
            and digest(mod.read_bytes()) == TEXT_NATIVE,
            "text release changed",
        )
        inputs["keys/qa_native.py"] = mod
        inputs["keys/qa-exec"] = image
    data = json.loads(inputs["fixture.json"].read_bytes())
    check(
        sorted(data["tables"]) in (["lineitem", "orders"], ["t"]), "unexpected tables"
    )
    for table in data["tables"]:
        inputs[table + ".json"] = folder / (table + ".json")
    for p in (folder / "objects").iterdir():
        check(p.is_file() and not p.is_symlink(), "expected a regular file")
        inputs["objects/" + hexword(p.name)] = p
    check(sum(p.stat().st_size for p in inputs.values()) < 400 << 20, "staging cap")
    return inputs, data


def study(folder, dest, reps, selected, repeat=False, readers="current", seed=None):
    check(__debug__, "enable the reference comparison checks")
    check(not dest.exists() and dest.suffix == ".gz", "choose a fresh .gz destination")
    integer(reps, 2, 32)
    pace = MacPacing() if sys.platform == "darwin" else None
    with tempfile.TemporaryDirectory() as tmp:
        inputs, data = payload(folder, Path(tmp), readers)
        await_capacity(pace)
        queries = selected or list(data["oracle"])
        membership = readers == "membership"
        if membership:
            check(
                repeat and reps == 8 and not selected, "use --repeat --reps 8 with SF1"
            )
            queries = ["q12", "alternate", "all"]
            check(set(queries) <= data["oracle"].keys(), "membership requires SF1")
        tags = ["base", "keys", "equal"] if membership else ["base", "keys"]
        stamps = {t: digest(inputs[t + "/qa-exec"].read_bytes()) for t in tags}
        stamps["duckdb"] = DUCK_SHA
        if seed is None:
            seed = 415393 if membership else 19067
        with isolated(inputs, "qa_key_once.py") as proc:
            guard = receive(proc)
            check(guard["readers"] == stamps, "executables changed")
            guard.update(
                fixture=data, queries=queries, reps=reps, seed=seed, repeat=repeat
            )
            samples = []
            with dest.with_suffix(".partial").open("x") as log:
                print(json.dumps(guard), file=log, flush=True)
                for n, key, order in schedule(guard["seed"], reps, stamps, queries):
                    await_capacity(pace)
                    for run in range(1 + int(repeat)):
                        positions = order[::-1] if membership and run else order
                        proc.stdin.write(encode([key, positions]) + b"\n")
                        proc.stdin.flush()
                        sample = receive(proc)
                        check(
                            sample["key"] == key
                            and [r["engine"] for r in sample["trials"]] == positions,
                            "response order",
                        )
                        for row in sample["trials"]:
                            check(
                                row.pop("limits") == guard["limits"], "resource change"
                            )
                        sample.update(
                            round=n, run=run, host=pace.last if pace else None
                        )
                        samples.append(sample)
                        print(json.dumps(sample), file=log, flush=True)
                        print(
                            n,
                            run,
                            key,
                            {
                                r["engine"]: round(r["wall_ns"] / 1e6, 2)
                                for r in sample["trials"]
                            },
                            flush=True,
                        )
    with gzip.open(dest, "xb") as out:
        out.write(encode({"setup": guard, "samples": samples}))
    if membership:
        print("Both orders saved. Use qa_text_report.py to combine paired times.")
        return
    for key in queries:
        print(
            key,
            {
                e: round(
                    median(
                        r["wall_ns"] / 1e6
                        for s in samples
                        if s["key"] == key and s["round"] and not s["run"]
                        for r in s["trials"]
                        if r["engine"] == e
                    ),
                    2,
                )
                for e in stamps
            },
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--reps", type=int, default=6)
    p.add_argument(
        "--repeat",
        action="store_true",
        help="repeat immediately, reversing the order for membership",
    )
    p.add_argument(
        "--readers", choices=("current", "text", "membership"), default="current"
    )
    p.add_argument("--queries", nargs="+")
    p.add_argument("--seed", type=int, help="override the launch and query order seed")
    args = p.parse_args()
    study(
        args.folder,
        args.dest,
        args.reps,
        args.queries,
        args.repeat,
        args.readers,
        args.seed,
    )
