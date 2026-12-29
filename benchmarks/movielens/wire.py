"""Count real loopback requests. No WAN, S3 latency or provider price estimates."""
from contextlib import contextmanager
from collections import defaultdict
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urlsplit
import csv, os, re, secrets, struct, subprocess, sys
import duckdb, numpy as np, pyarrow as pa, pyarrow.parquet as pq
from analyze import requests
from live import ROOT, WORK, RESULTS, now, read, write
from prepare import TARGET, digest
from workload import STRATA

EXT=WORK/'httpfs.duckdb_extension'
CHUNK=16384
DBSQL='SELECT count(*),sum(rating_x2) FROM read_parquet([{}]) WHERE {};'
@contextmanager
def mirror(files, *, backend=None):
    """Serve only fixtures on loopback. A supplied backend handles every
    request, including HEAD. Never serve local bytes after remote failure.
    """
    prefix='/'+secrets.token_hex(16)+'/'
    mapping={prefix+p.name:p for p in files}
    assert len(mapping)==len(files)
    requests=[]
    class Fixture(BaseHTTPRequestHandler):
        protocol_version='HTTP/1.1'
        def log_message(self,*args):pass
        def serve(self,head=False):
            path=mapping.get(self.path)
            if path is None:return self.send_error(404)
            n=path.stat().st_size
            lo,hi=0,n
            header=self.headers.get('Range')
            if header:
                match=re.fullmatch('bytes=(\\d*)-(\\d*)',header)
                if not match or not any(match.groups()):return self.send_error(416)
                if not match[1]:lo=max(0,n-int(match[2]))
                else:
                    lo=int(match[1])
                    if match[2]:hi=min(n,int(match[2])+1)
                if not 0<=lo<hi<=n:return self.send_error(416)
            if backend is not None:
                try:
                    tag,body=backend(path,lo,hi,head)
                    assert len(body)==(0 if head else hi-lo)
                except Exception:
                    return self.send_error(502)
            requests.append((path.name,self.command,lo,hi,bool(header)))
            self.send_response(206 if header else 200)
            if backend is not None:self.send_header('ETag',tag)
            self.send_header('Accept-Ranges','bytes')
            self.send_header('Content-Type','application/octet-stream')
            self.send_header('Content-Length',str(hi-lo))
            self.send_header('Last-Modified','Wed, 01 Jan 2025 00:00:00 GMT')
            if header:self.send_header('Content-Range',f'bytes {lo}-{hi-1}/{n}')
            self.end_headers()
            if not head:
                if backend is not None:return self.wfile.write(body)
                with path.open('rb') as f:
                    f.seek(lo);self.wfile.write(f.read(hi-lo))
        def do_HEAD(self):self.serve(True)
        def do_GET(self):self.serve()
    server=ThreadingHTTPServer(('127.0.0.1',0),Fixture)
    t=Thread(target=server.serve_forever,daemon=True);t.start()
    try:yield f'http://127.0.0.1:{server.server_port}'+prefix,requests
    finally:server.shutdown();server.server_close();t.join()

def merge(intervals,gap=0):
    merged=[]
    for lo,hi in sorted(intervals):
        if merged and lo<=merged[-1][1]+gap:
            merged[-1]=(merged[-1][0],max(hi,merged[-1][1]))
        else:merged.append((lo,hi))
    return merged
def measure(log):
    spans=defaultdict(list)
    for name,op,a,b,_ in log:
        if op=='GET':spans[name].append((a,b))
    total=sum(b-a for items in spans.values() for a,b in items)
    unique=sum(b-a for items in spans.values() for a,b in merge(items))
    return dict(head=sum(op=='HEAD' for _,op,*_ in log),get=sum(op=='GET' for _,op,*_ in log),
                objects=len(spans),size=total,unique=unique,whole=sum(op=='GET' and not h for _,op,_,_,h in log))

def dbcheck(paths,pred,expected,log=None):
    # Fresh in-memory instance for cold object and metadata caches. Default
    # Parquet I/O behavior. Never install or load extensions on demand.
    with duckdb.connect(config={'autoinstall_known_extensions':'false',
             'autoload_known_extensions':'false','threads':4}) as db:
        if paths[0].startswith('http'):
            db.execute("LOAD '"+str(EXT).replace("'","''")+"'")
            assert not db.execute("select current_setting('http_proxy')").fetchone()[0]
        sql=DBSQL.format(','.join("'"+p.replace("'","''")+"'" for p in paths),pred)
        answer=db.execute(sql).fetchall()
        assert answer==[expected],answer
        if log is not None:
            cold=measure(log)
            log.clear()
            assert db.execute(sql).fetchall()==[expected]
            return cold,measure(log)

