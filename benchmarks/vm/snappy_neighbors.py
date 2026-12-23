"""Count possible producer dependencies in two independent Snappy samples."""
from collections import Counter
from hashlib import sha256
import csv
from pathlib import Path
import sys

import pyarrow as pa
import pyarrow.parquet as pq
from page_rows import pages
from snappy_inventory import commands

FIELDS = 'URL Title SearchPhrase OriginalURL Referer UserID SearchEngineID'.split()
KEYS = ('pages bytes commands eligible output same_copy2 paired_copy2 '
        'paired_short either_long dependency excess adjacent long64 page_hash').split()


def overlap(previous,length,distance):
    # The output cursor is zero. The previous logical result lies in
    # [-previous,0). This command starts reading at -distance.
    assert 1<=previous<=64 and 1<=length<=64 and distance>=length
    return distance<previous+length, distance<previous+64


def record(chunk):
    result=Counter()
    ptype,pn,pd=0,0,0
    for t,n,d in chunk:
        result['commands']+=1
        result['bytes']+=n
        if not ((t==0 and n<=60) or t in (1,2) and d>=n):
            pn=0
            continue
        result['eligible']+=1
        result['output']+=n
        result['long64']+=n==64
        if pn:
            result['adjacent']+=1
            if t==ptype==2:
                result['paired_copy2']+=1
                result['same_copy2']+=pd==d
            if n<=16 and pn<=16:
                result['paired_short']+=1
            if n>32 or pn>32:
                result['either_long']+=1
            if d:
                true,wide=overlap(pn,n,d)
                result['dependency']+=true
                result['excess']+=wide and not true
        ptype,pn,pd=t,n,d
    assert result['dependency']+result['excess']<=result['adjacent']
    assert result['paired_short']+result['either_long']<=result['adjacent']
    assert result['same_copy2']<=result['paired_copy2']<=result['adjacent']
    return result


def inspect(path,name,limit=2<<20):
    f=pq.ParquetFile(path)
    column=f.metadata.row_group(0).column(f.schema.names.index(name))
    assert column.compression=='SNAPPY'
    start=column.dictionary_page_offset or column.data_page_offset
    info=Counter()
    h=sha256()
    with path.open('rb') as stream:
        for _,size,stored,_,_,remaining in pages(path,column):
            stream.seek(start+column.total_compressed_size-remaining)
            raw=stream.read(stored)
            assert len(raw)==stored
            h.update(raw)
            counts=record(commands(raw))
            assert size==counts['bytes']==len(pa.decompress(raw,size,codec='snappy'))
            info.update(counts)
            info['pages']+=1
            if info['bytes']>=limit:
                break
    assert info['pages'] and info['adjacent']
    info['page_hash']=h.hexdigest()
    return info


def render(rows):
    print('# Neighboring Snappy commands in two ClickBench shards\n')
    print('First complete pages through at least 2 MiB of decoded bytes, or '
          'the first row group if smaller. Each page begins a new sample. '
          'Each decoded size was checked independently with Arrow.\n')
    print('A candidate command is a short literal or a nonoverlapping one- or '
          'two-byte copy. These counts include short page tails where a runtime '
          'guard can choose the scalar path. Numeric columns provide controls. '
          'The percentages use all adjacent candidate pairs, including literals. '
          'Consecutive pairs can overlap.\n')
    print('| Shard | Field | Pairs | Both ≤ 16 B | Either > 32 B | Two COPY_2 | Same distance COPY_2 | Needs previous | Only extra lanes | Logical B / 64 B |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    for r in rows:
        n=int(r['adjacent'])
        measures=['paired_short','either_long','paired_copy2','same_copy2','dependency','excess']
        ratios=' | '.join(f'{int(r[key])/n:.2%}' for key in measures)
        logical=int(r['output'])/int(r['eligible'])
        print(f"| {r['shard']} | {r['field']} | {n:,} | {ratios} | {logical:.1f} |")
    print('\nNeeds previous means the logical source overlaps the preceding output. '
          'Only extra lanes means that a 64-byte source window reaches the previous '
          'output but its logical portion does not. These are address relationships, '
          'not measured memory stalls. A distance repeat is a subset of two consecutive '
          'COPY_2 commands. They can have different lengths.')


if __name__=='__main__':
    assert __debug__
    if len(sys.argv)==2:
        with open(sys.argv[1]) as f:
            render(csv.DictReader(f))
    else:
        writer=csv.writer(sys.stdout,lineterminator='\n')
        writer.writerow(['shard','field',*KEYS])
        for i in (0,99):
            for field in FIELDS:
                c=inspect(Path(f'.build/real/hits/{i}.parquet'),field)
                writer.writerow([i,field,*(c[k] for k in KEYS)])
