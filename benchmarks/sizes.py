"""Measure packed Linux ARM64 files and reproduce the dashboard size series.

No reader is executed. v6 is retained only as a known-bad layout fixture.
"""
from argparse import ArgumentParser
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

from sql.report import FIRST, NEXT, BASE, WORKERS, RELEASE, DUCK
from sql.report import BOUNDED as JOINS, BUFFERED, DECODER, SHARED
from sql.joins.study import HASH, RANGE, REDUCED, ATTRIBUTE
from vm.retrospective import reader

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "benchmarks/results/sizes"
BINS = ROOT / ".build/runtime-bin"
# Selected prototypes preceding the numbered, single-table releases.
PROTOTYPES = [
    ("Probe", "Fixed single-column scan", "fixed-baseline"),
    ("Dynamic", "Variable page and row-group sizes", "dynamic-baseline"),
    ("Scan", "Footer statistics and pruning", "scan"),
    ("Orders", "Independent filter and measure with NULLs", "orders-v1"),
    ("Scalar", "Conditional selection over NULLs", "orders-scalar"),
    ("NEON", "Vectorized validity masks", "orders-neon"),
    ("Dict", "PLAIN and dictionary amounts", "orders"),
    ("Query", "Runtime selection of columns and predicate", "query"),
]
# The original SQL campaign and the join reader stages.
JOIN_FLAGS = {"Hash": ["--hash"], "Range": ["--dense"], "Reduce": ["--reduce"],
              "Groups": ["--attribute"], "Joins": ["--bounded"], "Buffered": ["--buffered"],
              "Decoder": ["--decoder"], "Shared": ["--shared"]}
SQL_BUILDS = [
    ("Bound", "SQL over a bound input table", "sql-first", FIRST),
    ("Files", "Original SQL with file lists", "sql-next", NEXT),
    ("Pages", "Page predicate shortcut and proof checks", "sql-proof", BASE),
    ("Workers", "Carry compound filters into workers", "sql-workers", WORKERS),
    ("SQL", "Compound filters before DISTINCT and LIKE '%'", "sql-release", RELEASE),
    ("Hash", "SQL inner joins with integer keys and grouped aggregates", "sql-join-hash", HASH),
    ("Range", "Scalar range checks and empty-file handling", "sql-join-dense", RANGE),
    ("Reduce", "Page reduction and selective key filters", "sql-join-reduce", REDUCED),
    ("Groups", "Direct group lookup for consecutive unique keys", "sql-join-attribute", ATTRIBUTE),
    ("Joins", "Direct lookup with missing keys in a bounded span", "sql-joins", JOINS),
    ("Buffered", "Row-group sharing, Snappy reuse and buffered join output", "sql-buffered", BUFFERED),
    ("Decoder", "One Zstandard decoder for both SQL paths", "sql-decoder", DECODER),
    ("Shared", "Shared decoder, metadata and formatting routines in the join kernel", "sql-shared", SHARED),
]
BRANCHES = [
    ("Join", "Key filter on a dimension table", "engine/join.hex"),
    ("Join by", "Group by an independent dimension attribute", "engine/join-by.hex"),
    ("CLI trial", "Alternate positional key storage", "experiments/direct-index-next.hex"),
    ("Session", "Persistent positional session", "experiments/channel-idle.hex"),
    ("Split ELF", "Separate constants and trap padding", "experiments/sql-separated.hex"),
]


