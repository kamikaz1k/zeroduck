"""Boundary tests for lending scalar byte-key pages to idle workers."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import random
import sys
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0,'tests')
from metadata_order import uint
from mixed_pages import move_ids
from snappy_commands import literal,num


def alternating(values):
    # A single required leaf lets V1, compressed V2 and uncompressed
    # V2 occupy the same chunk. Leave the physical row order unchanged.
    all_pages=[]
    raw=0
    counts=Counter()
    for i,start in enumerate(range(0,len(values),512)):
        chunk=values[start:start+512]
        body=b''.join(len(v).to_bytes(4,'little')+v for v in chunk)
        n=num(len(chunk))
        mode=(0,0,1,0,2)[i%5]
        counts[mode]+=1
        contents=uint(len(body))+literal(body) if mode!=2 else body
        header=(b'\x15'+num(3 if mode else 0)+b'\x15'+num(len(body))+b'\x15'+num(len(contents)))
        if mode:
            header+=b'\x5c\x15'+n+b'\x15\x00\x15'+n+b'\x15\x00\x15\x00\x15\x00'
            header+=b'\x11' if mode==1 else b'\x12'
        else:
            header+=b'\x2c\x15'+n+b'\x15\x00\x15\x06\x15\x06'
        header+=b'\x00\x00'
        raw+=len(header)+len(body)
        all_pages.append(header+contents)
    assert min(counts.values())>=10 and len(counts)==3
    payload=b''.join(all_pages)
    rows=num(len(values))
    # Compact Protocol column metadata for k BYTE_ARRAY with Snappy.
    schema=b'\x48\x04root\x15\x02\x00\x15\x0c\x25\x00\x18\x01k\x00'
    meta=(b'\x15\x0c\x19\x25\x00\x06\x19\x18\x01k\x15\x02\x16'+rows+
          b'\x16'+num(raw)+b'\x16'+num(len(payload))+b'\x26\x08\x00')
    group=b'\x19\x1c\x26\x00\x1c'+meta+b'\x00\x16'+num(raw)+b'\x16'+rows+b'\x00'
    footer=b'\x15\x02\x19\x2c'+schema+b'\x16'+rows+b'\x19\x1c'+group+b'\x00'
    return b'PAR1'+payload+footer+len(footer).to_bytes(4,'little')+b'PAR1'


def build(root):
    rng=random.Random(76731)
    root.mkdir(exist_ok=True,parents=True)
    pool=[(b'yes/' if i%3 else b'no/')+rng.randbytes(13+i%51).hex().encode()
          +(b'.org/' if i%7 else b'.net/') for i in range(74119)]
    assert len(set(pool))==len(pool)
    values=[b'' if i%103==0 else pool[(i*541+31*(i//111))%len(pool)] for i in range(130417)]
    nulls=[v if i%19 else None for i,v in enumerate(values)]
    files=set()
    oracle=[]
    pad=root/'pad.parquet'
    pq.write_table(pa.table({'k':pa.array([None]*13,type=pa.binary())}),pad,
                   compression='none',use_dictionary=False,write_statistics=False)
    files.add(pad)
    # The spare workers' files have to match the heavy file's repetition.
    # An existing nonempty key leaves all four DISTINCT results unchanged.
    required=root/'required.parquet'
    duplicate=min(set(values).intersection(pool[:513]))
    pq.write_table(pa.Table.from_arrays([pa.array([duplicate]*13, type=pa.binary())],
                   schema=pa.schema([pa.field('k',pa.binary(),nullable=False)])),required,
                   compression='none',use_dictionary=False,write_statistics=False)
    files.add(required)
    def inventory(label,rows,*,same_order=True):
        path=root/(label+'.parquet')
        reread=pq.read_table(path,use_threads=False,page_checksum_verification=True)['k']
        assert len(reread)==len(rows)
        if same_order:
            assert reread.to_pylist()==rows
        else:
            assert Counter(reread.to_pylist())==Counter(rows)
        live={v for v in rows if v is not None}
        if not pq.read_schema(path).field('k').nullable:
            assert duplicate in live
        oracle.append(f'{label} {len(rows)} {len(live-{b""})} {len(live)} '
                      f'{sum(k.startswith(b"yes/") for k in live)} '
                      f'{sum(b".net/" in k for k in live)}')
        files.add(path)
    for name,rows in [('tiny',[b'',b'yes/small.net/',b'no/one',None]*31),
                      ('plain',values),('checked',nulls),('dict',nulls),
                      ('begin',nulls),('v2',nulls),('uncompressed',values),
                      ('reuse',[pool[i%513] for i in range(len(values))])]:
        schema=pa.schema([pa.field('k',pa.binary(),nullable=None in rows)])
        table=pa.Table.from_arrays([pa.array(rows,type=pa.binary())],schema=schema)
        path=root/(name+'.parquet')
        pq.write_table(table,path,use_dictionary=name in ('dict','begin'),
                       compression='none' if name=='uncompressed' else 'snappy',
                       write_statistics=False,write_page_checksum=name in ('begin','checked','v2'),
                       row_group_size=len(rows),write_batch_size=211,
                       data_page_size=64000,dictionary_pagesize_limit=(16<<20 if name=='dict' else 131072),
                       data_page_version='2.0' if name=='v2' else '1.0')
        inventory(name,rows)
        if name=='begin':
            for key,split in (('middle',True),('end',False)):
                dest=root/(key+'.parquet')
                a,b=move_ids(path,dest,0,split=split)
                assert a>64 and b>0
                inventory(key,rows,same_order=False)
        if name=='checked':
            col=pq.ParquetFile(path).metadata.row_group(0).column(0)
            body=bytearray(path.read_bytes())
            corrupt=col.data_page_offset+col.total_compressed_size-17
            body[corrupt]^=1
            broken=root/'damaged.parquet'
            broken.write_bytes(body)
            try:
                pq.read_table(broken,use_threads=False,page_checksum_verification=True)
            except (OSError,pa.ArrowInvalid) as err:
                assert 'checksum' in str(err).lower()
            else:
                raise AssertionError('the damaged final page went undetected')
            files.add(broken)
    mixed=root/'alternating.parquet'
    mixed.write_bytes(alternating(values))
    inventory('alternating',values)
    for shape in ('plain','checked','begin','middle','end','alternating','reuse'):
        path=root/(shape+'.parquet')
        assert pq.ParquetFile(path).metadata.row_group(0).column(0).total_compressed_size>1<<20
    expected=root/'expected'
    expected.write_text('\n'.join(oracle)+'\n')
    files.add(expected)
    assert set(root.glob('*'))==files
    for f in sorted(files):
        print(sha256(f.read_bytes()).hexdigest(),f.name,sep='  ')


if __name__=='__main__':
    build(Path('.build/vm-input/lend'))
