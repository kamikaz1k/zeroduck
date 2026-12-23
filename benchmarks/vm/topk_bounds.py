"""Offline estimate for exact top K with one withheld row per address.

The observation path uses the complete group on every admitted row. The
only information about withheld rows available to the decision is their
bucket. The exact table is used separately to check the result.
"""
from argparse import ArgumentParser
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import csv
import sys
import zlib

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from adjacent_keys import ROOT
from deferred_keys import SETS
from key_fragments import stride
from page_rows import pages
from paired_lists import TRACES, alternate_oracle

# Composite frequencies including the two real reports, a scalar
# ranking, a different text field and a short-key negative control.
CASES = (('OriginalURL','SearchEngineID'),('SearchPhrase','SearchEngineID'),
         ('SearchPhrase',None),('Title','OS'),('BrowserCountry','OS'))
LIMIT = 10
BITS = (18,21,24)
CUTS = (32,128)
ORDERS = ('forward','reverse')
NAMES = ('sample field measure order bits threshold k rows selected keys groups '
         'eligible occupied skipped singletons replay winners cutoff lower ties '
         'arena avoided index touched net raw read pages stored fetched digest').split()


def kth(counts,k):
    assert k>0
    return int(np.partition(counts,-k)[-k]) if len(counts)>=k else 0


def finalists(counts,k):
    limit=max(1,kth(counts,k))
    return np.flatnonzero(counts>=limit)


def recover(observed, addressed, qualified, occupied, k):
    """Choose replays using only positive exact counts and known addresses."""
    lower=kth(observed,k)
    if lower<=1:
        return lower,np.arange(len(occupied))
    candidates=np.flatnonzero((observed>=lower-1)&qualified)
    # No lookup of the hidden row's identity until after this selection.
    # A collision can increase work but cannot suppress a required lookup.
    return lower,np.flatnonzero(np.isin(occupied,addressed[candidates]))


