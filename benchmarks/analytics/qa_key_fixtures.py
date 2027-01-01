"""Reordered dictionaries, mixed pages and the analytical interner boundary."""

from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from qa_layout import describe
from qa_oracle import reference
from r2_pages import encode

LABELS = [
    None,
    "",
    "\x00",
    "A",
    "A\x00",
    "a" * 7,
    "a" * 8,
    "a" * 9,
    "a" * 8 + "b",
    "Aa" * 9,
    "BB" * 9,
    'repeated,"phrase"',
    "一二三",
    "📚" * 14,
    "a" * 56,
]
QUERIES = [
    "select k, count(*), sum(n), count(v), min(n), max(n) from t group by 1 order by 1",
    "select v, avg(n), count(*) from t group by 1 having count(*) > 2 order by 1",
    "select k, v, count(*), sum(n) from t group by 1, 2 order by 3 desc, 1, 2 limit 20",
    "select k, v, n, k, count(*) from t group by 1, 2, 3, 4 order by 1, 2, 3, 4",
    "select k, count(*) from t where starts_with(k,'aaa') or v is null group by 1",
    "select k, v from t",
    "select k, count(*) from t where k in ('','A','aaaaaaa','aaaaaaaa','aaaaaaaaa','一二三','A') group by 1",
    "select v, count(*) from t where k in ('AAAA','aaaaaaaab','aaaaaaaa','一二三',null) group by 1",
    (
        "select k, count(*) from t where k in "
        "('','ab','abc','bbbb','ccccc','dddddd','eeeeeee','ffffffff','ggggggggg',"
        "'📚📚','x','AAAA','zzzzzzzzz','一二三','A','aaaaaaaa') group by 1"
    ),
    "select k, count(*) from t where k not in ('aaaaaaa','一二三',null) or k is null group by 1",
]


def make(folder):
    dataset = []
    with duckdb.connect(config={"threads": 1, "memory_limit": "128MiB"}) as db:
        for saturation in (False, True):
            names, files = [], []
            for i, codec in enumerate(("zstd", "snappy", "NONE")):
                if saturation:
                    # A common first word and more distinct labels than the
                    # interner. Repeat both sides of the cutoff after a spill.
                    # Four copies per label keep the first physical dictionary
                    # eligible. Several row groups fill one worker dictionary.
                    keys = [
                        f"shared-prefix-{j:06d}" for j in range(32771) for _ in range(4)
                    ]
                    if i == 1:
                        keys.reverse()
                    keys += keys[:3] + keys[-4:]
                    table = pa.table({"k": keys})
                else:
                    k = LABELS if i == 0 else LABELS[::-1]
                    keys = [(j + i) % len(k) for j in range(768)]
                    table = pa.table(
                        {
                            "k": [k[j] for j in keys],
                            "v": [
                                k[(j // 5 + n // 8) % len(k)]
                                for n, j in enumerate(keys)
                            ],
                            "n": pa.array(
                                [n % 7 - 3 for n in range(len(keys))], pa.int32()
                            ),
                        }
                    )
                f = Path(folder) / f"key-{int(saturation)}-{i}.parquet"
                pq.write_table(
                    table,
                    f,
                    compression=codec,
                    use_dictionary=i != 2,
                    row_group_size=32768 if saturation else 256,
                    write_batch_size=32,
                    dictionary_pagesize_limit=64 if i == 1 else 1 << 20,
                )
                fields, _, groups = describe(f.read_bytes(), "t", 1)
                kinds = {p[4] for p in groups[0][1][0][-1]}
                assert kinds == ({1, 2}, {0, 1, 2}, {0})[i], (i, kinds)
                files.append([f.name, groups])
                names.append(str(f))
            db.read_parquet(names).create_view("t", replace=True)
            sql = (
                [
                    "select k, k, count(*) from t group by 1, 2 order by 1, 2",
                    "select k, count(*) from t group by 1 order by 1",
                ]
                if saturation
                else QUERIES
            )
            dataset.append(
                {
                    "fields": fields,
                    "files": files,
                    "cases": [reference(db, q) for q in sql],
                }
            )
    (folder / "keys.json").write_bytes(encode(dataset))


if __name__ == "__main__":
    import sys

    make(Path(sys.argv[1]))
