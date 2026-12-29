"""Recompute the checked-in summaries without network or the Apple guest."""
import argparse
import numpy as np
from common import RESULT,WORK,SHARED,manifest,ranges,read,write,live,G,PER_FILE,RATES
from fetch import DIGEST,DATASET,RELEASE,digest,SIZE,SOURCE
from guest import bits,files_for
import writer,storage,native,planning,remote,packs,pipeline,interruption,exposure,train,paired,rolling,producer,bulk,stream_pairs,compaction,ice_audit

def get(key):
    result=read(RESULT/(key+'.json'),None)
    if result is None:raise ValueError('missing '+key)
    return result

def verify_layout(l):
    m=l['input']
    assert (m['source'],m['release'],m['source_bytes'],m['source_sha256'])==(DATASET,RELEASE,SIZE,DIGEST)
    assert (m['cells'],m['features'],m['entries'],m['positive_sum'])==(406187,22301,1781883877,20392358737)
    assert m['density']==m['entries']/(m['cells']*m['features'])
    assert l['jobs']==ranges(l)
    assert len(l['files'])==m['files']==107 and len(l['groups'])==m['groups']==3416
    assert m['parquet']==sum(f['bytes'] for f in l['files'])==4784053726
    assert m['entries']==sum(f['rows'] for f in l['files'])
    assert m['index_bytes']==sum(f['index_bytes'] for f in l['files'])==200608160
    assert m['projected']==sum(g['hi']-g['lo'] for g in l['groups'])
    assert m['groups_per_file']==PER_FILE and m['target']==G
    for i,f in enumerate(l['files']):
        assert f['first']==i*PER_FILE and f['name']==f'{i:04d}.parquet' and len(bytes.fromhex(f['sha']))==32
        groups=l['groups'][i*PER_FILE:(i+1)*PER_FILE]
        assert len(groups)==f['groups'] and sum(g['rows'] for g in groups)==f['rows']
        assert sum(g['index_bytes'] for g in groups)==f['index_bytes']
        end=4
        for g in groups:
            assert end<=g['lo']<g['lo']+g['feature_bytes']<g['hi']<f['bytes']
            assert 0<g['rows']<=G and 8<g['index_bytes']<=8+4*131072
            assert g['index_bytes']%4==0 and len(bytes.fromhex(g['sha']))==32
            end=g['hi']
    assert [c['name'] for c in l['cases']]==['rare','low','middle','broad','new','miss']
    for c in l['cases']:
        mask=bits(l['expected'][c['name']])
        assert mask.bit_length()<=m['groups'] and mask.bit_count()==c['groups']
        assert files_for(mask,l).bit_count()==c['files']
        assert c['total']>=c['count']>=c['groups']
        if mask:assert (mask&-mask).bit_length()-1==c['first']
        if c['name']=='new':assert mask and not mask&planning.coverage(l,'bulk')
    return dict(info=m,cases=l['cases'],jobs=l['jobs'])

def verify_bulk(l,recompute=False):
    # Optional checks with locally retained private files. Never re-download.
    m=l['input']
    for path,k in [(SOURCE,'source_sha256'),(WORK/'totals.npy','reference_totals'),(SHARED/'frames','frames'),
                   (WORK/'vectors.ref','reference'),(WORK/'vectors.bin','reference'),(SHARED/'restored','reference')]:
        assert digest(path)==m[k]
    for f in l['files']:assert digest(SHARED/'data'/f['name'])==f['sha']
    if (RESULT/'producer.json').exists():
        inputs=get('producer')
        assert digest(SHARED/'dict-sizes')==inputs['meta']
        assert digest(SHARED/'dict-frames')==inputs['sha']
        assert (SHARED/'dict-frames').stat().st_size==inputs['bytes']
    if (RESULT/'rolling5.json').exists():
        _,_,hashes=rolling.prepare(l)
        for key in ('rolling5','rolling10','supplied5','supplied2'):
            if (RESULT/(key+'.json')).exists():assert get(key)['sources']==hashes
    if (RESULT/'scale-local.json').exists():compaction.check_fixture(l,get('scale-local'))
    count=np.load(WORK/'totals.npy',mmap_mode='r')
    assert count.shape==(m['groups'],2,m['features'])
    assert int(count[:,0].sum())==m['entries'] and int(count[:,1].sum())==m['positive_sum']
    assert np.array_equal(count[:,0].sum(axis=1),[g['rows'] for g in l['groups']])
    for c in l['cases']:
        if c['key']==m['features']:
            assert c['count']==c['total']==0
            continue
        t=count[:,:,c['key']]
        assert t.sum(axis=0).tolist()==[c['count'],c['total']]
        assert np.packbits(t[:,0]>0,bitorder='little').tobytes().hex()==l['expected'][c['name']]
    if recompute:
        traffic=get('traffic')['levels']
        for k in planning.LEVELS:assert planning.population(l,count[:,0],k)==traffic[k]