def fetch(base,names,sizes,mask,folder,gap,stored,metadata=None):
    # Benchmark storage adapter. File lengths come from the immutable
    # manifest. Fetch a tail, parse the footer in memory and fetch all
    # needed column chunks including dictionaries. Never evaluate a row.
    url=urlsplit(base)
    conn=HTTPConnection(url.hostname,url.port,timeout=30)
    def get(name,start,end):
        conn.request('GET',url.path+name,headers={'Range':f'bytes={start}-{end-1}'})
        resp=conn.getresponse()
        assert resp.status==206 and resp.getheader('Content-Range')==f'bytes {start}-{end-1}/{sizes[name]}'
        block=resp.read()
        assert len(block)==end-start
        return block
    footer_bytes=0
    try:
        for name,gmask in zip(names,mask,strict=True):
            n=sizes[name];start=max(0,n-CHUNK)
            if metadata is not None and folder is not None:
                header,start,tail=metadata[name]
                assert start+len(tail)==n and gap==0
            else:
                tail=get(name,start,n)
                assert tail[-4:]==b'PAR1'
                footer=int.from_bytes(tail[-8:-4],'little')+8
                if footer>len(tail):
                    tail=get(name,n-footer,start)+tail;start=n-footer
                footer_bytes+=len(tail)
                if folder is None:
                    # This cache lives for exactly one verified snapshot.
                    # Charge both requests to its initial fill.
                    header=get(name,0,4)
                    assert header==b'PAR1' and name not in metadata
                    metadata[name]=(header,start,tail)
                    continue
            meta=pq.read_metadata(pa.BufferReader(tail))
            assert meta.num_row_groups in (1,8) and meta.num_columns==4
            assert 0<gmask<1<<meta.num_row_groups
            ranges=[(0,4)] if metadata is None else []
            for j in range(meta.num_row_groups):
                if not (gmask>>j)&1:continue
                group=meta.row_group(j)
                for c,field in [(1,'movie_id'),(2,'rating_x2')]:
                    column=group.column(c)
                    assert column.path_in_schema==field
                    pos=min(x for x in (column.dictionary_page_offset,column.data_page_offset) if x is not None)
                    ranges.append((pos,pos+column.total_compressed_size))
            # Keep original offsets. Unrequested bytes are holes in a
            # temporary cache entry private to this frozen query.
            # Identical transfers are still made independently and compared
            # byte for byte. Share their disk allocation for guest validation.
            spans=tuple(merge(ranges,gap))
            prior=stored.get((name,spans))
            target=folder/name
            with (prior or target).open('rb' if prior else 'wb') as out:
                def place(begin,blob):
                    out.seek(begin)
                    if prior:assert out.read(len(blob))==blob
                    else:out.write(blob)
                place(start,tail)
                if metadata is not None:place(0,header)
                for lo,hi in spans:
                    if lo>=start:continue
                    place(lo,get(name,lo,min(start,hi)))
            if prior:os.link(prior,target)
            else:stored[name,spans]=target
    finally:conn.close()
    return footer_bytes

def cases(cap):
    answers={k:(int(n),int(x) if n!='0' else None) for k,n,x in csv.reader((TARGET/'hold.answers').open(),delimiter='\t')}
    coverage=read(WORK/'u32-coverage.json',{})['hold']
    files=sorted((TARGET/'u32').glob('*.parquet'))
    assert len(files)==32
    facts=read(RESULTS/'layouts.json',{})['u32']['files']
    assert all(digest(p)==f['sha256'] for p,f in zip(files,facts,strict=True))
    groups={}
    for p in files:
        pf=pq.ParquetFile(p)
        groups[p.name]=[np.unique(pf.read_row_group(j,columns=['movie_id'])[0].to_numpy()) for j in range(8)]
    chosen={}
    for q,(family,key,pred) in requests('hold',cap).items():
        if family not in STRATA:continue
        masks={k:sum(1<<j for j,v in enumerate(parts) if int(key) in v) for k,parts in groups.items()}
        masks={k:m for k,m in masks.items() if m}
        assert len(masks)==coverage[q]['files'] and sum(m.bit_count() for m in masks.values())==coverage[q]['groups']
        chosen[q]=(family,pred,answers[q],masks)
    return files,chosen

def routed(pending,files,chosen,cap):
    # Ask the actual ZeroLang probe for both file and group masks. The
    # independent Parquet map is only an oracle for checking its replies.
    frames=requests('hold',cap)
    (pending/'probes').write_bytes(b''.join(struct.pack('<Ii60x',1,int(frames[q][1])) for q in chosen))
    data=subprocess.check_output([ROOT/'benchmarks/vm/guests.sh','apple','bash',
         '/scripts/movielens/wire.sh',pending.name,'route'],cwd=ROOT)
    assert len(data)==64*len(chosen)
    for i,(q,(family,pred,expected,oracle)) in enumerate(chosen.items()):
        first=32*i;second=first+32*len(chosen)
        bitset=int.from_bytes(data[first:first+32],'little')
        groups=data[second:second+32]
        masks={p.name:b for p,b in zip(files,groups,strict=True) if b}
        assert masks==oracle and bitset==sum(1<<j for j,b in enumerate(groups) if b)
        yield q,(family,pred,expected,masks)

