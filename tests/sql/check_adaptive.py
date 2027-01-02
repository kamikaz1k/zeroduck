"""Exercise the packed strategies directly and through SQL on real Parquet pages."""
from collections import Counter
import errno
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
import re
from subprocess import run
import sys
from tempfile import TemporaryDirectory

import pyarrow as pa
import pyarrow.parquet as pq

from adaptive_layout import A, B, G, MULT, R, controls, verify
from check_join_worker import Worker as Join
from check_plans import Worker as Count
from kernel_offsets import Kernel, ROOT
from machine import BASE, READER, REGISTER, SQL, STACK, PlanMachine, uc, words

sys.path.insert(0,str(ROOT/"verification"))
import stream_io

IMAGE = ROOT/".build/zeroduck-adaptive"
MASK = (1<<64)-1
LO,HI = -(1<<63),(1<<63)-1
CTRL = 0x4000000


def bucket(x):
    if -G <= x < G:
        return (x ^ (x << 1)) ^ ((2*G-1) if x < 0 else 0)
    return ((x*MULT)&MASK)>>46


def address(p):
    return BASE+4*p


def fragments():
    q = PlanMachine("", executable=IMAGE)
    kernel = Kernel(IMAGE)
    m = q.m
    q.map(CTRL,1<<20)
    def k(index):
        return kernel.offset(index)//4
    def execute(start,end,**values):
        for name,value in values.items():
            m.reg_write(REGISTER[int(name[1:])],value&MASK)
        stop = address(end)
        m.emu_start(address(start),stop,count=200000)
        assert q.pc==stop,(start,end,(q.pc-BASE)//4)
    # Each admissible signed compact key has a distinct start bucket.
    assert {bucket(x) for x in range(-G,G)}==set(range(2*G))
    rng = Random(0x24558)
    keys = [LO,HI,-G-1,-G,-G+1,G-1,G,G+1,-1,0,1]
    keys += [v for bit in range(62) for v in (1<<bit,-(1<<bit))]
    keys += [rng.randint(LO,HI) for _ in range(512)]
    for site,stop,src,dst in [(1991,1995,15,1),(4693,4697,15,1),(9121,9125,15,1),
                              (12029,12032,15,1),(3027,3030,1,2)]:
        for key in keys:
            execute(R+site,R+stop,**{f"x{src}":key})
            assert q.x(src)==key&MASK and q.x(dst)==bucket(key), (site,key,q.x(dst))
    # Exercise both parities of skipped radix passes. The second sort
    # consumes the first sort's actual returned pointer, including ties.
    first,second,bins = CTRL+0x10000,CTRL+0x20000,CTRL+0x30000
    for n in range(9):
        mask = (1<<(8*n))-1
        data = [(rng.getrandbits(64)&mask, rng.randrange(5)) for _ in range(43)]
        if n==8:
            data.extend([(1<<63,1),(HI,1),(MASK,1),(0,1)])
        ptrs = [CTRL+64*i for i in range(len(data))]
        for p,row in zip(ptrs,data,strict=True):
            m.mem_write(p,words(*row))
        m.mem_write(first,words(*ptrs))
        for p in (first,second):
            m.mem_write(p+8*len(ptrs),words(0xbad))
        order = sorted(range(len(data)), key=lambda i:data[i][0]^(1<<63))
        x,y = first,second
        for by_count in (0,1):
            if by_count:
                order.sort(key=lambda i:-data[i][1])
            execute(R+2114,R+2159,x19=x,x20=len(ptrs),x21=y,x23=bins,x24=0,x6=by_count)
            x,y = q.x(19),q.x(21)
            expected = second if (n+by_count)%2 else first
            assert {x,y}=={first,second} and x==expected
            assert m.mem_read(x,len(ptrs)*8)==words(*(ptrs[i] for i in order))
            assert q.u64(x+len(ptrs)*8)==q.u64(y+len(ptrs)*8)==0xbad

    # Wait statuses are encoded by wait4. A signal, a malformed file
    # or an earlier failure must always dominate a capacity request.
    for seq in product((0,64<<8,2<<8,9,11),repeat=3):
        v = 0
        for raw in seq:
            execute(A+68,R+2507,x9=raw,x26=v)
            v = q.x(26)
        assert v == (1 if any(s not in (0,64<<8) for s in seq) else 2 if any(seq) else 0)
    for status,width in product((64<<8,2<<8,11),(G,1<<20)):
        retry = status==64<<8 and width>G
        m.mem_write(CTRL+24,words(width))
        execute(B+328,B+97 if retry else A+47,x9=status,x28=CTRL)
        assert q.u64(CTRL+24)==(G if retry else width)
    for left in (0,1,2,MASK):
        m.mem_write(STACK+0x4a0,words(CTRL))
        m.mem_write(CTRL+0x648,words(left))
        execute(B+390,B+98 if left else A+47,x28=CTRL)
        assert q.u64(CTRL+0x648)==max(0,left-1)
    # Window input is the sequence of already-selected, non-NULL build
    # rows. Test every skip/take boundary, including a one-row lookahead.
    # Run the scan initializer as well as the per-key entry. Ordinary
    # facts use the positive plan pointer, ordinary builds use zero,
    # retries use the negated window control. NULL bypasses all three.
    plan = CTRL+0x8000
    m.mem_write(STACK+0x430,words(plan))
    m.mem_write(STACK+0x4a0,words(plan))
    for role,dim,active in [(0,0,0),(plan,CTRL,0),(plan,CTRL,CTRL),(-CTRL,0,CTRL)]:
        m.mem_write(STACK+0x408,words(dim))
        m.mem_write(plan+0x638,words(active))
        execute(B+344,k(4424))
        assert q.u64(STACK+0x3d8)==role&MASK
        execute(k(1989),k(1998),x14=0)
        execute(k(1989),{0:k(1992),plan:k(5065),-CTRL:B+1}[role],x14=1)
        assert q.x(17)==role&MASK
    for size,width in product(range(25),range(1,9)):
        taken = []
        for lo in range(0,size+1,width):
            m.mem_write(CTRL,words(0,lo,width))
            for ordinal in range(size):
                keep = lo<=ordinal<lo+width
                execute(k(1989),k(1992 if keep else 4875),x14=1,x15=ordinal%3)
                assert q.x(15)==ordinal%3 and q.x(17)==0
                if keep:
                    taken.append(ordinal)
            assert bool(q.u64(CTRL))==(size>lo+width)
            if not q.u64(CTRL):
                break
        assert taken==list(range(size))
    # A failed add must reject before committing the new count.
    for left,right in ((MASK,1),(MASK-10,11),(1,MASK)):
        m.mem_write(CTRL+8,words(left))
        execute(B+297,A+47,x21=left,x23=right,x17=CTRL)
        assert q.u64(CTRL+8)==left
    print(f"5 hash sites × {len(keys)} inputs, signed compact domain, stable rankings, "
          "125 wait sequences, 200 window partitions and overflow checks passed.")


def retry_io(folder):
    """Inject completed wait statuses, then run the real serial fallback."""
    data = [LO,HI,None,*range(23),None,LO,HI,4,8,3,4,7,9,12]
    files = {b"a":stream_io.fixture(data)}
    counts = Counter(data)
    keys = sorted(counts,key=lambda k:(-counts[k],k is None,k))
    expected = "".join(f"{'NULL' if k is None else k},{counts[k]}\n" for k in keys).encode()
    count = 0
    for path in (IMAGE,folder/"tiny",folder/"tiny-general"):
        raw = path.read_bytes()
        def replay(state=64<<8, *, fail=False, **kwargs):
            nonlocal count
            q = stream_io.run(raw,files,direct_wait=state,**kwargs)
            assert (q.status,q.out)==((2,b"") if fail else (0,expected)), (path,state,kwargs,q)
            assert q.calls["clone"]==q.calls["wait"]==8
            count += 1
            return q
        normal = replay()
        assert normal.calls["temp"]==(0 if path==IMAGE else 2)
        assert normal.calls["open"]==3 and normal.max_fd<=5
        replay((0,)*7+(64<<8,))
        for bad in (2<<8,9,11):
            for pair in ((64<<8,bad),(bad,64<<8)):
                result = replay(pair,fail=True)
                assert not result.calls["temp"] and result.calls["open"]==2
        if path==IMAGE:
            continue
        replay(short=3)
        for operation in ("read","write","sync","truncate"):
            replay(fault=(operation,1,-errno.EINTR))
            replay(fail=True,fault=(operation,1,-errno.EIO))
        for failure in (("temp",1,-errno.EOPNOTSUPP),("temp",2,-errno.ENOSPC),
                        ("read",2,0),("write",4,0),("write",5,-errno.ENOSPC)):
            replay(fail=True,fault=failure)
        replay(fail=True,first_run_change=(0,0))
        replay(fail=True,first_run_change=(0,15))
        replay(fail=True,budget=0)
    print(f"{count} SQL retry and failure checks including short transfers, failed sync and corrupt runs.")


def unchanged_text_scans(folder):
    """Compare executed worker blocks, not just the output or a static code range.

    Exclude planning, launch and parent wait, which legitimately changed. This
    detects a change to the worker scan on the synthetic pages. It makes no
    claim about execution time or the entire archive.
    """
    path = folder / "text.parquet"
    reference = ROOT / ".build/zeroduck-sparse"
    def signature(image, sql):
        raw = image.read_bytes()
        worker = Count(sql, path, executable=image)
        sig = sha256()
        instructions = 0
        def block(machine, pc, size, unused):
            nonlocal instructions
            if not worker.children:
                return
            offset = pc - BASE
            assert 0 <= offset and size > 0 and offset + size <= len(raw)
            sig.update(words(offset, size))
            sig.update(raw[offset:offset+size])
            instructions += size // 4
        worker.m.hook_add(uc.UC_HOOK_BLOCK,block)
        worker.check()
        assert instructions > 1000
        return instructions, sig.digest()
    # Use the actual two archived SQL formulations. Bind the tiny input as t.
    queries = {}
    for line in (ROOT/"benchmarks/results/sql/archive.tsv").read_text().splitlines():
        k, sql, _ = line.split("\t")
        if k in ("google100", "report-Q14-100"):
            queries[k], n = re.subn(r"read_parquet\([^)]*\)", "t", sql)
            assert n == 1
    assert len(queries) == 2
    urls = [f"https://{'google' if i%5 else 'example'}.com/{i%33}".encode() for i in range(1297)]
    strings = [url if i%8 else b"" for i,url in enumerate(urls)]
    table = pa.table(dict(URL=urls, SearchPhrase=strings, UserID=[i%71 for i in range(len(urls))]))
    for dictionary, codec in product((True,False),("snappy","zstd")):
        pq.write_table(table,path,row_group_size=577,compression=codec,use_dictionary=dictionary)
        for k,sql in queries.items():
            old = signature(reference,sql)
            new = signature(IMAGE,sql)
            assert old == new,(dictionary,codec,k,old,new)
            print(k,codec,"dictionary" if dictionary else "plain",new[0],"identical worker instructions")


def strategies(folder):
    # Use the production binder and the real dictionary decoder. A forced
    # build must reach a different operation on the SAME bytes.
    source = ROOT/"engine/sql/adaptive/source.sh"
    for mode in ("general","shared","tiny","tiny-general","tiny-shared"):
        path = folder/(mode+".hex")
        with path.open("wb") as f:
            run(["bash",source,"--"+mode],check=True,stdout=f)
        run([ROOT/".tools/zero","pack","--file",path,"--out",folder/mode,"--executable"],
            check=True,capture_output=True)
    controls(folder,IMAGE.read_bytes())
    retry_io(folder)
    fact,dim = folder/"fact.parquet",folder/"dim.parquet"
    for n in (256,257):
        vals = [k for k in range(n) for _ in range(64)]
        pq.write_table(pa.table({"k":vals}),fact,use_dictionary=True,compression="snappy")
        for force in (False,True):
            image = folder/"general" if force else IMAGE
            w = Count("SELECT k,count(*) n FROM t WHERE k<>-1 GROUP BY 1 ORDER BY n DESC,1 LIMIT 10",
                      fact,executable=image,zero_stack=True)
            for pc in (9033,9121,1991,4693,4698,2004):
                addr = READER+pc*4
                w.m.hook_add(uc.UC_HOOK_CODE,w.observe,begin=addr,end=addr)
            w.check()
            optimized = n==256 and not force
            assert bool(w.counters[9033])==optimized, (n,force,w.counters)
            assert bool(w.counters[9121])==optimized and bool(w.counters[2004])!=optimized
    kernel = Kernel(IMAGE)
    pq.write_table(pa.table({"k":[0,1,2,2]*8,"v":list(range(32))}),fact)
    pq.write_table(pa.table({"dk":[0,1,2],"attr":[44,None,44]}),dim)
    for image,offset,attribute in [(IMAGE,1,1),(folder/"general",0,0),(folder/"shared",0,1)]:
        sql = "SELECT d.attr,count(*),sum(t.v) FROM t JOIN d ON t.k=d.dk GROUP BY d.attr ORDER BY 1"
        w = Join(image,sql,fact,dim,kernel)
        w.run(start=SQL,until=BASE+kernel.offset(4923))
        assert w.status is None and w.calls.count(220)==1
        assert bool(w.seen[5044])==offset and bool(w.seen[5254])==attribute,(image,w.seen)
    print("SQL traces selected the histogram at 256, general probes at 257, "
          "and separate join lookup and contribution strategies.")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    verify(IMAGE)
    fragments()
    with TemporaryDirectory(dir=ROOT/".build") as tmp:
        strategies(Path(tmp))
        unchanged_text_scans(Path(tmp))
