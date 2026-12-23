"""Construct exact two-command Snappy windows without relying on an encoder."""
from hashlib import sha256
from pathlib import Path
import sys
import pyarrow.parquet as pq

sys.path.insert(0,'tests')
from snappy_commands import copy,literal,parquet

SEED=bytes((i*53+11)%251+1 for i in range(257))


def write(folder):
    folder.mkdir(exist_ok=True,parents=True)
    paths=set()
    rows=[]
    def save(name,data):
        path=folder/(name+'.parquet')
        assert path not in paths
        path.write_bytes(data)
        paths.add(path)
        return path

    def valid(name,cmd,body,width=0):
        path=save(name,parquet(cmd,len(body),byte_array=True))
        assert pq.read_table(path,use_threads=False)['k'][0].as_py()==body
        expected='0x'+body.hex().upper()+',1\n'
        rows.append((name,width,sha256(expected.encode()).hexdigest()))

    def start():
        # The initial four-byte length and an extended literal lead to
        # the first interior pair at a known boundary. Avoid zero bytes.
        return bytearray(literal(SEED[:97])),bytearray(SEED[:97])

    def append(cmd,body,n,width=0,d=0):
        if width:
            assert 1<=d<=len(body) and n<=64 and (width!=1 or 4<=n<=11)
            cmd+=copy(width,n,d)
            for _ in range(n):
                body.append(body[-d])
        else:
            cmd+=literal(SEED[:n])
            body+=SEED[:n]

    # For each length pair, make the second source read bytes of the
    # first result. Include literal pairs and an overlap in the scalar
    # backreference decoder. The expected key contains every output byte.
    for mode in ('dependent','literal','overlap','one'):
        cmd,body=start()
        for m in range(1,65):
            for n in range(1,65) if mode!='one' else range(4,12):
                append(cmd,body,m,0 if m<=60 and mode!='dependent' else 2,67)
                if mode=='literal' and n<=60:
                    append(cmd,body,n)
                else:
                    append(cmd,body,n,1 if mode=='one' else 2,max(1,n-(mode=='overlap')))
        append(cmd,body,192)
        assert len(body)<1<<20
        valid(mode,cmd,body)

    # Exactly one pair with a successful second transfer. A long final
    # literal cannot enter the short-copy code regardless of data values.
    for n in (1,15,16,17,30,31,32,33,60,61,63,64):
        for m,k in ((n,2),(2,n),(n,n)):
            cmd,body=start()
            append(cmd,body,m,0 if m<=60 else 2,64)
            append(cmd,body,k,2,k)
            append(cmd,body,192)
            valid(f'pair-{m}-{k}',cmd,body,max(m,k))
    # Extended literals and wide offsets in the second slot.
    for m in (1,16,17,31,32,60):
        for kind in (0,4):
            cmd,body=start()
            append(cmd,body,m)
            append(cmd,body,63,kind,64)
            append(cmd,body,192)
            valid(f'slow-{m}-{kind}',cmd,body,-1)
        for kind in (1,2,4):
            for d in (0,2000):
                cmd,body=start()
                append(cmd,body,m)
                cmd+=copy(kind,7,d)+literal(SEED[:192])
                save(f'bad-{m}-{kind}-{d}',parquet(cmd,len(body)+7+192,byte_array=True))
    # Check a transfer guard at exact and near page ends.
    for m in (1,16,17,31,32,60):
        for end in (125,126,127,128,129,130):
            cmd,body=start()
            append(cmd,body,m)
            append(cmd,body,8,2,8)
            append(cmd,body,end-m-8)
            assert len(body)==97+end
            valid(f'end-{m}-{end}',cmd,body)
    output=folder/'expected'
    with output.open('w') as f:
        for row in rows:
            print(*row,file=f)
    assert set(folder.glob('*.parquet'))==paths
    for path in sorted([output,*paths]):
        print(sha256(path.read_bytes()).hexdigest(),path.name,sep='  ')


if __name__=='__main__':
    write(Path('.build/vm-input/window'))
