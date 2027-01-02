"""Independent integer aggregate oracles and Parquet cases for the native reader."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import sys

import pyarrow as pa
import pyarrow.parquet as pq

CAP = 1 << 17
LO, HI = -(1 << 63), (1 << 63) - 1


def result(rows):
    h = sha256()
    n = 0
    for row in rows:
        h.update((",".join("NULL" if x is None else str(x) for x in row) + "\n").encode())
        n += 1
    return {"sha": h.hexdigest(), "rows": n}


class Examples:
    def __init__(self, folder):
        self.root = folder
        self.files = {}
        self.cases = []

    def file(self, name, data, dictionary=False, codec="snappy", rg=32768, narrow=False):
        name += ".parquet"
        path = self.root/name
        assert name not in self.files
        t = pa.table({k: pa.array(v, pa.int32() if narrow else pa.int64()) for k, v in data.items()})
        pq.write_table(t, path, compression=codec, use_dictionary=dictionary, row_group_size=rg)
        assert pq.read_table(path).equals(t)
        self.files[name] = sha256(path.read_bytes()).hexdigest()
        return name

    def counts(self, name, parts, *, repeat=False, dictionaries=(), where="", keep=None,
               limits=(None, 10), inline=False, rg=32768, variants=False, narrow=False, key_filter=None):
        paths = []
        counts = Counter()
        for i, values in enumerate(parts):
            data = dict(k=values)
            if keep:
                data["flag"] = [keep(i, j) for j in range(len(values))]
            path = self.file(name+"-"+str(i), data, i in dictionaries,
                             "zstd" if i in dictionaries and i % 2 else "snappy", rg, narrow)
            paths.append(path)
            chosen = [k for j,k in enumerate(values) if (not keep or keep(i,j) == 1)
                      and (not key_filter or key_filter(k))]
            counts.update(chosen)
            if i == 0 and repeat:
                paths.append(path)
                counts.update(chosen)
        rows = sorted(counts.items(), key=lambda p: (-p[1], p[0] is None, p[0]))
        for limit in limits:
            sql = "SELECT k, count(*) n FROM t" + where + " GROUP BY 1 ORDER BY n DESC, 1"
            if limit is not None:
                sql += " LIMIT " + str(limit)
            spec = dict(paths=paths, groups=len(counts)-(None in counts))
            self.cases.append(dict(key=name+"/"+("all" if limit is None else str(limit)),
                                   sql=sql+";", **spec, **result(rows[:limit])))
            if variants and limit is None:
                for end, label in [("", "unordered"), (" ORDER BY n DESC", "ties")]:
                    self.cases.append(dict(key=name+"/"+label, sql=sql.split(" ORDER BY")[0]+end+";",
                                           order=label, **spec, **result(rows)))
            if inline and limit:
                query = sql.replace("FROM t ", "FROM read_parquet(["+
                                    ",".join("'"+p+"'" for p in paths)+"]) ")
                self.cases.append(dict(key=name+"/inline-"+str(limit), sql=query+";",
                                       **spec, **result(rows[:limit])))

    def grouped(self):
        # Same full key domain twice, rows spread across four files. The
        # final insert at G may be a repeat. NULL is never charged to G.
        for n, null in [(CAP-1,True), (CAP,False), (CAP,True), (CAP+1,False), (CAP+1,True)]:
            seq = list(range(n))*2
            seq.extend([i for i in range(8) for _ in range(i)])
            random.Random(913315).shuffle(seq)
            self.counts("rank-"+str(n)+("-null" if null else ""),
                        [seq[i::4]+([None] if null else []) for i in range(4)])
        # Multiple workers fit independently but the union exceeds the cap.
        self.counts("merge", [list(range(i, CAP+211, 8))+[None, i, 0] for i in range(8)],
                    inline=True, limits=(None, 1, 17), variants=True)
        # One indivisible row group forces local overflow before publication.
        self.counts("worker", [list(range(CAP+3))+[LO, HI, None, 4, None, LO, HI]],
                    rg=200000, limits=(None, 10), variants=True)
        self.counts("restart", [list(range(CAP+9))+[None,3,1], [None,3,1]*31, [3,HI,LO]*37],
                    rg=200000, limits=(None, 3))
        # Alternate small dictionary runs, literals and NULLs. Key zero,
        # endpoints, ties and repeated paths must survive multiple runs.
        keys = [LO, HI, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
        self.counts("mixed", [[k for k in keys for _ in range(65)], keys[::-1]*130,
                              [None,LO,HI]*51 + keys, keys*21+[None]*3],
                    repeat=True, dictionaries=(0,1,2), limits=(None, 1, 5, 16), variants=True)
        self.counts("independent", [keys*127, [None,0]*1024+keys*89], dictionaries=(0,1),
                    where=" WHERE flag = 1", keep=lambda i,j: (1,1,0,None)[(i+j)%4])
        self.counts("null", [[None]*129, [None]], dictionaries=(1,))
        self.counts("empty", [keys*10], where=" WHERE flag = 1", keep=lambda i,j: 0)
        for n in (6,7,8,255,256,257):
            self.counts("runs-"+str(n), [[k for k in range(n) for _ in range(65)]],
                        dictionaries=(0,), limits=(None,))
        self.counts("repeat-at-cap", [keys[:7]*203+[None]*7], limits=(None,))
        # Remap the same buckets over high bits without changing multiplicities.
        for spacing in (1, 1 << 32):
            self.counts("stride-"+str(spacing), [[k*spacing for k in range(4096)]*16],
                        limits=(10,))
        self.counts("signed-mix", [list(range(-32768,32768))+[(i+4)<<38 for i in range(512)]],
                    limits=(10,))
        self.counts("narrow", [list(range(-1000, CAP+12)), [None,7,8,9]*100],
                    narrow=True,rg=200000,where=" WHERE flag = 1", keep=lambda i,j: 1 if j%250 else 0)
        self.counts("multi-filter", [list(range(0,CAP+1500)), [None,7,8,9]*100],
                    where=" WHERE flag = 1 AND k >= 0", keep=lambda i,j: 1 if j%250 else 0,
                    key_filter=lambda k: k is not None and k >= 0)
        # Alternating negative, strided and compact keys on multiple
        # passes. In the seven-slot control this needs several merge levels.
        rng = random.Random(95537)
        universe = [None,LO,HI,*range(-23,24),*(i<<36 for i in range(11,52))]
        for i in range(4):
            chunks = [rng.choices(universe, k=rng.randrange(175,319)) for _ in range(3)]
            self.counts("shuffle-"+str(i),chunks,repeat=i%2==0,dictionaries=(1,2),
                        rg=83,limits=(None,13))
        # The previous output buffers also failed with a NULL tied
        # for first place. Alternate the parity of the key/count passes.
        self.counts("signed-cap",[list(range(-CAP,0))+[-1,None,None]],
                    dictionaries=(),limits=(None,5),rg=2048)

    def save(self, name):
        assert len({c["key"] for c in self.cases}) == len(self.cases)
        payload = json.dumps(dict(files=self.files,cases=self.cases), sort_keys=True, indent=2)+"\n"
        (self.root/(name+".json")).write_text(payload)
        print(name, len(self.files), "files,", len(self.cases), "answers", sha256(payload.encode()).hexdigest())

    def join(self, name, facts, dims, *, limits=(None, 3), repeat=False, filtered=False,
             dictionary=False, dimension_rg=32768):
        # Fact-first Python oracle. Use unbounded integers and no physical
        # hash, window, reference or reduction code from the tested engines.
        paths, lookup = [], {}
        for i, part in enumerate(facts):
            f = self.file(name+"-f"+str(i), dict(fk=[r[0] for r in part],amount=[r[1] for r in part]),
                          dictionary=(i==1),codec="zstd" if i==1 else "snappy")
            for _ in range(2 if repeat and not i else 1):
                paths.append(f)
                for k,m in part:
                    if k is not None and (not filtered or k>=0):
                        lookup.setdefault(k,[]).append(m)
        dim = self.file(name+"-d", dict(dk=[r[0] for r in dims], label=[r[1] for r in dims]),
                        dictionary,rg=dimension_rg)
        groups = {}
        scalar = [0, 0, 0, None, None]
        unique, attrs, rows = set(), set(), 0
        for k,label in dims:
            if k is None or (filtered and k==5):
                continue
            unique.add(k)
            rows += 1
            if label is not None:
                attrs.add(label)
            for m in lookup.get(k,()):
                for agg in (scalar,groups.setdefault(label,[0,0,0,None,None])):
                    agg[0] += 1
                    if m is not None:
                        agg[1] += m
                        agg[2] += 1
                        agg[3] = m if agg[3] is None else min(m,agg[3])
                        agg[4] = m if agg[4] is None else max(m,agg[4])
        def values(a):
            return [a[0], a[1] if a[2] else None, *a[2:]]
        ordered = [[k,*values(groups[k])] for k in sorted(groups,key=lambda v:(v is None,v))]
        for grouped,limit in [(False,None)]+[(True,n) for n in limits]:
            q = "SELECT "+("b.label, " if grouped else "")
            q += "count(*), sum(f.amount), count(f.amount), min(f.amount), max(f.amount) FROM t f JOIN d b ON f.fk=b.dk"
            if filtered:
                q += " WHERE f.fk >= 0 AND b.dk <> 5"
            if grouped:
                q += " GROUP BY b.label ORDER BY 1"
            if limit is not None:
                q += " LIMIT "+str(limit)
            key = name+("/groups" if grouped else "/scalar")+("" if limit is None else "-"+str(limit))
            n = len(groups)-(None in groups) if grouped else 0
            self.cases.append(dict(key=key, paths=paths, dim=dim, sql=q+";", groups=n,
                              selected=rows, distinct=len(unique), attributes=len(attrs), grouped=grouped,
                              old_limit=len(unique)>CAP or (grouped and (rows>1<<20 or n>CAP)),
                              **result(ordered[:limit] if grouped else [values(scalar)])))

    def joins(self):
        # Repeated keys on both sides, both endpoints, unmatched keys,
        # all-null measures, NULL attributes, tie-free LIMIT after union.
        hot = [[(0,HI),(0,HI),(1,None),(None,4),(HI,-1),(LO,LO),(-3,LO),(9,LO)],
               [(0,5),(9,HI),(9,HI),(None,None),(7,None)]]
        for n in (6,7,8,14,15,32,33,87):
            dim = [(i,i-3) for i in range(n)]+[(None,66)]
            self.join("fit-"+str(n),hot,dim)
        dims = [(0,HI),(0,None),(9,HI),(1,-3),(None,7),(LO,LO),(HI,HI),(-3,None),
                (0,HI),(9,None),(0,LO),(1,-3),(0,3),(9,3),(HI,LO),(7,88),(9,4)]
        self.join("hot",hot,dims*5,repeat=True,dictionary=True)
        self.join("filtered",hot,dims*3+[(5,9),(None,12)],filtered=True)
        # Tiny runs start with 32 copies of the same key, then require
        # more than seven keys and groups in the next attempted batch.
        # With all rows on one page the key scan fills first. Split after
        # 33 rows so the attribute log fills before the first new key.
        for label,rg in (("shrink",33),("key-first",32768)):
            self.join(label, [*hot, [(i,i) for i in range(45)]],
                      [(0,None)]*33+[(i,i) for i in range(45)]+[(0,0)]*5,dimension_rg=rg)
        self.join("none",hot,[(i,i) for i in range(20,43)])
        self.join("null-measure", [[(i,None) for i in range(11)]], [(i,i) for i in range(11)])
        self.join("wide-output",hot,[(0,i-100) for i in range(143)]+[(None,4),(9,None)]+
                  [(9,k) for k in reversed(range(-98,30))], limits=(None,0,1,14))
        # Three independent production boundaries: keys, attribute
        # records, and live output groups. Include an exact-cap repeat.
        keys = [(i, 1 if i%5 else None) for i in range(CAP+1)]
        self.join("build-cap", [keys], [(i, i%23) for i in range(CAP)],limits=(None,))
        self.join("build-next", [keys[::2],keys[1::2]], [(i, i%23) for i in range(CAP+1)])
        self.join("output-next", [[(1,9),(1,None),(2,-4)]],
                  [(1,i-10000) for i in range(CAP+1)]+[(2,None),(2,1)])
        self.join("many-labels", [[(1,4),(2,None)]], [(1,i%9) for i in range(CAP+1)],limits=(None,))
        self.join("records-next", [[(1,1),(2,None)]], [(1,7)]*(1<<20)+[(2,None)],
                  limits=(None,),dictionary=True)
        # One value can be NULL on an entire pass, then defined in a later
        # pass. Reorder dimensions independently of facts and of labels.
        rng = random.Random(944731)
        for trial in range(8):
            ids = [LO,HI,None,0,0,1,1,2,3,-1,*range(-13,19)]
            labels = [None,LO,HI,*range(-9,13)]
            dims = [(rng.choice(ids),rng.choice(labels)) for _ in range(91)]
            facts = [[(rng.choice(ids),rng.choice([None,None,LO,HI,0,1,-1])) for _ in range(37)]
                     for _ in range(2)]
            self.join("random-"+str(trial),facts,dims,filtered=bool(trial&1),
                      repeat=bool(trial&2),dictionary=bool(trial&4))
        # Repeated dimensions with different levels of grouping pressure.
        self.join("only-null", [[(1,None),(1,None),(0,LO)]],
                  [(1,None)]*72+[(None,3)],dictionary=True)
        self.join("labels-cap", [[(1,HI),(1,None),(2,LO)]],
                  [(1,i) for i in range(CAP)]+[(1,0),(2,None)],limits=(None,3))
        self.join("keys-repeat", [[(0,HI),(CAP-1,-1)]],
                  [(i,0) for i in range(CAP)]+[(0,77),(None,2)],limits=(None,1))

    def locality(self):
        import numpy as np
        # Permute complete cycles, preserving the same exact frequencies.
        for n, dictionary, spacing in ((64,False,1),(8192,False,1),(65536,False,1),
                                       (256,True,1),(257,True,1),(4096,False,1 << 31)):
            label = f"locality-{n}-{spacing}"
            pathlist = []
            cycles = (1<<18)//n if spacing==1 else 4
            if dictionary:
                cycles = (cycles//64)*64
            for file in range(8):
                keys = np.arange(n, dtype=np.int64)*spacing
                np.random.default_rng(file+985).shuffle(keys)
                col = np.tile(np.repeat(keys, 64), cycles//64) if dictionary else np.tile(keys,cycles)
                pathlist.append(self.file(label+"-"+str(file), dict(k=col), dictionary))
            # Each row group needs the whole dictionary for the eligibility check.
            rows = [(int(i*spacing), cycles*8) for i in range(10)]
            sql = "SELECT k, count(*) n FROM t WHERE k <> -1 GROUP BY 1 ORDER BY n DESC, 1 LIMIT 10;"
            self.cases.append(dict(key=label,paths=pathlist,groups=n,sql=sql,**result(rows)))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("The fixture oracle requires Python assertions")
    data = Examples(Path(sys.argv[1]))
    suite = sys.argv[2] if len(sys.argv)>2 else "groups"
    if suite == "locality":
        data.locality()
    elif suite == "groups":
        data.grouped()
    elif suite == "joins":
        data.joins()
    else:
        raise ValueError(suite)
    data.save(suite)
