"""Canonical schedule and user-visible traffic accounting. No network imports."""

from itertools import product
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "benchmarks/results/elastic"
TAGS = ("zi", "di", "zs", "ds")
NAMES = ("selective", "rare", "absent", "distinct", "near64", "far64")
READ_BLOCKS = ("quick", "census", "many", "model")


def read_grid(block):
    """Indexed GET-only work. No all-range controls in the live schedule."""
    if block == "quick":
        for i, case in enumerate(("absent", "rare", "selective")):
            for tag in TAGS[:2] if i % 2 == 0 else ("di", "zi"):
                yield case, 4, tag, 1, "direct", "raw"
    elif block in ("census", "many"):
        case = "selective" if block == "census" else "distinct"
        for w in (1, 2):
            for tag in TAGS[:2] if w == 1 else ("di", "zi"):
                yield case, w, tag, 1, "direct", "raw"
        for rep in (1, 2, 3):
            for tag in TAGS[:2] if rep % 2 else ("di", "zi"):
                for mode in ("direct", "disk") if (rep % 2) == (tag == "zi") else ("disk", "direct"):
                    yield case, 4, tag, rep, mode, "raw"
                if case == "distinct":
                    yield case, 4, tag, rep, "direct", "zlib1"
        if block == "census":
            for case, tag, mode in product(("rare", "absent"), TAGS[:2], ("direct", "disk")):
                yield case, 4, tag, 1, mode, "raw"
    elif block == "model":
        for case, tag in product(("near64", "far64"), TAGS[:2]):
            yield case, 4, tag, 1, "direct", "raw"
    else:
        raise ValueError("unknown read study")


def by_read(rows):
    out = []
    for mode, codec in (("direct", "raw"), ("disk", "raw"), ("direct", "zlib1")):
        group = [r for r in rows if r["handoff"] == mode and r["codec"] == codec]
        for item in summarize(group):
            batch = [r for r in group if all(item[k] == r[k] for k in ("case", "tag", "readers"))]
            item.update(
                handoff=mode,
                codec=codec,
                piped=median(r["pipe_body_bytes"] for r in batch),
                assignments=median(r["request_bytes"] for r in batch),
                local=median(sum(v.get("write", 0) for v in r["local_io"].values()) for r in batch),
            )
            out.append(item)
    return out


def grid(block):
    # Wider and narrower waves have different numbers of durable checkpoints.
    # Pair engines at every width and alternate the order on successive runs.
    if block == "census":
        for w in (1, 2, 4):
            if w == 1:
                for case in ("rare", "absent"):
                    for tag in TAGS[:2]:
                        yield case, w, tag, 1
            for rep in (1, 2, 3):
                for tag in ("zi", "di") if (rep + (w == 2)) % 2 else ("di", "zi"):
                    yield "selective", w, tag, rep
    elif block == "scan":
        for tag in ("ds", "zs"):
            yield "selective", 4, tag, 1
    elif block == "many":
        for w in (1, 2, 4):
            for rep in (1, 2, 3) if w == 4 else (1,):
                for tag in ("di", "zi") if (rep + (w == 2)) % 2 else ("zi", "di"):
                    yield "distinct", w, tag, rep
        for tag in TAGS[2:]:
            yield "distinct", 4, tag, 1
    elif block == "model":
        for w in (1, 4):
            for name in ("near64", "far64"):
                for tag in ("zi", "di") if (name == "near64") == (w == 1) else ("di", "zi"):
                    yield name, w, tag, 1
    else:
        raise ValueError("unknown study")


def encoding_grid(block):
    if block not in ("pack", "small"):
        raise ValueError("expected a transport comparison")
    for rep in (1, 2, 3) if block == "pack" else (1,):
        for tag in ("zi", "di") if rep % 2 else ("di", "zi"):
            for codec in ("raw", "zlib1") if (rep % 2) == (tag == "zi") else ("zlib1", "raw"):
                yield ("distinct" if block == "pack" else "selective"), 4, tag, rep, codec


