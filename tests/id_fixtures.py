"""Repetitive, genuinely bit-packed, nullable and corrupt integer dictionaries."""
from pathlib import Path
from random import Random
import pyarrow as pa
import pyarrow.parquet as pq
from metadata_order import Footer

out = Path('.build/runtime-bin/id-fixtures')
out.mkdir(parents=True, exist_ok=True)
rng = Random(916811)


def emit(name, key, vals, *, nullable=False, codec='SNAPPY', version='1.0', limit=65536):
    path = out / (name+'.parquet')
    schema = pa.schema([pa.field('id',key,nullable),pa.field('n',pa.int32(),False)])
    table = pa.Table.from_arrays([pa.array(vals, type=key),
                                  pa.array([i%7 for i in range(len(vals))],type=pa.int32())],
                                 schema=schema)
    pq.write_table(table,path,row_group_size=11027,use_dictionary=True,
                   compression=codec,data_page_version=version,write_batch_size=101,
                   data_page_size=1031,dictionary_pagesize_limit=limit)
    c = pq.ParquetFile(path).metadata.row_group(0).column(0)
    assert c.dictionary_page_offset is not None
    print(name,len(vals),len(set(vals)),c.encodings)
    return path,c


for key, numbers in [(pa.int32(),[1,2,5,13,17,33,65,129,256,257]),
                     (pa.int64(),[2,7,31,67,254,256])]:
    for n in numbers:
        # Force collisions, including a full-width signed key in each direction.
        bits = key.bit_width
        pool = [i*(1<<26) if bits==64 else i-98 for i in range(n)]
        pool[0] = -(1<<(bits-1))
        if n > 1:
            pool[-1] = (1<<(bits-1))-1
        values = pool + [rng.choice(pool) for i in range(6377)]
        for i in range(75):
            values.extend([rng.choice(pool)]*(29*i%453+1))
        emit(f'int{bits}-{n}',key,values,nullable=n%2==0,
             version='2.0' if n in (17,31,65,129,254) else '1.0')
        if n in (5,67,256):
            emit(f'nullable{bits}-{n}',key,[v if i<11027 or i%7 else None for i,v in enumerate(values)],
                 nullable=True,codec='NONE',limit=511)

for packed in [True,False]:
    name = 'packed' if packed else 'rle'
    vals = [i%3 for i in range(1017)] if packed else [7]*937+[1]*68+[2]*12
    path,c = emit(name,pa.int32(),vals,codec='NONE')
    raw = path.read_bytes()
    x = Footer(raw,set())
    x.i = c.data_page_offset
    x.value(12,())
    assert x.byte()==2
    header = x.i
    count = x.number()
    assert count%2==int(packed)
    for what,at,value in [('id',x.i,0xff),('zero',header,0),('huge',header,0xfe)]:
        (out / f'bad-{name}-{what}.parquet').write_bytes(raw[:at]+bytes([value])+raw[at+1:])
    if packed:
        # All three IDs occur in the first group. Keep testing *after* that
        # point, once in the vector span and once in the scalar tail.
        assert count >> 1 >= 32
        for what,at in [('middle',x.i+24),('late',x.i+2*((count>>1)-1))]:
            (out / f'bad-{name}-{what}.parquet').write_bytes(raw[:at]+b'\xff'+raw[at+1:])

# Repeated values leave the last entry unused until the end. Lengths on
# both sides of the bulk threshold also vary the number of padding bits.
for n in (3, 11, 49, 123, 251):
    vals = [i%(n-1) for i in range(4029)] + [n-1]
    emit(f'late-{n}',pa.int32(),vals,codec='NONE')

# Preserve dictionary, page size, min/max and logical count. The two RLE
# runs save just enough space to pad the final packed run by a whole group,
# a layout observed in the DuckDB-written SF10 quantity column.
path,c = emit('padding',pa.int32(),[i%9 for i in range(64)],codec='NONE')
raw = path.read_bytes()
x = Footer(raw,set())
x.i = c.data_page_offset
x.value(12,())
tail = [i%9 for i in range(48)]
payload = bytes([4,16,0,16,1,15] + [a+16*b for a,b in zip(tail[::2],tail[1::2])] + [0]*4)
assert len(payload)==c.dictionary_page_offset+c.total_compressed_size-x.i
assert raw[x.i:x.i+2]==bytes([4,17])
path.write_bytes(raw[:x.i]+payload+raw[x.i+len(payload):])
assert pq.read_table(path)['id'].to_pylist()==[0]*8+[1]*8+tail
