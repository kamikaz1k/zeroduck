"""Small independent composite counts for batching and queue boundaries."""
from collections import Counter
from hashlib import sha256
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def generate(root):
    root.mkdir(exist_ok=True,parents=True)
    def digest(path):
        print(sha256(path.read_bytes()).hexdigest(),path.name,sep='  ')
    manifest=[]
    measures=[0,1,-1,2**63-1,-2**63,2**40,-2**40]
    groups=[b'a',b'\xff\x00',b'long'*14]
    for ident in [*range(34),47,48,49,63,64,65,129,255,256,257,1025]:
        for shape in ('dense','sparse','nullable'):
            pairs=Counter()
            keys=[]
            values=[]
            for row in range(ident):
                key=groups[(row//7)%len(groups)]
                value=measures[(row*5+ident)%len(measures)]
                if shape=='nullable' and row%11==0:
                    value=None
                if shape=='sparse':
                    keys.extend([b'',None]*(row%8))
                    values.extend([-2147483648,2147483647]*(row%8))
                pairs[key,value]+=1
                keys.append(key)
                values.append(value)
            # Keep the last selected offset independent of the page boundary.
            if shape!='dense' or not ident:
                keys.extend([b'']*17)
                values.extend([None if shape=='nullable' else -3]*17)
            table=pa.table({'s':pa.array(keys,pa.binary()),'n':pa.array(values,pa.int64())})
            f=root/f'{shape}-{ident}.parquet'
            pq.write_table(table,f,use_dictionary=bool(ident&1),
                           compression='snappy' if ident&2 else 'none',
                           data_page_version='2.0' if ident&4 else '1.0',
                           write_page_checksum=True)
            assert pq.read_table(f,page_checksum_verification=True,use_threads=False).equals(table)
            digest(f)
            expected=sorted(f"{'NULL' if n is None else n},0x{k.hex().upper()},{v}\n"
                            for (k,n),v in pairs.items())
            assert sum(pairs.values())==ident and len(expected)<64
            manifest.append(f"{f.name} {shape} {ident} {len(expected)} {sha256(''.join(expected).encode()).hexdigest()}\n")
    f=root/'expected'
    f.write_text(''.join(manifest))
    digest(f)


if __name__=='__main__':
    generate(Path('.build/vm-input/gather'))
