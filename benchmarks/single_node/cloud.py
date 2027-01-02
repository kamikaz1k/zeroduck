"""Package and replay native GitHub-hosted ARM64 measurements."""
import argparse
import gzip
import json
from pathlib import Path

from audit import OUTPUT, check_inventory, pack
from cases import EN, digest, require
from report import LABELS, matrix, summary

CLOUD = OUTPUT.parent / "hosted"
RAW = CLOUD / "recordings"
ROUTES = {"entry4":"Public command control", "all4":"New process", "all1":"New process",
          "request1":"Session #1", "open4":"Session #2", "request3":"Session #3",
          "request4":"Session #4", "extra4":"Additional scans"}
REPO = "https://github.com/kamikaz1k/zeroduck"
# Only this byte-identical historical recording used the Text launcher.
PRE_SPARSE = "7607883b8f9e8ea3598e81025779037e10390f49c12da40c439c040cbdeccc03"


def describe(row):
    host = row["host"]
    link = f'{REPO}/actions/runs/{host["run"]}/attempts/{host["attempt"]}'
    engines = list(EN) + (["launcher"] if "launcher" in row["startup"]["cold"] else [])
    values = []
    for name, label in ROUTES.items():
        if name not in row["lanes"]:
            continue
        lane = row["lanes"][name]
        for suite, totals in lane["totals"].items():
            if suite == "probe":
                continue
            values.append((f'{label} · {lane["cpus"]} CPU · {LABELS[suite]}',
                           lambda e,t=totals: f'{t[e]["wall"]/1000:.3f}' if e in t else "—"))
    versions = row["policy"]["versions"]
    return "\n\n".join([
        f'## {row["id"]} · {host["model"]}',
        f'[Run {host["run"]}, attempt {host["attempt"]}]({link}) · '
        f'[Source {host["commit"][:8]}]({REPO}/tree/{host["commit"]}) · '
        f'GitHub {host["label"]}, image {host["image"]}, four CPUs, 5 GiB, swap off. '
        f'DuckDB {versions["duck"]}, {versions["ice"]}. '
        f'{row["checked"]:,} verified results on {row["files"]} local inputs ({row["bytes"]/2**30:.2f} GiB).',
        matrix("Bytes or median ms", engines, [
            ("ELF bytes", lambda e:str(row["images"][e]["bytes"]) if e in EN else "same ZeroDuck ELF"),
            ("Cold to first open", lambda e:f'{row["startup"]["cold"][e]["open"][0]:.3f}'),
            ("Cold to process exit", lambda e:f'{row["startup"]["cold"][e]["wall"][0]:.3f}'),
            ("Cached to first open", lambda e:f'{row["startup"]["fresh"][e]["open"][0]:.3f}'),
            ("Cached to process exit", lambda e:f'{row["startup"]["fresh"][e]["wall"][0]:.3f}')]),
        matrix("Sum of per-query medians (seconds)", engines, values),
        "Cold covers private executable, scripts where applicable and probe data in Linux’s page cache. "
        "Session requests share one connection per query, engine and round. Request 1 includes "
        "initialization still pending at submission. ZeroDuck’s prompt starts the reader each time. "
        + ("The separate command control uses absolute paths. A dash means the launcher was unmeasured."
           if "launcher" in engines else "All startup and new-process times use native binaries.")
    ])


def decode(content, latest=False):
    data = json.loads(gzip.decompress(content))
    require(data["schema"]==2, "expected hosted recording")
    row = summary(data, latest=latest)
    row.update(receipt=digest(content))
    return row


def save(content, out, run=None):
    row = decode(content, latest=True)
    if run is not None:
        require(row["host"]["run"] == run, "unexpected workflow run")
    out.mkdir(parents=True, exist_ok=True)
    target = out / (row["id"]+".json.gz")
    with target.open("xb") as f:
        f.write(content)
    return row


def replay():
    history = []
    records = sorted(RAW.glob("*.json.gz"))
    require(records, "no hosted recordings")
    for p in records:
        content = p.read_bytes()
        legacy = digest(content)==PRE_SPARSE
        if legacy:
            check_inventory(json.loads(gzip.decompress(content))["inventory"], True, 4)
        row = decode(content, latest=p==records[-1] and not legacy)
        require(row["id"]+".json.gz" == p.name, "timestamp mismatch")
        history.append(row)
    return history


def outputs(history):
    title = ("# Native Linux ARM64 comparisons\n\n"
             "[Method and rerun instructions](../../hosted/README.md) · "
             "[Machine-readable history](history.json) · [Raw recordings](recordings/)\n\n"
             "Each section is one complete run on its own VM. Hardware and image versions "
             "can change between runs. Keep the Apple guest results separate.")
    text = "\n\n".join([title, *(describe(row) for row in reversed(history))]) + "\n"
    return {CLOUD/"history.json":json.dumps(history,indent=2,ensure_ascii=False)+"\n",
            CLOUD/"README.md":text}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    tasks = p.add_mutually_exclusive_group(required=True)
    tasks.add_argument("--package", type=Path, metavar="DIR")
    tasks.add_argument("--record", type=Path, metavar="FILE")
    tasks.add_argument("--check", action="store_true")
    p.add_argument("--out",type=Path)
    p.add_argument("--run",type=int)
    a = p.parse_args()
    if a.package:
        require(a.out, "package needs an output directory")
        raw = json.dumps(pack(a.package,2),separators=(",",":")).encode()
        print(describe(save(gzip.compress(raw,mtime=0),a.out)))
        return
    if a.record:
        require(a.run, "specify the verified GitHub run number with --run")
        save(a.record.read_bytes(), RAW, a.run)
    history = replay()
    for path, body in outputs(history).items():
        if a.check:
            require(path.read_text()==body, f"stale report {path}")
        else:
            path.write_text(body)
    print(f'{len(history)} hosted run(s), {history[-1]["checked"]} verified timings in the latest.')


if __name__ == "__main__":
    main()
