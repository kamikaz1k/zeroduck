"""Boundary cases for resolving filtered string offsets directly into place."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from struct import pack

import pyarrow as pa
import pyarrow.parquet as pq

KEYS = [bytes([k+1])*n for k,n in enumerate((1,3,7,8,15,16,33,65,257))]
NUMBERS = [None, 0, -(1<<63), (1<<63)-1, 1+(1<<44), 1]
SCHEMA = pa.schema([('s',pa.binary()),('n',pa.int64())])


def rows(shape,part,accepted):
    # Each row group is one page per column. Each shape goes through every
    # possible partial batch, a full one, and at least one full refill.
    data=[]
    for i in range(accepted):
        k=(i+part)%len(KEYS)
        n=None if not k else NUMBERS[(i+part+accepted)%6]
        data.append((KEYS[k],n))
        if shape!='dense' and i%7==0:
            data.extend([(b'',-1)]*((i+part)%12))
    if shape!='dense':
        data.extend([(b'',0)]*(1+accepted%15))
    if shape=='nullable':
        data.insert(len(data)//2,(None,1))
    return data


def digest(lines):
    return sha256(''.join(x+'\n' for x in sorted(lines)).encode()).hexdigest()


def expected(data):
    for op in ('ne','starts_with'):
        counts=Counter()
        values=defaultdict(set)
        pairs=Counter()
        for key,n in data:
            if key is None or (op=='ne' and not key):
                continue
            text='0x'+key.hex().upper()
            counts[text]+=1
            if n is not None:
                values[text].add(n)
            pairs[text,n]+=1
        assert len(pairs)<=64 and not values['0x01']
        assert ('0x' in counts)==(op=='starts_with' and any(k==b'' for k,_ in data))
        yield op, 'scalar', digest([str(len(counts))])
        yield op, 'counts', digest(f'{key},{n}' for key,n in counts.items())
        yield op, 'distinct', digest(f'{key},{len(values[key])}' for key in counts)
        yield op, 'composite', digest(f"{'NULL' if n is None else n},{key},{count}"
                                     for (key,n),count in pairs.items())


def save(path):
    print(f'{sha256(path.read_bytes()).hexdigest()}  {path.name}')


def build(root):
    root.mkdir(parents=True,exist_ok=True)
    manifest=root/'expected'
    with manifest.open('w') as file:
        for shape in ('plain','dense','nullable','dict','mixed'):
            data=[]
            for part in range(8):
                path=root/f'{shape}-{part}.parquet'
                dictionary=shape=='dict' or (shape=='mixed' and part%2==1)
                with pq.ParquetWriter(path,SCHEMA,compression='snappy' if part&2 else 'none',
                                      data_page_version='2.0' if part&4 else '1.0',
                                      use_dictionary=dictionary,write_page_checksum=True) as writer:
                    for accepted in range(0 if shape!='dense' else 1,35):
                        group=rows(shape,part,accepted)
                        writer.write_table(pa.Table.from_arrays(
                            [pa.array(x,type=f.type) for f,x in zip(SCHEMA,zip(*group))],schema=SCHEMA))
                        data.extend(group)
                save(path)
            for line in expected(data):
                print(shape,*line,file=file)
    save(manifest)

    # An otherwise valid page has 16 accepted keys, five empty keys
    # and a final length one byte larger than the remaining payload.
    for v in ('1.0','2.0'):
        path=root/f'damaged-{v}.parquet'
        last=b'last-invalid-length'
        items=KEYS[:8]*2+[b'']*5+[last]
        pq.write_table(pa.table({'s':pa.array(items,pa.binary()),'n':list(range(len(items)))}),
                       path,data_page_version=v,compression='none',use_dictionary=False,
                       write_statistics=False)
        blob=path.read_bytes()
        prefix=pack('<I',len(last))
        assert blob.count(prefix+last)==1
        path.write_bytes(blob.replace(prefix+last,pack('<I',len(last)+1)+last))
        save(path)


if __name__=='__main__':
    build(Path('.build/vm-input/direct'))
