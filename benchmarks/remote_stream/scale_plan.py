"""Check the complete ordered file stream against the fixture definition.
The plan-only run deliberately has no SQL answer. The optional replay
rebuilds the DuckDB oracle and checks the digest of an executed dense query.
"""

import argparse
import json
import tempfile
from collections import Counter
from hashlib import sha256
from pathlib import Path

from bench import session, trial
from model import CASES, flags_at, reference, template
from query import Options
from r2_pages import Directory, Local, check, read_ticket, write_ticket


def expected(n, files):
    h = sha256()
    for i, k in enumerate(flags_at(n)):
        h.update(i.to_bytes(8, "little") + files[k] + (15).to_bytes(8, "little"))
    return h.hexdigest()


def replay(area, result, out):
    prev = json.loads((area / "reference.json").read_text())
    n = prev["files"]
    hist = Counter(flags_at(n))
    blobs = {}
    with tempfile.TemporaryDirectory() as tmp:
        for label in hist:
            data = template(label)[0]
            (Path(tmp) / f"{label}.parquet").write_bytes(data)
            blobs[label] = sha256(data).digest()
        ref = reference(hist, Path(tmp), n)
    check(
        prev["rows"] == ref["rows"] and all(ref["cases"][k] == v for k, v in prev["cases"].items()),
        "model replay changed",
    )
    signature = expected(n, blobs)
    check(
        result["files"] == n and result["groups"] == n * 4 and result["plan_sha"] == signature,
        "wrong dense sequence, identity or bit set",
    )
    if "answer" in result:
        check(result["answer"] == ref["cases"][result["case"]]["answer"], "different dense result")
    write_ticket(out, dict(ref, dense_sha=signature))
    print("verified replay of", n, "files and", n * 4, "row groups")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--area", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--replay", type=Path)
    a = p.parse_args()
    if a.replay:
        return replay(a.area, json.loads(a.replay.read_text()), a.out)
    pin = read_ticket(a.area / "pin")
    d = Directory(Local(a.area / "objects"), pin)
    n = d.count
    tpl = sorted(set(flags_at(n)))
    files = {name: bytes.fromhex(d.locate(i, template=True)[0].sha) for i, name in enumerate(tpl)}
    opts = Options(engine="plan", reads=n, frame=64, data_mib=32768, index_window=1)
    with session(a.area / "pin") as s:
        result = trial(s, CASES["dense"].sql, opts)
    check(
        result["files"] == result["planned_gets"] == n
        and result["groups"] == 4 * n
        and result["plan_sha"] == expected(n, files),
        "incomplete dense plan",
    )
    write_ticket(a.out, result)
    print(
        "checked",
        n,
        result["groups"],
        result["host_kib"],
        result["index_gets"],
        result["index_bytes"],
        result["ns"] / 1e9,
    )


if __name__ == "__main__":
    main()
