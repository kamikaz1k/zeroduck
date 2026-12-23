"""Snappy transition matrix, exact guard boundaries and damaged second commands."""
from collections import Counter
from pathlib import Path
import sys
import pyarrow.parquet as pq
from snappy_commands import copy, literal, parquet

seed=bytes((i*73+i//7+i//61)%256 for i in range(4096))


def emit(tag,seq,body,salt):
    kind,k=tag&3,tag>>2
    if not kind:
        size=k+1
        payload=seed[salt:salt+size]
        # Vary the length prefix of an extended literal without inflating
        # the file. Zero high bytes are legal in a Snappy length field.
        encoded=bytes([tag])+(k.to_bytes(k-59,'little') if k>=60 else b'')+payload
    else:
        size=(k&7)+4 if kind==1 else k+1
        distance=((k>>3)<<8 if kind==1 else 2048)+64+(salt%192)
        assert size<=distance<=len(body)
        encoded=copy(1<<(kind-1),size,distance)
        begin=len(body)-distance
        payload=body[begin:begin+size]
    assert encoded[0]==tag and len(payload)==size
    seq.extend(encoded)
    body.extend(payload)


def make(out):
    out.mkdir(parents=True,exist_ok=True)
    counts=Counter()
    def valid(key,seq,body):
        assert 0<len(body)<=1048576
        file=out/f'ok-{key}.parquet'
        file.write_bytes(parquet(seq,len(body),byte_array=True))
        assert pq.read_table(file)['k'][0].as_py()==body
        counts[bytes(body)]+=1

    for start in range(0,256,4):
        body=bytearray(seed)
        seq=bytearray(literal(seed))
        for first in range(start,start+4):
            for second in range(256):
                emit(first,seq,body,second+1)
                emit(second,seq,body,first+501)
        seq+=literal(seed[:260])
        body+=seed[:260]
        valid(f'tags-{start:03d}',seq,body)
    # The Parquet builder puts a 5-byte literal (4-byte PLAIN length)
    # before this input. The guard tests both lengths before loading it.
    for compressed in (128,129,130):
        for expanded in (127,128,129):
            tail=seed[80:80+compressed-75]
            n=expanded-4-64-len(tail)
            seq=literal(seed[:64])+copy(2,n,32)+literal(tail)
            body=seed[:64]+seed[32:32+n]+tail
            assert len(seq)+5==compressed and len(body)+4==expanded
            yes='in' if compressed>=129 and expanded>=128 else 'out'
            valid(f'{yes}-{compressed}-{expanded}',seq,body)
    # A short first command, followed by an invalid offset while both
    # input and output have room. Use every short literal length.
    invalid=0
    for size in range(1,61):
        for width in (1,2,4):
            seq=literal(seed)+literal(seed[:size])+copy(width,8,0)+literal(seed[:256])
            declared=len(seed)+size+8+256
            (out/f'bad-{size}-{width}.parquet').write_bytes(parquet(seq,declared,byte_array=True))
            invalid+=1
    expected=sorted(f'0x{k.hex().upper()},{v}\n' for k,v in counts.items())
    (out/'expected.txt').write_text(''.join(expected))
    assert len(list(out.glob('ok-*.parquet')))==sum(counts.values())==73
    assert len(list(out.glob('bad-*.parquet')))==invalid==180
    print('65,536 ordered tag pairs, 9 guard edges,',invalid,'illegal distances')


if __name__=='__main__':
    make(Path(sys.argv[1]))
