"""Full local SF1 read study under one enforced shared Linux resource limit."""

from __future__ import annotations

import argparse
import json
import os
import secrets
import subprocess
import sys
import tarfile
from contextlib import contextmanager
from pathlib import Path

from capacity_host import STOP, MacPacing
from qa_cases import LOCAL_QUERIES as QUERIES
from qa_cases import Q12
from qa_native import verify
from qa_oracle import reference
from r2_pages import Local, check, digest, encode, integer

ROOT = Path(__file__).resolve().parents[2]
PROGRAMS = ROOT / ".build/vm-input/analytics"


def prepare(folder, reuse):
    import qa_lineitem as source
    from qa_codes import producer
    from qa_index import Catalog
    from qa_publish import publish

    folder.mkdir(parents=True)
    lake = Local(folder / "objects")
    if reuse:
        # Reuse the eight authenticated LINEITEM objects without copying them.
        ticket = json.loads((reuse / "fixture.json").read_bytes())["tables"][
            "lineitem"
        ]["pin"]
        old = Catalog(Local(reuse / "index", reuse / "data"), ticket)
        paths = []
        for i in range(old.count):
            blob, _, _ = old.file(i)
            src = reuse / "data" / blob.sha
            check(digest(src.read_bytes()) == blob.sha, "changed LINEITEM shard")
            os.link(src, lake.folder / blob.sha)
            paths.append(src)
    with producer(PROGRAMS) as codes:
        for name, field in (("lineitem", 15), ("orders", 6)):
            blocks = (
                paths
                if name == "lineitem" and reuse
                else source.blocks(folder, table=name)
            )
            pin, _ = publish(lake, blocks, name, field, codes, folder=folder)
            (folder / f"{name}.json").write_bytes(encode(pin))
    certify(folder)


def certify(folder):
    import duckdb
    import qa_lineitem as source
    from qa_index import Catalog

    lake = Local(folder / "objects")
    meta, files = {}, {}
    for name in ("lineitem", "orders"):
        cat = Catalog(lake, json.loads((folder / f"{name}.json").read_bytes()))
        files[name] = [cat.file(i)[0].sha for i in range(cat.count)]
        info = meta[name] = cat.meta
        check(len(set(files[name])) == source.PARTS, "expected eight different shards")
        print(
            name,
            info["rows"],
            info["groups"],
            info["size"],
            info["schema"][1][cat.field - 1],
            flush=True,
        )
    with duckdb.connect(
        config={
            "threads": 1,
            "memory_limit": "320MiB",
            "max_temp_directory_size": "0B",
            "autoinstall_known_extensions": False,
        }
    ) as db:
        for name, shards in files.items():
            db.from_parquet([str(lake.folder / x) for x in shards]).create_view(name)
        source.confirm(db)
        check(
            db.execute("select count(*) from orders").fetchone() == (1500000,),
            "SF1 orders",
        )
        text, answer = db.execute(
            "select query,answer from tpch_queries() join tpch_answers() using (query_nr) "
            "where scale_factor=1 and query_nr=12"
        ).fetchone()
        check(Q12 == text, "unexpected Q12 definition")
        source.compare_tpch(12, db.execute(Q12), answer)
        oracle = {name: reference(db, sql) for name, sql in QUERIES.items()}
        print(
            "Checked Q1, Q6, Q12 against the extension. Q12",
            oracle["q12"]["rows"],
            flush=True,
        )
    (folder / "fixture.json").write_bytes(
        encode(
            {
                "tables": files,
                "meta": meta,
                "oracle": oracle,
                "version": duckdb.__version__,
                "reference": [1, 6, 12],
            }
        )
    )


