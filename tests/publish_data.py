"""One unused dictionary entry first appears on a later PLAIN page."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq

from byte_id_refs import make


def generate(directory):
    directory.mkdir(parents=True,exist_ok=True)
    rows={}
    def save(path):
        print(sha256(path.read_bytes()).hexdigest(),' '+path.name)
    raw,encoded,_=make(8,243,5)
    source=directory/'ids.parquet'
    source.write_bytes(raw)
    save(source)
    schema=pq.read_schema(source)
    assert not schema.field('s').nullable
    rows['ids']=encoded
    unseen=b'\x02\0\0\0\0\xff'
    seen=b'\x01\0\0\0\0\xff'
    assert seen in encoded and unseen not in encoded and len(set(encoded))==4
    for i in range(8):
        name='plain'+str(i)
        path=directory/(name+'.parquet')
        keys=[unseen,seen,b'',b'x',b'\0\xff']
        # Every list crosses a queue boundary and a long private reservation.
        keys.extend(bytes([(n+i)%253])+b'\0'*(n-1) for n in (1,2,3,4,7,8,9,15,16,17,31,32,33,127,257))
        keys.extend([unseen]*257+[seen]*67+[b'x']*137+[b'']*15)
        keys.extend([bytes([128+i])*(98304+i),unseen,seen])
        if i&2:
            keys.reverse()
        rows[name]=keys
        data=pa.Table.from_arrays([pa.array(keys,type=pa.binary()),pa.array(range(len(keys)))],schema=schema)
        pq.write_table(data,path,compression='snappy' if i&1 else 'none',use_dictionary=False,
                       data_page_version='2.0' if i&4 else '1.0',write_statistics=False,
                       row_group_size=73,write_page_checksum=True)
        save(path)
    plain=['plain'+str(k) for k in range(8)]
    shapes={'only':['ids'],'new':['plain0'],'first':['ids','plain0'],
            'last':['plain0','ids'],'shards':plain,
            'interleaved':[x for k in plain for x in ('ids',k)],'repeat':['plain0']*8}
    path=directory/'expected'
    with path.open('w') as out:
        for label,files in shapes.items():
            for op in ('ne','starts_with'):
                hist=Counter(k for f in files for k in rows[f] if k or op=='starts_with')
                lines=sorted('0x'+k.hex().upper()+','+str(n)+'\n' for k,n in hist.items())
                digest=sha256(''.join(lines).encode()).hexdigest()
                print(label,op,len(hist),digest,*files,file=out)
    save(path)


if __name__=='__main__':
    generate(Path('.build/vm-input/publish'))
