"""Private validation before publishing stream timings. Keep keys and answers local."""
import csv, gzip, hashlib, io, re, sys
from live import WORK, RESULTS, read, write
from audit import BASE as READER, DUCK
from stream_stats import summarize, ENGINES, NS

BASE,CYCLE,STEP=28,544,17

def identity(i):return BASE+(i-1)%CYCLE
def snapshots(needed,parts):
    # Replay commits independently in sequence, tracking every installed
    # version including those that have aged out of the live manifest.
    fixed=[(-1000-i,i) for i in range(BASE)]
    active=fixed[:]
    installed={}
    seen={-2:((),frozenset())}
    def apply(i):
        j=identity(i)
        if i%STEP==0:
            active[BASE:]=[x for x in active[BASE:] if x[0]%STEP==0][-7:]
        active.append((i,j))
        installed[parts[j]['slot']]=i
    for i in range(-7*STEP,1,STEP):apply(i)
    for i in range(max(needed)+1):
        if i:apply(i)
        if i in needed:
            assert len(active)==36+i%STEP and len(set(j for _,j in active))==len(active)
            known=set(installed.values())|{v for v,_ in fixed}
            assert all(v in known for v,_ in active)
            seen[i]=tuple(active),frozenset(known)
    return seen

def validate(tag,mode,rate,seconds,publish=True):
    assert __debug__ and re.fullmatch('[a-z0-9-]+',tag)
    assert mode in ('writer','live','cached','merge','decoded','lease','combine')
    rate=int(rate);seconds=int(seconds)
    hashes={q:h for h,q in (s.split() for s in (WORK/f'stream-{tag}.err').read_text().splitlines())}
    layout=read(RESULTS/'layout.json',{})
    expected=read(RESULTS/'stream-input.json',{})
    assert hashes['zero']==READER and hashes['/store/parquet/duckdb']==DUCK
    for k in ('delta','fold','keybuild'):
        ref=hashes[k]
        assert ref==layout['keys' if k=='keybuild' else k]['sha256']
    for k in ('manifest','requests','check'):
        assert hashes['stream/'+k]==expected[k+'_sha256']
    if 'ingest' in hashes or mode in ('decoded','lease','combine'):
        assert hashes['ingest']==layout['ingest']['sha256'] and hashes['stream/columns']==expected['decoded_sha256']
    gold=read(WORK/'stream-gold.json',{})
    parts=gold['parts'];oracle=gold['oracle']
    files={int(k):set(v) for k,v in gold['membership'].items()}
    raw=(WORK/f'stream-{tag}.csv').read_bytes()
    records=list(csv.reader(io.StringIO(raw.decode())))
    assert len(records)>1 and records[-1][0]=='R' and sum(r[0]=='B' for r in records)==1
    needed={0}
    for r in records:
        if r[0]=='Q':needed.update((int(r[3]),int(r[8])))
        if r[0]=='M':needed.add(int(r[1]))
    snaps=snapshots(needed,parts)
    config=dict(mode=mode,rate=rate,seconds=seconds,sha256=hashes,raw_sha256=hashlib.sha256(raw).hexdigest())
    host=read(WORK/f'stream-{tag}.host.json',None)
    if host:
        assert host['cpus']>0 and len(host['load1'])>=2
        assert all(t>=0 and v>=0 for t,v in host['load1'])
        config['host']=host
    output=io.StringIO()
    dest=csv.writer(output,lineterminator='\n')
    prefix=-2
    group=-5;bundle=[];seen=0
    def flush():
        if not bundle:return
        assert len(bundle)==4 and {r[2] for r in bundle}==set(ENGINES)
        same=bundle[0][-1]==bundle[1][-1]==bundle[2][-1]==bundle[3][-1]
        paired=[r[-2] for r in bundle if r[2] in ('DI','ZI')]
        assert same
        for r in bundle:dest.writerow([*r[:-2],int(paired[0]==paired[1])])
        bundle.clear()
    for r in records:
        kind=r[0]
        if kind!='Q':flush()
        if kind=='U':
            i=int(r[1]);part=parts[identity(i)]
            assert int(r[7])==4*(part['nkeys']+1)
            dest.writerow([*r,part['rows'],part['bytes'],part['columns'][1]])
        elif kind=='M':
            i=int(r[1])
            assert int(r[2])==len(snaps[i][0]) and int(r[7])==4*(parts[identity(i)]['nkeys']+1)
            assert int(r[3])>16 and (int(r[3])-16)%12==0
            dest.writerow(r)
        elif kind in ('B','I','R','L'):dest.writerow(r)
        else:
            assert kind=='Q'
            _,g,stamp,visible,q,f,seat,engine,done,mask,n,selected,route,ns,answer=r
            g,stamp,visible,seat,done,mask,n,selected,route,ns=map(int,(g,stamp,visible,seat,done,mask,n,selected,route,ns))
            assert ns>0 and 0<=route<=ns and engine in ENGINES
            if group!=g:
                flush();assert g==group+1
                group=g
            assert len(bundle)==seat
            if g>=0:
                assert stamp<seconds*NS and visible==(1+stamp*rate//NS if rate else 8)
            active,_=snaps[visible]
            assert n==len(active)
            if q=='newest':
                part=parts[active[-1][1]]
                keys=[part['key']];count,total=1,part['canary']
                assert q==f
            else:
                request=oracle[q]
                assert request['family']==f
                keys=request['frame']
                count,total=map(sum,zip(*(request['totals'][k] for _,k in active)))
            expected=f"{count},{total if count else 'NULL'}"
            assert answer==expected,(g,q,engine,visible,done,expected,answer)
            indexed=engine in ('DI','ZI') and bool(keys)
            unknown=[];extra=[];expired=[];fresh=False
            if indexed:
                assert prefix<=done<=(rate*seconds or 8)
                assert (done==-2)==(group<-2)
                prefix=done
                installed=snaps[done][1]
                lookup=set.union(*(files[k] for k in keys))
                bits=0
                for j,(v,k) in enumerate(active):
                    covered=(v<=done) if mode in ('lease','combine') and group>=0 else v in installed
                    if not covered:
                        unknown.append(k)
                        if k not in lookup:
                            extra.append(k)
                            if done>=0 and v<=done:expired.append(k)
                        if j==len(active)-1:fresh=True
                    if not covered or k in lookup:bits|=1<<j
                assert mask==bits,(g,visible,done,engine,mask,bits)
            else:assert done==-1 and not mask
            chosen=[k for j,(_,k) in enumerate(active) if not mask or mask&(1<<j)]
            assert len(chosen)==selected
            cols=[2]
            if f not in ('total','user'):cols.append(1)
            if f in ('user','either','newest','absent','hit'):cols.append(0)
            if f=='since':cols.append(3)
            def projected(indices):
                return sum(parts[k]['footer']+sum(parts[k]['columns'][c] for c in cols) for k in indices)
            # The published output contains counts and work estimates, no
            # masks, file names, source values, bind parameters or results.
            bundle.append([kind,g,engine,f,ns,route,selected,done,len(unknown),len(extra),
                           projected(extra),int(fresh),projected(chosen),len(expired),projected(expired),
                           seat,mask,(q,stamp,visible)])
            seen+=1
    flush()
    blob=gzip.compress(output.getvalue().encode(),mtime=0)
    result=summarize(blob,config)
    assert result['checked']==seen
    if publish:
        (RESULTS/'timings'/f'stream-{tag}.csv.gz').write_bytes(blob)
        write(RESULTS/'stream'/f'{tag}.json',result)
    print(tag,seen,'answers',result.get('peak_probe_kib'),'KiB')
    if 'updates' in result:
        u=result['updates']
        print('lag p95',u['searchable_ms']['p95'],'ms, pending',u['end_outstanding'],'throughput',u['applied_per_s'])
    if 'merge' in result:print(result['merge'])
    return result
if __name__=='__main__':validate(*sys.argv[1:])
