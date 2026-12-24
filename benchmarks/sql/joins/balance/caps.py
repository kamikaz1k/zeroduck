"""Same guest CPU budget. Two extra SQL controls on the existing random keys."""
from hashlib import sha256
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ORDER=("random-groups","random-key-dense","ordered-key-dense","random-key-gap",
       "random-key-limit","nation10","supplier-key-dense")
ROSTER=("duck","two-workers","four-workers","eight-workers")


def manifest(holdout):
    cases={}
    for source in (HERE.parent/"cases.tsv",holdout):
        for line in source.read_text().splitlines():
            n,kind,dim,sql=line.split("\t")
            cases[n]=[kind,dim,sql]
    kind,dim,q=cases["random-key-dense"]
    assert q.endswith("ORDER BY 1;") and kind=="random131072"
    cases["ordered-key-dense"]=["ordered131072",dim,q]
    cases["random-key-limit"]=[kind,dim,q[:-1]+" LIMIT 1;"]
    return "".join("\t".join([key,*cases[key]])+"\n" for key in ORDER)


def build(folder):
    import duckdb
    from check import HEAD, LIMIT, SOURCES
    assert duckdb.__version__=="2.0.1"
    known={n:h for h,n,_ in (line.split() for line in SOURCES.read_text().splitlines())}
    name="buffered-policy-2"
    raw=(folder/name).read_bytes()
    before=bytearray((folder/"buffered-policy-8").read_bytes())
    assert sha256(before).hexdigest()==known["buffered-policy"]
    pos=HEAD+4428*4
    assert before[pos:pos+4]==bytes.fromhex("090180d2")
    before[pos:pos+4]=bytes.fromhex("490080d2")
    assert len(raw)==LIMIT and before==raw
    text=manifest(folder/"holdout.tsv")
    (folder/"caps.tsv").write_text(text)
    # Use an independent scalar filter on the smallest key to check LIMIT.
    with duckdb.connect(config={"threads":1}) as db:
        sql="""select fk,count(*),sum(amount),count(amount),min(amount),max(amount)
               from read_parquet(?) where fk=0 group by fk"""
        row,=db.execute(sql,[str(folder/"random131072-*.parquet")]).fetchall()
        assert row[0]==0 and row[1]>0
        (folder/"first.csv").write_text(",".join(map(str,row))+"\n")
    print(sha256(raw).hexdigest(),name,len(raw))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    build(Path(sys.argv[1]))
