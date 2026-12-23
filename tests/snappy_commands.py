"""One required INT32 or BYTE_ARRAY column with exact Snappy commands, independent of encoder choices."""
import pyarrow.parquet as pq
from metadata_order import uint

def num(n):
    return uint(n*2)

def literal(data):
    n=len(data)-1
    if n<60: return bytes([n<<2])+data
    width=(n.bit_length()+7)//8
    return bytes([(59+width)<<2])+n.to_bytes(width,'little')+data

def copy(width,n,d):
    if width==1:
        return bytes([1|((n-4)<<2)|((d>>8)<<5),d&255])
    return bytes([(2 if width==2 else 3)|((n-1)<<2)])+d.to_bytes(width,'little')

def parquet(commands,size,*,byte_array=False):
    assert byte_array or size%4==0
    if byte_array:
        commands=literal(size.to_bytes(4,'little'))+commands
        size+=4
    physical=num(6 if byte_array else 1)
    rows=num(1 if byte_array else size//4)
    payload=uint(size)+commands
    # DataPageHeader V1 with PLAIN data, RLE levels. Required values have no levels.
    header=b'\x15\x00\x15'+num(size)+b'\x15'+num(len(payload))+b'\x2c\x15'+rows+b'\x15\x00\x15\x06\x15\x06\x00\x00'
    stored=num(len(header)+len(payload))
    raw=num(len(header)+size)
    schema=b'\x48\x04root\x15\x02\x00\x15'+physical+b'\x25\x00\x18\x01k\x00'
    meta=b'\x15'+physical+b'\x19\x25\x00\x06\x19\x18\x01k\x15\x02\x16'+rows+b'\x16'+raw+b'\x16'+stored+b'\x26\x08\x00'
    chunk=b'\x26\x00\x1c'+meta+b'\x00'
    group=b'\x19\x1c'+chunk+b'\x16'+raw+b'\x16'+rows+b'\x00'
    footer=b'\x15\x02\x19\x2c'+schema+b'\x16'+rows+b'\x19\x1c'+group+b'\x00'
    return b'PAR1'+header+payload+footer+len(footer).to_bytes(4,'little')+b'PAR1'

def exercise_snappy(out,check):
    seed=bytes((37*i+i//257)%256 for i in range(65536))
    for width,distances in [(1,[1,7,16,255,256,511,1024,2047]),
                            (2,[1,4,15,16,17,255,256,2048,65535]),(4,[1,16,65536])]:
        decoded=bytearray(seed)
        commands=bytearray(literal(seed))
        for d in distances:
            for n in (range(4,12) if width==1 else range(1,65)):
                commands+=copy(width,n,d)
                for _ in range(n): decoded.append(decoded[-d])
        pad=b'x'*(-len(decoded)%4)
        if pad:
            commands+=literal(pad)
            decoded+=pad
        # Finish directly on a copy, including a one-byte offset at EOF.
        commands+=copy(width,4,1)
        decoded+=decoded[-1:]*4
        name=f'copy{width}'
        dest=out/(name+'.parquet')
        dest.write_bytes(parquet(commands,len(decoded)))
        assert pq.read_table(dest)['k'].combine_chunks().buffers()[1].to_pybytes()==decoded
        check(name,'k','ge',-2147483648,'k','@','k>=-2147483648')
        for i,bad in enumerate([copy(width,4,0),copy(width,4,5),copy(width,4,1)[:-1],copy(width,5,1)]):
            tag=f'copy{width}-bad{i}'
            (out/(tag+'.parquet')).write_bytes(parquet(literal(b'abcd')+bad,8))
            check(tag,'k','ge',0,'k','@')
    # A short literal and a copy share an input and output guard. Exercise
    # legal self-overlaps as well as distances smaller than a full vector
    # but at least as large as the logical command length.
    for width in (1,2,4):
        commands = bytearray(literal(seed[:65]))
        decoded = bytearray(seed[:65])
        for m in range(1,18):
            for n in (range(4,12) if width==1 else (1,2,7,8,15,16,17,32,64)):
                for d in sorted(set([max(1,n-1),n,n+1,15,16,17,33,64])):
                    commands += literal(seed[512:512+m])+copy(width,n,d)
                    decoded += seed[512:512+m]
                    for _ in range(n):
                        decoded.append(decoded[-d])
        tail = seed[:80+(-len(decoded))%4]
        name = 'numeric-pairs-'+str(width)
        path = out/(name+'.parquet')
        path.write_bytes(parquet(commands+literal(tail),len(decoded)+len(tail)))
        assert pq.read_table(path)['k'].combine_chunks().buffers()[1].to_pybytes()==decoded+tail
        check(name,'k','nn',0,'k','@','k IS NOT NULL')
        check(name,'k','lt',0,'k','@','k<0')
        for n in (1,8,16):
            for d in (0,n+1):
                name = f'numeric-bad-{width}-{n}-{d}'
                size = n+8
                tail = seed[:80+(-size)%4]
                stream = literal(seed[:n])+copy(width,8,d)+literal(tail)
                (out/(name+'.parquet')).write_bytes(parquet(stream,size+len(tail)))
                check(name,'k','nn',0,'k','@')
    for n in range(24,39):
        data = seed[:8]+seed[:8]+seed[:n-16]
        # An extended-length literal at the start keeps the guard cases
        # independent of any leading alignment.
        for mode in ('input','output'):
            head = seed[:68+(-n)%4]
            end = literal(data[16:]) if mode=='input' else b''.join(literal(bytes([c])) for c in data[16:])
            name = f'numeric-{mode}-{n}'
            extra = copy(2,8,8)
            stream = literal(head)+literal(data[:8])+extra+end
            if mode=='input':
                # The last n bytes cover both commands and their trailer.
                # Split the trailer into enough literal headers for n.
                tail = data[16:]
                end = b''.join(literal(bytes([c])) for c in tail[:3])+literal(tail[3:])
                stream = literal(head)+literal(data[:8])+extra+end
                assert len(stream)-len(literal(head))==n
            path = out/(name+'.parquet')
            path.write_bytes(parquet(stream,len(head)+n))
            assert pq.read_table(path)['k'].combine_chunks().buffers()[1].to_pybytes()==head+data
            check(name,'k','nn',0,'k','@','k IS NOT NULL')
