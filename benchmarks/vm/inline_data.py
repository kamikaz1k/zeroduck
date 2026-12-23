"""Known cardinalities from mixed encodings, unused entries and key lengths."""
from pathlib import Path
from hashlib import sha256
from random import Random

import pyarrow as pa
import pyarrow.parquet as pq

dest = Path('.build/vm-input/inline')
dest.mkdir(parents=True, exist_ok=True)
random = Random(2849)
base = sorted({bytes([c])*n for c in (0, 65, 255) for n in range(18)} |
              {s + bytes(z) for s in (b'A', b'B', b'AA', b'XYZ') for z in range(12)} |
              {random.randbytes(n) for n in range(1,15) for _ in range(241)})
seen = set()
for i in range(8):
    shared = base[::13]
    choices = list(dict.fromkeys(shared + base[i::8] + [b'',b'A',b'B']))
    values = choices * (4+i) + [None, None, b'', b'A'] * 1000
    random.shuffle(values)
    seen.update(v for v in values if v is not None)
    path = dest / f'mixed-{i}.parquet'
    if i%2==0:
        # Unobserved values include both code paths. Build ID arrays by hand
        # so the dictionary entries are physically present in the file.
        mapping = {v:j for j,v in enumerate(choices)}
        unused = [b'unused'+bytes([i]), b'long-unused'+bytes([i])]
        assert not set(unused) & set(base)
        column = pa.DictionaryArray.from_arrays(
            pa.array([mapping.get(v) for v in values], type=pa.int32()),
            pa.array(choices+unused, type=pa.binary()))
    else:
        column = pa.array(values, type=pa.binary())
    pq.write_table(pa.table({'k':column}), path, use_dictionary=(i%2==0),
                   compression='NONE' if i%4<2 else 'SNAPPY',
                   row_group_size=1031, data_page_size=1024, write_batch_size=57,
                   data_page_version='1.0' if i<4 else '2.0')
    if i%2==0:
        data = pq.read_table(path, read_dictionary=['k'])['k']
        assert set(unused) <= set(data.chunk(0).dictionary.to_pylist())
        assert not set(unused) & set(data.to_pylist())
for size in (132,133):
    values = [j.to_bytes(2,'little') for j in range(size)] * 10
    path = dest/f'limit-{size}.parquet'
    pq.write_table(pa.table({'k':pa.array(values,type=pa.binary())}), path,
                   compression='NONE',use_dictionary=False,row_group_size=241)
assert seen == set(base)
(dest/'counts.txt').write_text(''.join(f'{key} {sum(bool(op(v)) for v in seen)}\n' for key,op in [
    ('all',lambda v:True),('nonempty',bool),('empty',lambda v:v==b''),
    ('prefix',lambda v:v.startswith(b'A')),('eq',lambda v:v==b'A'),
    ('contains',lambda v:b'A' in v)]))
for path in sorted(dest.iterdir()):
    print(f'{sha256(path.read_bytes()).hexdigest()}  {path.name}')
