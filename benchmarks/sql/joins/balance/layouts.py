"""Vary only the shard list on an integer supplier total. No new Parquet data."""
from hashlib import sha256
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
QUERY, = [row.split("\t")[3] for row in (HERE.parent/"cases.tsv").read_text().splitlines()
          if row.startswith("supplier10\t")]
BIG = [f"sf10-{i}" for i in range(10)]
SMALL = [f"sf1-{i}" for i in range(10)]
# The original 10 and two sides of the experimental 16-file cutoff.
# Pairs with different order have byte-identical output.
LAYOUTS = {
    "equal8": BIG[:8], "equal9": BIG[:9], "equal10": BIG,
    "large1": BIG[:1]+SMALL[:9],
    "large2-first": BIG[:2]+SMALL[:8], "large2-last": SMALL[:8]+BIG[:2],
    "split16-front": BIG[:8]+SMALL[:8], "split16-back": SMALL[:8]+BIG[:8],
    "split16-mixed": [file for pair in zip(BIG[:8],SMALL[:8]) for file in pair],
    "balanced17": BIG[:8]+SMALL[:9], "uneven17": BIG[:9]+SMALL[:8],
    "split20-front": BIG+SMALL, "split20-back": SMALL+BIG,
}


def manifest():
    return "".join(f"{name}\t{','.join(parts)}\tsupplier10\t{QUERY}\n"
                   for name,parts in LAYOUTS.items())


def answers(facts):
    for name,parts in LAYOUTS.items():
        assert len(set(parts))==len(parts)
        rows = [facts[file] for file in parts]
        count,amount = [sum(r[col] for r in rows) for col in ("rows","cents")]
        lo = min(r["lo"] for r in rows)
        hi = max(r["hi"] for r in rows)
        raw = f"{count},{amount},{count},{lo},{hi}\n"
        yield name, sha256(raw.encode()).hexdigest()


def prepare(folder):
    import duckdb
    import pyarrow.parquet as pq
    assert duckdb.__version__=="2.0.1"
    facts={}
    with duckdb.connect(config={"threads":1}) as db:
        dim=folder/"supplier10.parquet"
        assert db.execute("select count(*),count(distinct s_suppkey),min(s_suppkey),max(s_suppkey) "
                          "from read_parquet(?)",[str(dim)]).fetchone()==(100000,100000,1,100000)
        for stem in BIG+SMALL:
            f=folder/(stem+".parquet")
            q="""SELECT count(*), count(l_suppkey), min(l_suppkey), max(l_suppkey),
                        count(price_cents), sum(price_cents), min(price_cents), max(price_cents)
                        FROM read_parquet(?)"""
            n, keys, a, b, present, total, lo, hi = db.execute(q,[str(f)]).fetchone()
            m=pq.read_metadata(f)
            # Every fact matches once. Compute the expected CSV without a join.
            assert n==keys==present==m.num_rows and 1<=a<=b<=100000
            facts[stem]=dict(size=f.stat().st_size,groups=m.num_row_groups,rows=n,cents=total,lo=lo,hi=hi)
    (folder/"layout.tsv").write_text(manifest())
    (folder/"layout-answers.txt").write_text("".join(f"{n} {d}\n" for n,d in answers(facts)))
    with (folder/"layout-facts.csv").open("w") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(["name",*facts[BIG[0]]])
        for name,stats in facts.items():
            writer.writerow((name,*stats.values()))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    prepare(Path(sys.argv[1]))
