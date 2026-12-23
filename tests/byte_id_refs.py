"""Test the boundary between validated byte IDs and ignored packed padding."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import struct

import pyarrow as pa
import pyarrow.parquet as pq

from metadata_order import uint
from snappy_commands import num


def make(width, count, tail, corrupt=None, large=False, *, integer=None, byte_groups=False):
    # Required dictionary and independent signed PLAIN measures.
    if integer is None:
        kind=6
        values = [b'']+[i.to_bytes(4,'little')+b'\0\xff' for i in range(1,count)]
        dictionary = b''.join(struct.pack('<I',len(s))+s for s in values)
    else:
        assert integer in (32,64)
        kind=integer//32
        values=[0,-(1<<(integer-1)),(1<<(integer-1))-1,-1]+list(range(1,count+1))
        values=values[:count]
        dictionary=b''.join(n.to_bytes(integer//8,'little',signed=True) for n in values)
    size = num(len(dictionary))
    page = b'\x15\x04\x15'+size+b'\x15'+size+b'\x4c\x15'+num(count)+b'\x15\x00\x00\x00'+dictionary
    stream = bytearray([width])
    ids = []
    fill = (1<<width)-1
    take = [0,1,count-1,1,min(3,count-1),0,1,count-1]
    def packed(seq, damage=None):
        ids.extend(seq)
        seq = seq+[fill]*(-len(seq)%8)
        if damage is not None:
            seq[damage] = fill
        stream.extend(uint(2*(len(seq)//8)+1))
        for i in range(0,len(seq),8):
            stream.extend(sum(v<<(width*j) for j,v in enumerate(seq[i:i+8])).to_bytes(width,'little'))
    def repeat(n,k):
        ids.extend([k]*n)
        stream.extend(uint(2*n))
        stream.extend(k.to_bytes((width+7)//8,'little'))
    packed(take*8, corrupt if isinstance(corrupt,int) else None)
    for i,n in enumerate((1,7,8,9,15,16,17,136)):
        repeat(n,take[i])
        packed(take)
    if large:
        repeat(count*2,count-1)
    if corrupt == 'repeat':
        stream.extend(uint(2)+count.to_bytes((width+7)//8,'little'))
        ids.append(0)
    elif corrupt == 'overrun':
        stream.extend(uint(12)+bytes((width+7)//8))
        ids.append(0)
    else:
        packed(take[:tail],tail-1 if corrupt=='last' else None)
        if corrupt == 'short':
            stream.pop()
        if corrupt == 'extra':
            stream.append(0)
    rows = num(len(ids))
    def data(buf,encoding):
        header = b'\x15\x00\x15'+num(len(buf))+b'\x15'+num(len(buf))
        return header+b'\x2c\x15'+rows+b'\x15'+num(encoding)+b'\x15\x06\x15\x06\x00\x00'+buf
    first = page+data(stream,8)
    numbers = [(-(1<<63),-1,0,1,(1<<63)-1)[i%5] for i in range(len(ids))]
    if byte_groups:
        assert integer in (32,64)
        # Exclude the first eight IDs to check that validation precedes
        # filtering. Hold the group fixed within runs and cross boundaries.
        second_kind=6
        choices=(b'',b'k',b'\0\xff',b'abc',b'',b'k',b'12345678901234567')
        numbers=[choices[(i//8)%len(choices)] for i in range(len(ids))]
        second=data(b''.join(struct.pack('<I',len(k))+k for k in numbers),0)
    else:
        second_kind=2
        second=data(b''.join(struct.pack('<q',n) for n in numbers),0)
    schema=(b'\x48\x04root\x15\x04\x00\x15'+num(kind)+b'\x25\x00\x18\x01s\x00\x15'+
            num(second_kind)+b'\x25\x00\x18\x01n\x00')
    def chunk(kind,enc,name,size,start,extra=b''):
        meta = b'\x15'+num(kind)+b'\x19'+enc+b'\x19\x18\x01'+name+b'\x15\x00\x16'+rows
        meta += b'\x16'+num(size)+b'\x16'+num(size)+b'\x26'+num(start)+extra+b'\x00'
        return b'\x26\x00\x1c'+meta+b'\x00'
    chunks = chunk(kind,b'\x35\x00\x06\x10',b's',len(first),4+len(page),b'\x26\x08')
    chunks += chunk(second_kind,b'\x25\x00\x06',b'n',len(second),4+len(first))
    group = b'\x19\x2c'+chunks+b'\x16'+num(len(first)+len(second))+b'\x16'+rows+b'\x00'
    footer = b'\x15\x02\x19\x3c'+schema+b'\x16'+rows+b'\x19\x1c'+group+b'\x00'
    raw = b'PAR1'+first+second+footer+struct.pack('<I',len(footer))+b'PAR1'
    return raw, [values[k] for k in ids], numbers


def answers(keys, numbers):
    def digest(lines):
        return sha256(''.join(s+'\n' for s in sorted(lines)).encode()).hexdigest()
    for op in ('starts_with','ne'):
        pairs = Counter()
        groups = defaultdict(set)
        for key,n in zip(keys,numbers):
            if key is None or (not key and op=='ne'):
                continue
            group = '0x'+key.hex().upper()
            pairs[group,n]+=1
            if n is not None:
                groups[group].add(n)
            else:
                groups[group]
        assert len(pairs)<=64
        yield op,'d',digest(f'{k},{len(v)}' for k,v in groups.items())
        yield op,'c64',digest(f'{n if n is not None else "NULL"},{k},{v}' for (k,n),v in pairs.items())


def generate(root):
    root.mkdir(exist_ok=True,parents=True)
    def record(path):
        print(sha256(path.read_bytes()).hexdigest(), path.name, sep='  ')
    def save(name,raw,keys,numbers,route):
        path = root/(name+'.parquet')
        path.write_bytes(raw)
        record(path)
        assert pq.read_table(path).to_pydict() == {'s':keys,'n':numbers}
        for op,mode,digest in answers(keys,numbers):
            index.append(f'{name} {route} {op} {mode} {digest}\n')
    index = []
    for width in range(1,25):
        count = min(9,max(2,(1<<width)-1))
        tail = 1+(width-1)%7
        name = f'width{width}'
        save(name,*make(width,count,tail), int(width<=16))
        damage = ['repeat','overrun','extra','short']
        if width>1:
            damage.extend([*range(8),'last'])
        for what in damage:
            path = root/f'bad-{name}-{what}.parquet'
            path.write_bytes(make(width,count,tail,what)[0])
            record(path)
    save('sparse',*make(10,900,7),0)
    save('high',*make(16,65536,5,large=True),1)
    for name,nullable in (('mixed',False),('null',True)):
        keys = [None if nullable and i%13==0 else (b'',b'\xff',b'k\0')[i%3] for i in range(26414)]
        numbers = [None if i%5==0 else i%11 for i in range(len(keys))]
        sink = pa.BufferOutputStream()
        pq.write_table(pa.table({'s':keys,'n':numbers}),sink,use_dictionary=True,
                       data_page_version='2.0',data_page_size=1024,compression='snappy')
        save(name,sink.getvalue().to_pybytes(),keys,numbers,int(not nullable))
    path = root/'expected'
    path.write_text(''.join(index))
    record(path)


if __name__ == '__main__':
    generate(Path('.build/vm-input/byte-refs'))
