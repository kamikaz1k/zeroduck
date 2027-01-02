"""Exercise the number of file *occurrences* without producing a forest of files.

Two local one-row Parquet files. Only the final two occurrences match.
The checked column has a single physical posting per row. No time score.
"""

import argparse
import csv
import errno
import hashlib
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from contextlib import chdir
from pathlib import Path

SQL = "SELECT SUM(id) FROM t WHERE id=7"
SIZES = (65534, 65535, 65536)
PATHS = (1023, 1024, 1025, 4094, 4095, 4096)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs(n):
    if not 2 <= n <= 65536:
        raise ValueError("expected 2 to 65536 file occurrences")
    return ["a.parquet"] * (n - 2) + ["b.parquet"] * 2


def path_trial(n):
    # Give every engine the exact same raw name. Do not normalize the
    # separators with pathlib. An independent open isolates the OS limit.
    label = "b.parquet"
    path = "." + "/" * (n - len(label) - 1) + label
    assert len(os.fsencode(path)) == n
    try:
        with open(path, "rb") as fh:
            assert fh.read() == Path(label).read_bytes()
    except OSError as exc:
        if exc.errno != errno.ENAMETOOLONG:
            raise
        return path, False
    return path, True


def guest(root, folder):
    from qa_driver import Budget, run
    from r2_pages import Local

    def answer(binary, names, listing, cwd):
        command = [folder / binary, "--sql", SQL]
        if listing:
            command.extend(["8192", "160", "/tmp"])
            body = (str(len(names)) + "\n" + "\n".join(names) + "\n").encode()
        else:
            command.extend(["--scratch-mib", "160", "--", *names])
            body = b""
        try:
            proc = subprocess.run(command, input=body, cwd=cwd, capture_output=True, timeout=150)
        except OSError as exc:
            if exc.errno == 7:
                return {"error": "OS argument limit"}
            raise
        if proc.returncode:
            if proc.returncode != 2 or proc.stdout:
                raise RuntimeError(f"{binary} returned {proc.returncode} with {len(proc.stdout)} bytes")
            return {"error": "reader declined (status 2)"}
        return {"sum": int(proc.stdout)}

    lake = Local(folder / "objects")
    with tempfile.TemporaryDirectory() as local:
        # Avoid a separate VirtioFS round trip for every repeated open.
        for name in ("a.parquet", "b.parquet"):
            shutil.copyfile(folder / name, Path(local) / name)
            assert digest(Path(local) / name) == digest(folder / name)
        with chdir(local):
            for size in PATHS:
                raw, ok = path_trial(size)
                print(json.dumps(dict(size=size, linux_open=ok,
                      cli=answer("zeroduck", [raw, raw], False, local),
                      file_list=answer("zeroduck-stream-wide", [raw, raw], True, local))), flush=True)
        for n, pin in json.loads((folder / "pins.json").read_bytes()):
            names = inputs(n)
            data, stats = run(root, lake, pin, SQL, Budget(workers=1, memory_mib=512))
            result = dict(n=n, zeroduck=dict(sum=int(data), groups=stats["groups"],
                          index_gets=stats["index_gets"], data_gets=stats["data_gets"],
                          index_bytes=stats["index_bytes"], data_bytes=stats["data_bytes"]),
                          cli=answer("zeroduck", names, False, local),
                          file_list=answer("zeroduck-stream-wide", names, True, local))
            print(json.dumps(result), flush=True)


