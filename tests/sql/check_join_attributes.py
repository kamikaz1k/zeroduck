"""Compare the AArch64 attribute map, private slots and page output with a Python model."""
from argparse import ArgumentParser
from itertools import product
from pathlib import Path
from struct import pack

from check_join_range import CTX, DIM, HASH, HI, KEYS, LIST, LO, MASK, REFS
from kernel_offsets import Kernel
from sparse_layout import LABEL_CLASH, bucket
from machine import BASE, PlanMachine, REGISTER, ROOT, STACK, words

ATTRIBUTES = DIM + (20 << 20)
LOOKUP = DIM + (8 << 20)
INTERN = DIM + (4 << 20)


def test(image):
    machine = PlanMachine("", executable=image)
    m = machine.m
    kernel = Kernel(image)
    bounded = kernel.words > 5340
    for addr in (CTX, DIM, DIM+LIST, ATTRIBUTES, HASH, KEYS, REFS):
        machine.map(addr, 4096)
    machine.map(LOOKUP, 131072*4)
    machine.map(INTERN, 4 << 20)
    dirty = set()

    def execute(start, end, **registers):
        for name, value in registers.items():
            m.reg_write(REGISTER[int(name[1:])], value & MASK)
        stop = BASE+kernel.offset(end)
        m.emu_start(BASE+kernel.offset(start), stop, count=10000)
        assert machine.pc == stop, (start, end, hex(machine.pc))

    def build(first, labels, step):
        # Reverse the dimension key order and permute its hash positions.
        # Group numbers follow first appearance in the input.
        n = len(labels)
        span = (n-1)*step+1
        groups = list(dict.fromkeys(labels))
        g = len(groups)
        for page in dirty:
            m.mem_write(page, bytes(4096))
        dirty.clear()
        m.mem_write(CTX, bytes(4096))
        m.mem_write(CTX+72, words(1))
        m.mem_write(CTX+288, b"\xa5"*40)
        m.mem_write(STACK+0x4a0, words(CTX))
        m.mem_write(STACK+0x380, words(n))
        m.mem_write(ATTRIBUTES, words(n,0))
        # For a sparse range only actual keys are written. A fresh
        # anonymous mapping supplies zero for the holes.
        m.mem_write(LOOKUP, (bytes(4*span) if step>1 else b"\xa5"*(4*span))+b"\xa5"*4)
        for i, label in enumerate(labels):
            offset = (255-3*i)*16
            m.mem_write(DIM+offset, words((first+(n-1-i)*step) & MASK, 1))
            m.mem_write(DIM+LIST+i*8, words(DIM+offset))
            m.mem_write(ATTRIBUTES+16*(i+1), words((int(label is not None)<<32)+offset+1, (label or 0)&MASK))
            if label is not None:
                x = (label ^ (label<<2)) & MASK
                slot = (x ^ (x>>8)) & 262143
                if kernel.sparse:
                    slot = bucket(label, label=True)
                for j in range(n):
                    dirty.add(INTERN+16*((slot+j) & 262143) & ~4095)
        m.mem_write(ATTRIBUTES+16*(n+1), b"\xa5"*16)
        execute(4792,1324,x22=DIM)
        assert m.mem_read(CTX+288,40) == words(span, first&MASK, 0, LOOKUP, g)
        assert machine.u64(ATTRIBUTES) == g
        assert m.mem_read(ATTRIBUTES+16*(n+1),16) == b"\xa5"*16
        for i, label in enumerate(groups):
            record = words((int(label is not None)<<32)+i*16+1, (label or 0)&MASK)
            assert m.mem_read(ATTRIBUTES+16*(i+1),16) == record
        refs = [0]*span
        refs[::step] = [64*groups.index(label)+1 for label in reversed(labels)]
        assert m.mem_read(LOOKUP,4*span+4) == pack(f"<{span}I", *refs)+b"\xa5"*4
        m.mem_write(HASH, bytes(g*64)+b"\xa5"*64)
        m.mem_write(STACK+0x408, words(DIM))
        m.mem_write(STACK+0x430, words(CTX))
        m.mem_write(STACK+0x380, words(0))
        execute(1974, 4802, x10=HASH)
        assert machine.u64(STACK+0x380) == g
        assert m.mem_read(HASH,64*g) == words(0,0,0,0,0,HI,LO&MASK,0)*g
        assert m.mem_read(HASH+64*g,64) == b"\xa5"*64
        values = [LO, -3, -2, -1, 0, 1, 2, 3, HI, *range(first, first+span)]
        m.mem_write(KEYS, words(*(v&MASK for v in values)))
        counts = [0]*g
        for mask in range(16):
            valid = [refs[v-first] if first<=v<first+span and mask & (1 if v>0 else 2 if v==0 else 4)
                     else 0 for v in values]
            m.mem_write(REFS, b"\xa5"*(4*len(values)+4))
            execute(1975, 2038, x0=KEYS, x7=42, x9=2, x10=mask, x11=len(values),
                    x13=REFS, x16=0, x30=HASH)
            assert machine.x(7) == 42+sum(bool(r) for r in valid)
            assert m.mem_read(REFS,4*len(valid)+4) == pack(f"<{len(valid)}I",*valid)+b"\xa5"*4
            for ref in filter(bool, valid):
                counts[(ref-1)//64] += 1
            assert [machine.u64(HASH+64*i+8) for i in range(g)] == counts
        # Claiming another file must preserve all slots, including extrema.
        for i in range(g):
            m.mem_write(HASH+64*i+40, words((-99-i)&MASK, 100+i))
        before = m.mem_read(HASH,64*(g+1))
        execute(1974, 4802, x10=HASH)
        assert before == m.mem_read(HASH,64*(g+1))

    cases = [labels for n in range(1,5) for labels in product((None,0,-2),repeat=n)]
    # Four values start at the very last slot and force wraparound.
    clash = LABEL_CLASH[:4] if kernel.sparse else [208899+i*(1<<26) for i in range(4)]
    cases.append([*clash, 0, None, LO, *reversed(clash), HI, 0, None])
    builds = 0
    for labels in cases:
        for step in ((1,3) if bounded and len(labels)>1 else (1,)):
            for first in (LO, -2, HI-step*(len(labels)-1)):
                build(first, labels, step)
                builds += 1
    print(f"Attribute mapping, group state and {16*builds} pages checked across {builds} builds.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--reader", type=Path, default=ROOT/".build/zeroduck-shared")
    test(parser.parse_args().reader)
