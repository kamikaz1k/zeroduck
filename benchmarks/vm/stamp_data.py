"""Exercise increasing and decreasing log sizes, including all six ordinal bits."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def make(root):
    root.mkdir(parents=True,exist_ok=True)
    def emit(path):
        print(sha256(path.read_bytes()).hexdigest(),path.name,sep='  ')
    # The shaped diagnostic uses the low six bits of u only to distribute
    # pairs. Production chooses a partition with its usual mixed hash.
    sizes={0:3,1:4096,2:17,3:24576,4:128,5:129,6:127,7:32,31:513,63:768}
    numbers=(None,0,-1,1,-(1<<63),(1<<63)-1,1<<36,301)
    groups=defaultdict(set)
    def blob(num):
        if num is None:
            return b'null'
        return num.to_bytes(8,'big',signed=True)+b'\x00\xff'*(abs(num)%20)
    for part in range(8):
        keys=[]
        vals=[]
        def row(k,n):
            keys.append(k)
            vals.append(n)
            values=groups[k]
            if n is not None:
                values.add(n)
        for section in range(64):
            n=sizes.get(section,1+section%4)
            for i in range(part,n,8):
                x=(i//2+1)*64+section
                if i%2:
                    x-=1<<63
                row(numbers[i%len(numbers)],x)
                if i%31==0:
                    row(-33,None)
                    row(numbers[i%len(numbers)],x)
        row(301,-(1<<63))
        row(None,(1<<63)-1)
        row(0,0)
        row(-33,None)
        table=pa.table(dict(g=pa.array(keys,pa.int64()),s=pa.array([blob(n) for n in keys],pa.binary()),
                            u=pa.array(vals,pa.int64()),ok=pa.array([1]*len(vals),pa.int32())))
        file=root/f'part-{part}.parquet'
        pq.write_table(table,file,use_dictionary=bool(part&1),write_page_checksum=True,
                       row_group_size=1031,data_page_version='2.0' if part&2 else '1.0',
                       compression='snappy' if part&4 else 'none')
        assert pq.read_table(file,page_checksum_verification=True,use_threads=False).equals(table)
        emit(file)
    assert len(groups)==9 and not groups[-33]
    for mode in ('bytes','ints'):
        def key(n):
            if mode=='bytes':
                return '0x'+blob(n).hex().upper()
            return str(n) if n is not None else 'NULL'
        path=root/f'{mode}.csv'
        path.write_text(''.join(sorted(f'{key(g)},{len(ns)}\n' for g,ns in groups.items())))
        emit(path)


if __name__=='__main__':
    make(Path('.build/vm-input/stamps'))
