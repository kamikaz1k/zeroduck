"""Exercise real Zstd scans, posting pruning and the native page boundary."""

import json
import subprocess
import sys
from pathlib import Path
from time import monotonic

from qa_driver import Budget, run
from qa_index import Catalog, spans
from qa_index_guest import fail
from qa_native import bind
from qa_oracle import compare, parse
from qa_wire import END, config, frame
from r2_pages import Local


def page_checks(root, lake, pin):
    directory = Catalog(lake, pin)
    obj, footer, groups = directory.file(0)
    rows, columns = groups[0]
    lo, hi, sha, optional, codec, pages = columns[0]
    ((header, size, plain, count, kind),) = pages
    payload = lake.span(obj, lo + header, hi, "data")
    assert codec == 2 and kind == 0 and count == rows and size == len(payload)

    def admit(tag, decoded):
        chunk = [lo, hi, sha, optional, tag, [[header, size, decoded, rows, kind]]]
        task = [0, obj.ref(), footer, [n for n, _ in groups], [[0, [chunk]]]]
        return spans(task, [1])

    assert admit(codec, plain) == [(obj, lo, hi)]
    fail(lambda: admit(3, plain), "integer")
    fail(lambda: admit(codec, (64 << 20) + 1), "integer")

    plan = bind(
        root, directory.header, "select count(region) from sales", monotonic() + 5
    )

    def scan(data, decoded=plain, tag=codec):
        # Reframe even the truncated payload so the outer lengths are valid.
        page = [0, len(data), decoded, rows, kind]
        chunk = [0, len(data), sha, optional, tag, [page]]
        block = frame(rows, [(1, chunk, data)])
        return subprocess.run(
            [root / "qa-exec"],
            input=plan + config(1, scratch=0) + block + END,
            capture_output=True,
            check=False,
            timeout=5,
        )

    valid = scan(payload)
    assert valid.returncode == 0 and valid.stdout
    for reason, result in (
        ("unknown codec", scan(payload, tag=3)),
        ("bad magic", scan(b"\0" + payload[1:])),
        ("truncated", scan(payload[:-1])),
        ("trailing garbage", scan(payload + b"x")),
        ("undersized", scan(payload, plain - 1)),
        ("oversized", scan(payload, plain + 1)),
    ):
        assert result.returncode == 2 and not result.stdout, (reason, result.returncode)


def main(root, folder):
    bundle = json.loads((folder / "codecs.json").read_bytes())
    lake, pin = Local(folder / "objects"), bundle["pin"]
    page_checks(root, lake, pin)
    for full in (False, True):
        budget = Budget(groups=32 if full else 4096, workers=2)
        for i, case in enumerate(bundle["cases"]):
            data, stats = run(root, lake, pin, case["sql"], budget, no_index=full)
            compare(parse(data, case["types"]), case)
            assert stats["source_groups"] == 8
            assert stats["groups"] == (4 if i == 1 and not full else 8)
            if i == 0 and full:
                assert stats["worker_spill"] and stats["merge_spill"]
    print(
        "Zstd passed eight DuckDB comparisons, admission and six malformed page checks"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