@dataclass
class Events:
    # ids and pages include selected events only. The page references
    # model encoded data bytes, not headers, read-ahead or OS traffic.
    keys: list
    measures: list
    key_ids: np.ndarray
    measure_ids: np.ndarray
    key_pages: np.ndarray
    measure_pages: np.ndarray
    directory: list
    rows: int

    def prepare(self):
        n=len(self.keys)
        self.length=np.array([len(k) for k in self.keys],dtype=np.int64)
        self.size=np.array([stride(v) for v in self.length],dtype=np.int64)
        self.hash=np.array([zlib.crc32(k) for k in self.keys],dtype=np.uint32)
        self.freq=np.bincount(self.key_ids,minlength=n)
        assert np.all(self.freq>0)
        group=self.key_ids.astype(np.int64)*len(self.measures)+self.measure_ids
        codes,events,self.totals=np.unique(group,return_inverse=True,return_counts=True)
        self.groups=events.ravel().astype(np.int32)
        self.group_keys=codes//len(self.measures)
        self.group_values=codes%len(self.measures)
        plain=np.array([p[0] for p in self.directory],dtype=bool)
        self.plain_rows=np.flatnonzero(plain[self.key_pages])
        # At most one row can win for each key, then one per bucket.
        # Use a reversed row stream as the second deterministic order.
        self.first={}
        for direction,indices in zip(ORDERS,(self.plain_rows,self.plain_rows[::-1]),strict=True):
            _,chosen=np.unique(self.key_ids[indices],return_index=True)
            self.first[direction]=indices[np.sort(chosen)]
        return self

    def rank(self,counts,k):
        result=[]
        for i in finalists(counts,k):
            result.append((self.keys[self.group_keys[i]],self.measures[self.group_values[i]],int(counts[i])))
        return sorted(result,key=lambda r:(-r[2],r[0],r[1] is None,r[1]))[:k]

    def measure(self,direction,bits,threshold,k=LIMIT,forced=False):
        assert 0<=bits<=31 and threshold>=1
        qualified=self.length>=threshold
        address=self.hash&((1<<bits)-1)
        if forced:
            address=np.zeros_like(self.hash)
        first=self.first[direction]
        first=first[qualified[self.key_ids[first]]]
        occupied,offset=np.unique(address[self.key_ids[first]],return_index=True)
        hidden=first[offset]
        # Build actual exact counts only from admitted rows, never from
        # hash equality. Zero-count codes serve only as unused padding.
        admitted=np.ones(len(self.groups),dtype=bool)
        admitted[hidden]=False
        observed=np.bincount(self.groups[admitted],minlength=len(self.totals))
        lower,which=recover(observed,address[self.group_keys],qualified[self.group_keys],occupied,k)
        replay=hidden[which]
        # The replay reads the original bytes and signed measure. In the
        # model group IDs are lossless pairs, including the NULL flag.
        np.add.at(observed,self.groups[replay],1)
        full=finalists(self.totals,k)
        assert np.array_equal(finalists(observed,k),full)
        assert np.array_equal(observed[full],self.totals[full])
        assert int(observed.sum())==len(self.groups)-len(hidden)+len(replay)
        # Even colliding singletons revisited with a finalist incur
        # their full stride in this conservative storage estimate.
        remaining=np.ones(len(hidden),dtype=bool)
        remaining[which]=False
        unique=self.key_ids[hidden[remaining]]
        single=unique[self.freq[unique]==1]
        skipped=int(self.size[single].sum())
        # Even a 4-byte per-bucket locator requires a separate directory
        # or a change to primary slot semantics. Charge touched 4 KiB pages.
        touched=len(np.unique(occupied//1024))*4096
        needed=set(map(int,self.key_pages[replay]))
        if self.measure_pages is not None:
            needed.update(map(int,self.measure_pages[replay]))
        needed.update(self.directory[i][3] for i in tuple(needed) if self.directory[i][3] is not None)
        assert all(0<=i<len(self.directory) for i in needed)
        cut=kth(self.totals,k)
        return dict(order=direction,bits=bits,threshold=threshold,k=k,
                    rows=self.rows,selected=len(self.groups),keys=len(self.keys),groups=len(self.totals),
                    eligible=len(first),occupied=len(occupied),skipped=len(single),
                    singletons=int((self.freq==1).sum()),replay=len(replay),winners=len(full),
                    cutoff=cut,lower=lower,ties=int((self.totals==cut).sum()),
                    arena=int(self.size.sum()),avoided=skipped,index=4*(1<<bits),touched=touched,
                    net=skipped-touched,raw=sum(p[1] for p in self.directory),
                    read=sum(self.directory[i][1] for i in needed),pages=len(needed),
                    stored=sum(p[2] for p in self.directory),fetched=sum(self.directory[i][2] for i in needed))


def page_index(path,meta,directory,n):
    result=np.empty(n,dtype=np.int32)
    pos=0
    dictionary=None
    for kind,raw,compressed,count,encoding,_ in pages(path,meta):
        ordinal=len(directory)
        if kind==2:
            assert dictionary is None
            dictionary=ordinal
            directory.append((False,raw,compressed,None))
            continue
        assert kind==0 and encoding in (0,2,8) and pos+count<=n
        if encoding!=0:
            assert dictionary is not None
        directory.append((encoding==0,raw,compressed,None if encoding==0 else dictionary))
        result[pos:pos+count]=ordinal
        pos+=count
    assert pos==n
    return result


def intern(array,pool,strings=False):
    encoded=pc.dictionary_encode(array)
    values=[]
    for key in encoded.dictionary.to_pylist():
        if strings and not key:
            values.append(-1)
        else:
            values.append(pool.setdefault(key,len(pool)))
    missing=-1 if strings else pool.setdefault(None,len(pool))
    values.append(missing)
    return np.array(values,dtype=np.int32)[pc.fill_null(encoded.indices,-1).to_numpy()]


def read(paths,field,measure):
    key_map={}
    value_map={}
    directory=[]
    blocks=[]
    rows=0
    fields=[field]+([measure] if measure else [])
    for path in paths:
        reader=pq.ParquetFile(path)
        for i in range(reader.num_row_groups):
            table=reader.read_row_group(i,columns=fields,use_threads=False)
            n=table.num_rows
            rows+=n
            def physical(name):
                meta=reader.metadata.row_group(i).column(reader.schema.names.index(name))
                return page_index(path,meta,directory,n)
            ids=intern(pc.cast(table[field].combine_chunks(),pa.binary()),key_map,True)
            use=ids>=0
            kp=physical(field)
            if measure:
                mids=intern(table[measure].combine_chunks(),value_map)
                mp=physical(measure)
            else:
                value_map={None:0}
                mids=np.zeros(n,dtype=np.int32)
                mp=None
            blocks.append((ids[use],mids[use],kp[use],mp[use] if measure else None))
    def column(i):
        return np.concatenate([b[i] for b in blocks])
    result=Events(list(key_map),list(value_map),column(0),column(1),column(2),
                  column(3) if measure else None,directory,rows)
    return result


def exact(paths,field,measure):
    import duckdb
    assert (field,measure) in CASES and duckdb.__version__=='2.0.1'
    with duckdb.connect(config={'threads':2,'memory_limit':'1800MB'}) as db:
        select=measure or 'NULL::BIGINT'
        return db.execute(f"""SELECT {field} AS k,{select} AS m,count(*) AS n
            FROM read_parquet(?) WHERE {field}<>''::BLOB
            GROUP BY 1,2 ORDER BY n DESC,k,m NULLS LAST LIMIT {LIMIT}""",
            [[str(p) for p in paths]]).fetchall()


def digest(answer,composite):
    prefix=lambda m: (('NULL' if m is None else str(m))+',') if composite else ''
    text=''.join(sorted(f'{prefix(m)}0x{k.hex().upper()},{n}\n' for k,m,n in answer))
    return sha256(text.encode()).hexdigest()


def collect():
    writer=csv.DictWriter(sys.stdout,fieldnames=NAMES,lineterminator='\n')
    writer.writeheader()
    for sample,ids in SETS.items():
        paths=[ROOT/f'{i}.parquet' for i in ids]
        for field,measure in CASES:
            answer=exact(paths,field,measure)
            check=digest(answer,bool(measure))
            if sample=='Last eight' and field=='OriginalURL':
                assert check==alternate_oracle(TRACES/'alternate47.log')['check-pages']
            stream=read(paths,field,measure).prepare()
            assert stream.rank(stream.totals,LIMIT)==answer
            if sample=='Last eight':
                assert stream.rows==7_997_497
            for direction in ORDERS:
                for bits in BITS:
                    for limit in CUTS:
                        stats=stream.measure(direction,bits,limit)
                        writer.writerow(dict(sample=sample,field=field,measure=measure or '-',digest=check,**stats))
            print(sample,field,measure,stream.rows,len(stream.keys),check,file=sys.stderr,flush=True)
            del stream
            sys.stdout.flush()


def report(path):
    import re
    rows={}
    with path.open() as f:
        reader=csv.DictReader(f)
        assert reader.fieldnames==NAMES
        for r in reader:
            d={name:int(r[name]) for name in NAMES[4:-1]}
            ident=r['sample'],r['field'],r['measure'],r['order'],d['bits'],d['threshold']
            assert ident not in rows and d['k']==LIMIT and re.fullmatch('[a-f0-9]{64}',r['digest'])
            rows[ident]=dict(d,digest=r['digest'])
    assert len(rows)==len(CASES)*len(SETS)*len(BITS)*len(CUTS)*2
    print('# Withholding one observation per bucket for exact top K\n')
    print('This offline model compares memory traffic and necessary page replays. '
          'It supplies no timings. All ten rankings agree with DuckDB 2.0.1. '
          'Original URL and search engine on shards 92–99 also matches the stored '
          '[Apple guest answer](alternate47.log). The samples overlap.\n')
    print('Each eligible PLAIN string maps to one bucket using a CRC32 of the full key. '
          'Withhold the first matching row per bucket and count every other row by '
          'exact string and measure. Each group is missing at most one count. '
          'If the observed tenth count L exceeds one, a group that could finish in the '
          'top ten has at least L − 1 observed rows. Read every such group’s bucket '
          'if occupied. Restore the exact row, even on a collision, then rank again. '
          'If L is one or less, replay all withheld rows. All ties at the threshold '
          'are checked, including groups beyond the first ten.\n')
    print('The arena estimate counts one padded record per distinct byte key. '
          'Net subtracts the cost of touched 4 KiB pages in a four-byte locator array '
          'from the bytes saved by skipping unreplayed singletons. It charges a full '
          'record for each replayed singleton. The locator assumes a stable ordinal '
          'within a 32-bit row limit. This ignores synchronization, finding page '
          'boundaries, extra allocations, dictionary lookups and rank rescans. '
          'Replay counts each necessary data page and dependent dictionary once '
          'for both columns. Values are uncompressed MiB. The two values in each '
          'cell use forward and reversed row order. Actual worker order can differ.\n')
    print(f'[Raw measures]({path.name}) · [Calculation](../../vm/topk_bounds.py) · '
          '[Tests](../../../tests/check_topk_bounds.py)\n')
    for sample,ids in SETS.items():
        print(f"## {sample} · shards "+', '.join(map(str,ids))+'\n')
        for field,measure in CASES:
            prefix=(sample,field,measure or '-')
            row=rows[*prefix,ORDERS[0],BITS[0],CUTS[0]]
            if sample=='Last eight':
                assert row['rows']==7_997_497
                if field=='OriginalURL':
                    assert row['digest']==alternate_oracle(TRACES/'alternate47.log')['check-pages']
            print('### '+field+(' and '+measure if measure else ' alone')+'\n')
            print(f"{row['keys']:,} keys, {row['singletons']:,} singletons, {row['groups']:,} "
                  f"groups, {row['arena']/2**20:.2f} MiB in records. Tenth count {row['cutoff']:,}.\n")
            print('| Minimum bytes | Buckets | Withheld | Lower cutoff | Replayed rows | Pages | Replay MiB | Net MiB |')
            print('|---:|---:|---:|---:|---:|---:|---:|---:|')
            for limit in CUTS:
                for bits in BITS:
                    a,b=[rows[*prefix,side,bits,limit] for side in ORDERS]
                    for item in (a,b):
                        assert all(item[key]==row[key] for key in ('rows','selected','keys','groups',
                                   'singletons','arena','cutoff','ties','winners','raw','stored','digest'))
                        assert item['rows']>=item['selected']>=item['groups']>=item['keys']>=item['eligible']
                        assert item['index']==4<<bits and 0<=item['touched']<=item['index']
                        assert item['touched']%4096==0 and item['net']==item['avoided']-item['touched']
                        assert 0<=item['skipped']<=item['singletons']<=item['keys']
                        assert 0<=item['replay']<=item['occupied']<=min(item['eligible'],1<<bits)
                        assert item['skipped']<=item['occupied']-item['replay']
                        assert 0<=item['read']<=item['raw'] and 0<=item['fetched']<=item['stored']
                        assert item['cutoff']-1<=item['lower']<=item['cutoff']
                        assert 0<=item['avoided']<=item['arena'] and (item['pages']>0)==(item['replay']>0)
                        if item['lower']<=1:
                            assert item['replay']==item['occupied']
                    assert all(a[k]==b[k] for k in ('eligible','occupied','touched'))
                    def both(name):
                        return ' / '.join(f"{v[name]/2**20:.2f}" if name in ('net','read')
                                          else f"{v[name]:,}" for v in (a,b))
                    print(f"| {limit} | 2^{bits} | {a['occupied']:,} | {both('lower')} | "
                          f"{both('replay')} | {both('pages')} | {both('read')} | {both('net')} |")
            print()


if __name__=='__main__':
    assert __debug__
    parser=ArgumentParser()
    parser.add_argument('--report',type=Path)
    args=parser.parse_args()
    if args.report:
        report(args.report)
    else:
        collect()
