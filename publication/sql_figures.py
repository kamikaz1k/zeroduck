"""Render the four SQL charts from the audited SQL report. See sql-thread.md."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import re
import sys

from figures import HERE, OUT, all_queries, headline, influence, passes_chart

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"benchmarks"))
from sql.report import snapshot, OUT as RESULTS


def render(data):
    assert __debug__
    s = data["direct"]["summary"]
    assert s["pairs"] == 864 and s["count"] == 18
    repeated = dict(summed=s["summed"], geometric=s["geometric"],
                    zeroduck_ms=s["z"], duckdb_ms=s["d"])
    queries = [dict(case=key, label=q["label"], median_paired=q["r"],
                    share_saved_pct=q["share"]*100, saved_ms=q["delta"],
                    summed_without=q["without"])
               for key, q in data["direct"]["queries"].items()]
    lists = {}
    passes = []
    for name, source, n in (("expanded", data["lists"], 12), ("other", data["other"]["lists"], 16)):
        assert n == source["passes"] == len(source["rows"])
        lists[name] = dict(median=source["median"], at_least_2x=source["double"])
        for row in source["rows"]:
            passes.append(dict(workload=name, duckdb_us=round(row["d"]*1000),
                               zeroduck_us=round(row["z"]*1000)))
    metrics = dict(repeated=repeated, back_to_back=lists)
    headline(metrics, sql=True)
    all_queries(queries, sql=True)
    influence(queries, metrics, sql=True)
    passes_chart(passes, metrics, sql=True)


def package(path):
    draft = (HERE/"sql-thread.md").read_text()
    posts = re.findall(r"\x60{3}text\n(.*?)\n\x60{3}", draft, re.S)
    assert len(posts) == 7
    for i, post in enumerate(posts, 1):
        assert post.startswith(f"{i}/7 ") and sum(1+(ord(c)>255) for c in post)<=280
    figures = re.findall(r"\((figures/sql/[^\)]+\.png)\)", draft)
    assert len(set(figures)) == len(figures) == 4
    path.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(path, "w", compression=ZIP_DEFLATED) as z:
        z.writestr("posts.txt", "\n\n".join(posts)+"\n")
        z.writestr("posts-and-alt-text.md", "# ZeroDuck SQL\n\n## 1\n"+draft.split("## 1\n",1)[1])
        for name in figures:
            assert (HERE/name).parent == OUT/"sql"
            z.write(HERE/name,name)
        z.write(HERE/"sql_recalculate.py","sql_recalculate.py")
        for source in ("queries","pairs","lists","other","other-pairs","other-lists","release-cross",
                       "release-lists","list-sensitivity","predecessors"):
            z.write(RESULTS/(source+".csv"),"data/"+source+".csv")
        z.writestr("data/README.txt",
            "Use Python 3.10+ to run python3 sql_recalculate.py at the root of the extracted "
            "directory. This checks the arithmetic offline. It does not run either engine.\n"
            "Repeated queries and complete lists are separate experiments. All ratios compare "
            "DuckDB time with ZeroDuck time unless the column specifies another pair.\n"
            "pairs.csv uses microseconds. Summary times z (ZeroDuck), d (DuckDB) and v47 are "
            "milliseconds. In query summaries r is the median of paired ratios. In complete lists "
            "it is the ratio of statement time totals. The abbreviated SQL omits file names.\n"
            "The release-cross and release-lists tables rotate three engines in all six orders. "
            "The other 14 use eight overlapping shards with different columns and predicates.\n")
        records=[]
        for name in z.namelist():
            content=z.read(name)
            if not name.endswith(".png"):
                assert all(m not in content.lower() for m in (b"/users/",b"file://",b"kamikaz1k/"))
            records.append(f"{sha256(content).hexdigest()}  {name}\n")
        z.writestr("checksums.sha256","".join(records))
    with ZipFile(path) as result:
        assert result.testzip() is None
    print(path)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to check all inputs")
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--package",action="store_true",help="Also export the SQL media ZIP to output/")
    args=parser.parse_args()
    render(snapshot())
    if args.package:
        package(HERE.parent/"output/ZeroDuck-SQL-media.zip")
