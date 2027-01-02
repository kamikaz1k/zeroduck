"""Compare v47 and the SQL image on DuckDB-valid SELECT examples."""
from argparse import ArgumentParser
from hashlib import sha256
import csv
import io
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

import duckdb
from check_queries import ROOT, execute

sys.path.insert(0,str(ROOT/"benchmarks"))
from sql.capabilities import DEMO, REPORT, PAGE, ROWS, checked, examples, markdown
from sql.report import RELEASE, V47, BUFFERED, DECODER, SHARED
from kernel_offsets import ADAPTIVE, EXTERNAL, SPARSE, TEXT


def read_rows(payload,ranked):
    rows = list(csv.reader(io.StringIO(payload.decode(),newline=""),strict=True))
    if ranked:
        assert [r[-1] for r in rows] == sorted((r[-1] for r in rows),key=int,reverse=True)
        rows.sort()
    return rows


def compare(root,apple,reader="shared"):
    expected_digest = {"joins":BUFFERED, "shared":SHARED, "decoder":DECODER, "text":TEXT,
                       "sparse":SPARSE, "adaptive":ADAPTIVE, "external":EXTERNAL}[reader]
    queries=list(examples())
    root.chmod(0o755)
    (root/"orders").mkdir()
    shutil.copyfile(DEMO,root/"orders/orders.parquet")
    shutil.copyfile(Path(__file__).with_name("worker.sh"),root/"worker.sh")
    (root/"cases.tsv").write_text("".join(f"orders\t{sql}\n" for i,k,sql in queries))
    results=[]
    cwd=os.getcwd()
    try:
        # All engines see the same relative order file path.
        os.chdir(root)
        with duckdb.connect(config={"threads":1}) as db:
            db.read_parquet("orders/orders.parquet").create_view("t")
            for i,kind,sql in queries:
                expected=[["NULL" if v is None else str(v) for v in row] for row in db.execute(sql).fetchall()]
                # Compare complete membership while permitting unspecified tie order.
                if "ORDER BY n DESC" in sql and kind=="works":
                    expected.sort()
                results.append(dict(feature=ROWS[i].feature,sql=sql,answer=expected))
    finally:
        os.chdir(cwd)
    errors=[]
    for name,field,digest in (("v47","before",V47),("zeroduck-sql","single",RELEASE),
                              ("zeroduck-"+reader,"now",expected_digest)):
        binary=(ROOT/".build"/name).read_bytes()
        assert sha256(binary).hexdigest()==digest
        (root/"reader").write_bytes(binary)
        (root/"reader").chmod(0o755)
        for (i,kind,sql),record,result in zip(queries,results,execute(root,apple),strict=True):
            rc,data=result.decode().split(":",1)
            raw=bytes.fromhex(data)
            assert rc in ("0","2") and (rc=="0" or not raw),(name,sql,rc,raw)
            record[field]=rc=="0"
            if record[field]:
                got=read_rows(raw,"ORDER BY n DESC" in sql and kind=="works")
                assert got==record["answer"],(name,sql,got,record["answer"])
            supported = {"before": ROWS[i].old, "single": " JOIN " not in sql, "now": True}
            if record[field]!=(kind=="works" and supported[field]):
                errors.append((name,sql,rc,raw))
        print(name,sum(r[field] for r in results),"matches in",len(queries),"valid DuckDB statements")
    assert not errors,errors
    return dict(duckdb=duckdb.__version__,fixture=sha256(DEMO.read_bytes()).hexdigest(),
                v47=V47,single=RELEASE,release=expected_digest,checks=results)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--apple",action="store_true")
    ap.add_argument("--reader",choices=("joins","shared","decoder","text","sparse","adaptive","external"),default="shared")
    ap.add_argument("--out",type=Path,help="Write an independent comparison after the checks pass")
    ap.add_argument("--save",action="store_true",help="Write the checked answers to the project")
    args=ap.parse_args()
    base=ROOT/(".build/vm-input" if args.apple else ".build")
    base.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base,prefix="cap-") as tmp:
        data=compare(Path(tmp),args.apple,args.reader)
    if args.save:
        assert args.reader=="shared", "Use --out for an earlier reader"
        REPORT.parent.mkdir(exist_ok=True,parents=True)
        REPORT.write_text(json.dumps(data,indent=2)+"\n")
    assert json.loads(REPORT.read_text())==dict(data,release=SHARED)
    if args.out:
        args.out.write_text(json.dumps(data,indent=2)+"\n")
    rows=checked()
    if args.save:
        PAGE.write_text(markdown(rows))
    assert PAGE.read_text()==markdown(rows)
    print(len(rows),"capability rows checked including expected rejections")