def check_writers(l):
    items=[]
    for file in sorted((RESULT/'writer').glob('*.json')):
        trial=read(file,{})
        trace=file.with_suffix('.csv.gz')
        assert trial['tag']==file.stem and digest(trace)==trial['trace']
        # The first full build predates the resident option.
        if file.stem=='00-initial':assert trial.get('source','shared')=='shared'
        else:assert trial['source'] in {'memory','shared','disk'}
        job=trial['job']
        assert trial['first']==(0 if job=='all' else l['jobs'][job]['first_group'])
        times=writer.unpack(trace)
        assert writer.examine(l,trial,times)==trial['measure']
        n=len(l['groups'])-trial['first']
        for w in range(trial['workers']):
            stream=times.reshape(trial['rounds'],n,-1)[:,w::trial['workers'],:].reshape(-1,5)
            assert (stream[1:,0]>=stream[:-1,-1]).all()
        items.append(trial)
    assert {t['rate'] for t in items}.issuperset(RATES)
    return items

def verify(complete=True):
    l=manifest()
    out=dict(input=verify_layout(l),builds=check_writers(l),traffic=planning.audit(l,get('traffic')))
    def check(key,data):
        assert data==get(key)['summary'],key
        return data
    out['native']=check('native',native.summarize(l,get('native')))
    out['dataR2']=check('admission',storage.audit_files(l,get('admission')))
    for mode in ['raw','zstd']:
        for op in ['put','get']:
            key=op+'-'+mode
            out[op+'_'+mode]=check(key,storage.audit_index(l,get(key),op=='get'))
        assert out['put_'+mode]['bytes']==out['get_'+mode]['bytes']
    for key,verify in [('wire',remote.audit),('packs',packs.audit),('capture',pipeline.audit),
                       ('backfill',pipeline.audit),('dictionary',pipeline.audit),('interruption',interruption.audit),
                       ('train',train.audit),('paired',paired.audit),
                       ('rolling5',rolling.summarize),('rolling10',rolling.summarize),
                       ('producer',producer.audit),('encoder',pipeline.audit),
                       ('closed',pipeline.audit),('stream',pipeline.audit),
                       ('supplied5',rolling.summarize),('supplied2',rolling.summarize),
                       ('bulk10',bulk.summarize),('bulk5',bulk.summarize),('bulk20',bulk.summarize)]:
        if (RESULT/(key+'.json')).exists():
            data=get(key)
            if verify is rolling.summarize:
                assert rolling.label(data['period'],data.get('encoder',False))==key
            if verify is pipeline.audit:assert data['mode']==key
            if verify is bulk.summarize:assert key=='bulk'+str(data['period'])
            out[key]=check(key,verify(l,data))
    if (RESULT/'producer-paired.json').exists():
        out['producerPair']=check('producer-paired',producer.check_pair(l,get('producer-paired')))
    if (RESULT/'stream-pairs.json').exists():
        out['streamPairs']=check('stream-pairs',stream_pairs.audit(l,get('stream-pairs')))
    if (RESULT/'scale-local.json').exists():
        out['scaleLocal']=check('scale-local',compaction.audit(l,get('scale-local')))
        if 'stream' in out:
            assert out['scaleLocal']['rows'][-1]['output']==out['stream']['written']
    if (RESULT/'iceberg.json').exists():
        out['iceberg']=check('iceberg',ice_audit.audit(l,get('iceberg')))
    if (RESULT/'capacity.json').exists():
        import guard_audit
        out['capacity']=guard_audit.audit()
    if (RESULT/'shared10.json').exists():
        import shared_audit
        out.update(shared_audit.saved())
    if (RESULT/'partitions.json').exists():
        import part_audit
        out['partitions']=part_audit.audit()
    if (RESULT/'exposure.json').exists():
        items={k:get(k) for k in get('exposure')}
        assert {'capture','backfill'}<=set(items)<={'capture','backfill','dictionary','encoder','closed','stream'}
        exp=exposure.summarize(l,items)
        assert get('exposure')==exp
        out['exposure']={k:v['low'] for k,v in exp.items()}
        if 'stream' in exp:
            out['indexGuide']=exposure.index_guide(l,items['stream'],exp['stream'])
    if complete:
        assert [int(r['tag'].split('-')[0]) for r in out['builds']]==list(range(26))
        assert out['native']['n']==96 and len(out['wire']['rows'])==10
        assert set(out['exposure'])=={'capture','backfill','dictionary','encoder','closed','stream'}
        assert all(out[k] for k in ('packs','interruption','train','paired','rolling5','producer','producerPair',
                                    'supplied5','bulk10','streamPairs'))
        assert all(out[k]['written']==out['capture']['written'] for k in out['exposure'])
        for k in out['exposure']:assert out[k]['puts']==7
        if any(4*t['on_time']<=3*t['jobs'] or t['slowest']>10 for t in out['rolling5']['trials']):
            assert 'rolling10' in out
        if out['supplied5']['summary']['concurrent']['median']<2:assert 'supplied2' in out
        fast=out['bulk10']['on_time']==out['bulk10']['jobs']
        assert ('bulk5' if fast else 'bulk20') in out
        assert ('bulk20' if fast else 'bulk5') not in out
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--full',action='store_true',help='also hash the private files and reproduce all traffic estimates')
    p.add_argument('--publish',action='store_true')
    p.add_argument('--partial',action='store_true',help='allow missing stages during a new study')
    args=p.parse_args()
    clean=verify(not args.partial)
    if args.full:verify_bulk(manifest(),True)
    path=live.RESULTS/'overview.json'
    overview=read(path,{})
    if args.publish:
        overview['census']=clean
        write(path,overview)
    if 'census' in overview:
        for k,item in clean.items():assert overview['census'].get(k)==item,k
    repeated=[v for k,v in clean.items() if k.startswith(('rolling','supplied','bulk'))]
    roots=sum(r['restored'] for r in repeated)
    queries=sum(sum(a['n'] for a in r['sql'].values()) for r in repeated)
    print(f"Census OK · {len(clean['builds'])} writer traces · {clean['native']['n']} local SQL answers · {len(clean.get('wire',{}).get('rows',[]))} private R2 answers · {roots} repeated replacements · {queries} queries during replacements")
    if 'iceberg' in clean:
        trial=clean['iceberg']
        print(f"Iceberg OK · {len(trial['jobs'])} compactions · {len(trial['sql']['points'])*2} SQL answers · "
              f"{len(trial['controls']['pairs'])} paired replays · {trial['population']['present']:,} present IDs")
    if 'partitions' in clean:
        directory=clean['partitions']
        sql=sum(directory[name]['answers'] for name in ('sql','packedSQL','locality','traffic','wait'))
        checks=[t for name in ('local','repeat') for t in directory[name]['gate']['tests']]
        passed=sum(not t['investigate'] for t in checks)
        print(f"Partitioned directory OK · {sql} private R2 SQL answers · "
              f"{directory['verify']['tested']:,} membership checks · {passed}/{len(checks)} local timing checks · "
              f"{directory['io']['rx']/1e9:.2f} GB received · estimated request cost ${directory['cost']:.5f}")