def payload(folder):
    """Stage immutable generated data once. Never send the checkout or host credentials."""
    from exchange_wire import DUCK_SHA
    from qa_native import IMAGES

    folder = folder.resolve()
    guests = {name: PROGRAMS / name for name in IMAGES}
    guests["duckdb"] = ROOT / ".build/elastic/duckdb"
    check(digest(guests["duckdb"].read_bytes()) == DUCK_SHA, "wrong Linux CLI")
    guests["r2_pages.py"] = ROOT / "benchmarks/remote_stream/r2_pages.py"
    for name in (
        "cli",
        "wire",
        "driver",
        "worker",
        "join",
        "index",
        "native",
        "oracle",
        "join_once",
    ):
        key = "qa_" + name + ".py"
        guests[key] = Path(__file__).with_name(key)
    for title in ("lineitem.json", "orders.json", "fixture.json"):
        guests[title] = folder / title
    from r2_pages import hexword

    for p in (folder / "objects").iterdir():
        check(p.is_file() and not p.is_symlink(), "expected regular generated objects")
        guests["objects/" + hexword(p.name)] = p
    check(sum(p.stat().st_size for p in guests.values()) < 400 << 20, "staging cap")
    return guests


def lookup_sizes(folder, fixture):
    """Predict the integer-MiB boundary without running the native reader."""
    import duckdb

    with duckdb.connect(config={"threads": 1, "memory_limit": "64MiB"}) as db:
        shards = [str(folder / "objects" / key) for key in fixture["tables"]["orders"]]
        db.from_parquet(shards).create_view("orders")
        distribution = db.execute(
            "SELECT o_orderpriority, count(*) FROM orders "
            "WHERE o_orderkey IS NOT NULL GROUP BY 1 ORDER BY 1"
        ).fetchall()
    used = sum(
        n * (13 + (4 + len(s.encode()) if s is not None else 0))
        for s, n in distribution
    )
    check(36 << 20 < used <= 37 << 20, "unexpected priority size")
    return {"distribution": distribution, "bytes": used}


def laboratory(folder):
    return isolated(payload(folder), "qa_join_once.py")


@contextmanager
def isolated(inputs, driver):
    """One anonymous study volume. Only the setup process can write it."""
    from bundle import BASE

    check(
        os.environ.get("DOCKER_HOST", "").startswith("unix://")
        and not os.environ.get("DOCKER_CONTEXT"),
        "use the local Linux VM",
    )
    volume = "zero-join-" + secrets.token_hex(10)
    tag = "zeroduck.study=" + volume
    cmd = [
        "docker",
        "run",
        "--rm",
        "--pull=never",
        "-i",
        "--network=none",
        "--read-only",
        "--cpus=1",
        "--cpuset-cpus=0",
        "--memory=512m",
        "--memory-swap=512m",
        "--pids-limit=64",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--tmpfs",
        "/tmp:rw,noexec,nosuid,size=4m",
        "--env",
        "HOME=/tmp",
        "--label",
        tag,
        "--entrypoint",
        "/var/lang/bin/python",
        "--mount",
    ]
    mount = "type=volume,source=" + volume + ",target=/bench,volume-nocopy"
    code = (
        "import tarfile,sys; "
        "tarfile.open(fileobj=sys.stdin.buffer,mode='r|').extractall('/bench',filter='data')"
    )
    check(driver in inputs, "missing benchmark driver")
    subprocess.run(
        ["docker", "volume", "create", "--label", tag, volume],
        check=True,
        stdout=subprocess.DEVNULL,
        timeout=30,
    )
    try:
        with subprocess.Popen(
            [*cmd, mount, BASE, "-B", "-S", "-c", code], stdin=subprocess.PIPE
        ) as stage:
            with tarfile.open(fileobj=stage.stdin, mode="w|", bufsize=1 << 20) as arc:
                for name, p in inputs.items():
                    info = tarfile.TarInfo(name)
                    info.mode = (
                        0o555 if Path(name).name.startswith("qa-") or name == "duckdb" else 0o444
                    )
                    info.size = p.stat().st_size
                    with p.open("rb") as f:
                        arc.addfile(info, f)
            stage.stdin.close()
            check(stage.wait(timeout=80) == 0, "Linux staging failed")
        command = [
            *cmd,
            mount + ",readonly",
            "--user=65534:65534",
            "--workdir=/bench",
            BASE,
            "-B",
            "-S",
            driver,
        ]
        with subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE
        ) as guest:
            try:
                yield guest
            finally:
                guest.stdin.close()
                check(guest.wait(timeout=80) == 0, "guest failed")
    finally:
        subprocess.run(
            ["docker", "volume", "rm", volume],
            check=True,
            timeout=30,
            stdout=subprocess.DEVNULL,
        )


