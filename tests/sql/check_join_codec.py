"""Validate the two shared Zstandard entry paths with complete SQL statements."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from check_queries import ROOT, execute

SQL = ("SELECT b.attr, count(*), sum(f.amount) FROM t f JOIN d b ON f.fk=b.dk "
       "GROUP BY b.attr ORDER BY b.attr ASC NULLS LAST")
MAGIC = bytes.fromhex("28b52ffd")


def fixtures(root, page, dictionary):
    # Use compressible keys and amounts, with several row groups.
    for kind, names, rows in (("dim", ("dk","attr"), 499), ("fact", ("fk","amount"), 2003)):
        schema = pa.schema([pa.field(name,pa.int64(),nullable=dictionary) for name in names])
        keys = [None if dictionary and i%29==0 else i%67 for i in range(rows)]
        data = [None if dictionary and i%19==0 else i%7-3 for i in range(rows)]
        path = root/f"{kind}-{page}-{int(dictionary)}"
        pq.write_table(pa.table([keys,data],schema=schema),path,compression="zstd",
                       data_page_version=page,use_dictionary=dictionary,row_group_size=213)
        raw = path.read_bytes()
        table = pq.ParquetFile(path)
        for i in range(2):
            col = table.metadata.row_group(0).column(i)
            first = col.dictionary_page_offset if dictionary else col.data_page_offset
            assert col.compression == "ZSTD" and first is not None
            start = raw.index(MAGIC, first, first+col.total_compressed_size)
            # Change only the frame magic. A complete file and page header
            # still reach the compressed-input check on each side of JOIN.
            (root/f"{path.name}-bad{i}").write_bytes(raw[:start]+bytes(4)+raw[start+4:])
        # Reader sees a valid trailer, but the first metadata byte is STOP.
        footer = len(raw)-8-int.from_bytes(raw[-8:-4],"little")
        assert raw[footer] != 0
        (root/f"{path.name}-footer").write_bytes(raw[:footer]+b"\0"+raw[footer+1:])
    return f"dim-{page}-{int(dictionary)}", f"fact-{page}-{int(dictionary)}"


def run(root, reader, apple):
    root.chmod(0o755)
    shutil.copyfile(reader,root/"reader")
    (root/"reader").chmod(0o755)
    shutil.copyfile(Path(__file__).with_name("join_worker.sh"),root/"worker.sh")
    inputs, results = [], []
    with duckdb.connect(config={"threads":1}) as db:
        for version in ("1.0","2.0"):
            for dictionary in (False,True):
                dim, fact = fixtures(root,version,dictionary)
                for files in (1, 4, 17):
                    db.read_parquet([str(root/fact)]*files).create_view("t", replace=True)
                    db.read_parquet(str(root/dim)).create_view("d", replace=True)
                    want = "".join(",".join("NULL" if v is None else str(v) for v in row)+"\n"
                                   for row in db.execute(SQL).fetchall()).encode()
                    assert want
                    def add(d, f, expected):
                        paths = ",".join([fact]*(files-1)+[f])
                        inputs.append(f"{d}\t{paths}\t{SQL}\n")
                        results.append(expected)
                    add(dim, fact, b"0:"+want.hex().encode())
                    for suffix in ("bad0","bad1","footer"):
                        add(dim+"-"+suffix, fact, b"2:")
                        add(dim, fact+"-"+suffix, b"2:")
    (root/"cases.tsv").write_text("".join(inputs))
    got = execute(root, apple)
    for spec, actual, expected in zip(inputs,got,results,strict=True):
        assert actual == expected, (spec,actual[:100],expected[:100])
    print(json.dumps(dict(duckdb=duckdb.__version__,pyarrow=pa.__version__,
                          reader_sha256=sha256(reader.read_bytes()).hexdigest(),
                          valid=len(results)-results.count(b"2:"),rejected=results.count(b"2:")),indent=2))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--reader",type=Path,required=True)
    parser.add_argument("--apple",action="store_true")
    args = parser.parse_args()
    base = ROOT / (".build/vm-input" if args.apple else ".build")
    base.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix="join-codec-",dir=base) as tmp:
        run(Path(tmp),args.reader,args.apple)