def run(cap=10,verify=True,warm_metadata=False):
    assert __debug__ and duckdb.__version__=='2.0.1'
    files,chosen=cases(cap)
    sizes={p.name:p.stat().st_size for p in files}
    assert len(chosen)==5*cap
    raw=[];validations=[];gold=[]
    # Only the temporary projected fragments enter the isolated Linux VM.
    # The HTTP endpoint is loopback on the host and is torn down first.
    with TemporaryDirectory(dir=TARGET,prefix='wire-') as tmp:
        pending=Path(tmp)
        plan=dict(routed(pending,files,chosen,cap))
        stored={}
        with mirror(files) as (base,log):
            metadata=None
            if warm_metadata:
                assert verify and cap==10
                metadata={}
                fetch(base,list(sizes),sizes,[255]*len(sizes),None,0,{},metadata)
                fill=measure(log)
                assert fill['objects']==32 and fill['get']==64 and fill['size']==32*(4+CHUNK)
            for iteration,(q,(family,pred,expected,masks)) in enumerate(plan.items(),1):
                if verify:
                    write(WORK/'progress.json',dict(text=f'HTTP transfer check · {iteration} of {len(plan)} statements',at=now()))
                modes=['D','DI','Z','ZI','ZG','ZG-packed'] if verify else ['D','DI']
                if warm_metadata:modes=['Z','ZI','ZG']
                for mode in modes:
                    names=list(sizes if mode in ('D','Z') else masks)
                    log.clear();footer=0
                    if mode in ('D','DI'):
                        observed,warm=dbcheck([base+n for n in names],pred,expected,log)
                        raw.append(dict(id=q,family=family,mode=mode+'-repeat',footer=0,**warm))
                    else:
                        ms=[masks[name] if mode.startswith('ZG') else 255 for name in names]
                        folder=pending/(q+'-'+mode);folder.mkdir()
                        footer=fetch(base,names,sizes,ms,folder,262144 if mode=='ZG-packed' else 0,stored,metadata)
                        selector=''.join(f'{m:08b},' for m in ms) if mode.startswith('ZG') else '-'
                        validations.append('\t'.join([folder.name,pred,selector,','.join(names)]))
                        gold.append(','.join(map(str,expected)))
                        if mode in ('Z','ZI'):dbcheck([str(folder/n) for n in names],pred,expected)
                        observed=measure(log)
                    assert observed['objects']==len(names) and observed['get']>0
                    raw.append(dict(id=q,family=family,mode=mode,footer=footer,**observed))
                n=len(modes)+(0 if warm_metadata else 2)
                print(q,[(d['mode'],d['head'],d['get'],d['size']) for d in raw[-n:]],flush=True)
        if not verify:return
        write(WORK/'progress.json',dict(text=f'Checking {len(gold)} projected-cache answers in the guest',at=now()))
        (pending/'cases').write_text('\n'.join(validations)+'\n')
        proc=subprocess.run([ROOT/'benchmarks/vm/guests.sh','apple','bash','/scripts/movielens/wire.sh',pending.name],
                            cwd=ROOT,capture_output=True,text=True)
        if proc.returncode:raise RuntimeError(proc.stderr[-640:])
        assert proc.stdout.splitlines()==gold
        assert 'verified' in proc.stderr
    families={}
    for family in STRATA:
        items={}
        for mode in modes+([] if warm_metadata else ['D-repeat','DI-repeat']):
            a=[v for v in raw if v['family']==family and v['mode']==mode]
            assert len(a)==cap
            items[mode]={k:round(float(np.mean([r[k] for r in a])),3) for k in ('objects','head','get','whole','size','unique','footer')}
        families[family]=items
    result=dict(cases=len(chosen),duck_direct=4*len(chosen),duck_staged=2*len(chosen),zero_staged=len(gold),
       platform='host loopback and Apple ARM64 guest',extension_sha256=digest(EXT),duckdb=duckdb.__version__,
       footer_target=CHUNK,gap=262144,families=families,requests=raw)
    if warm_metadata:
        result.update(duck_direct=0,fill=fill)
        write(RESULTS/'wire-metadata.json',result)
    else:
        write((RESULTS/'wire.json') if cap==10 else WORK/'wire-preflight.json',result)
    write(WORK/'progress.json',{})
    print('verified',len(chosen),'cases',len(gold),'ZeroDuck answers')
if __name__=='__main__':
    if '--smoke' in sys.argv:run(1,False)
    elif '--preflight' in sys.argv:run(1)
    elif '--metadata' in sys.argv:run(warm_metadata=True)
    else:run()
