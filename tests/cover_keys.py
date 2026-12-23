"""Single-byte mutations on either side of the vector and page boundaries."""
from collections import Counter
import hashlib
from pathlib import Path
import sys

import pyarrow as pa
import pyarrow.parquet as pq


def mutations(width):
    key = (bytes(range(256))*(width//256+1))[:width]
    yield key
    if width <= 129:
        positions = range(width)
    else:
        positions = sorted({i for k in (0, 8, 16, 32, 64, width//2, width-32, width-16, width)
                            for i in (k-1, k, k+1) if 0<=i<width})
    for i in positions:
        yield key[:i]+bytes([key[i]^0x80])+key[i+1:]


def fixtures(folder):
    folder.mkdir(parents=True, exist_ok=True)
    spans = [list(range(1,33)),list(range(33,65)),list(range(65,97)),
             list(range(97,130)),[255,256,257,1023,1024,1025,4095,4096,4097]]
    for batch,widths in enumerate(spans):
        keys = [k for w in widths for k in mutations(w)]
        counts = Counter()
        for i in range(4):
            values = keys + keys[i::4] + keys[::31]
            if i%2:
                values.reverse()
                values += [None,b'']
            counts.update(k for k in values if k)
            schema = pa.schema([pa.field('s',pa.binary(),nullable=True)])
            pq.write_table(pa.Table.from_arrays([pa.array(values,type=pa.binary())],schema=schema),
                           folder/f'cover-{batch}-{i}.parquet',use_dictionary=i in (1,2),
                           data_page_version='1.0' if i<2 else '2.0',data_page_size=32768,
                           compression='SNAPPY' if i in (0,2) else 'NONE',
                           write_batch_size=256, write_page_checksum=True)
        output = b''.join(sorted(f'0x{k.hex().upper()},{n}\n'.encode() for k,n in counts.items()))
        digest = hashlib.sha256(output).hexdigest()
        (folder/f'cover-{batch}.txt').write_text(f'{len(counts)} {digest}\n')
        print(batch, widths[0], widths[-1], len(counts), digest)


if __name__=='__main__':
    fixtures(Path(sys.argv[1]))
