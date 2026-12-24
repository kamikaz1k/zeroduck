"""Targeted ARM64 checks for the experimental entry points, separate from SQL timings."""
from itertools import product
from pathlib import Path
from random import Random
from struct import pack
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT/"tests/sql"), str(ROOT/"tests")]
from check_join_plans import DIM, GROUPED
from kernel_offsets import Kernel
from machine import BASE, PlanMachine, REGISTER, STACK, words
from snappy_commands import copy, literal, uint

K = BASE+61104
J = BASE+57008
U64 = (1<<64)-1


def registers(p, **values):
    for reg, v in values.items():
        p.m.reg_write(REGISTER[int(reg[1:])], v & U64)


def blocks():
    rng = Random(20261224)
    for n in (1, 7, 8, 9, 15, 16, 17, 18, 31, 32, 33, 59, 60, 61, 127, 128, 129, 255, 256, 257):
        data = rng.randbytes(n)
        yield uint(n)+literal(data), n, data
    for width in (1, 2, 4):
        for dist in (1, 2, 3, 4, 7, 8, 15, 16, 17, 31, 32, 64, 255, 256, 1024, 2047):
            buf = bytearray(rng.randbytes(dist))
            stream = bytearray(literal(buf))
            for size in (range(4,12) if width==1 else range(1,65)):
                raw = rng.randbytes(1+(size%8))
                buf.extend(raw)
                stream.extend(literal(raw))
                stream.extend(copy(width, size, dist))
                for _ in range(size):
                    buf.append(buf[-dist])
            yield uint(len(buf))+stream, len(buf), bytes(buf)
    # The two-command decoder can resume at either tag. Exercise both
    # guards, and copies whose logical length exceeds their distance.
    for i in range(192):
        buf, commands = bytearray(), bytearray()
        for _ in range(1+(i%32)):
            raw = rng.randbytes(rng.choice((1,2,3,4,5,7,8,9,16,60,61,129)))
            buf.extend(raw)
            commands.extend(literal(raw))
            width = rng.choice((1,2,4))
            size = rng.randrange(4,12) if width==1 else rng.randrange(1,65)
            dist = rng.randrange(1,min(len(buf), 2047 if width==1 else 65535)+1)
            commands.extend(copy(width,size,dist))
            for _ in range(size):
                buf.append(buf[-dist])
        yield uint(len(buf))+commands, len(buf), bytes(buf)
    for n, width in product((4,8,17,60,130,257), (1,2,4)):
        prefix = literal(b"x"*n)
        for invalid in (copy(width,4,0), copy(width,4,n+1), copy(width,4,1)[:-1], copy(width,5,1)):
            yield uint(n+4)+prefix+invalid, n+4, None
        yield uint(n+1)+prefix, n, None
        yield uint(n)+prefix[:-1], n, None


def decoder(image):
    p = PlanMachine("", executable=image)
    kernel = Kernel(image)
    entry = BASE+176+1244*4 if kernel.name == "shared" else BASE+kernel.offset(1244)
    src, dst, cap = 0x3000000, 0x4000000, 0x10000
    p.map(src-cap, cap, const=True)
    p.map(dst-cap, cap)
    valid = invalid = 0
    for i,(payload, size, expected) in enumerate(blocks()):
        assert max(len(payload),size)+16 < cap
        p.m.mem_write(src-len(payload), bytes(payload))
        # Input and destination end on unmapped page boundaries. Failure
        # cases must use the reader's error return, never an emulator fault.
        for dictionary in (False, True):
            ret = BASE+kernel.offset(1437 if dictionary else 1366)+4
            p.m.mem_write(STACK+0x40, words(int(dictionary)))
            p.m.mem_write(STACK+0xc0, words(2+2*(i%2), 2))
            p.m.mem_write(dst-size-16, b"\xa5"*(size+16))
            registers(p,x0=src-len(payload),x6=src,x9=size,x12=dst-size,x30=ret,x19=i%2)
            saved = {j:p.x(j) for j in (7,8,9,11,12,*range(18,30))}
            p.status = None
            p.run(start=entry, until=ret)
            assert p.m.mem_read(dst-size-16,16) == b"\xa5"*16
            if expected is None:
                assert p.status == 2, i
                invalid += 1
            else:
                assert p.pc == ret and p.status is None and p.sp == STACK
                assert p.x(0)==dst-size and p.x(6)==dst
                assert all(p.x(reg)==v for reg,v in saved.items())
                assert p.m.mem_read(dst-size,size)==expected, i
                valid += 1
    return valid, invalid


class Projection(PlanMachine):
    def __init__(self, image, short=False):
        self.output = bytearray()
        self.writes = 0
        self.short = short
        super().__init__("", executable=image)

    def syscall(self, machine, cause, data):
        if self.x(8) != 64:
            return super().syscall(machine, cause, data)
        assert self.x(0)==1 and 0 < self.x(2) <= 65536
        self.writes += 1
        n = self.x(2)-int(self.short)
        self.output.extend(machine.mem_read(self.x(1),n))
        registers(self,x0=n)


