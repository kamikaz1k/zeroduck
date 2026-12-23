"""Exercise every hybrid group width, including invalid final lanes."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from byte_id_refs import make


def generate(root):
    root.mkdir(exist_ok=True,parents=True)
    files=[]
    answers=[]
    def save(name,raw):
        path=root/name
        path.write_bytes(raw)
        files.append(f'{sha256(raw).hexdigest()}  {name}\n')

    for bits in (32,64):
        for width in range(1,25):
            count=min(9,max(2,(1<<width)-1))
            tail=1+(width-1)%7
            name=f'i{bits}-w{width}'
            raw,keys,values=make(width,count,tail,integer=bits)
            groups=defaultdict(set)
            for key,value in zip(keys,values):
                groups[key].add(value)
            actual=pq.read_table(pa.BufferReader(raw))
            assert actual.column('s').to_pylist()==keys
            assert actual.column('n').to_pylist()==values
            save(f'{name}.parquet',raw)
            data=''.join(sorted(f'{key},{len(seen)}\n' for key,seen in groups.items()))
            answers.append(f'{name} {int(width<=16)} {sha256(data.encode()).hexdigest()}\n')
            corrupt=['repeat','overrun','extra','short']
            if width>1:
                corrupt.extend([*range(8),'last'])
            for change in corrupt:
                save(f'bad-{name}-{change}.parquet',make(width,count,tail,change,integer=bits)[0])
        for label,width,count,tail,large,eligible in (
                ('full',16,65536,7,True,1),('sparse',10,900,5,False,0),
                ('wide',17,65537,3,True,0)):
            name=f'i{bits}-{label}'
            raw,keys,values=make(width,count,tail,large=large,integer=bits)
            save(f'{name}.parquet',raw)
            groups=defaultdict(set)
            for key,value in zip(keys,values):
                groups[key].add(value)
            data=''.join(sorted(f'{key},{len(seen)}\n' for key,seen in groups.items()))
            answers.append(f'{name} {eligible} {sha256(data.encode()).hexdigest()}\n')
    save('expected',''.join(answers).encode())
    root.with_suffix('.sha256').write_text(''.join(files))
    print(len(answers),'valid matrices and',len(files)-len(answers)-1,'damaged streams')


if __name__=='__main__':
    generate(Path('.build/vm-input/integer-ids'))
