"""Measure PLAIN byte-key reuse within pages without running a timed engine."""
from collections import Counter
import csv
from pathlib import Path
import sys
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from page_rows import pages


ROOT=Path('.build/real/hits')
ARCHIVE=Path('benchmarks/results/goal/key-inventory.csv')
FIELDS='SearchPhrase OriginalURL Title URL Referer BrowserCountry UserAgentMinor'.split()
STATS='pages values empty nonempty payload unique adjacent same_length same_bytes repeat_bytes'.split()


def count(mask):
    return pc.sum(mask).as_py() or 0


def reuse(page):
    """Compare adjacent nonempty keys in one PLAIN page, excluding nulls."""
    assert page.null_count==0
    live=pc.not_equal(page,b'')
    keys=pc.filter(page,live)
    sizes=pc.binary_length(keys)
    n=len(keys)
    data=Counter(pages=1,values=len(page),empty=len(page)-n,nonempty=n,
                 payload=count(sizes),unique=pc.count_distinct(keys).as_py())
    if n>=2:
        def eq(values):
            return pc.equal(values.slice(1),values.slice(0,len(values)-1))
        same=eq(keys)
        data['adjacent']=count(pc.and_(eq(page),live.slice(1)))
        data['same_length']=count(eq(sizes))
        data['same_bytes']=count(same)
        data['repeat_bytes']=count(pc.filter(sizes.slice(1),same))
    assert data['adjacent']<=data['same_bytes']<=n-data['unique']
    assert data['same_bytes']<=data['same_length']<=max(n-1,0)
    assert data['repeat_bytes']<=data['payload']
    return data


def check():
    for values in [[],[b''],[b'',b'',b''],[b'A'],[b'A',b'B',b'',b'A'],
                   [b'x']*17+[b'y']*33,[b'a',b'',b'a',b'a',b'b',b'a',b'b',b'b',b''],
                   [b'a\x00c',b'a\x00c',b'a\xffc',b'a\x00c'],[b'url'*700]*2]:
        data=reuse(pa.array(values,type=pa.binary()))
        chosen=[k for k in values if k]
        pairs=list(zip(chosen,chosen[1:]))
        expected=[1,len(values),values.count(b''),len(chosen),sum(map(len,chosen)),
                  len(set(chosen)),sum(a==b and b!=b'' for a,b in zip(values,values[1:])),
                  sum(len(a)==len(b) for a,b in pairs),sum(a==b for a,b in pairs),
                  sum(len(b) for a,b in pairs if a==b)]
        assert [data[k] for k in STATS]==expected


def run():
    check()
    with ARCHIVE.open() as f:
        prior={int(r['shard']):r for r in csv.DictReader(f) if r['column']=='SearchPhrase'}
    assert set(prior)==set(range(100))
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['column','shard','rows','ids',*STATS])
    for shard in range(100):
        path=ROOT/f'{shard}.parquet'
        source=pq.ParquetFile(path)
        for field in FIELDS if shard>=92 else FIELDS[:1]:
            index=source.schema.names.index(field)
            data=Counter()
            for i in range(source.num_row_groups):
                g=source.metadata.row_group(i)
                col=g.column(index)
                assert col.physical_type=='BYTE_ARRAY'
                offset=0
                values=None
                for kind,size,stored,n,encoding,_ in pages(path,col):
                    if kind==2:
                        continue
                    if encoding==0:
                        if values is None:
                            table=source.read_row_group(i,columns=[field],use_threads=False)
                            values=table[field].combine_chunks()
                            assert len(values)==g.num_rows
                        data.update(reuse(values.slice(offset,n)))
                    else:
                        assert encoding in (2,8)
                        data['ids']+=n
                    offset+=n
                assert offset==g.num_rows
            rows=source.metadata.num_rows
            assert data['ids']+data['values']==rows
            if field=='SearchPhrase':
                for k,v in [('pages','pages'),('values','rows'),('empty','empty'),('payload','bytes')]:
                    assert data[k]==int(prior[shard]['plain_'+v])
            out.writerow([field,shard,rows,data['ids'],*[data[k] for k in STATS]])


def report(path):
    check()
    grouped={k:Counter() for k in FIELDS}
    shards={k:set() for k in FIELDS}
    with Path(path).open() as stream:
        for r in csv.DictReader(stream):
            field=r.pop('column')
            shard=int(r.pop('shard'))
            assert shard not in shards[field]
            shards[field].add(shard)
            grouped[field].update({k:int(v) for k,v in r.items()})
    print('# Consecutive PLAIN keys on original ClickBench files\n')
    print('Search phrases use all 100 shards. Other fields use 92–99. '
          'Dictionary IDs and page boundaries never contribute to a pair. '
          'Physical repeats count two adjacent nonempty values that are equal. '
          'The last two comparisons skip empty values first. The percentages '
          'use all nonempty PLAIN values in that field as the denominator.\n')
    print('| Column | PLAIN pages | PLAIN rows | Nonempty | Physical repeats | Equal length | Equal value | Share of bytes repeated |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for field,r in grouped.items():
        allfiles=field=='SearchPhrase'
        assert shards[field]==set(range(0 if allfiles else 92,100))
        assert r['rows']==(99997497 if allfiles else 7997497)
        assert r['rows']==r['ids']+r['values'] and r['nonempty']+r['empty']==r['values']
        def pct(k,d='nonempty'):
            return f"{r[k]/r[d]:.2%}" if r[d] else '—'
        print(f"| {field} | {r['pages']:,} | {r['values']:,} | {r['nonempty']:,} | "
              f"{pct('adjacent')} | {pct('same_length')} | {pct('same_bytes')} | {pct('repeat_bytes','payload')} |")
    print('\nA repeat can skip a hash and shared lookup only after verifying every '
          'byte. It still contributes to counts. No previous key can be retained '
          'across pages. These percentages describe opportunities, never a measured '
          'time saving. [Raw counts]('+Path(path).name+')')


if __name__=='__main__':
    assert __debug__
    if len(sys.argv)==1:
        run()
    elif sys.argv[1]=='--check':
        check()
        print('Page-local equality checks passed')
    else:
        report(sys.argv[1])
