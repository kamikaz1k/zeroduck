"""Construct tied groups, unequal integers sharing a tag and a stable top 64."""
from collections import Counter
from hashlib import sha256
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def digest(rows):
    return sha256(''.join(s+'\n' for s in sorted(rows)).encode()).hexdigest()


def build(folder):
    folder.mkdir(exist_ok=True,parents=True)
    def save(path):
        print(sha256(path.read_bytes()).hexdigest(),path.name,sep='  ')
    labels=[b'',*(b'\0'+bytes([i,255]) for i in range(47))]
    summaries=[]
    for kind in ('same','varied'):
        # All 64 bits matter even if one tag has thousands of matches.
        levels=[None,0,-(1<<63),(1<<63)-(128 if kind=='same' else 1)]
        levels.extend((i<<36)+(0 if kind=='same' else i) for i in range(-32,33) if i)
        assert len(set(levels))==68
        if kind=='same':
            assert all(((n or 0)&127)==0 for n in levels)
        leaders=[(labels[i%48],levels[i]) for i in range(64)]
        counts=Counter()
        for shard in range(8):
            data=[(s,u) for u in levels for s in labels]
            offset=shard*401
            data=data[offset:]+data[:offset]
            for n,entry in enumerate(leaders,1):
                data.extend([entry]*sum(i%8==shard for i in range(n)))
            counts.update(data)
            data.extend([(None,0),(None,None)])
            s,u=zip(*data)
            table=pa.table({'s':pa.array(s,pa.binary()),'u':pa.array(u,pa.int64())})
            path=folder/f'{kind}-{shard}.parquet'
            pq.write_table(table,path,use_dictionary=bool(shard&1),
                           data_page_version='2.0' if shard&2 else '1.0',
                           compression='snappy' if shard&4 else 'none',row_group_size=513)
            save(path)
        assert len(counts)==48*68 and counts.most_common(65)[64][1]==8
        fmt=lambda s:'0x'+s.hex().upper()
        comp=digest(f"{'NULL' if u is None else u},{fmt(s)},{n}"
                    for (s,u),n in counts.most_common(64))
        distinct=digest(f'{fmt(s)},67' for s in labels)
        summaries.append(f'{kind} {comp} {distinct}\n')
    path=folder/'expected'
    path.write_text(''.join(summaries))
    save(path)


if __name__=='__main__':
    build(Path('.build/vm-input/slot-pairs'))
