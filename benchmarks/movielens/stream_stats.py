"""Recompute update and pinned-read statistics from redacted timings."""
import csv, gzip, hashlib, io
from collections import defaultdict
import numpy as np
from live import RESULTS, read

ENGINES=('D','DI','Z','ZI')
NS=10**9
def rounded(x):return round(float(x),5)
def describe(x):
    x=np.asarray(x)
    if not len(x):return {}
    return dict(n=len(x),mean=rounded(np.mean(x)),p50=rounded(np.median(x)),
        p95=rounded(np.percentile(x,95)),p99=rounded(np.percentile(x,99)),peak=rounded(np.max(x)))
def reads(rows):
    result={}
    for scope in ('all','regular','newest','rare','keyed','paired','balanced'):
        by={e:[] for e in ENGINES}
        for b in rows:
            rows4=rows[b]
            assert set(rows4)==set(ENGINES)
            f=rows4['D'][0]
            if scope=='regular' and f=='newest':continue
            if scope=='balanced' and (f=='newest' or b>=68*(len(rows)//68)):continue
            if scope in ('newest','rare') and f!=scope:continue
            if scope=='paired' and not rows4['DI'][-1]:continue
            if scope=='keyed' and (f=='newest' or rows4['DI'][4]<0):continue
            for e,v in rows4.items():by[e].append(v)
        if not by['D']:continue
        result[scope]={}
        for e in ENGINES:
            a=np.array([r[1:] for r in by[e]],dtype=np.float64).T
            result[scope][e]=dict(ms=describe(a[0]/1e6),route_us=describe(a[1]/1e3),files=describe(a[2]),
                    replaced_extra=int(a[9].sum()),waiting_extra=int((a[5]-a[9]).sum()),
                    replaced_first=int(a[9,a[11]==0].sum()),replaced_projected_bytes=int(a[10].sum()),
                    unknown_files=describe(a[4]),extra_files=describe(a[5]),
                    projected_extra_bytes=describe(a[6]),fresh_unknown=int(a[7].sum()),projected_bytes=describe(a[8]))
    return result
def delays(rows,rate,seconds):
    a=np.array(rows,np.int64).T
    seq,due,start,ready,locked,stop,size,user,system,rss,nrows,source_bytes,indexed_bytes=a
    assert np.array_equal(seq,np.arange(1,rate*seconds+1)) and np.array_equal(due,(seq-1)*NS//rate)
    assert (start>=due).all() and (start[1:]>=stop[:-1]).all()
    assert (ready>=start).all() and (locked>=ready).all() and (stop>=locked).all()
    is_compact=(seq%17)==0
    lag=(stop-due)/1e6
    backlog=seq-np.searchsorted(stop,due,side='right')
    # Number waiting plus in service at exact one-second boundaries.
    samples=np.arange(1,seconds+1)*NS
    end=samples//NS*rate-np.searchsorted(stop,samples,side='right')
    peak=int(backlog.max())
    drain=max(0,(stop[-1]-seconds*NS)/1e6)
    # Compare first and last thirds of 1s samples. A small operational
    # tolerance avoids treating a single in-flight request as a trend.
    thirds=max(1,len(end)//3)
    growth=float(np.mean(end[-thirds:])-np.mean(end[:thirds]))
    good=bool(np.percentile(lag,95)<1000 and end[-1]<rate and growth<=max(2,rate*0.05))
    per=max(seconds,float(stop[-1])/NS)
    out=dict(searchable_ms=describe(lag),queue_ms=describe((start-due)/1e6),
             service_ms=describe((stop-start)/1e6),publish_us=describe((stop-locked)/1e3),
             lock_us=describe((locked-ready)/1e3),prepare_ms=describe((ready-start)/1e6),
             child_cpu_ms=describe((user+system)/1e3),peak_child_kib=int(rss.max()),
             done_at_end=int(len(stop)-end[-1]),peak_outstanding=peak,end_outstanding=int(end[-1]),
             growth_files=rounded(growth),outstanding=end.tolist(),drain_ms=rounded(drain),
             during_load_per_s=rounded((len(stop)-end[-1])/seconds),
             offered_ok=good,applied_per_s=rounded(len(seq)/per),active_s=rounded(per),
             append_rows_per_s=rounded(nrows[~is_compact].sum()/per),input_bytes_per_s=rounded(source_bytes.sum()/per),
             indexed_bytes_per_s=rounded(indexed_bytes.sum()/per),segment_bytes_per_s=rounded(size.sum()/per))
    for name,mask in [('append',~is_compact),('compaction',is_compact)]:
        out[name]=dict(events=int(mask.sum()),rows=int(nrows[mask].sum()),input_bytes=int(source_bytes[mask].sum()),
                       indexed_bytes=int(indexed_bytes[mask].sum()),vector_bytes=int(size[mask].sum()),
                       service_ms=describe((stop[mask]-start[mask])/1e6),lag_ms=describe(lag[mask]))
    return out
def summarize(blob,config):
    updates=[];pairs=defaultdict(dict);warm=0;fold=[];pins=[];info=dict(config=config)
    for r in csv.reader(io.StringIO(gzip.decompress(blob).decode())):
        if r[0]=='Q':
            b,engine,family=int(r[1]),r[2],r[3]
            if b<0:warm+=1;continue
            assert engine not in pairs[b]
            pairs[b][engine]=(family,*map(int,r[4:]))
        elif r[0]=='B':info['bootstrap_ms']=rounded(int(r[2])/1e6)
        elif r[0]=='L':
            assert int(r[1])==len(pins) and int(r[2])>=0
            pins.append(int(r[2])/1000)
        elif r[0]=='I':
            info.update(ingest_cpu_ms=rounded((int(r[1])+int(r[2]))/1000),peak_ingest_kib=int(r[3]))
        elif r[0]=='R':
            info.update(probe_cpu_ms=rounded((int(r[1])+int(r[2]))/1000),peak_probe_kib=int(r[3]))
        elif r[0]=='U':updates.append(list(map(int,r[1:])))
        elif r[0]=='M':fold.append(list(map(int,r[1:])))
        else:raise AssertionError(r[0])
    assert 'bootstrap_ms' in info and 'probe_cpu_ms' in info
    rate=config['rate'];duration=config['seconds']
    assert ('peak_ingest_kib' in info)==(config['mode'] in ('decoded','lease','combine'))
    assert len(pins)==(len(pairs) if config['mode'] in ('lease','combine') else 0)
    if pins:info['pin_us']=describe(pins)
    if config['mode']=='merge':
        assert len(fold)==rate and not pairs and not updates
        a=np.array(fold,np.int64).T
        info['merge']=dict(refold_ms=describe(a[3]/1e6),read_and_put_us=describe(a[4]/1e3),
                           put_us=describe(a[5]/1e3),ratio=describe(a[3]/a[4]))
    else:
        assert len(updates)==rate*duration and not fold
        if rate:info['updates']=delays(updates,rate,duration)
        if config['mode']=='combine':
            # An update record includes its complete vector length, row
            # count and compressed movie column length. Count the actual
            # parent frames reused for completed compactions only.
            batches=len(updates)//17
            assert batches>0
            a=np.asarray(updates[:17*batches],np.int64).reshape(batches,17,-1)
            assert np.array_equal(a[:,:16,10].sum(axis=1),a[:,16,10])
            packed=a[:,:16,6].sum(axis=1)
            body=packed-16*4
            assert np.all((body>=0)&(body<=4*a[:,16,10]))
            info['compaction_reuse']=dict(compactions=batches,source_column=int(a[:,16,12].sum()),
              parent_vectors=int(packed.sum()),parent_key_bytes=int(body.sum()),peak_buffer=int(body.max()),
              decoded=int(4*a[:,16,10].sum()),output_vectors=int(a[:,16,6].sum()))
        if config['mode']!='writer':
            assert list(pairs)==list(range(len(pairs))) and pairs and warm==16
            info['reads']=reads(pairs)
    info['checked']=4*len(pairs)+warm
    info['timings_sha256']=hashlib.sha256(blob).hexdigest()
    return info
def audit_refresh():
    # The source oracle is private. The public timings can independently
    # check completeness, rotation and identical pruning across encodings.
    previous=None
    for fmt in ('text','binary'):
        tag='refresh-'+fmt
        report=read(RESULTS/(tag+'.json'),None)
        if not report:continue
        cases=report['cases']
        passes=report['passes']
        expected=sum(d['queries'] for d in cases.values())
        assert len(cases)==20 and report['native']==expected
        assert report['answers']==expected*4*(passes+2)
        queries=defaultdict(set)
        groups=defaultdict(dict)
        selections={}
        with gzip.open(RESULTS/'timings'/(tag+'.csv.gz'),'rt') as f:
            reader=csv.DictReader(f)
            assert 'answer' not in reader.fieldnames
            for r in reader:
                name,q,e=r['snapshot_case'],r['id'],r['engine']
                t,s,files=int(r['pass']),int(r['seat']),int(r['files'])
                assert -1<=t<=passes and e in ENGINES
                assert 0<=int(r['route_ns'])<=int(r['ns']) and int(r['ns'])>0
                queries[name].add(q)
                group=groups[name,q,t]
                assert e not in group
                group[e]=s
                case=cases[name]
                if e in ('D','Z'):assert files==case['files']
                else:
                    assert max(1,case['uncovered'])<=files<=case['files']
                    assert files==selections.setdefault((name,q),files)
        assert {k:len(v) for k,v in queries.items()}=={k:v['queries'] for k,v in cases.items()}
        assert len(groups)==expected*(passes+2)
        assert all(set(g)==set(ENGINES) and set(g.values())==set(range(4)) for g in groups.values())
        if previous is not None:assert selections==previous
        previous=selections
        print(tag,report['answers'],'SQL timings across',len(cases),'refresh cases')

def audit():
    from audit import BASE,DUCK
    from cost_analysis import aggregate
    assert __debug__
    audit_refresh()
    layout=read(RESULTS/'layout.json',{})
    fixtures=read(RESULTS/'stream-input.json',{})
    total=0
    for p in sorted((RESULTS/'stream').glob('*.json')):
        result=read(p,{})
        path=RESULTS/'timings'/('stream-'+p.stem+'.csv.gz')
        assert summarize(path.read_bytes(),result['config'])==result,p
        h=result['config']['sha256']
        assert h['zero']==BASE and h['/store/parquet/duckdb']==DUCK
        for name in ('delta','fold','keybuild'):
            assert h[name]==layout['keys' if name=='keybuild' else name]['sha256']
        if 'ingest' in h:
            assert h['ingest']==layout['ingest']['sha256'] and h['stream/columns']==fixtures['decoded_sha256']
        for name in ('manifest','requests','check'):
            assert h['stream/'+name]==fixtures[name+'_sha256']
        if result['config']['mode'] in ('lease','combine'):
            assert all(row['replaced_extra']==0 for row in result['reads']['all'].values())
        total+=result['checked']
        print(p.stem,result['checked'],'SQL answers,',result.get('updates',{}).get('during_load_per_s',0),'updates/s during load')
    print(total,'stream SQL answers')
    capture=read(RESULTS/'capture.json',{})
    if capture:
        _,items=aggregate(RESULTS/'timings'/'capture.csv')
        assert items==capture['items']
        real=read(RESULTS/'verified.json',{})['real']
        real['g256']=read(RESULTS/'group-oracle.json',{})['g256']
        expected=set()
        for key,v in capture['totals'].items():
            a=items[key+'-parquet']['build'];b=items[key+'-decoded']['build']
            assert a['runs']==b['runs']
            assert v==dict(reopen=a['ms'],decoded=b['ms'],ratio=round(a['ms']/b['ms'],4))
            expected.update(f"verified {key} {i+1} {real[key]['catalog']}" for i in range(a['runs']))
        lines=(RESULTS/'timings'/'capture.err').read_text().splitlines()
        assert set(lines)==expected and len(lines)==len(expected)==capture['checked']
        print(len(lines),'matched build pairs')
    wire=read(RESULTS/'wire.json',{})
    if wire:
        entries=wire['requests']
        assert len(entries)==8*wire['cases'] and len({(r['id'],r['mode']) for r in entries})==len(entries)
        assert wire['cases']==50 and wire['duck_direct']==wire['zero_staged']==4*wire['cases']
        assert wire['duck_staged']==2*wire['cases']
        for fam,arms in wire['families'].items():
            for mode,fields in arms.items():
                rows=[x for x in entries if x['mode']==mode and x['family']==fam]
                assert len(rows)==10
                assert all(0<=v['unique']<=v['size'] and v['get']>=v['objects'] for v in rows)
                assert fields=={k:round(sum(v[k] for v in rows)/len(rows),3) for k in fields}
        for name in {x['id'] for x in entries}:
            cases={x['mode']:x for x in entries if x['id']==name}
            assert cases['D']['objects']==cases['Z']['objects']==32
            assert len({cases[k]['objects'] for k in ('DI','ZI','ZG','ZG-packed')})==1
            assert cases['ZG']['size']<=cases['ZI']['size']<=cases['Z']['size']
            assert cases['ZG']['get']>=cases['ZG-packed']['get'] and cases['ZG']['size']<=cases['ZG-packed']['size']
        print(len(entries),'HTTP request summaries')
        metadata=read(RESULTS/'wire-metadata.json',{})
        if metadata:
            assert metadata['cases']==50 and metadata['duck_staged']==100
            assert metadata['duck_direct']==0 and metadata['zero_staged']==150
            assert metadata['fill']['get']==64 and metadata['fill']['size']==32*(4+wire['footer_target'])
            before={(v['id'],v['mode']):v for v in entries if v['mode'] in ('Z','ZI','ZG')}
            for row in metadata['requests']:
                cold=before.pop((row['id'],row['mode']))
                assert cold['objects']==row['objects'] and cold['family']==row['family']
                assert cold['get']==row['get']+2*row['objects']
                assert cold['size']==row['size']+cold['footer']+4*row['objects']
                assert row['unique']==row['size'] and row['footer']==row['head']==row['whole']==0
            assert not before
            for fam,arms in metadata['families'].items():
                for mode,fields in arms.items():
                    rows=[x for x in metadata['requests'] if x['mode']==mode and x['family']==fam]
                    assert len(rows)==10
                    assert fields=={k:round(sum(v[k] for v in rows)/len(rows),3) for k in fields}
            print(len(metadata['requests']),'metadata-only cache comparisons')
    if (RESULTS/'batch-cost.json').is_file():
        from batch_cost import audit as audit_batches
        audit_batches()
if __name__=='__main__':audit()
