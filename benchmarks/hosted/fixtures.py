"""Generate the frozen out-of-sample cases and an independent exact oracle."""
from collections import defaultdict
import decimal
import json
from pathlib import Path
import sys
import zipfile

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"single_node"))
from cases import digest, file_hash, require

UCI = "9f84b46ade8a2d8e1286ec4b2b6c2987a45a755c59f263be3b3b3d10dfbda3ff"
DAY = "SELECT count(DISTINCT day_label) FROM t;"
POWER = "SELECT count(*), sum(watts), count(watts), min(watts), max(watts) FROM t WHERE watts >= 1000;"
WATTS = "SELECT count(DISTINCT watts) FROM t;"
STAMP = "SELECT count(*) FROM t WHERE contains(decode(stamp_label), '2009');"
SCALAR = ("SELECT count(*), sum(f.reading), count(f.reading), min(f.reading), max(f.reading) "
          "FROM t f JOIN d ON f.station = d.ref_id;")
GROUP = ("SELECT d.band, count(*), sum(f.reading), count(f.reading) "
         "FROM t f JOIN d ON f.station = d.ref_id GROUP BY d.band ORDER BY 1;")
K = 65_537
N = 1_048_576


def case(name, layout, query, answers):
    canonical = "".join(",".join("NULL" if v is None else str(v) for v in row)+"\n" for row in answers)
    return dict(name=name, layout=layout, query=query, answer=digest(canonical.encode()), rows=len(answers))


def write(folder, name, table, codec="none", dictionary=False):
    p = folder / (name+".parquet")
    pq.write_table(table, p, compression=codec, use_dictionary=dictionary,
                   row_group_size=32_768, dictionary_pagesize_limit=1 << 20)
    # Every row of each representation must agree with the source columns.
    require(pq.read_table(p).equals(table), f"round trip {name}")
    return dict(file=p.name, sha=file_hash(p), bytes=p.stat().st_size, rows=len(table))


