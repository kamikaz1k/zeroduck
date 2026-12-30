"""Run one private R2 binding and independently prove it reaches Cloudflare.

Wrangler uses its own login. Never share a service credential with the
guest, store one in the report, publish a Worker, or enable bucket access.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from http.client import HTTPConnection
import json,os,re,secrets,shutil,signal,socket,subprocess,tempfile,time
from pathlib import Path
from live import WORK

HERE = WORK/"remote"

@dataclass
class Endpoint:
    port:int
    headers:dict
    etags:dict
    stats:dict
    mode:str

def unused():
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        return s.getsockname()[1]

def request(endpoint,verb,path,content=None,extra=None):
    c=HTTPConnection('127.0.0.1',endpoint.port,timeout=90)
    try:
        c.request(verb,'/'+path,body=content,headers={**endpoint.headers,**(extra or {})})
        res=c.getresponse()
        return res.status,{k.lower():v for k,v in res.getheaders()},res.read()
    finally:c.close()

@contextmanager
def bridge(bucket,local=False,*,census=False,iceberg=None,exchange=False,ranges_only=False):
    if not re.fullmatch('zeroduck-[a-z0-9-]{1,51}[a-z0-9]',bucket):
        raise ValueError('Use a dedicated private zeroduck- test bucket')
    if iceberg is not None and (not census or not re.fullmatch('[a-f0-9]{16}',iceberg)):
        raise ValueError('Expected an isolated Iceberg study ID')
    if exchange and iceberg is None:
        raise ValueError('The worker exchange requires a pinned study')
    if ranges_only and (exchange or iceberg is None):
        raise ValueError('A range-only adapter requires a pin and cannot enable exchange writes')
    HERE.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(prefix='binding-',dir=HERE) as tmp:
        root=Path(tmp)
        shutil.copyfile(Path(__file__).with_name('r2_bridge.mjs'),root/'bridge.mjs')
        if ranges_only:
            shutil.copyfile(Path(__file__).parent.parent/'elastic'/'read.mjs',root/'bridge.mjs')
        elif exchange:
            shutil.copyfile(Path(__file__).parent.parent/'elastic'/'exchange.mjs',root/'bridge.mjs')
        elif iceberg:
            shutil.copyfile(Path(__file__).parent.parent/'census'/'ice_bridge.mjs',root/'bridge.mjs')
        token=secrets.token_hex(32)
        (root/'.dev.vars').write_text('SESSION='+token+'\n')
        mode='local-test' if local else 'R2'
        config=dict(name='zeroduck-private-test',compatibility_date='2026-01-01',main='bridge.mjs',
                    workers_dev=False,preview_urls=False,vars={'MODE':mode,'STUDY':'census' if census else 'movie'},
                    r2_buckets=[dict(binding='OBJECTS',bucket_name=bucket,remote=not local)])
        if iceberg:config['vars']['RUN']=iceberg
        (root/'wrangler.json').write_text(json.dumps(config))
        env=dict(os.environ,WRANGLER_SEND_METRICS='false',WRANGLER_HIDE_BANNER='true')
        wr=['npm','exec','--offline','--yes','--package=wrangler@4.177.0','--','wrangler']
        port=unused()
        endpoint=Endpoint(port,{'X-Session':token},{},{},mode)
        args=[*wr,'dev','--ip','127.0.0.1','--port',str(port),'--inspector-ip','127.0.0.1',
              '--inspector-port',str(unused()),'--log-level','warn']
        if local:args.append('--local')
        with (root/'server.log').open('wb') as log:
            p=subprocess.Popen(args,env=env,cwd=root,stdin=subprocess.DEVNULL,
                               stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            try:
                for _ in range(180):
                    if p.poll() is not None:raise RuntimeError('Wrangler exited before startup. Verify login, bucket and CLI installation.')
                    try:
                        res,_,body=request(endpoint,'GET','ready')
                        if res==200 and body==mode.encode():break
                    except (OSError,TimeoutError):pass
                    time.sleep(.25)
                else:raise RuntimeError('Wrangler binding did not become ready')
                yield endpoint,wr,env,root
            finally:
                if p.poll() is None:
                    os.killpg(p.pid,signal.SIGTERM)
                    try:p.wait(10)
                    except subprocess.TimeoutExpired:
                        os.killpg(p.pid,signal.SIGKILL)
                        p.wait(10)

def admit(endpoint,obj):
    rc,h,_=request(endpoint,'HEAD',obj.key)
    if rc==404:
        rc,h,_=request(endpoint,'PUT',obj.key,obj.path.read_bytes())
        if rc!=201:raise RuntimeError(f'R2 immutable upload failed ({rc})')
        wrote=True
    else:
        if rc!=200 or int(h['x-size'])!=obj.size:raise ValueError('remote object unavailable or size mismatch')
        wrote=False
    if h.get('x-source')!=obj.sha or h.get('x-storage')!=endpoint.mode:
        raise ValueError('unverified object')
    return obj.key,h['etag'],obj.size if wrote else 0

@contextmanager
def private(sources,indices):
    from prepare import digest
    bucket=os.environ.get('ZERODUCK_R2_BUCKET','')
    with bridge(bucket) as (endpoint,wr,env,root):
        # Verify a real bucket via a separate API path before trusting the
        # dev binding. The test never deploys a public URL.
        config={'env':env,'cwd':root,'check':True,'stdout':subprocess.DEVNULL,
                'stderr':subprocess.DEVNULL,'timeout':120}
        objects=[sources[i] for i in indices]
        first=min(objects,key=lambda obj:obj.size)
        row=admit(endpoint,first)
        target=root/'verify.parquet'
        subprocess.run([*wr,'r2','object','get',bucket+'/'+first.key,'--remote','--file',str(target)],**config)
        if digest(target)!=first.sha:raise RuntimeError('independent R2 download did not match the private input')
        with ThreadPoolExecutor(max_workers=3) as pool:
            records=[row,*pool.map(lambda x:admit(endpoint,x),(o for o in objects if o is not first))]
        endpoint.etags={k:t for k,t,_ in records}
        assert len(endpoint.etags)==len(objects)
        endpoint.stats=dict(head=len(objects),put=sum(n>0 for _,_,n in records),
                            uploaded=sum(n for _,_,n in records),check_get=1,check_bytes=first.size)
        yield endpoint