def await_capacity(pace):
    """Allow a busy host six wait windows without repeating any timed command."""
    if pace is None:
        return
    for window in range(6):
        try:
            pace.wait()
            return
        except ValueError as exc:
            # Never retry a critical pressure, disk or counter failure.
            if str(exc) != STOP or window == 5:
                raise


def collect(folder, dest, reps):
    import gzip
    import random

    from exchange_wire import DUCK_SHA

    check(
        __debug__ and not dest.exists(),
        "choose a fresh destination with assertions enabled",
    )
    integer(reps, 3, 12)
    source = (folder / "fixture.json").read_bytes()
    fixture = json.loads(source)
    check(
        all(fixture["oracle"][k]["sql"] == v for k, v in QUERIES.items()), "changed SQL"
    )
    image = verify(PROGRAMS)
    pace = MacPacing() if sys.platform == "darwin" else None
    await_capacity(pace)
    sizes = lookup_sizes(folder, fixture)
    with laboratory(folder) as guest:

        def read():
            import select

            check(
                select.select([guest.stdout], [], [], 95)[0], "guest response timeout"
            )
            data = guest.stdout.readline(65536)
            check(data.endswith(b"\n"), "empty or oversized guest response")
            return json.loads(data)

        def ask(name, engine, cap=64):
            await_capacity(pace)
            guest.stdin.write(encode([name, engine, cap]) + b"\n")
            guest.stdin.flush()
            row = read()
            if pace:
                row["host"] = pace.last
            return row

        setup = read()
        check(
            setup["image"] == image
            and setup["fixture"] == digest(source)
            and setup["duck_sha"] == DUCK_SHA,
            "mismatched guest",
        )
        print(setup, flush=True)
        control = ask("q12", "zero", 32)
        boundary = [ask("q12", "zero", n) for n in (36, 37)]
        print("Q12 rejected 32 and 36 MiB. Matched at 37 MiB.", flush=True)
        log = {
            "fixture": fixture,
            "setup": setup,
            "control": control,
            "boundary": boundary,
            "lookup": sizes,
            "reps": reps,
            "warmup": [],
            "rows": [],
        }
        rng = random.Random(125601)
        trace = dest.with_suffix(".partial")
        with trace.open("xb") as events:
            for rep in range(reps + 1):
                order = list(QUERIES)
                rng.shuffle(order)
                for name in order:
                    engines = ["zero", "duckdb"]
                    if (rep + list(QUERIES).index(name)) % 2:
                        engines.reverse()
                    for engine in engines:
                        row = ask(name, engine)
                        row["rep"] = rep
                        log["rows" if rep else "warmup"].append(row)
                        events.write(encode(row) + b"\n")
                        events.flush()
                        print(
                            rep,
                            name,
                            engine,
                            round(row["wall_ns"] / 1e6, 2),
                            "ms",
                            flush=True,
                        )
    with dest.open("xb") as f:
        f.write(gzip.compress(encode(log), mtime=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    p = parser.add_subparsers(dest="mode", required=True)
    init = p.add_parser("prepare")
    init.add_argument("directory", type=Path)
    init.add_argument(
        "--reuse", type=Path, help="earlier, verified SF1 LINEITEM directory"
    )
    run = p.add_parser("run")
    run.add_argument("directory", type=Path)
    run.add_argument("output", type=Path)
    run.add_argument("--reps", type=int, default=5)
    opts = parser.parse_args()
    if opts.mode == "prepare":
        prepare(opts.directory, opts.reuse)
    else:
        collect(opts.directory, opts.output, opts.reps)