def projection(image, grouped, n, limit, columns, short=False):
    p = Projection(image, short)
    resume = BASE+Kernel(image).offset(2188)
    ctx, src = 0x4000000, 0x5000000
    p.map(ctx, 2<<20)
    p.map(src, 4096)
    p.m.mem_write(STACK+0x430, words(ctx))
    p.m.mem_write(STACK+0x78, words(1 if grouped else 0))
    p.m.mem_write(ctx+0x88, words(len(columns)))
    p.m.mem_write(ctx+0x98, words(0 if grouped else 16))
    p.m.mem_write(ctx+0x100, bytes(columns))
    p.m.mem_write(ctx+0x2d0, words(0 if limit is None else limit+1))
    p.m.mem_write(ctx+0x110000, b"\xa5"*128)
    want = bytearray()
    for i in range(n):
        fields = [str(i),str(i+7),str(-(1<<119)+i),str(i+3),str(-(1<<63)),str(2**63-1),"NULL"]
        raw = (",".join(fields[int(not grouped):])+"\n").encode()
        p.m.mem_write(src, raw)
        registers(p,x1=src,x2=len(raw),x20=n-i)
        p.run(start=J+4*896,until=resume)
        if short:
            assert p.status == 2 and p.writes == 1
            return p.writes
        if limit is not None and i==limit:
            assert p.status == 0
            break
        assert p.status is None and p.pc==resume
        want.extend((",".join(fields[c] for c in columns)+"\n").encode())
        assert p.u64(ctx+2040) < 32768
    assert p.output == want and p.u64(ctx+2040)==0, (n,limit,len(p.output),len(want))
    assert p.m.mem_read(ctx+0x110000,128)==b"\xa5"*128
    return p.writes


def selection(image):
    """Drive both paths with biased samples, map holes and signed extremes."""
    p = PlanMachine("", executable=image)
    keys, ctx, table, refs, slots = (i << 24 for i in range(3,8))
    sink = 8 << 20
    p.map(keys-32768,32768,const=True)
    p.map(ctx,4096)
    p.map(table-4096,4096,const=True)
    p.map(refs-16384,16384)
    p.map(slots,4096)
    p.map(slots+sink,4096)
    p.m.mem_write(STACK+0x430,words(ctx))
    # Only keys -1 and 1 map to groups. The entry for key 0 is a hole.
    p.m.mem_write(table-12,pack("<3I",1,0,65))
    rejected = (0, 2, -(1<<63), (1<<63)-1)
    runs = masked = 0
    for n, hits in product((1,63,64,1023,1024,1025,1087,2047,4096),(0,1,15,16,17,32,47,48,49,63,64)):
        # Put a conflicting distribution in the unsampled rows. The
        # selector must change only how the page is processed.
        data = [rejected[i%4] if hits>=32 else (-1,1)[i%2] for i in range(n)]
        if n>=64:
            for i in range(64):
                data[i*(n//64)] = (-1,1)[i%2] if i<hits else rejected[i%4]
        choose = n>=1024 and 16<=hits<=48
        dummy = sink+1 if choose else 0
        expected = [1 if x==-1 else 65 if x==1 else dummy for x in data]
        p.m.mem_write(keys-n*8,words(*(k & U64 for k in data)))
        p.m.mem_write(refs-n*4,b"\xa5"*(n*4))
        p.m.mem_write(slots,bytes(128)+b"\xa5"*64)
        p.m.mem_write(slots+sink,bytes(64)+b"\xa5"*64)
        registers(p,x0=keys-n*8,x1=table-12,x3=-1,x5=701,x6=702,x7=42,x8=703,
                  x10=4,x11=n,x13=refs-n*4,x16=2,x17=3,x30=slots)
        p.run(start=K+4*5290,until=K+4*2038)
        assert p.sp==STACK and p.status is None and p.pc==K+4*2038
        assert [p.x(i) for i in (0,5,6,8,11,13)]==[keys,701,702,703,0,refs]
        assert p.x(7)==42+data.count(-1)+data.count(1)
        assert p.m.mem_read(refs-n*4,n*4)==pack(f"<{n}I",*expected), (n,hits)
        assert [p.u64(slots+i+8) for i in (0,64,sink)]==[expected.count(r) for r in (1,65,sink+1)]
        for guard in (slots+128, slots+sink+64):
            assert p.m.mem_read(guard,64)==b"\xa5"*64
        runs += 1
        masked += choose
    print("Adaptive filter matched",runs,"pages with",masked,"masked and",runs-masked,"ordinary scans.")


def check_buffered(old, new):
    stop = BASE+Kernel(new).offset(4776)
    for n in (1, 2, 7, 8, 9, 15, 16, 17, 32, 100, 65535):
        p = PlanMachine(GROUPED, files=["file"]*n, dimension=DIM, executable=new).run(until=stop)
        assert p.pc == stop and p.u64(p.sp)==n+10
        ctx = p.u64(p.sp+80)
        assert p.text(ctx) == ("^#" if n <= 16 else "+#")
        assert p.u64(ctx+2040) == 0
        assert all(p.u64(p.sp+88+8*i)==a for i,a in enumerate(p.paths+[0]))
    print("Planner selected both schedules, preserving all paths at 11 file counts through 65535.")
    a,b = decoder(old),decoder(new)
    assert a == b
    print("Each image passed",a[0],"Snappy blocks matched and",a[1],"invalid blocks rejected.")
    for image in (old,new):
        assert projection(image,False,1,None,[3,2,1])==1
        projection(image,False,1,None,[1],short=True)
        for limit in (0,1,2,257,521,1542,1543,1544,None):
            projection(image,True,1543,limit,[0,3,5,2,1,6])
        projection(image,True,97,67,[2]*32)
        before = projection(image,True,1543,None,[0,1,2,3,4,5])
        if image == old:
            assert before == 1543
        else:
            assert 1 < before < 10
            print("Writes for 1543 complete rows fell from",1543,"to",before)
    print("Scalar and grouped CSV, zero/early/exact/late LIMIT, 32 fields and short writes passed.")


def main(folder):
    check_buffered(folder/"files", folder/"buffered-policy")
    selection(folder/"sampled")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if sys.argv[1] == "--reader":
        check_buffered(ROOT/".build/join-bounded", Path(sys.argv[2]))
    else:
        main(Path(sys.argv[1]))
