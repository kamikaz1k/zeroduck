"""Execute the packed frontend in Unicorn. Check plan fields and real decoder branches."""
import argparse
from collections import Counter
import mmap
from pathlib import Path
import tempfile

import pyarrow as pa
import pyarrow.parquet as pq

from machine import PlanMachine, READER, REGISTER, ROOT, SQL, STACK, arm, uc

IMAGE = ROOT / ".build/zeroduck-sql"


class Worker(PlanMachine):
    """Observe one fork child. No emulation of scheduling, parent merge or output."""
    def __init__(self, query, path, *, zero_stack=False, fail_stack=False, executable=None):
        super().__init__(query, path, executable=executable or IMAGE)
        if zero_stack:
            self.m.mem_write(STACK-0x100000, bytes(0x100000))
        self.fail_stack = fail_stack
        self.flags = []
        self.selected=[]
        self.mappings = []
        self.counters = Counter()
        self.pages = []
        self.children = 0
        self.m.hook_add(uc.UC_HOOK_MEM_READ_UNMAPPED | uc.UC_HOOK_MEM_WRITE_UNMAPPED, self.lazy)
        for pc in (1013,11957,11986,2045,2046,1907,9696,9723,12160+1976,12160+1994,
                   12160+2036,12160+2042):
            addr = READER+4*pc
            self.m.hook_add(uc.UC_HOOK_CODE, self.observe, begin=addr, end=addr)

    @staticmethod
    def read_input(path):
        with path.open("rb") as f:
            return mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)

    def observe(self, m, pc, size, data):
        site = (pc-READER)//4
        self.counters[site] += 1
        if site == 12160+2042:
            assert self.x(12)==1
            key=self.x(15)
            self.selected.append(key if key<2**63 else key-2**64)
        if site in (11957,2045):
            stack = self.sp
            n = (self.u64(stack+0x270)-stack-0x280)//16
            masks = [self.u64(stack+0x288+16*i) for i in range(n)]
            self.pages.append((self.x(24), self.u64(stack+0x70), masks))

    def lazy(self, m, kind, address, size, value, data):
        page = address & ~4095
        for lo,hi,backed in self.mappings:
            if lo <= page < hi:
                self.map(page,4096,self.file[page-lo:page-lo+4096] if backed else b"",const=backed)
                return True
        raise AssertionError(f"read or write beyond mmap at {address:#x}")

    def syscall(self, m, cause, data):
        nr = self.x(8)
        if nr == 222:
            if self.fail_stack and self.x(1)==2<<20 and self.x(2)==0:
                m.reg_write(REGISTER[0],2**64-12)
                return
            start = self.start
            length = (self.x(1)+4095)&~4095
            self.start += length+4096
            backed = not self.x(3)&0x20
            if backed:
                assert self.x(4)==3 and self.x(5)==0 and self.x(1)==len(self.file)
            assert 0 < length <= 1 << 34
            self.mappings.append((start,start+length,backed))
            m.reg_write(REGISTER[0],start)
        elif nr == 215:
            # Never reuse addresses. The simulated kernel leaves old pages
            # accessible, so this trace makes no use-after-unmap claim.
            m.reg_write(REGISTER[0],0)
        elif nr == 80:
            m.reg_write(REGISTER[0],2**64-38)  # fstat unavailable, conservative path
        elif nr == 226:
            lo,hi,backed=self.mappings[-1]
            assert not backed and self.x(0)==lo+65536 and self.x(1)==hi-self.x(0) and self.x(2)==3
            self.mappings[-1]=(self.x(0),hi,False)
            m.reg_write(REGISTER[0],0)
        elif nr == 220:
            self.children += 1
            self.flags.append(self.x(0))
            if self.x(0) == 0x111:
                child=self.x(1)
                delta=self.u64(self.sp+0x270)-self.sp
                assert delta in range(0x290,0x381,16)
                assert self.u64(child+0x270)==child+delta
                assert m.mem_read(child+0x280,0x100)==m.mem_read(self.sp+0x280,0x100)
                m.reg_write(arm.UC_ARM64_REG_SP,child)
            else:
                assert self.x(0)==17 and not self.x(1)
            m.reg_write(REGISTER[0],0)  # only the child's clone return
        else:
            super().syscall(m,cause,data)

    def check(self):
        try:
            self.m.emu_start(SQL,0,count=45_000_000)
            assert self.children == 1 and self.status == 0
            return self
        finally:
            self.file.close()