def study(sizes, ice, out):
    from functools import lru_cache
    import duckdb
    import pyarrow as pa
    import pyarrow.parquet as pq
    from qa_codes import GUEST, producer
    from qa_native import verify
    from r2_pages import Local
    from qa_publish import publish
    from qa_capacity_report import source_digest
    from space import require_space

    base = Path(".build/vm-input").resolve()
    require_space(base, base, 1 << 30)
    root = base / "analytics"
    stamp = source_digest()
    results, pins, paths = [], [], []
    with (tempfile.TemporaryDirectory(dir=base, prefix="fan-in-") as tmp,
          duckdb.connect(config={"threads": 1, "memory_limit": "512MiB"}) as db):
        folder = Path(tmp)
        lake = Local(folder / "objects")
        db.execute("SET temp_directory=?", [str(folder / "duck-temp")])
        db.execute("SET max_temp_directory_size='160MiB'")
        for name, value in (("a.parquet", 0), ("b.parquet", 7)):
            pq.write_table(pa.table({"id": pa.array([value], pa.int32())}), folder / name,
                           compression="NONE", use_dictionary=False, write_statistics=False, store_schema=False)
        binaries = {}
        for path in (base.parent.parent / "bin/zeroduck", base.parent / "zeroduck-stream-wide"):
            shutil.copy(path, folder)
            binaries[path.name] = digest(folder / path.name)
        files = {name: digest(folder / name) for name in ("a.parquet", "b.parquet")}
        with chdir(folder):
            for size in PATHS:
                raw, ok = path_trial(size)
                try:
                    db.read_parquet([raw, raw]).create_view("t", replace=True)
                    assert db.execute(SQL).fetchall() == [(14,)]
                    duck = {"sum": 14}
                except duckdb.IOException as exc:
                    if ok or "No files found" not in str(exc):
                        raise
                    duck = {"error": "no files found"}
                query = SQL.replace("FROM t", f"FROM read_parquet(['{raw}','{raw}'])")
                proc = subprocess.run([ice, "--no-init", "--verify-files", "--workers", "1",
                                       "--memory", "512", "--temp", folder, "--mode", "csv", query],
                                      timeout=30, capture_output=True)
                if proc.returncode:
                    if ok or proc.returncode < 0 or proc.stdout or b"File name too long" not in proc.stderr:
                        raise RuntimeError("unexpected Iceblood file-open failure")
                    other = {"error": "file name too long"}
                else:
                    _, (value,) = csv.reader(io.StringIO(proc.stdout.decode()))
                    assert int(value) == 14
                    other = {"sum": 14}
                paths.append(dict(size=size, host_open=ok, duckdb=duck, iceblood=other))
        for n in sizes:
            names = inputs(n)
            print(f"Querying {n} paths on DuckDB", flush=True)
            db.read_parquet([str(folder / name) for name in names]).create_view("t", replace=True)
            rows = db.execute(SQL).fetchall()
            assert rows == [(14,)], rows
            statement = SQL.replace("FROM t", "FROM read_parquet([" + ",".join(map(repr, names)) + "])")
            (folder / "query.sql").write_text(statement + ";\n")
            print(f"Querying {n} paths on Iceblood", flush=True)
            proc = subprocess.run([ice, "--no-init", "--verify-files", "--workers", "1",
                                   "--memory", "512", "--temp", folder, "--mode", "csv",
                                   "--file", "query.sql"], cwd=folder, timeout=150, capture_output=True)
            if proc.returncode:
                if proc.returncode < 0 or proc.stdout:
                    raise RuntimeError(f"Iceblood returned {proc.returncode} with {len(proc.stdout)} bytes")
                other = dict(error=proc.stderr.decode(errors="replace").replace(str(folder), "<fixture>").splitlines()[0][:200])
            else:
                _, (value,) = csv.reader(io.StringIO(proc.stdout.decode()))
                other = dict(sum=int(value))
                assert other == {"sum": 14}, other
            results.append(dict(n=n, duckdb={"sum": 14}, iceblood=other,
                                input=hashlib.sha256("\n".join(names).encode()).hexdigest()))
        with producer(root) as codes:
            # Avoid 196,605 identical native producer launches. Only this
            # fixture memoizes exact (header, SQL, framed bytes). Every file
            # occurrence still goes through the publisher and Arrow witness.
            reuse = lru_cache(maxsize=2)(codes)
            files_raw = {name: (folder / name).read_bytes() for name in files}
            for n in sizes:
                print(f"Publishing {n} logical sources for indexed SQL", flush=True)
                pin, meta = publish(lake, (files_raw[name] for name in inputs(n)), "t", 1, reuse, folder=folder)
                assert meta["files"] == meta["groups"] == meta["rows"] == n
                pins.append([n, pin])
        (folder / "pins.json").write_text(json.dumps(pins))
        print("Querying the three Linux readers", flush=True)
        if platform.system() == "Linux":
            cmd = ["taskset", "-c", "0", sys.executable, "-B", "-S", __file__, "--guest", root, folder]
        else:
            cmd = ["container", "exec", "zerolang-parquet", "env",
                   "PYTHONPATH=/scripts/remote_stream:/scripts/movielens",
                   "taskset", "-c", "0", GUEST, "-B", "-S", "/scripts/analytics/qa_fan_in.py",
                   "--guest", "/inputs/analytics", "/inputs/" + folder.name]
        raw = subprocess.check_output(cmd, timeout=360)
        lines = raw.splitlines()
        for row, line in zip(paths, lines[:len(PATHS)], strict=True):
            result = json.loads(line)
            assert row["size"] == result["size"]
            row.update(result)
            for key in ("cli", "file_list"):
                assert "error" in row[key] or row[key]["sum"] == 14, row
        for row, line in zip(results, lines[len(PATHS):], strict=True):
            result = json.loads(line)
            assert row["n"] == result["n"]
            row.update(result)
            for key in ("cli", "file_list", "zeroduck"):
                assert "error" in row[key] or row[key]["sum"] == 14, row
        assert stamp == source_digest()
        report = dict(source=stamp, recipe=digest(Path(__file__)), sql=SQL, base_files=files,
                      duckdb=duckdb.__version__, pyarrow=pa.__version__, host=platform.system(),
                      iceblood_sha=digest(ice), image=verify(root), other_images=binaries,
                      policy=dict(workers=1, zeroduck_mib=512, duckdb_mib=512, iceblood_mb=512,
                                  iceblood_scratch="no CLI quota", timing=False),
                      cases=results, paths=paths)
        out.write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(results))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("checks require assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--iceblood", type=Path, default=os.environ.get("ICEBLOOD"))
    parser.add_argument("--guest", nargs=2, type=Path)
    parser.add_argument("--sizes", nargs="+", type=int, default=SIZES)
    args = parser.parse_args()
    if args.guest:
        guest(*args.guest)
    elif args.out and args.iceblood:
        study(args.sizes, args.iceblood.resolve(), args.out)
    else:
        parser.error("expected --out and --iceblood or ICEBLOOD")
