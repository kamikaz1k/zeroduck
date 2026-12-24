"""Reduce the independent QEMU profiles. No emulator time enters a latency score."""
from argparse import ArgumentParser
from collections import Counter
import ast
import csv
from hashlib import sha256
import io
import json
import lzma
from pathlib import Path
from statistics import median
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
BENCH = ROOT / "benchmarks"
sys.path.insert(0, str(BENCH))
from sizes import elf
from sql.joins.study import LABELS

HERE = BENCH/"footprint"
RESULTS = BENCH/"results"
OUT = RESULTS/"footprint"
NATIVE = RESULTS/"sql-joins"
SINGLES = {"taxi": "Taxi · filtered aggregate", "lineitem": "Lineitem · filtered aggregate",
           "adcount": "ClickBench · ad filter", "URL": "ClickBench · nonempty URL"}
CASES = {**SINGLES, **{"join-"+name: "Join · "+label for name,label in LABELS.items()}}
NAMES = {"sql":"Joins", "duck":"DuckDB", "old":"SQL"}
FILES = json.loads((RESULTS/"sizes/binaries.json").read_text())
EXE = {key:next(s for s in FILES[name]["segments"] if s["flags"] & 1) for key,name in NAMES.items()}
SCANS = ("taxi","lineitem","adcount","URL")
EARLY = set(SCANS) | {"join-"+key for key in ("supplier1","nation1","small-groups","random-groups","ordered-groups")}
ARCHIVE = OUT/"traces.json.xz"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def images():
    """Read the tables of this specific ELF after verifying its measured digest."""
    raw = (ROOT/".build/runtime-bin/duckdb").read_bytes()
    assert elf(raw) == FILES["DuckDB"]
    shoff, = struct.unpack_from("<Q", raw, 40)
    stride,n,i = struct.unpack_from("<HHH",raw,58)
    sections = list(struct.iter_unpack("<IIQQQQIIQQ", raw[shoff:shoff+n*stride]))
    names = sections[i][4]
    def label(k):
        return raw[names+k:raw.index(0,names+k)].decode("ascii")
    return {label(k):length for k,t,flags,addr,off,length,*_ in sections if t!=8 and length}


def noncode():
    """Use the same audited literal ranges as the ELF layout checks."""
    def value(path, name):
        return next(stmt.value for stmt in ast.parse((ROOT/path).read_text()).body
                    if isinstance(stmt,ast.Assign) and getattr(stmt.targets[0],"id",None)==name)
    body = value("verification/reader/layout.py","LITERALS")
    sql = value("verification/reader/layout.py","SQL")
    class ExpandSQL(ast.NodeTransformer):
        def visit_BinOp(self,node):
            assert isinstance(node.op,ast.Add) and node.left.id=="SQL"
            return ast.Constant(ast.literal_eval(sql)+ast.literal_eval(node.right))
    intervals = list(ast.literal_eval(ExpandSQL().visit(body)))
    extra = ast.literal_eval(value("tests/sql/join_layout.py","DATA"))
    for area,start in [("j",57008),("k",61104)]:
        shift = (start-176)//4
        intervals.extend((a+shift,b+shift) for a,b in extra[area])
    assert all(0<=a<b and b<=c for (a,b),(c,_) in zip(intervals,intervals[1:]))
    return set(range(44)) | {44+i for a,b in intervals for i in range(a,b)}


def manifest(tag):
    if tag in SINGLES:
        _,sql,paths = next(row for row in csv.reader((RESULTS/"sql/archive.tsv").read_text().splitlines(),
                                                      delimiter="\t") if row[0]==tag)
        ans = next(line.split("\t")[1] for line in (BENCH/"sql/cases.tsv").read_text().splitlines()
                   if line.startswith(tag+"\t"))
        return sql, paths.split()+[""], ans
    key = tag[5:]
    joins = BENCH/"sql/joins"
    _,kind,dim,sql = next(line.split("\t") for line in (joins/"cases.tsv").read_text().splitlines()
                          if line.startswith(key+"\t"))
    ans = dict(line.split() for line in (joins/"answers.txt").read_text().splitlines())[key]
    if kind=="hits":
        paths = sorted(f"hits/{i}.parquet" for i in range(100))
    elif kind=="taxi":
        paths = [f"taxi/{i:02}.parquet" for i in range(1,13)]
    elif kind=="lineitem":
        paths = [f"/tmp/holdout/balanced/{i:02}.parquet" for i in range(12)]
    else:
        paths = [f"{kind}-{i}.parquet" for i in range(10 if kind.startswith("sf") else 8)]
    return sql,paths+[dim+".parquet"],ans