def meter(root, archive, layouts, cases):
    require(file_hash(archive)==UCI, "UCI source changed")
    draws, days, stamps = [], [], []
    with zipfile.ZipFile(archive) as z, z.open("household_power_consumption.txt") as f:
        require(f.readline().startswith(b"Date;Time;Global_active_power;"),"header")
        for line in f:
            day, clock, kw, _ = line.split(b";",3)
            draw = None
            if kw not in (b"",b"?"):
                value = decimal.Decimal(kw.decode("ascii"))*1000
                require(int(value)==value, "fractional watt")
                draw = int(value)
            draws.append(draw)
            days.append(day)
            stamps.append(day+b" "+clock)
    require(len(draws)==2_075_259 and None in draws, "unexpected meter data")
    high = [x for x in draws if x is not None and x>=1000]
    answers = [
        ("high",POWER,[(len(high),sum(high),len(high),min(high),max(high))]),
        ("distinct-watts",WATTS,[(len(set(draws)-{None}),)]),
        ("distinct-date",DAY,[(len(set(days)),)]),
        ("contains",STAMP,[(sum(b"2009" in s for s in stamps),)])]
    table=pa.table(dict(watts=pa.array(draws, pa.int32()), day_label=pa.array(days, pa.binary()),
                        stamp_label=pa.array(stamps, pa.binary())))
    print(len(table),"meter readings,",table["watts"].null_count,"NULL,",len(high),"high")
    for codec in ("snappy","zstd"):
        for use in (False,True):
            layout = codec+("-dict" if use else "-plain")
            parts=[]
            for i in range(8):
                start = i*len(table)//8
                batch = table.slice(start,(i+1)*len(table)//8-start)
                parts.append(write(root, f"{layout}-{i}",batch,codec,use))
            layouts[layout] = dict(facts=parts)
            cases.extend(case(key,layout,query,result) for key,query,result in answers)


def remap(key, kind):
    if kind=="dense": return key
    if kind=="span131072": return 2*key-(key==K-1)
    if kind=="span131073": return 2*key
    if kind.startswith("stride"): return int(kind[6:])*key+17
    return 65_537*key+17


def join_oracle(keys, values, dkeys, attrs):
    # Plain integer arithmetic on logical keys, independent of all three
    # SQL engines and of the physical remapping. SQL NULL never matches.
    buckets=defaultdict(list)
    for key,band in zip(dkeys,attrs,strict=True):
        if key is not None:
            buckets[key].append(band)
    groups=defaultdict(lambda:[0,0,0])
    lo,hi=10**9,-10**9
    for key,value in zip(keys,values,strict=True):
        for band in buckets.get(key,()):
            r = groups[band]
            r[0]+=1
            if value is not None:
                r[1]+=value
                r[2]+=1
                lo=min(lo,value)
                hi=max(hi,value)
    agg=[sum(r[i] for r in groups.values()) for i in range(3)]
    rows=[(k,count,total if defined else None,defined)
          for k,(count,total,defined) in sorted(groups.items(),key=lambda kv:(kv[0] is None,kv[0]))]
    return [(*agg,lo,hi)],rows


def joins(root, layouts, cases, spacing=False):
    for skew in ([False] if spacing else [False,True]):
        rng=np.random.default_rng(78421)
        key=rng.integers(0,K+3001,size=N).tolist()
        if skew:
            key=[v%23 if i%10 else v for i,v in enumerate(key)]
        key[::71]=[None]*len(key[::71])
        measure=[(i*71)%2001-1000 if i%43 else None for i in range(N)]
        dim=list(range(K))+[None]
        attr=[None if v is None or v%37==0 else v%23-11 for v in dim]
        if skew:
            dim+=list(range(0,K,3))
            attr+=[-7 for _ in range(0,K,3)]
        scalar,group=join_oracle(key,measure,dim,attr)
        kinds = [("skew",16)] if skew else [
            ("dense",16),("span131072",16),("span131073",16),("sparse",15),("sparse",16),("sparse",17)]
        maps={}
        if spacing:
            kinds=[(x,16) for x in ("dense","span131072","span131073","sparse",
                                     "stride3","stride257","stride65535","sorted","random")]
            values=np.random.default_rng(56571).choice(2**32,K+3001,replace=False).tolist()
            require(len(set(values))==K+3001, "mapping collision")
            maps=dict(sorted=sorted(values),random=values)
        for kind, pieces in kinds:
            layout=f"{kind}-{pieces}"
            def mapping(keys):
                lookup=maps.get(kind)
                return pa.array([None if x is None else (lookup[x] if lookup else remap(x,kind))
                                 for x in keys],pa.int64())
            dimension=pa.table(dict(ref_id=mapping(dim),band=pa.array(attr,pa.int32())))
            facts=pa.table(dict(station=mapping(key),reading=pa.array(measure,pa.int64())))
            parts=[]
            for i in range(pieces):
                start=N*i*i//(pieces*pieces)
                end=N*(i+1)**2//(pieces*pieces)
                parts.append(write(root, f"{layout}-{i:02}",facts.slice(start,end-start)))
            layouts[layout]=dict(facts=parts,dimension=write(root,f"{layout}-dim",dimension))
            cases.extend([case("scalar",layout,SCALAR,scalar),case("group",layout,GROUP,group)])
            print(layout,scalar[0],len(group))


def main():
    archive,root=map(Path,sys.argv[1:])
    root.mkdir(parents=True,exist_ok=False)
    layouts,cases={},[]
    spacing = str(archive)=="--spacing"
    if not spacing:
        meter(root,archive,layouts,cases)
    joins(root,layouts,cases,spacing)
    require(len(cases)==(18 if spacing else 30), "missing controls")
    report=dict(uci=None if spacing else UCI, layouts=layouts, cases=cases)
    (root/"catalog.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    main()
