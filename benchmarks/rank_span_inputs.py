"""Rank groups in records spanning allocation blocks, including the 1 MiB edge."""
import hashlib
from pathlib import Path
import random
import pyarrow as pa
import pyarrow.parquet as pq


def make(size, serial):
    seed = serial.to_bytes(4, 'little') + b'\0aZ!'
    return (seed * ((size+7)//8))[:size]


def build(root):
    root.mkdir(exist_ok=True, parents=True)
    spans = (65514,65515,65516,65517,65535,65536,65537,131051,131052,131053)
    used = 0
    schema = pa.schema([('s',pa.binary()), ('n',pa.int64()), ('u',pa.int64()), ('p',pa.int32())])
    for shard in range(8):
        rows = []
        for i in range(120):
            width = spans[i%len(spans)] if i else 1 << 20
            serial = 1000 + i + 120*shard
            rows.append((make(width, serial), serial, None, 1))
            used += (width+27) & ~7
        for i in range(67):
            count = 10 + 2*i
            key = make(65537 if i == 12 else (43+i%4), i)
            value = [0, -1, None, 2**63-1, -2**63][i % 5]
            rows.extend((key, value, u, 1) for u in range(count))
            if i == 66:
                # Both a second integer on the same string and the
                # original pair must be in the composite top K.
                rows.extend([(key, 2**62+1, None, 1)]*150)
        for i in range(143):
            rows.append((make(28, 3000+i), i, None, 1))
        rows.extend([(None, None, None, 1)] * 170 + [(b'', 3, 7, 1)] * 3)
        random.Random(7919+shard).shuffle(rows)
        table = pa.Table.from_arrays(list(zip(*rows)), schema=schema)
        path = root / f'spans-{shard}.parquet'
        pq.write_table(table, path, use_dictionary=shard%4<2,
                       data_page_version='2.0' if shard%2 else '1.0',
                       compression='NONE' if shard%4==3 else 'snappy',
                       data_page_size=1<<20, row_group_size=2047,
                       write_batch_size=113, write_page_checksum=True)
        assert pq.read_table(path,page_checksum_verification=True).equals(table)
        print(hashlib.sha256(path.read_bytes()).hexdigest(), ' ' + path.name)
    assert 64 << 20 < used < 128 << 20


if __name__ == '__main__':
    build(Path('.build/vm-input/rank-spans'))
