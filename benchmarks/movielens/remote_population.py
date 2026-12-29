"""All-present-movie sensitivity analysis for the fixed private R2 replays.

Only compressed byte counts and numbers of projected ranges are modeled.
The reference does no SQL timing. Every actual preflight and network case
must request the same payload independently derived from row membership.
"""
import argparse
from hashlib import sha256
from statistics import mean

import numpy as np
import pyarrow.parquet as pq
from live import RESULTS,WORK,read,write
from prepare import TARGET,digest
from remote_data import movie_clocks,movie_pin
from stream_check import snapshots,BASE,STEP
from workload import STRATA

PATH=RESULTS/'remote-controls/movie-population.json'
LEVELS=('scan','0','10','100','1000','observed','repeat')
MIXES=(*STRATA,'uniform','balanced','weighted')

def inputs():
    gold=read(WORK/'stream-gold.json',{})
    parts=gold['parts']
    stream=TARGET/'stream'
    meta=read(RESULTS/'stream-input.json',{})
    assert digest(stream/'check')==meta['check_sha256']
    assert digest(stream/'columns')==meta['decoded_sha256']
    entries=[s.split() for s in (stream/'check').read_text().splitlines()]
    # Global popularity bands use the full rating counts, with stable ID ties.
    frequency=np.bincount(np.load(WORK/'movie_id.npy',mmap_mode='r'))
    ids=np.flatnonzero(frequency)
    source=read(RESULTS/'source.json',{})
    assert len(ids)==source['movies'] and frequency.sum()==source['rows']
    ranked=ids[np.lexsort((ids,-frequency[ids]))]
    band=np.searchsorted([5,50,500],frequency)
    band[ranked[:(len(ranked)+99)//100]]=4
    files=[]
    with (stream/'columns').open('rb') as fp:
        for (sha,name),part in zip(entries,parts,strict=True):
            path=TARGET/name
            assert digest(path)==sha
            info=pq.ParquetFile(path).metadata
            size=0
            for j in range(info.num_row_groups):
                a,b=[info.row_group(j).column(i) for i in (1,2)]
                def first(c):return c.dictionary_page_offset if c.has_dictionary_page else c.data_page_offset
                assert first(a)+a.total_compressed_size==first(b)
                size+=a.total_compressed_size+b.total_compressed_size
            assert size==sum(part['columns'][1:3])
            col=np.frombuffer(fp.read(part['rows']*4),dtype='<i4')
            keys,n=np.unique(col,return_counts=True)
            assert len(col)==part['rows'] and len(keys)==part['nkeys']
            assert sha256(b'ZDK1'+keys.tobytes()).hexdigest()==part['sha']
            files.append((info.num_row_groups,size,keys,n))
        assert not fp.read(1)
    selected=[gold['oracle'][q]['frame'][0] for b in STRATA for q in sorted(gold['oracle'])
              if gold['oracle'][q]['family']==b and len(gold['oracle'][q]['frame'])==1]
    assert len(selected)==20
    rates={}
    for rate in (100,500):
        clocks=movie_clocks(rate,True)
        pins=[movie_pin(i,rate,clocks) for i in range(20)]
        states=snapshots({p['revision'] for p in pins},parts)
        rows=[]
        for i,pin in enumerate(pins):
            active=states[pin['revision']][0]
            # Derive the distribution only from the exact live versions.
            counts=np.zeros_like(frequency)
            for _,idx in active:
                _,_,keys,n=files[idx]
                counts[keys]+=n
            in_scope=np.flatnonzero(counts)
            assert len(in_scope)>0 and counts[selected[i]]>0
            totals=[*np.bincount(band[in_scope],minlength=5),counts.sum()]
            stats=[]
            for version,idx in active:
                gets,size,keys,_=files[idx]
                numerator=[*np.bincount(band[keys],minlength=5),counts[keys].sum()]
                stats.append(dict(v=version,gets=gets,bytes=size,hits=list(map(int,numerator)),
                                  sampled=int(selected[i] in keys)))
            rows.append(dict(totals=list(map(int,totals)),files=stats))
        rates[str(rate)]=rows
    return rates

def aggregate(data):
    from batch_cost import expiry
    catalog=read(RESULTS/'source.json',{})['movies']
    summary={}
    for rate in (100,500):
        rows=data[str(rate)]
        clocks=movie_clocks(rate,True)
        assert len(rows)==20
        samples={k:{level:[] for level in LEVELS} for k in MIXES}
        fixture=read(RESULTS/f'remote-controls/movie-observed-{rate}.json',{})
        check={(r['case'],r['lag']):r for r in fixture['runs'] if r['arm'][0]=='D'}
        assert len(check)==35
        nkeys=[]
        for i,row in enumerate(rows):
            pin=movie_pin(i,rate,clocks)
            v=pin['revision']
            live=[j for j in range(max(1,v-8*STEP),v+1) if expiry(j)>v]
            assert [f['v'] for f in row['files']]==[-1000-j for j in range(BASE)]+live
            totals=row['totals']
            assert len(totals)==6 and min(totals)>0 and sum(totals[:5])<=catalog
            nkeys.append(sum(totals[:5]))
            assert sum(f['sampled'] for f in row['files'])>0
            for f in row['files']:
                assert len(f['hits'])==6 and all(0<=n<=t for n,t in zip(f['hits'],totals))
                assert f['gets']==(8 if f['v']<0 else 1) and f['bytes']>0
            for level in LEVELS:
                until=pin['covered'].get(level)
                def missing(f):return until is None or f['v']>until
                if i%4==0:
                    ref=check[i//4,level]
                    chosen=[f for f in row['files'] if missing(f) or f['sampled']]
                    assert len(chosen)==ref['selected'] and STRATA[i//4]==ref['band']
                    for field in ('gets','bytes'):
                        assert sum(f[field] for f in chosen)==ref[field]
                values={}
                for field in ('gets','bytes'):
                    counts=[sum((tot if missing(f) else f['hits'][j])*f[field] for f in row['files'])
                            for j,tot in enumerate(totals)]
                    ratios=[n/t for n,t in zip(counts,totals)]
                    values[field]=[*ratios[:5],sum(counts[:5])/sum(totals[:5]),mean(ratios[:5]),ratios[5]]
                for j,k in enumerate(MIXES):
                    samples[k][level].append([values['gets'][j],values['bytes'][j]])
        def metrics(pairs):
            op,size=zip(*pairs)
            return dict(gets=round(mean(op),5),bytes=round(mean(size),2))
        summary[str(rate)]=dict(pins=len(rows),min_movies=min(nkeys),max_movies=max(nkeys),
            mixes={k:{l:metrics(v) for l,v in levels.items()} for k,levels in samples.items()})
    return summary

def audit():
    data=read(PATH,{})
    assert data['model']==aggregate(data['counts'])
    return data['model']

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--build',action='store_true')
    if p.parse_args().build:
        counts=inputs()
        write(PATH,dict(counts=counts,model=aggregate(counts)))
    for rate,group in audit().items():
        print(rate,group['min_movies'],group['max_movies'])
        for k,v in group['mixes'].items():
            print(k,[(level,round(v[level]['gets'],1),round(v[level]['bytes']/1e6,3)) for level in ('scan','0','1000')])