def elf(raw):
    assert raw[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<H",raw,18)[0] == 183
    entry,phoff,shoff = struct.unpack_from("<QQQ",raw,24)
    stride,count,shsize,sections = struct.unpack_from("<HHHH",raw,54)
    assert stride == 56 and (not sections or shsize == 64)
    loads = []
    dynamic = False
    for i in range(count):
        t,f,off,addr,_,size,mem,_ = struct.unpack_from("<IIQQQQQQ",raw,phoff+stride*i)
        dynamic |= t == 3  # PT_INTERP
        if t == 1:
            assert off + size <= len(raw) and size <= mem
            assert not loads or loads[-1]["offset"]+loads[-1]["file_bytes"] <= off
            loads.append(dict(offset=off,file_bytes=size,flags=f,address=addr))
    assert any(p["flags"]&1 and p["address"] <= entry < p["address"]+p["file_bytes"] for p in loads)
    return dict(sha256=sha256(raw).hexdigest(), bytes=len(raw),
                mapped=sum(p["file_bytes"] for p in loads), segments=loads, interpreter=dynamic,
                symtab=any(struct.unpack_from("<I",raw,shoff+i*shsize+4)[0]==2 for i in range(sections)))


def source_bytes(path):
    # Read only. Offsets in the separated assembly-free image create holes
    # in R. Its size comes from the actual packed file, never the text length.
    raw = bytearray()
    for line in path.read_text().splitlines():
        text = line.partition(";")[0]
        if ":" in text:
            ruler,text = text.split(":",1)
            assert int(ruler,16) >= len(raw)
            raw.extend(bytes(int(ruler,16)-len(raw)))
        raw.extend(bytes.fromhex(text))
    return bytes(raw)


def archive():
    for name,feature,stem in PROTOTYPES:
        yield name,feature,"Prototype",ROOT/f"engine/{stem}.hex"
    with (ROOT/"benchmarks/milestones.tsv").open() as f:
        milestones = [r for r in csv.DictReader(f,delimiter="\t") if r["build"].startswith("v")]
    assert [r["build"] for r in milestones] == [f"v{i}" for i in range(1,48)]
    for i,r in enumerate(milestones,1):
        yield r["build"],r["change"],"Positional",reader(i)


def capture():
    """Optional on the original bench host. The normal audit needs no VM."""
    captured = {}
    for name,path,expected in [("DuckDB","duckdb",DUCK)] + [(a,c,d) for a,_,c,d in SQL_BUILDS]:
        rec = elf((BINS/path).read_bytes())
        assert rec["sha256"] == expected
        captured[name] = rec
    return captured


def repack():
    paths = [p for _,_,_,p in archive()] + [ROOT/p for _,_,p in BRANCHES]
    (ROOT/".build").mkdir(exist_ok=True)
    with TemporaryDirectory(dir=ROOT/".build") as folder:
        tmp = Path(folder)
        for name, flags in JOIN_FLAGS.items():
            joined = tmp/(name+".hex")
            joined.write_bytes(subprocess.check_output(["bash", ROOT/"engine/sql/join/source.sh", *flags]))
            paths.append(joined)
        for p in paths:
            r = subprocess.check_output([ROOT/".tools/zero","pack","--file",p,"--out",tmp/"file"])
            raw = (tmp/"file").read_bytes()
            assert raw == source_bytes(p) and json.loads(r)["sha256"] == "sha256:"+sha256(raw).hexdigest(), p
    print("Checked",len(paths),"ZeroLang packer outputs without executing any of them")


def snapshot():
    records = json.loads((OUT/"binaries.json").read_text())
    duck = records["DuckDB"]
    assert duck["sha256"] == DUCK and duck["interpreter"] and duck["symtab"]
    assert (duck["bytes"],duck["mapped"]) == (75508568,57009392)
    for rec in records.values():
        end = 0
        for p in rec["segments"]:
            assert 0 <= end <= p["offset"] < p["offset"]+p["file_bytes"] <= rec["bytes"]
            end = p["offset"]+p["file_bytes"]
        assert sum(p["file_bytes"] for p in rec["segments"]) == rec["mapped"]
    rows,extra = [],[]
    def add(name,feature,group,p,rec=None):
        if rec is None:
            rec = elf(source_bytes(p))
        assert not rec["interpreter"]
        entry = dict(name=name,feature=feature,group=group,bytes=rec["bytes"],mapped=rec["mapped"],
                     sha256=rec["sha256"],source=p.relative_to(ROOT).as_posix())
        if group == "Separate":
            extra.append(entry)
            return
        # Two historical headers cover slightly less than their files.
        # Count only the ELF-declared extents in the second view.
        assert rec["bytes"]-rec["mapped"] == {"v3":256,"v6":8}.get(name,0), name
        entry["delta"] = rec["bytes"]-rows[-1]["bytes"] if rows else None
        rows.append(entry)
    for args in archive():
        add(*args)
    for name,feature,_,check in SQL_BUILDS:
        rec = records[name]
        assert rec["sha256"] == check
        if name in JOIN_FLAGS:
            script = ROOT/"engine/sql/join/source.sh"
            src = subprocess.check_output(["bash", script, *JOIN_FLAGS[name]], text=True)
            raw = bytes.fromhex(" ".join(line.partition(";")[0] for line in src.splitlines()))
            assert elf(raw) == rec
            add(name,feature,"SQL",script,rec)
            continue
        proofdir = ROOT/"benchmarks/results/sql"
        source = {"Bound":"bringup/bound-check.log","Files":"bringup/archive-check.log",
                  "Pages":"proofs.json","Workers":"worker-proofs.json","SQL":"release-proofs.json"}[name]
        assert check in (proofdir/source).read_text()
        if check == RELEASE:
            raw = source_bytes(ROOT/"engine/sql/reader.hex")+source_bytes(ROOT/"engine/sql/frontend.hex")
            assert elf(raw) == rec
        add(name,feature,"SQL",proofdir/source,rec)
    for name,feature,p in BRANCHES:
        add(name,feature,"Separate",ROOT/p)
    assert len(rows)==68 and len({r["name"] for r in rows})==len(rows)
    v47 = next(r for r in rows if r["name"]=="v47")
    assert rows[-9]["bytes"]-v47["bytes"] == 56+20+8192
    assert [r["delta"] for r in rows[-8:]] == [4096+5016*4, 120*4, 56*4, 148*4, 28*4, 0, -4172, -4200]
    assert rows[0]["bytes"]==456 and v47["bytes"]==48740 and rows[-1]["bytes"]==74204
    return dict(rows=rows,extra=extra,duck=duck,version="2.0.1")


def table(s):
    buf = io.StringIO(newline="")
    out = csv.writer(buf,lineterminator="\n")
    out.writerow(["build","track","change","bytes","delta_bytes","duckdb_bytes","duckdb_over_zeroduck",
                  "mapped_file_bytes","duckdb_mapped_file_bytes","mapped_ratio","sha256","source"])
    d = s["duck"]
    for r in s["rows"]+s["extra"]:
        out.writerow([r["name"],r["group"],r["feature"],r["bytes"],r.get("delta"),d["bytes"],
                      f'{d["bytes"]/r["bytes"]:.5f}',r["mapped"],d["mapped"],f'{d["mapped"]/r["mapped"]:.5f}',
                      r["sha256"],r["source"]])
    return buf.getvalue()


def checked():
    data = snapshot()
    assert table(data) == (OUT/"history.csv").read_text(), "Regenerate the packed size table"
    return data


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--repack",action="store_true",help="Check source measurements with the ZeroLang packer")
    parser.add_argument("--capture",action="store_true",help="Refresh the SQL and DuckDB measurements on the bench host")
    parser.add_argument("--write",action="store_true",help="Refresh the CSV after checking the inputs")
    args = parser.parse_args()
    if args.repack:
        repack()
    if args.capture:
        OUT.mkdir(parents=True,exist_ok=True)
        (OUT/"binaries.json").write_text(json.dumps(capture(),indent=2)+"\n")
    if args.write:
        (OUT/"history.csv").write_text(table(snapshot()))
    data = checked()
    print(len(data["rows"]),"milestones and",len(data["extra"]),"side builds. SQL",
          data["rows"][-1]["bytes"],"bytes, DuckDB CLI",data["duck"]["bytes"],"bytes")
