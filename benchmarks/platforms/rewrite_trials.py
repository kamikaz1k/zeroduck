"""S12 local recovery drills. No production credentials, live scans or remote deletion."""

import argparse
import gzip
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from design import comparison
from direct_lab import deployment
from fixtures_lab import Publisher
from lab import LAB
from query_job import definition
from r2_pages import check, encode
from rewrite_evidence import schedule, verify
from rewrite_source import CASE, History

sys.path.append(str(Path(__file__).resolve().parents[1] / "census"))
from ice_retention import Retention


def query(pin, engine, width, scan=False):
    spec = definition(
        pin,
        CASE.sql,
        readers=width,
        batch=1,
        groups=256,
        index_window=4,
        case=CASE if engine == "duckdb" else None,
        codec="zlib1",
        scan=scan,
    )
    spec["options"].update(data_mib=16, reads=64, index_gets=64, index_mib=2)
    return spec


def trial(call, h, engine, width, sweep):
    pin = h.advance("initial")
    spec = query(pin, engine, width)
    fresh = call(dict(action="control", spec=spec))
    registry = Retention()

    def register(stage):
        r = h.receipts[stage]
        return registry.register(r["root"], r["pages"])

    initial = register("initial")
    with registry.pin(initial):
        pause = call(dict(action="drill", spec=spec))
        check(pause["paused"]["exclusive"], "disk ownership")
        for action in ("append", "compact", "substitute", "delete"):
            with registry.activity():
                h.advance(action)
                register(action)
        changes = h.retention()
        for stage in ("initial", "append", "compact", "substitute"):
            registry.expire(h.receipts[stage]["root"])
        all_pages = set().union(*registry.roots.values())
        mark = lambda n: registry.mark(all_pages, n, 5)
        check(not mark(0).obsolete, "premature sweep")
        stale = mark(6)
        with registry.activity():
            pass
        try:
            registry.confirm(stale, all_pages, 7, 5)
        except ValueError:
            pass
        else:
            raise ValueError("stale sweep allowed")
        held = registry.confirm(mark(8), all_pages, 9, 5)
        resumed = call(dict(proceed=True))
    check(mark(10).obsolete == held, "skipped grace period")
    released = registry.confirm(mark(16), all_pages, 17, 5)
    changes["retention"] = dict(
        held=sorted(held), released=sorted(released), stale_rejected=True, removed=0
    )
    check(
        fresh["answer"] == resumed["answer"] == h.receipts["initial"]["answer"],
        "wrong snapshot after restart",
    )
    controls = []
    if sweep:
        # Full scans on tiny synthetic local files only. The old pin must
        # still work even after the final rewrite has committed.
        for stage, p in h.pins.items():
            for control in ("zero", "duckdb"):
                for scan in (False, True):
                    other = query(p, control, 2, scan=scan)
                    r = call(dict(action="control", spec=other))
                    check(r["answer"] == h.receipts[stage]["answer"], "bad independent sweep")
                    controls.append(dict(stage=stage, spec=comparison(other), r=r))
    print(
        h.seed,
        engine,
        width,
        fresh["answer"]["rows"],
        "IDs",
        resumed["restored"],
        "reused",
        resumed["retries"],
        "repeats",
        resumed["interrupted"]["scratch"],
        "spill B at kill",
        flush=True,
    )
    return dict(**changes, spec=comparison(spec), fresh=fresh, resumed=resumed, controls=controls)


def experiment(out):
    staged = out.with_suffix(".unverified.gz")
    check(not out.exists() and not staged.exists(), "new receipt required")
    archive = dict(rows=[])
    with deployment("emulator", retained=True) as (call, nodes):
        archive["nodes"] = nodes
        with TemporaryDirectory(dir=LAB) as tmp:
            folder = Path(tmp)
            pub = Publisher(folder / "objects")
            for i, (seed, engine, width, sweep) in enumerate(schedule()):
                h = History(folder / f"table-{i}", pub, seed)
                archive["rows"].append(trial(call, h, engine, width, sweep))
                h.catalog.engine.dispose()
    with staged.open("xb") as f:
        f.write(gzip.compress(encode(archive), mtime=0))
    print(verify(archive), flush=True)
    staged.rename(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    experiment(p.parse_args().out)
