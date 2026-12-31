"""Measure actual Iceberg commit-to-ticket latency with one coalescing wakeup slot."""

import argparse
from multiprocessing import get_context
from pathlib import Path
from time import monotonic_ns, sleep

from ice_catalog import replace
from ice_guest import guest
from ice_writer import Writer, export
from query import rss
from r2_pages import Directory, check, digest, encode
from writer_data import Lake
from writer_fixture import TABLE, catalog, make, path_for, physical

START = 4097
BATCHES = (("paced", 96, 20), ("burst", 96, 0))


def put(root, raw):
    path = path_for(root, digest(raw))
    with path.open("xb") as f:
        check(f.write(raw) == len(raw), "short append")
    return path.as_uri()


def producer(root, start, n, rate, begin, ready, done, report):
    commits = []
    try:
        other = catalog(root).load_table(TABLE)
        wait = (begin - monotonic_ns()) / 1e9
        check(wait >= 0, "cold startup missed deadline")
        sleep(wait)
        for i in range(n):
            path = put(root, physical(start + i + 1))
            if rate:
                wait = begin + i * 1_000_000_000 // rate - monotonic_ns()
                if wait > 0:
                    sleep(wait / 1e9)
            other.add_files([path], check_duplicate_files=False)
            committed = monotonic_ns() - begin
            commits.append(
                dict(seq=other.current_snapshot().sequence_number, commit=committed)
            )
            # Drop every fifth notification, including delayed commits.
            if (i + 1) % 5:
                ready.set()
        report.write_bytes(encode(commits))
    finally:
        done.set()
        ready.set()


def stream(root, t, writer, out, start, mode, n, rate):
    ctx = get_context("spawn")
    ready, done = ctx.Event(), ctx.Event()
    published = []
    report = out / (mode + ".json")
    # Exclude module/cold launch from pacing. The two independent
    # processes share only a single coalescing event, never an inventory.
    begin = monotonic_ns() + 2_000_000_000
    worker = ctx.Process(
        target=producer, args=(root, start, n, rate, begin, ready, done, report)
    )
    worker.start()
    try:
        total = 0
        last = None
        while True:
            if not ready.wait(0.2):
                check(worker.is_alive() or done.is_set(), "producer disappeared")
                check(monotonic_ns() - begin < 180_000_000_000, "update deadline")
            ready.clear()
            finished = done.is_set()
            before = monotonic_ns()
            t.refresh()
            pin, c = writer.publish(t)
            export(out / ("pin-" + pin["identity"]["snapshot"]), pin)
            elapsed = monotonic_ns()
            if not c.get("noop"):
                total += c["opened"]
                check(
                    c["opened"] == c["snapshots"] == c["events"] == c["dirty_slots"],
                    "unexpected change",
                )
                published.append(
                    dict(
                        visible=elapsed - begin,
                        service_ns=elapsed - before,
                        seq=pin["identity"]["sequence"],
                        stats=c,
                    )
                )
            last = pin
            if finished:
                break
    finally:
        worker.join(timeout=15)
        if worker.is_alive():
            worker.terminate()
            worker.join(timeout=5)
    check(worker.exitcode == 0, "producer failed")
    import json

    commits = json.loads(report.read_bytes())
    check(total == len(commits) == n, "did not converge")
    end = Directory(writer.lake, last)
    check(end.count == start + n, "wrong visible file count")
    for i in range(start + 1, start + n + 1):
        post = list(
            end.records("hits", lambda v, i=i: [r for r in v if r[0] <= -i <= r[1]])
        )
        check(
            len(post) == 1
            and post[0][1] == 1
            and end.locate(post[0][0])[0].sha == digest(physical(i)),
            "wrong key after sustained updates",
        )
    result = dict(
        mode=mode,
        target=rate,
        start=start,
        commits=commits,
        publications=published,
        dropped=n // 5,
        peak_kib=rss(),
    )
    check(result["peak_kib"] <= 384 * 1024, "memory threshold")
    return result, last


def run(base, report_dir):
    report_dir.mkdir(exist_ok=False, parents=True)
    report = {}
    with guest("build") as builder, guest("post") as folder:
        for mode, n, rate in BATCHES:
            root = base / mode
            out = report_dir / mode
            make(root, START, steps=())
            out.mkdir(exist_ok=False)
            t = catalog(root).load_table(TABLE)
            lake = Lake(out / "pages", root / "data")
            w = Writer(out / "state.sqlite", lake, builder, folder)
            original, _ = w.publish(t)
            count = START
            data, pin = stream(root, t, w, out, count, mode, n, rate)
            report[mode] = data
            print(
                mode,
                len(data["publications"]),
                data["publications"][-1]["visible"] / 1e9,
                flush=True,
            )
            count += n
        # A partial compaction of 32 scattered files must preserve other
        # physical identities, even if their dense ordinal changes.
        import pyarrow as pa
        import pyarrow.parquet as pq
        from writer_fixture import SCHEMA

        ordinals = [1 + j * 127 for j in range(32)]
        paths = {path_for(root, digest(physical(i))).as_uri() for i in ordinals}
        chosen = [x.file for x in t.scan().plan_files() if x.file.file_path in paths]
        buf = pa.BufferOutputStream()
        rows = [r for i in ordinals for r in ((i, 7, 1), (-i, -i, i))]
        pq.write_table(
            pa.table(list(map(list, zip(*rows, strict=True))), schema=SCHEMA),
            buf,
            row_group_size=2,
            compression="snappy",
            use_dictionary=True,
            store_schema=False,
        )
        raw = buf.getvalue().to_pybytes()
        replace(t, chosen, [put(root, raw)])
        start = monotonic_ns()
        t.refresh()
        final, c = w.publish(t)
        export(out / "final", final)
        c["visible_ns"] = monotonic_ns() - start
        check(
            c["data_bytes"] == len(raw) and c["retired"] == 32 and c["opened"] == 1,
            "excess compaction input",
        )
        for prev in (original, pin, final):
            directory = Directory(lake, prev)
            check(
                directory.count
                == (count - 31 if prev == final else count if prev == pin else START),
                "lost pin",
            )
            for j, i in enumerate(ordinals):
                matches = list(
                    directory.records(
                        "hits", lambda v, i=i: [r for r in v if r[0] <= -i <= r[1]]
                    )
                )
                check(
                    len(matches) == 1
                    and matches[0][1] == (1 << j if prev == final else 1),
                    "wrong updated bit",
                )
                check(
                    directory.locate(matches[0][0])[0].sha
                    == digest(raw if prev == final else physical(i)),
                    "wrong updated file",
                )
            check(
                len(
                    list(
                        directory.records(
                            "hits", lambda v: [r for r in v if r[0] <= 7 <= r[1]]
                        )
                    )
                )
                == directory.count,
                "hot key dropped",
            )
        report["partial"] = c
    (report_dir / "queue.json").write_bytes(encode(report))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.root.resolve(), args.out.resolve())
