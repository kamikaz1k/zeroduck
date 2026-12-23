"""Independent byte-key workload with both byte orders and mixed writers."""
import hashlib
from pathlib import Path
import random


def columns(n=16387):
    assert 257 < n <= 65536
    for width in range(2, 17):
        # Include both leading and trailing constants. Some widths have a
        # common zero prefix. Others vary in the most significant bytes.
        yield f'be{width}', [j.to_bytes(width, 'big') for j in range(n)]
        yield f'le{width}', [j.to_bytes(width, 'little') for j in range(n)]
    yield 'digits', [f'{j:05d}'.encode() for j in range(n)]
    yield 'utf8', [f'雪{j:x}'.encode() for j in range(n)]
    yield 'letters', [(chr(65+j//676) + chr(65+j//26%26) + chr(65+j%26)).encode()
                      for j in range(min(n,26**3))]
    yield 'variable', [bytes([j % 17])* (j % 17) + j.to_bytes(2,'big') for j in range(n)]
    # A single first-mix value for every 16-byte key. Force overflow
    # even after changing the way short tails contribute to the hash.
    collisions = []
    for i in range(97):
        a = (i+1) * 0x0210_0000_0000_003
        v = a + 16
        b = ((v << 23) | (v >> 41)) & ((1 << 64)-1)
        collisions.append(a.to_bytes(8, 'little') + b.to_bytes(8, 'little'))
    yield 'collisions', collisions
    yield 'single', [bytes([j]) for j in range(256)]


def build(root):
    import pyarrow as pa
    import pyarrow.parquet as pq

    root.mkdir(exist_ok=True, parents=True)
    vocab = dict(columns())
    assert all(len(set(keys)) == len(keys) for keys in vocab.values())
    for shard in range(8):
        items = list(range(shard*16384, (shard+1)*16384))
        random.Random(48017+shard).shuffle(items)
        def values(keys):
            return pa.array([None if i%263 == 0 else b'' if i%167 == 0
                             else keys[i%len(keys)] for i in items] +
                            [keys[-1]]*197, type=pa.binary())
        table = pa.table({key: values(keys) for key,keys in vocab.items()})
        dest = root / f'part-{shard}.parquet'
        pq.write_table(table, dest, compression='snappy' if shard%2 else 'NONE',
                       use_dictionary=shard%4 < 2, data_page_version='2.0' if shard < 4 else '1.0',
                       row_group_size=8191, write_batch_size=209, write_page_checksum=True)
        assert pq.read_table(dest, page_checksum_verification=True).equals(table)
        print(hashlib.sha256(dest.read_bytes()).hexdigest(), ' ' + dest.name)


if __name__ == '__main__':
    build(Path('.build/vm-input/short'))