def window_grid():
    # One clustered control per engine and two scattered pairs in
    # opposite order. The worker count and all task limits stay fixed.
    for name, rep in (("far64", 1), ("near64", 1), ("far64", 2)):
        for tag in ("zi", "di") if rep == 1 else ("di", "zi"):
            for size in (1, 6) if (tag == "zi") == bool(rep % 2) else (6, 1):
                yield name, 4, tag, rep, size


def by_window(rows):
    out = []
    for case, tag, size in product(("near64", "far64"), TAGS[:2], (1, 6)):
        data = sorted(
            (r for r in rows if (r["case"], r["tag"], r["index_window"]) == (case, tag, size)),
            key=lambda r: r["rep"],
        )
        if data:
            out.append(
                {
                    "case": case,
                    "tag": tag,
                    "window": size,
                    "peak": max(r["index_peak"] for r in data),
                    "ms": [round(r["ns"] / 1e6, 2) for r in data],
                    "select_ms": [round(r["selection_ns"] / 1e6, 2) for r in data],
                    "gets": data[0]["index_gets"],
                    "bytes": data[0]["index_bytes"],
                }
            )
    return out


def by_encoding(rows):
    return {codec: summarize([r for r in rows if r["codec"] == codec]) for codec in ("raw", "zlib1")}


def serial_times(rows):
    out = []
    for case, tag in product(("selective", "rare"), TAGS[:2]):
        trials = sorted((r for r in rows if r["case"] == case and r["tag"] == tag), key=lambda r: r["rep"])
        if trials:
            times = [round(r["ns"] / 1e6, 2) for r in trials]
            http = trials[0]["http"]
            out.append(
                {
                    "case": case,
                    "tag": tag,
                    "times": times,
                    "ms": median(times),
                    "total": http["data_bytes"] + http["index_bytes"],
                    "gets": http["data_gets"] + http["index_gets"],
                }
            )
    return out


def recovered(doc):
    r = doc["recovered"]
    return {
        "restored": r["restored"],
        "launched": r["launched"],
        "reread": r["traffic"]["data"]["rx"],
        "planned": r["data_bytes"],
        "replay_data": doc["replay"]["traffic"].get("data", {}).get("rx", 0),
        "retries": doc["retry"]["retries"],
    }


def traffic(row):
    meter = row["traffic"]

    def rx(k):
        return meter.get(k, {}).get("rx", 0)

    def tx(k):
        return meter.get(k, {}).get("tx", 0)

    def size(k):
        return rx(k) + tx(k)

    data = rx("data")
    index = rx("index")
    control = sum(size(k) for k in ("head", "job", "page"))
    tasks = size("task")
    extra = tx("part") + rx("part") + tasks + index + control
    return {
        "data": data,
        "index": index,
        "task": tasks,
        "up": tx("part"),
        "down": rx("part"),
        "sync": control,
        "total": data + extra,
        "ratio": round((data + extra) / row["data_bytes"], 5) if row["data_bytes"] else None,
        "partial_ratio": round(row["partial_bytes"] / row["data_bytes"], 5) if row["data_bytes"] else None,
        "gets": sum(x["get"] for x in meter.values()),
        "puts": sum(x["put"] for x in meter.values()),
        "retries": sum(x["retries"] for x in meter.values()),
        "control_ms": round(sum(meter.get(k, {}).get("ns", 0) for k in ("head", "job", "page")) / 1e6, 1),
    }


def summarize(rows):
    out = []
    for case in NAMES:
        for w, tag in product((1, 2, 4), TAGS):
            matches = sorted(
                (r for r in rows if (r["case"], r["readers"], r["tag"]) == (case, w, tag)),
                key=lambda r: r["rep"],
            )
            if not matches:
                continue
            times = [round(r["ns"] / 1e6, 2) for r in matches]
            median_ms = median(times)
            sample = min(matches, key=lambda r: abs(r["ns"] / 1e6 - median_ms))
            out.append(
                {
                    "case": case,
                    "readers": w,
                    "tag": tag,
                    "ms": round(median_ms, 2),
                    "times": times,
                    "traffic": traffic(sample),
                    "tasks": sample["tasks"],
                    "index_gets": sample["index_gets"],
                    "files": sample["files"],
                    "rows": sample["answer"]["rows"],
                    "planned": sample["data_bytes"],
                    "partial": sample["partial_bytes"],
                }
            )
    return out
