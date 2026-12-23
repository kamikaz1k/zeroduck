"""Synthetic binary keys for the reservation and rank walk checks."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def build(root):
    root.mkdir(parents=True,exist_ok=True)
    sizes=(4,6,8,11,12,13,19,20,21,24,31,41,55,63,79,127,257)
    counters=Counter()
    measures=defaultdict(set)
    pairs=Counter()
    edges=(0,1,2,3,7,8,12,13,15,16,17,31,32,63,64,65)
    hot=[bytes([i])*size for i,size in enumerate(edges)]
    for part in range(8):
        # In composite mode the first inline value replaces the key's
        # pointer. A real record can have zero at both +0 and +16.
        rows=[(b'',0)]*90
        rows.extend([(None,0)]*7)
        for i,key in enumerate(hot[1:],1):
            n=(0,None,-(1<<63),(1<<63)-1,(1<<32)+11,-1)[i%6]
            rows.extend([(key,n)]*(90-4*i))
        for j in range(4101):
            key=(part*5000+j).to_bytes(4,'little')+bytes([173])*(sizes[j%len(sizes)]-4)
            rows.append((key,j if j%3 else None))
            if j%17==0:
                rows.append((key,-j))
        # Nonuniform strides leave gaps before, on and after a 64 KiB cell.
        # The upper bound is a 1 MiB key, even across data pages.
        for j,size in enumerate((65516,65517,98220,98221,98304,98305,196608)):
            rows.insert(101+501*j,(bytes([128+part])*size,part-j))
        if part==1:
            rows.append((bytes([255])*(1<<20),0))
        rows.extend([(hot[7],None),(hot[7],0),(hot[7],-1)])
        for key,n in rows:
            if key is not None:
                counters[key]+=1
                pairs[n,key]+=1
                if n is not None:
                    measures[key].add(n)
        table=pa.table({'s':pa.array([k for k,n in rows],pa.binary()),
                        'n':pa.array([n for k,n in rows],pa.int64())})
        path=root/f'keys-{part}.parquet'
        pq.write_table(table,path,compression='snappy' if part%2 else 'none',
                       data_page_version='2.0' if part&2 else '1.0',row_group_size=1853,
                       use_dictionary=bool(part&4),write_page_checksum=True)
        print(f'{sha256(path.read_bytes()).hexdigest()}  {path.name}')

    def fmt(k):
        return '0x'+k.hex().upper()
    def digest(rows):
        return sha256(''.join(row+'\n' for row in rows).encode()).hexdigest()
    counts=counters.most_common(11)
    winners=pairs.most_common(11)
    assert winners[0]==((0,b''),720) and counts[0]==(b'',720)
    for rank in (counts,winners):
        assert all(a[1]>b[1] for a,b in zip(rank,rank[1:]))
    values={
        'scalar':digest([str(len(counters))]),
        'counts':digest(sorted(f'{fmt(k)},{n}' for k,n in counters.items())),
        'distinct':digest(sorted(f'{fmt(k)},{len(measures[k])}' for k in counters)),
        'top':digest([f'{fmt(k)},{n}' for k,n in counts[:10]]),
        'composite':digest([f"{'NULL' if n is None else n},{fmt(k)},{count}"
                            for (n,k),count in winners[:10]]),
    }
    path=root/'expected'
    path.write_text(''.join(f'{case} {d}\n' for case,d in values.items()))
    print(f'{sha256(path.read_bytes()).hexdigest()}  expected')


if __name__=='__main__':
    build(Path('.build/vm-input/reservations'))
