"""Dense short keys beyond one overflow range and both ranking limits."""
from array import array
from hashlib import sha256
from pathlib import Path
import sys

import pyarrow as pa
import pyarrow.parquet as pq


def make(root):
    root.mkdir(parents=True, exist_ok=True)
    rows = 1 << 20
    offsets = array('I', range(0, rows * 4 + 1, 4))
    assert sys.byteorder == 'little' and offsets.itemsize == 4
    # 10 distinct leaders, all > 4 bytes. They span every file. The
    # unfiltered NULLs and empty byte strings must never enter a result.
    tail = pa.array([None, b''] + [f'head-{k}'.encode() for k in range(10)
                                 for _ in range(k+2)], type=pa.binary())
    for i in range(28):
        data = array('I', range(i * rows, (i+1) * rows))
        main = pa.Array.from_buffers(pa.binary(), rows,
                                     [None, pa.py_buffer(offsets), pa.py_buffer(data)])
        path = root / f'chunk-{i:02d}.parquet'
        with pq.ParquetWriter(path, pa.schema([('k', pa.binary())]),
                              use_dictionary=False, compression='NONE') as writer:
            writer.write_table(pa.table({'k': main}), row_group_size=1 << 17)
            writer.write_table(pa.table({'k': tail}))
        assert pq.ParquetFile(path).metadata.num_rows == rows + len(tail)
        print(f'{sha256(path.read_bytes()).hexdigest()}  {path.name}')


if __name__ == '__main__':
    make(Path('.build/vm-input/large-keys'))