def encode(path, engine):
    """Lossless runs of equally popular consecutive instruction addresses."""
    records,workers,other = [],[],None
    base = EXE[engine]["address"]
    prev = 0
    for row in path.read_text().splitlines():
        event,k,value = row.split(",")
        n = int(value)
        if event=="worker":
            workers.append([int(k),n])
        elif event=="outside":
            assert other is None
            other = n
        else:
            assert event=="pc" and other is not None
            i,r = divmod(int(k,16)-base,4)
            assert not r and i>=prev and n>0
            if records and i==prev and records[-1][2]==n:
                records[-1][1] += 1
            else:
                records.append([i-prev,1,n])
            prev = i+1
    return {"workers":workers,"external":other,"runs":records,"sha256":digest(path)}


def capture(raw):
    record = dict(sections=images(), sources={f.name:digest(f) for f in HERE.iterdir()
                  if f.name in ("count.c","trace.sh","control.sh","calibrate.c","calibrate.sh")},
                  images={k:FILES[name]["sha256"] for k,name in NAMES.items()},
                  calibration={mode:(raw/(mode+".test")).read_text() for mode in ("full","window")},
                  cases={})
    for tag in CASES:
        sql,paths,ans = manifest(tag)
        runs = record["cases"][tag] = []
        for trial in ((1,2) if tag in EARLY else (3,4)):
            folder = raw/f"p{trial}"
            assert (folder/(tag+".sql")).read_text() == sql
            assert (folder/(tag+".files")).read_text().splitlines()==paths, tag
            run = {}
            for key in NAMES if tag in SINGLES else ("sql","duck"):
                response = folder/f"{tag}.{key}.answer"
                assert digest(response)==ans
                run[key] = encode(folder/f"{tag}.{key}.csv",key)
            runs.append(run)
    return record