def page_gate(root, real):
    if real:
        src = ROOT / ".build/real/hits/0.parquet"
        key,measure = "RegionID","UserID"
        sizes = [(450560,450560),(549440,549440)]
    else:
        src = root / "pages.parquet"
        key,measure = "k","m"
        keys=[None if 1000<=i<2000 and i%100==0 else i%8 for i in range(3000)]
        pq.write_table(pa.table({"k":pa.array(keys,pa.int32()),
                                 "m":pa.array([i%11 for i in range(3000)],pa.int64())}),
                       src,row_group_size=1000,use_dictionary=True,compression="snappy")
        sizes=[(1000,1000),(990,1000),(1000,1000)]
    for where,masks in (("",[7,24]), (f" WHERE {key} IS NOT NULL",[7])):
        sql=(f"SELECT {key},count(DISTINCT {measure}) n FROM t{where} "
             f"GROUP BY 1 ORDER BY n DESC LIMIT 10")
        worker=Worker(sql,src,zero_stack=True).check()
        assert worker.flags == [0x111] and worker.counters[9723]==1
        assert worker.counters[9696]==int(not where)
        # Only the bootstrap and bind passes may use original argv slots.
        assert worker.counters[1013]==2
        assert worker.pages == [(n,total,masks) for n,total in sizes],worker.pages
        # The fast dictionary route is allowed on both fully defined pages.
        assert worker.counters[11986]==2
        assert worker.counters[12160+1976]==(2 if not where else 0)
        if not real:
            assert worker.counters[2045]==1
            assert worker.counters[1907]==int(not where)
            assert worker.counters[2046]==int(bool(where))
            for options in (dict(zero_stack=True,fail_stack=True),dict(zero_stack=False)):
                private=Worker(sql,src,**options).check()
                assert private.flags==[17] and private.pages==worker.pages
        print(src.name, "defined / logical / masks", worker.pages)


def distinct_gate(root):
    # Exercise the exact set insert boundary, including empty matches,
    # repeats, zero, full-width signed values and the final legal slot.
    values=[-2**63,-99,-1,0,1,2,3,4,99,2**63-1,None]*12
    included=[-2**63,2**63-1,0,1,3,-1,100,101,102,103,104,105,106,107,108,109]
    cases=[("k BETWEEN -2 AND 2",{-1,0,1,2}),("k BETWEEN 3 AND 0",set()),
           ("k IN ("+",".join(map(str,included))+")",set(v for v in values if v in included))]
    for dictionary in (False,True):
        src=root/"keys.parquet"
        pq.write_table(pa.table({"k":pa.array(values,pa.int64())}),src,
                       row_group_size=44,use_dictionary=dictionary,write_statistics=False)
        for pred,wanted in cases:
            q="SELECT count(DISTINCT k) FROM t WHERE "+pred
            p=Worker(q,src,zero_stack=True).check()
            assert p.flags==[0x111] and p.counters[9723]==1 and p.counters[9696]==1
            assert set(p.selected)==wanted,(dictionary,pred,p.selected)
            assert p.counters[12160+2036]>=len(wanted)
            if not dictionary:
                assert p.selected==[v for v in values if v in wanted]
    print("Compound signed DISTINCT filters traced through exact insertion with dictionary and plain keys")


