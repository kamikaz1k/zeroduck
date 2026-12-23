"""Common byte keys, mixed codecs, nulls and both sides of the 32 byte cutoff."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import random

import pyarrow as pa
import pyarrow.parquet as pq


def keys(big):
    lengths = (list(range(33,101)) + [111,112,113,127,128,129,255,256,257,511,512,
                513,4095,4096,4097,65535,65536,65537]) if big else list(range(1,33))
    for n in lengths:
        s = bytes((n+i*7)%251 for i in range(n))
        yield s
        for x in {0,n//2,n-1}:
            yield s[:x]+bytes([s[x]^255])+s[x+1:]
    if big:
        for i in range(16):
            yield (i.to_bytes(8,'little')+i.to_bytes(8,'big'))*8
        for x in (b'\x00', b'\xff'):
            yield x*(1<<20)


def build(root):
    root.mkdir(exist_ok=True,parents=True)
    manifest = root/'expected'
    paths = {manifest}
    summaries = []
    for kind in ('small','large'):
        all_keys = list(keys(kind=='large'))
        assert len(set(all_keys)) == len(all_keys)
        counts = Counter()
        users = defaultdict(set)
        for part in range(8):
            rng = random.Random(41235+part)
            rows = [(None,None),(b'',42)]
            for i,k in enumerate(all_keys):
                if len(k)>65537 and part>1:
                    continue
                repeats = 1 if len(k)>4097 else 1+(i+part)%5
                for j in range(repeats):
                    v = None if i%13==0 or (part+j)%11==0 else ((part+j)%7-3)*(1<<45)
                    rows.append((k,v))
                    counts[k]+=1
                    if v is not None:
                        users[k].add(v)
            rng.shuffle(rows)
            file = root/f'{kind}-{part}.parquet'
            table = pa.table({'s':pa.array([k for k,_ in rows],type=pa.binary()),
                              'n':pa.array([n for _,n in rows],type=pa.int64())})
            pq.write_table(table,file,compression='snappy' if part&1 else 'none',
                           data_page_version='2.0' if part&2 else '1.0',
                           use_dictionary=bool(part&4),write_page_checksum=True,
                           row_group_size=113,write_batch_size=13)
            assert pq.read_table(file,page_checksum_verification=True).equals(table)
            paths.add(file)
        for task in ('count','distinct'):
            def line(k):
                n = counts[k] if task=='count' else len(users[k])
                return '0x'+k.hex().upper()+','+str(n)+'\n'
            answers = sorted(line(k) for k in counts)
            digest = sha256(''.join(answers).encode()).hexdigest()
            summaries.append(f'{kind} {task} {len(answers)} {digest}')
    for n in (32,33,1<<20,(1<<20)+1):
        name = root/f'width-{n}.parquet'
        pq.write_table(pa.table({'s':[b'x'*n]}), name, compression='snappy',
                       use_dictionary=False,write_statistics=False)
        paths.add(name)
    manifest.write_text('\n'.join(summaries)+'\n')
    assert set(root.glob('*')) == paths
    for f in sorted(paths):
        print(sha256(f.read_bytes()).hexdigest(),f.name,sep='  ')


if __name__=='__main__':
    build(Path('.build/vm-input/lanes'))
