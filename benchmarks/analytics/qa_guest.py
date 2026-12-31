"""Run on Linux ARM64. No DuckDB library or fixture writer needed."""

import json
import struct
import sys
import tempfile
from pathlib import Path
from subprocess import PIPE, run
from time import monotonic

from qa_native import Stream, bind
from qa_oracle import compare, parse
from qa_wire import frame, routing, schema
from test_bind import suite


def types(plan):
    """Check the bound output schema separately from the CSV values."""
    columns = []
    keys, measures = struct.unpack_from("<QQ", plan, 24)
    for i in range(keys + measures):
        kind, _, field = struct.unpack_from("<QQQ", plan, 256 + i * 64 + 32)
        dtype = {0: None, 1: "INTEGER", 2: "BIGINT", 3: "VARCHAR"}[field]
        columns.append(
            {0: dtype, 21: "BIGINT", 22: "HUGEINT", 23: dtype, 24: dtype, 25: "DOUBLE"}[kind]
        )
    return columns


def main(root, data):
    def native(buf):
        p = run([root.resolve() / "qa-bind"], input=buf, stdout=PIPE, timeout=3, check=False)
        return p.returncode, p.stdout

    suite(native)
    fixture = json.loads((data / "tests.json").read_bytes())
    header = schema("sales", fixture["fields"], 1)
    files = [((data / item["name"]).read_bytes(), item["groups"]) for item in fixture["files"]]
    queries = rows = spills = 0
    with tempfile.TemporaryDirectory() as folder:

        def stream(plan, mode, cap, disk=8 << 20, output=8 << 20):
            return Stream(
                root,
                plan,
                mode,
                capacity=cap,
                scratch=disk,
                output=output,
                folder=folder,
                deadline=monotonic() + 10,
            )

        def frames(p, item):
            raw, groups = item
            ids, _ = routing(p)
            for n, chunks in groups:
                yield frame(
                    n, [(j, chunks[j - 1], raw[chunks[j - 1][0] : chunks[j - 1][1]]) for j in ids]
                )

        def query(sql, cap, reverse, disk=8 << 20, output=8 << 20, expected=None):
            p = bind(root, header, sql, monotonic() + 5)
            if expected is not None:
                assert types(p) == expected, (sql, types(p), expected)
            usage = [0, 0]
            with stream(p, 2, cap, disk, output) as merger:
                for item in reversed(files) if reverse else files:
                    with stream(p, 1, cap, disk) as scan:
                        for part in frames(p, item):
                            scan.send(part)
                        merger.partial(scan.finish())
                        usage[0] += scan.spill
                out = merger.finish()
                usage[1] += merger.spill
            return out, usage

        for i, case in enumerate(fixture["cases"]):
            for cap, reverse in [(4096, False), (16, True)]:
                try:
                    out, used = query(case["sql"], cap, reverse, expected=case["types"])
                    rows += compare(parse(out, case["types"]), case)
                    queries += 1
                    spills += int(all(used))
                    if cap == 4096:
                        assert not any(used)
                    if cap == 16 and i == 1:
                        assert all(used), used
                except Exception:
                    print("failed", i, cap, case["sql"], file=sys.stderr)
                    raise
        assert spills >= 3 and not list(Path(folder).iterdir())

        def reject(fn, msg):
            try:
                fn()
            except ValueError as exc:
                assert msg in str(exc), exc
                return
            raise AssertionError("expected rejection")

        for sql in (
            "select price * 8 from sales",
            "select revenue+2147483647 from sales",
            "select price - 9223372036854775807 from sales",
        ):
            reject(lambda sql=sql: query(sql, 16, False), "rejected")
        reject(lambda: query(fixture["cases"][1]["sql"], 2, False, 0), "capacity")
        reject(lambda: query(fixture["cases"][1]["sql"], 2, False, 1000), "capacity")
        reject(lambda: query(fixture["cases"][1]["sql"], 4096, False, output=8), "capacity")
        p = bind(root, header, "select region from sales", monotonic() + 2)
        part = next(frames(p, files[0]))

        def malformed(mode, buf):
            with stream(p, mode, 16) as scan:
                scan.send(buf)
                scan.finish()

        fail = "rejected"
        for raw in [
            part[:-5],
            part[:16] + bytes(4) + part[20:],
            part[:32] + bytes([255]) * 4 + part[36:],
            part[:44] + bytes([255]) * 4 + part[48:],
        ]:
            reject(lambda raw=raw: malformed(1, raw), fail)
        reject(lambda: malformed(2, struct.pack("<QQQ", 64, 1, 58) + bytes(56)), fail)
        assert not list(Path(folder).iterdir())
    print(f"{queries} complete answers, {rows} output rows, {spills} cases spilled in both stages")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
