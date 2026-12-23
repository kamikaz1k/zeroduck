"""Checked dictionary measures with byte groups, sparse rows and changing dictionaries."""
from hashlib import sha256
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from byte_id_refs import answers, make


def generate(root):
    root.mkdir(exist_ok=True,parents=True)
    manifest=[]
    expected=[]
    def save(name,data):
        (root/name).write_bytes(data)
        manifest.append(f'{sha256(data).hexdigest()}  {name}\n')

    def valid(name,raw,measures,keys,route):
        t=pq.read_table(pa.BufferReader(raw),use_threads=False)
        assert t['n'].to_pylist()==keys and t['s'].to_pylist()==measures
        save(name+'.parquet',raw)
        for op,mode,digest in answers(keys,measures):
            expected.append(f'{name} {route} {op} {mode} {digest}\n')

    for bits in (32,64):
        for width in range(1,25):
            count=min(9,max(2,(1<<width)-1))
            tail=1+(width-1)%7
            name=f'i{bits}-w{width}'
            args=dict(integer=bits,byte_groups=True)
            raw,values,keys=make(width,count,tail,**args)
            assert keys[:8]==[b'']*8 and any(keys[8:])
            valid(name,raw,values,keys,'narrow' if width<=16 else 'wide')
            changes=['repeat','overrun','extra','short']
            if width>1:
                changes.extend([*range(8),'last'])
            for change in changes:
                save(f'bad-{name}-{change}.parquet',make(width,count,tail,change,**args)[0])
        for width,count in ((16,65536),(17,65537)):
            raw,values,keys=make(width,count,7,large=True,integer=bits,byte_groups=True)
            valid(f'i{bits}-limit{width}',raw,values,keys,'narrow' if width==16 else 'wide')

        for layout in ('nullable','plain','reset','rejected','mixed'):
            values=[]
            keys=[]
            for i in range(4096):
                group=i//512
                # Reset puts ID zero at both sides of the boundary with
                # a different signed value and an identical group key.
                value=group-4 if layout=='reset' else (i//17+group)%7-3
                missing=layout=='nullable' or (layout=='mixed' and group%2==0)
                values.append(None if missing and i%9==0 else value)
                keys.append(b'' if layout=='rejected' else b'g' if layout=='reset'
                            else [b'',b'x',b'\xff',None,b'g'][i%5])
            table=pa.table({'s':pa.array(values,pa.int32() if bits==32 else pa.int64()),
                            'n':pa.array(keys,pa.binary())})
            stream=pa.BufferOutputStream()
            pq.write_table(table,stream,row_group_size=512,use_dictionary=layout!='plain',
                           write_statistics=False,compression='snappy',data_page_version='1.0')
            valid(f'i{bits}-{layout}',stream.getvalue().to_pybytes(),values,keys,
                  'skip' if layout in ('plain','nullable') else layout)
    save('expected',''.join(expected).encode())
    root.with_suffix('.sha256').write_text(''.join(manifest))
    print(len(expected)//4,'valid pages or files,',len(expected),'queries,',
          len(manifest)-1-len(expected)//4,'invalid streams')


if __name__=='__main__':
    generate(Path('.build/vm-input/measure-ids'))