def plans(root):
    files=["folder/a'quoted", "b", "b"]
    sample="SELECT count(*) FROM t WHERE "
    query=sample+"customer_id >= 1000 AND CUSTOMER_id < 1100 AND starts_with(region, 'C')"
    valid=[
        (query,["--and","region","starts_with",":C","customer_id","ge","1000&lt1100","*","+@"]),
        (sample+"amount BETWEEN -21 AND 2 AND amount != 0",["amount","ge","-21&le2&ne0","*","+@"]),
        (sample+"amount > 4 OR amount > 2",["--or","amount","gt","2","amount","gt","4","*","+@"]),
        ("SELECT count(DISTINCT region) FROM t",["region","starts_with",":","%","+@"]),
        ("SELECT count(*) FROM t",["amount","nn","0|nu0","*","+@"]),
        ("SELECT count(*) FROM read_parquet(['folder/a''quoted','b','b']) WHERE amount IS NULL;",
         ["amount","nu","0","*","+@"]),
        ("SELECT customer_id,count(*) AS n FROM t GROUP BY customer_id ORDER BY n DESC, 1 ASC LIMIT 3",
         ["customer_id","nn","0|nu0","*","+#3"]),
        ("SELECT region,count(DISTINCT customer_id) AS n FROM t WHERE region LIKE '%C%' "
         "GROUP BY region ORDER BY n DESC LIMIT 10",["--by","region","region","contains",":C","customer_id","+#d10"]),
    ]
    for sql,expected in valid:
        p=PlanMachine(sql,files=files,executable=IMAGE).run()
        assert p.args()==expected,(sql,p.status)
        assert p.u64(p.sp+8)==0x2000000 and p.sp<STACK and p.calls.count(56)==1
        assert p.calls[-1]==215
    long=sample+"region='"+"x"*120000+"'"
    assert len(PlanMachine(long,executable=IMAGE).run().args()[2])==120001
    # A practical upper-end predicate chain. The binder has no small
    # column-count or predicate-count whitelist.
    chain=sample+" AND ".join(["customer_id >= 1","amount > -2"]*400)
    assert len(PlanMachine(chain,executable=IMAGE).run().args())==4*799+5
    bad=[sample+"amount=4 OR amount IS NULL AND amount=3", sample+"region IN ('a,b')",
         sample+"amount < 'abc'", sample+"region LIKE '%suffix'",query+";SELECT 1",
         "SELECT count(*) FROM read_parquet(['b','b','folder/a''quoted'])",
         "SELECT count(*) FROM read_parquet(['folder/a''quoted','b'])",
         "SELECT count(*) FROM read_parquet(['folder/a''quoted','b','b'],arbitrary=true)",
         "SELECT count(*) FROM t"+" "*131072, "SELECT "+","*8192,
         "SELECT amount, count(*) n FROM t GROUP BY 1 ORDER BY n DESC,customer_id",
         "SELECT '0x'||hex(region),m FROM (SELECT region,count(*) n FROM t GROUP BY region ORDER BY n DESC LIMIT 2) ORDER BY m DESC"]
    for sql in bad:
        assert PlanMachine(sql,files=files,executable=IMAGE).run().status==2,sql[:100]
    clash=root/"ambiguous.parquet"
    pq.write_table(pa.table({"amount":[0,2],"AMOUNT":[1,1]}),clash)
    assert PlanMachine(sample+"amount=1",clash,executable=IMAGE).run().status==2
    print("Plan bindings, compound predicates, 800 terms, file order, duplicates and rejection checks passed")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real",action="store_true")
    parser.add_argument("--reader",type=Path,default=IMAGE,help="Packed SQL executable to check")
    options=parser.parse_args()
    IMAGE=options.reader
    with tempfile.TemporaryDirectory(dir=ROOT/".build") as tmp:
        plans(Path(tmp))
        page_gate(Path(tmp),False)
        distinct_gate(Path(tmp))
        if options.real:
            page_gate(Path(tmp),True)
