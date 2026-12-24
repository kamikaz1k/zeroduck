"""Validate the diagnostic records. All timed SQL runs use other executables."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2]/"results/sql-join-profile"
LOAD = 0x400000
KERNEL = 61104
IMAGE = 82928


def parse(source):
    rows = iter(source)
    for line in rows:
        tag, case, mode, probe, rep, n = line.split()
        assert tag == "run" and (
            (mode in ("files", "groups") and probe in ("time", "pc")) or
            (mode in ("old", "new") and probe == "column"))
        records = int(n)//16
        assert int(n) == records*16 and records >= 54
        markers = defaultdict(dict)
        hits = Counter()
        while records:
            pid, arg = map(int, next(rows).split())
            assert pid > 0
            if arg <= 3:
                assert records >= 3 and arg not in markers[pid]
                stamp, hz = map(int, next(rows).split())
                sec, ns = map(int, next(rows).split())
                assert stamp > 0 and hz > 0 and sec >= 0 and 0 <= ns < 10**9
                markers[pid][arg] = (stamp, hz, sec*10**9 + ns)
                records -= 3
            else:
                tagged = probe == "column"
                assert probe != "time" and LOAD+176 <= arg < LOAD+IMAGE+16*tagged
                assert arg%4 <= 2*tagged
                hits[pid, arg-LOAD] += 1
                records -= 1
        assert len(markers) == 9
        parent, = [pid for pid in markers if 0 in markers[pid]]
        assert all(pid in markers for pid, _ in hits)
        first, freq, _ = markers[parent][0]
        last = markers[parent][3][0]
        spans = []
        for pid, events in markers.items():
            assert set(events) == ({0, 3} if pid == parent else {1, 2})
            (start, hz, before), (end, hz2, after) = (events[t] for t in sorted(events))
            assert hz == hz2 == freq and first <= start < end <= last and before < after
            spans.append((start-first, end-first, after-before))
        yield (case, mode, probe, int(rep)), freq, sorted(spans), hits, parent


def summarize(path, root, rounds, columns=False):
    samples = Counter()
    run_set = set()
    workers = []
    for key, hz, spans, hits, parent in parse(path.open()):
        assert key not in run_set
        run_set.add(key)
        case, mode, probe, rep = key
        if probe == "time":
            for i, (start, end, cpu) in enumerate(spans):
                workers.append((case, mode, rep, i, hz, start, end, cpu))
        for (pid, offset), count in hits.items():
            role = "parent" if pid == parent else "worker"
            if columns:
                samples[case, mode, role, offset & ~3, offset%4] += count
            else:
                samples[case, mode, role, offset] += count
    cases = [line.split()[0] for line in (HERE.parent/"cases.tsv").read_text().splitlines()]
    cases += ["random-total-gap", "supplier-total-gap"]
    if columns:
        cases += ["random-key-dense", "supplier-key-dense"]
    modes, probes = (("old", "new"), ("column",)) if columns else (("files", "groups"), ("time", "pc"))
    assert run_set == {(case, mode, probe, r) for case in cases for mode in modes
                       for probe in probes for r in range(1, rounds+1)}
    root.mkdir(parents=True, exist_ok=True)
    if not columns:
        with (root/"workers.csv").open("w") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow("case,mode,rep,worker,hz,start_tick,end_tick,cpu_ns".split(","))
            writer.writerows(workers)
    with (root/("columns.csv" if columns else "pc.csv")).open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["case","mode","role","file_offset",*(["descriptor"] if columns else []),"samples"])
        for entry, count in sorted(samples.items()):
            writer.writerow((*entry, count))
    print(len(run_set), "verified queries,", len(workers), "process spans,", sum(samples.values()), "samples")


if __name__ == "__main__":
    summarize(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), "--columns" in sys.argv[4:])
