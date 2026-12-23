"""Write fixed and variable binary keys with equal distinct cardinality."""
from hashlib import sha256
from pathlib import Path
import random

import pyarrow as pa
import pyarrow.parquet as pq

WIDTHS=(1,2,3,7,8,14,15,16,17,31,32,33,128)
FIELDS=('lead16','center16','tail16','center48','binary96','pathtext')
N=1<<16


def build(root):
    root.mkdir(exist_ok=True,parents=True)
    values={name:[] for name in FIELDS}
    generated=set()
    for i in range(N):
        counter=i.to_bytes(2,'little')
        other=counter[::-1]
        prefix=bytes((j*139+7)&255 for j in range(16))
        values['lead16'].append(counter+prefix[2:])
        values['center16'].append(prefix[:7]+counter+prefix[9:])
        values['tail16'].append(prefix[:14]+counter)
        values['center48'].append(prefix*2+prefix[:9]+other+prefix[11:])
        values['binary96'].append(counter*48)
        values['pathtext'].append(f'https://example.org/p/{i}/file?item={N-i}&lang=en'.encode())
    schema=pa.schema([pa.field(name,pa.binary(),nullable=True) for name in values])
    expected=[]
    for name,col in values.items():
        assert len(set(col))==N and min(map(len,col))>=16
        data=''.join(sorted(f'0x{key.hex().upper()},16\n' for key in col)).encode()
        expected.append(f'{name} {N} {sha256(data).hexdigest()}')
    for i in range(8):
        path=root/f'keys-{i}.parquet'
        order=list(range(N))*2+[None]*64
        random.Random(23100+i).shuffle(order)
        table=pa.Table.from_arrays([pa.array([None if x is None else column[x] for x in order],
                                             type=pa.binary()) for column in values.values()],schema=schema)
        pq.write_table(table,path,compression='snappy' if i%2 else 'none',
                       data_page_version='2.0' if i&2 else '1.0',use_dictionary=bool(i&4),
                       row_group_size=65536,dictionary_pagesize_limit=8<<20,
                       data_page_size=512<<10,write_page_checksum=True)
        assert pq.read_table(path,page_checksum_verification=True).equals(table)
        generated.add(path)
    for n in WIDTHS:
        path=root/f'width-{n}.parquet'
        pq.write_table(pa.table({'s':[b'z'*n,None]}),path,compression='snappy',
                       use_dictionary=False,write_statistics=False)
        generated.add(path)
    path=root/'expected'
    path.write_text('\n'.join(expected)+'\n')
    generated.add(path)
    assert generated==set(root.iterdir())
    for f in sorted(generated):
        print(sha256(f.read_bytes()).hexdigest(),f.name,sep='  ')


if __name__=='__main__':
    build(Path('.build/vm-input/fold'))
