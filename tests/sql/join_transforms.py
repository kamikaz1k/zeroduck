"""Generate equivalent join problems. The oracle never sees the physical IDs."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

import pyarrow as pa
import pyarrow.parquet as pq

from sparse_layout import CLASH, LABEL_CLASH

LOW, HIGH = -(1 << 63), (1 << 63)-1
K = 37
N = K+5  # five fact-only keys
SEED = 395035


def layouts():
    rng = Random(SEED)
    yield "dense", list(range(N))
    yield "negative", [i-K for i in range(N)]
    yield "high", [HIGH-i for i in range(N)]
    for start in (-(1<<46),1<<46):
        yield f"translated-{start}", [start+i for i in range(N)]
    for span in (131071,131072,131073):
        yield f"width-{span}", [*(range(K-1)), span-1, *range(span,span+N-K)]
    for stride in (65535,65537,1<<26,1<<32,1<<54):
        yield f"stride-{stride}", [17+i*stride for i in range(N)]
    # Two absent keys share the last bucket with five present keys.
    yield "wrap", [*CLASH[1:6], *range(K-5), CLASH[0], CLASH[6], -1, -2, -3]
    yield "endpoints", [LOW,HIGH,*range(N-2)]
    yield "permuted", [rng.randint(LOW,HIGH) for _ in range(N)]


def oracle(rows, dim, grouped):
    lookup = defaultdict(list)
    for k, label in dim:
        if k is not None:
            lookup[k].append(label)
    groups = defaultdict(list)
    for k, measure in rows:
        for label in lookup.get(k, ()):
            groups[label if grouped else None].append(measure)
    result = []
    for label, values in sorted(groups.items(),key=lambda pair:(pair[0] is None,pair[0])):
        good = [m for m in values if m is not None]
        totals = [len(values),sum(good) if good else None,len(good),
                  min(good,default=None),max(good,default=None)]
        row = ([label] if grouped else [])+totals
        result.append(",".join("NULL" if v is None else str(v) for v in row)+"\n")
    assert result
    return sha256("".join(result).encode()).hexdigest(), len(result)


def generate(root):
    root.mkdir()
    rng = Random(SEED)
    # Unique first-file extrema, null-only group, mixed dictionary
    # frequencies, misses and a hot key. No dependence on Parquet order.
    rows = [(0, HIGH), (0, LOW), (None, 201), (1, None)]
    for i in range(3401):
        k = None if i%37 == 0 else 0 if i%4 == 0 else rng.randrange(N)
        rows.append((k, None if k==1 or i%11 == 0 else (i*97)%201-100))
    labels = [None, 0, *LABEL_CLASH, 0, None, -23, 88]
    unique = [(k,-777 if k==1 else labels[k%len(labels)]) for k in range(K)] + [(None,42)]
    uniform = unique*3
    # The duplicate key's extra labels can agree or disagree. Filtering
    # this key away must restore the fast path *after* dimension selection.
    uneven = [*uniform, (2,0), (2,None)]
    dimensions = {"unique":unique, "uniform":uniform, "uneven":uneven}
    base = {}
    cases = []
    files = {}

    def put(name, data, codec, version, dictionary, reverse):
        fields = list(data.items())
        if reverse:
            fields.reverse()
        table = pa.table({key:pa.array(col,pa.int64()) for key,col in fields})
        pq.write_table(table, root/name, row_group_size=113, compression=codec,
                       data_page_version=version, use_dictionary=dictionary)
        files[name] = sha256((root/name).read_bytes()).hexdigest()

    for i,(layout, mapping) in enumerate(layouts()):
        assert len(mapping)==len(set(mapping))==N and LOW<=min(mapping)<=max(mapping)<=HIGH
        pieces = (1,15,16,17)[i%4]
        # Change order, aliases, schema, page layout, codec and file boundaries
        # independently of the logical answer. Keep extrema in the first file.
        suffix = "_x" if i%2 else ""
        fk, val, dk, attr = (s+suffix for s in ("item", "amount", "ref_id", "band"))
        fact, dim = ("src","ref") if i%3 else ("f","b")

        def encode(k):
            return mapping[k] if k is not None else None

        def parquet(name, data, index):
            codec = ("none","snappy","zstd")[index%3]
            put(name,data,codec,("1.0","2.0")[index%2],index%4<2,i%2)

        physical = rows[:4] + rng.sample(rows[4:],len(rows)-4)
        splits = []
        # Exercise both sides of the scheduler switch with the same
        # shuffled rows, first-file extrema and key transform.
        for count in ((15,16,17) if layout=="stride-65537" else (pieces,)):
            paths = []
            for part in range(count):
                start = len(rows)*part**2//count**2
                end = len(rows)*(part+1)**2//count**2
                block = physical[start:end]
                name = f"{layout}-{count}-f{part}.parquet"
                parquet(name,{fk:[encode(k) for k,_ in block], val:[m for _,m in block]},i+part)
                paths.append(name)
            splits.append(paths)
        for name, data in dimensions.items():
            shuffled = rng.sample(data,len(data))
            parquet(f"{layout}-{name}.parquet",
                    {dk:[encode(k) for k,_ in shuffled],attr:[v for _,v in shuffled]},i)
        where = f" WHERE {dim}.{dk} <> {mapping[2]}"
        both = f" WHERE {fact}.{fk} IS NOT NULL AND {fact}.{fk} <> {mapping[2]}"
        for shape, source, predicate in (
            ("unique","unique",""), ("uniform","uniform",""), ("uneven","uneven",""),
            ("filtered","uneven",where), ("compound","unique",both),
        ):
            data = dimensions[source]
            if predicate:
                data = [(k,a) for k,a in data if k!=2]
            for grouped in (False,True):
                col, band = f"{fact}.{val}", f"{dim}.{attr}"
                q = "SELECT "+(band+", " if grouped else "")
                q += f"count(*), sum({col}), count({col}), min({col}), max({col})"
                q += f" FROM t {fact} JOIN d {dim} ON {fact}.{fk} = {dim}.{dk}"+predicate
                if grouped:
                    q += f" GROUP BY {band} ORDER BY {band} ASC NULLS LAST"
                name = shape+("/group" if grouped else "/scalar")
                answer = oracle(rows,data,grouped)
                assert base.setdefault(name,answer) == answer
                for paths in splits:
                    cases.append(dict(key=f"{layout}/{len(paths)}/{name}", paths=paths,
                                      dimension=f"{layout}-{source}.parquet",template=q,
                                      sha=answer[0],rows=answer[1]))
    assert len(cases)==180 and len(base)==10
    # At capacity every key gets a separate output reference. Compare
    # every returned group including the last one. One more build key
    # must fail cleanly on the two ZeroDuck images. Both references run it.
    for size in (131072,131073):
        keys = [LOW, *range(3,3*(size-1),3), HIGH]
        values = list(range(size))
        fact,dim = f"limit-{size}-f.parquet",f"limit-{size}-d.parquet"
        for name, key, column in ((fact,"fk","amount"),(dim,"dk","grp")):
            pq.write_table(pa.table({key:keys,column:values}),root/name,compression="none",
                           use_dictionary=False,row_group_size=32768)
            files[name] = sha256((root/name).read_bytes()).hexdigest()
        for grouped in (False,True):
            sql = "SELECT "+("b.grp, " if grouped else "")+"count(*), sum(f.amount), count(f.amount), "
            sql += "min(f.amount), max(f.amount) FROM t f JOIN d b ON f.fk=b.dk"
            if grouped:
                sql += " GROUP BY b.grp ORDER BY 1"
            answer,n = oracle(zip(values,values),zip(values,values),grouped)
            cases.append(dict(key=f"limit-{size}/"+("group" if grouped else "scalar"),paths=[fact],
                              dimension=dim,template=sql,sha=answer,rows=n,limit=size>131072))
    assert len({c["key"] for c in cases}) == 184
    (root/"transforms.json").write_text(json.dumps(dict(seed=SEED,files=files,cases=cases))+"\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    generate(Path(sys.argv[1]))