def stats(profile, key, skip, verify=False):
    first = EXE[key]["address"]
    hist, join = Counter(), Counter()
    rows = profile["workers"]
    other = profile["external"]
    assert 1<=len(rows)<=128 and len({i for i,v in rows})==len(rows) and min(v for i,v in rows)>0
    assert other>0 if key=="duck" else (other==0 and len(rows)==9)
    if verify:
        h = sha256()
        for i,v in rows:
            h.update(f"worker,{i},{v}\n".encode())
        h.update(f"outside,0,{other}\n".encode())
    pos = 0
    for gap,n,v in profile["runs"]:
        pos += gap
        assert gap>=0 and n>0 and v>0 and (pos+n)*4<=EXE[key]["file_bytes"]
        if key!="duck":
            assert skip.isdisjoint(range(pos,pos+n))
            for label,start,stop in (("plan",57008,61104),("kernel",61104,82576)):
                w = max(0,min(pos+n,stop//4)-max(pos,start//4))
                join[label] += w*v
                join[label+"_pcs"] += w
        hist[v] += n
        if verify:
            for i in range(pos,pos+n):
                h.update(f"pc,{first+4*i:x},{v}\n".encode())
        pos += n
    if verify:
        assert profile["sha256"] == h.hexdigest()
    inside = sum(n*v for v,n in hist.items())
    assert inside>0 and sum(v for i,v in rows) == inside + other
    def hot(percent):
        left = (percent*inside + 99)//100
        count = 0
        for v,n in sorted(hist.items(), reverse=True):
            if n*v>=left:
                return count+(left+v-1)//v
            count += n
            left -= n*v
        raise AssertionError
    return dict(sites=sum(hist.values()),once=hist[1],hot50=hot(50),hot90=hot(90),hot99=hot(99),
                main=inside,external=other,total=inside+other,**join)


def native_times(tag):
    """Re-read the wall clocks, previously collected without QEMU."""
    single = tag in SINGLES
    name = tag if single else tag[5:]
    prefix = NATIVE/("bounded-controls/archive-pairs" if single else "repeat/joins")
    runs = []
    for direction in ("forward","reverse"):
        pairs = {}
        base = Path(str(prefix)+"-"+direction)
        log = base.with_suffix(".log").read_text().splitlines()
        sql,_,ans = manifest(tag)
        assert "text "+name+" "+sha256(sql.encode()).hexdigest()+"  -" in log
        assert "answer "+name+" "+ans in log
        for engine in ("sql","duck"):
            assert any(x.startswith(FILES[NAMES[engine]]["sha256"]+"  ") for x in log)
        for row in csv.DictReader(base.with_suffix(".csv").read_text().splitlines()):
            if row["case"]!=name or row["round"]=="0": continue
            run = pairs.setdefault(int(row["round"]),{})
            assert row["engine"] not in run and int(row["us"])>0
            run[row["engine"]] = int(row["us"])
        assert sorted(pairs)==list(range(1,9 if single else 13))
        assert all(set(p)=={"sql","duck"} for p in pairs.values())
        runs += list(pairs.values())
    return {"pairs":len(runs),"ratio":median(p["duck"]/p["sql"] for p in runs),
            **{key:median(p[key] for p in runs) for key in ("sql","duck")}}


def summarize(record, verify=False):
    assert record["images"]=={k:FILES[name]["sha256"] for k,name in NAMES.items()}
    assert record["sources"]=={name:digest(HERE/name) for name in
                               ("count.c","trace.sh","control.sh","calibrate.c","calibrate.sh")}
    for mode,counts in (("full",[36016,36016,10]),("window",[36000,36000,8])):
        test = [s.split(",") for s in record["calibration"][mode].splitlines()]
        assert sum(k=="worker" for k,i,v in test)==9
        assert [int(v) for k,i,v in test if k=="pc"]==counts
        assert sum(int(v) if k=="worker" else -int(v) for k,i,v in test)==0
    du = FILES["DuckDB"]
    sec = record["sections"]
    rx = EXE["duck"]["file_bytes"]
    assert rx==sum(sec[k] for k in (".fini",".init",".plt",".plt.got",".text"))+24
    noexec = noncode()
    size = dict(duck=du["bytes"],sql=FILES["Joins"]["bytes"],mapped=du["mapped"],
                symbols=sec[".strtab"]+sec[".symtab"],rx=rx,
                unwind=sum(sec[k] for k in (".eh_frame",".eh_frame_hdr",".gcc_except_table")),
                code=FILES["Joins"]["bytes"]-4*len(noexec))
    assert size["code"]==79884 and len(record["cases"])==len(CASES)==22
    cases = {}
    for tag,label in CASES.items():
        runs = record["cases"][tag]
        assert len(runs)==2
        keys = ("sql","duck","old") if tag in SINGLES else ("sql","duck")
        assert all(set(row)==set(keys) for row in runs)
        data = [{k:stats(row[k],k,noexec,verify) for k in keys} for row in runs]
        for row in data:
            if tag in SINGLES:
                assert row["sql"]["kernel"]==0 and row["sql"]["plan_pcs"]==16
                assert row["sql"]["plan"]==(204 if tag in ("taxi","lineitem") else 36)
                assert row["old"]["plan"]==row["old"]["kernel"]==0
            else:
                assert row["sql"]["kernel"]>0
        means = {k:{field:median(r[k][field] for r in data) for field in data[0][k]} for k in keys}
        cases[tag]=dict(label=label, native=native_times(tag), avg=means, trials=data)
    return dict(sizes=size, cases=cases)


def csv_text(s):
    out = io.StringIO()
    wr = csv.writer(out,lineterminator="\n")
    fields = "sites once hot50 hot90 hot99 main external total plan_pcs plan kernel_pcs kernel".split()
    wr.writerow(["case","trace","image",*fields,"native_median_us","native_paired_ratio"])
    for key,row in s["cases"].items():
        for i,trial in enumerate(row["trials"],1):
            for engine,values in trial.items():
                pair = row["native"]
                wr.writerow([key,i,engine,*[values.get(f,"") for f in fields],
                             pair.get(engine,""),round(pair["ratio"],6) if engine!="old" else ""])
    return out.getvalue()


def checked(verify=False,source=OUT):
    archive = source/ARCHIVE.name
    with lzma.open(archive,"rt") as f:
        rec = json.load(f)
    if verify:
        assert digest(archive)==(source/"traces.sha256").read_text().split()[0]
        path = ROOT/".build/runtime-bin/duckdb"
        if path.is_file():
            assert images()==rec["sections"]
    data = summarize(rec,verify)
    assert json.loads((source/"summary.json").read_text())==data
    assert (source/"counts.csv").read_text()==csv_text(data)
    return data


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--capture",type=Path,help="directory containing raw trace.sh output")
    ap.add_argument("--out",type=Path,default=OUT)
    args = ap.parse_args()
    if not __debug__: sys.exit("Enable assertions")
    if args.capture:
        record = capture(args.capture)
        data = summarize(record,True)
        dest = args.out
        dest.mkdir(parents=True,exist_ok=True)
        archive = dest/ARCHIVE.name
        with lzma.open(archive,"wt",preset=4) as f:
            json.dump(record,f,separators=(",",":"))
        (dest/"traces.sha256").write_text(digest(archive)+"  "+archive.name+"\n")
        (dest/"summary.json").write_text(json.dumps(data,indent=2)+"\n")
        (dest/"counts.csv").write_text(csv_text(data))
    data = checked(True,args.out)
    print("case                     DuckDB / ZeroDuck    user instructions    native paired time")
    for tag,row in data["cases"].items():
        z,d = (row["avg"][k] for k in ("sql","duck"))
        print(f'{tag:23} {d["sites"]/z["sites"]:6.1f}x distinct PCs {d["total"]/z["total"]:7.3f}x'
              f'             {row["native"]["ratio"]:7.3f}x')
    print("22 queries, 96 profiles and two calibrations verified")


if __name__=="__main__":
    main()
