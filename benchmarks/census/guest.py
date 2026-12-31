"""Pinned offline guest API. No remote credentials enter the SQL guest."""
from contextlib import contextmanager,nullcontext
import os,selectors,subprocess
from common import NODE,SHARED
from scratch import Scratch

MACHINE='zeroduck-'+NODE if NODE else 'zerolang-parquet'
COMMAND=['container','exec','-i',MACHINE,'taskset','-c','0-3',
         'bash','/scripts/census/isolated.sh' if NODE else '/scripts/census/guest.sh']

def open_guest(cmd):
    if os.environ.get("ZD_TEST_CHANNELS") == "1" and not NODE:
        from guest_channels import channels
        return channels.open(cmd)
    return subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE)

def bits(s):return int.from_bytes(bytes.fromhex(s),'little')
def string(mask,length):
    # A zero-width frame would format as "0", inventing a group. A bool
    # would silently stand for either the empty set or the first group.
    if (type(mask) is not int or type(length) is not int or length<=0 or
            mask<0 or mask.bit_length()>length):
        raise ValueError('mask outside group range')
    return format(mask,'0'+str(length)+'b')[::-1]

def files_for(selected,layout):
    result=0
    for j,obj in enumerate(layout['files']):
        if selected>>obj['first']&((1<<obj['groups'])-1):
            result|=1<<j
    return result

class Reader:
    def __init__(self,proc,layout):
        self.proc=proc
        self.layout=layout
        self.ng=len(layout['groups'])
        self.nf=len(layout['files'])
        self.full=(1<<self.ng)-1
        self.hits={c['name']:bits(layout['expected'][c['name']]) for c in layout['cases']}
        self.known=None
        if self.exchange(None)!=['ready',str(self.ng),str(self.nf)]:raise ValueError('guest layout differs')
    def exchange(self,cmd):
        if cmd:
            self.proc.stdin.write((cmd+'\n').encode())
            self.proc.stdin.flush()
        with selectors.DefaultSelector() as sel:
            sel.register(self.proc.stdout,selectors.EVENT_READ)
            if not sel.select(900):raise TimeoutError('guest read deadline')
        row=self.proc.stdout.readline(32768)
        if not row.endswith(b'\n'):raise ValueError('offline guest exited before answering')
        return row.decode('ascii').split()
    def pin(self,known):
        if self.exchange('P '+string(known,self.ng))!=['pinned']:raise ValueError('pin failed')
        self.known=known
    def probe(self,case):
        tag,t,raw=self.exchange('R '+str(case['key']))
        observed=bits(raw)
        expected=self.hits[case['name']]|(self.full^self.known)
        if tag!='mask' or observed!=expected:raise ValueError('incorrect shard routing')
        # The empty case follows the same conservative path as MovieLens.
        return observed or self.full,int(t)
    def scalar(self,engine,case,files,location='V',attempt=None):
        if not files or engine not in ('D','Z') or location not in ('L','V','R'):
            raise ValueError('invalid query target')
        cmd=f"Q {engine} {location} {case['key']} "+string(files,self.nf)
        if location=='R':
            if not attempt or attempt<=0:raise ValueError('invalid attempt')
            cmd+=f' {attempt}'
        tag,t,answer=self.exchange(cmd)
        if tag!='answer':raise ValueError('invalid SQL response')
        return int(t),answer
    def sql(self,engine,case,files,location='V',attempt=None):
        t,answer=self.scalar(engine,case,files,location,attempt)
        expect=f"{case['count']},{case['total'] if case['count'] else 'NULL'}"
        if answer!=expect:
            raise ValueError(f"{engine} {case['name']} expected {expect}, got {answer}")
        return t
    def begin_stream(self,compressed=False):
        if self.exchange('S' if compressed else 'O')!=['open']:raise ValueError('stream unavailable')
    def invalidate(self,first,end):
        if self.known is None or not 0<=first<end<=self.ng:raise ValueError('bad pin bounds')
        if self.exchange(f'E {first} {end}')!=['changed']:raise ValueError('invalidation failed')
        self.known&=~((1<<end)-(1<<first))
    def create(self,index,attempt=0,stream=False):
        f=self.layout['files'][index]
        use=((1<<f['groups'])-1)<<f['first']
        if self.known is None or self.known&use:raise ValueError('inconsistent known groups')
        if stream and not attempt:raise ValueError('missing stream attempt')
        method='C' if stream else ('P' if attempt else 'W')
        tag,n,t=self.exchange(f'B {method} {index} {attempt}')
        if tag!='created' or int(n)!=f['index_bytes']:raise ValueError('invalid index frame')
        output=self.proc.stdout.read(int(n))
        if len(output)!=int(n):raise ValueError('truncated index frame')
        self.known|=use
        return output,int(t)
    def checks(self):
        # Cover the last shard, a stale slot, a hole, an unindexed start and a late prefix.
        offset=self.layout['jobs']['bulk']['first_group']
        tests=[0,self.full,self.full^1,self.full^(1<<(self.ng-1)),(1<<offset)-1,
               sum(1<<j for j in range(1,self.ng,3)),self.full]
        for k in tests:
            self.pin(k)
            for case in self.layout['cases']:self.probe(case)
        return len(tests)*len(self.layout['cases'])

@contextmanager
def server(layout,source='local',cache=False,encoder=False,*,reuse='move'):
    if reuse not in ('move','link',False):raise ValueError('invalid projection strategy')
    extra=['cache',layout['input']['frames']] if cache else []
    if encoder:
        from common import RESULT,read
        from fetch import digest
        meta=read(RESULT/'producer.json',{})
        if not cache or digest(SHARED/'dict-sizes')!=meta['meta']:raise ValueError('encoder metadata differs')
        extra=['cache',meta['sha'],'dictionary']
    with open_guest(COMMAND+['serve',source]+extra) as proc:
        try:
            reader=Reader(proc,layout)
            with Scratch(reader.nf,move=reuse=='move') if reuse else nullcontext() as scratch:
                reader.scratch=scratch
                yield reader
        finally:
            if proc.poll() is None:
                try:
                    proc.stdin.write(b'X\n');proc.stdin.close();proc.wait(timeout=20)
                except (BrokenPipeError,subprocess.TimeoutExpired):
                    proc.terminate();proc.wait(timeout=10)
        if proc.returncode:raise RuntimeError('guest failed')
