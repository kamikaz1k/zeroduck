"""Generate unique, independent small Parquet objects for a local file-count stress.

Write a compressed tar so a host share never needs 65,537 individual entries.
Only the native guest expands them, under the disposable benchmark directory.
"""

import io
import json
from pathlib import Path
import tarfile
import pyarrow as pa
import pyarrow.parquet as pq

N = 65537
BASE = Path(__file__).resolve().parents[2] / ".build/vm-input/stream"


def name(i):
    return f"many/{i // 1024:02}/{i:05}.parquet"


def main():
    BASE.mkdir(parents=True, exist_ok=True)
    size = 0
    with tarfile.open(BASE / "many.tar.gz", "w:gz", compresslevel=1) as out:
        for i in range(N):
            # Each key has 21 rows and there is one shared key across all files.
            # The measure numbers every row exactly once.
            table = pa.table(
                {"k": [-1] + [3 * i + j % 3 for j in range(63)], "v": range(i * 64, i * 64 + 64)}
            )
            buf = io.BytesIO()
            pq.write_table(
                table,
                buf,
                compression="snappy",
                use_dictionary=["k"] if i % 2 else False,
                store_schema=False,
            )
            header = tarfile.TarInfo(name(i))
            header.size = buf.tell()
            size += header.size
            buf.seek(0)
            out.addfile(header, buf)
    with (BASE / "many.paths").open("w") as out:
        print(N, file=out)
        for i in range(N):
            print(name((113 * i) % N), file=out)
    n = N * 64
    (BASE / "many.scalar").write_text(f"{n},{n * (n - 1) // 2},0,{n - 1}\n")
    with (BASE / "many.group").open("w") as out:
        print(f"-1,{N}", file=out)
        for i in range(N * 3):
            print(f"{i},21", file=out)
    data = dict(files=N, rows=n, groups=N * 3 + 1, size=size, pyarrow=pa.__version__)
    (BASE / "many.json").write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    print(data)


if __name__ == "__main__":
    main()
