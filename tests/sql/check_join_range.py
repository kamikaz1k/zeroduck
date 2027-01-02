"""Exercise the actual ARM64 range test and its transfer to the measure pass."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from struct import pack

from machine import BASE, PlanMachine, REGISTER, ROOT, STACK, words
from kernel_offsets import Kernel
from sparse_layout import CLASH, bucket

CTX, DIM, HASH, KEYS, REFS = 0x2000000, 0x3000000, 0x5000000, 0x7000000, 0x7001000
LIST = 17 << 20
MAP = DIM+(8 << 20)
LO, HI, MASK = -(1 << 63), (1 << 63)-1, (1 << 64)-1


def test(image):
    machine = PlanMachine("", executable=image)
    m = machine.m
    kernel = Kernel(image)
    bounded = kernel.words > 5340
    machine.map(MAP, 131072*4)
    machine.map(DIM, 4<<20)
    touched = set()
    for address in (CTX, DIM+LIST, DIM+(20<<20), HASH, HASH+LIST, KEYS, REFS):
        machine.map(address, 4096)
    def execute(start, end, **registers):
        for register, value in registers.items():
            m.reg_write(REGISTER[int(register[1:])], value & MASK)
        # k123 used to be an unconditional jump to the scalar probe.
        # The adaptive and external probes consume the scan's cached plan in x17.
        # Include the load and dispatch so the previous key cannot
        # leave a plausible but incorrect x17 for this test.
        if start == 123 and kernel.cached_join_plan:
            start = 1988
        elif start == 123 and kernel.name == "shared":
            start = 5064
        stop = BASE+kernel.offset(end)
        m.emu_start(BASE+kernel.offset(start), stop, count=10000)
        assert machine.pc == stop, (start, end, hex(machine.pc))

    def build(slots, grouped=False):
        m.mem_write(CTX, bytes(4096))
        m.mem_write(CTX+72, words(int(grouped)))
        m.mem_write(CTX+288, b"\xa5"*24)
        if slots and max(k for k,_ in slots)-min(k for k,_ in slots) >= 16:
            m.mem_write(MAP, bytes(131072*4))
        else:
            m.mem_write(MAP, bytes(64))
        m.mem_write(STACK+0x4a0, words(CTX))
        m.mem_write(STACK+0x380, words(len(slots)))
        for slot in touched:
            m.mem_write(DIM+16*slot, bytes(16))
        touched.clear()
        pointers = []
        for key, weight in slots:
            slot = bucket(key)
            while slot in touched:
                slot = (slot+1) % (1 << 18)
            touched.add(slot)
            pointers.append(DIM+16*slot)
            m.mem_write(pointers[-1], words(key & MASK, weight))
        m.mem_write(DIM+LIST, words(*pointers))
        execute(4792, 1324, x22=DIM)
        eligible = not grouped and slots and len({w for _, w in slots}) == 1
        wide = False
        if eligible:
            keys = [k for k,_ in slots]
            span = max(keys)-min(keys)+1
            wide = kernel.sparse and span > 131072
            eligible = (wide or span <= 131072) if bounded else span == len(keys)
        if not eligible:
            assert machine.u64(CTX+288) == 0, slots
            if kernel.sparse:
                assert m.mem_read(CTX+288, 32) == bytes(32)
                assert [machine.u64(p+8) for p in pointers] == [w for _,w in slots]
            return
        if wide:
            assert m.mem_read(CTX+288,32) == words(0, DIM, slots[0][1], DIM)
            assert all(m.mem_read(p,16) == words(key & MASK,1)
                       for p,(key,_) in zip(pointers,slots,strict=True))
        else:
            assert m.mem_read(CTX+288, 24) == words(span, min(keys) & MASK, slots[0][1])
            assert machine.u64(CTX+312) == (MAP if len(keys)!=span else 0)
        if not wide and span != len(keys):
            want = [int(x in keys) for x in range(min(keys), max(keys)+1)]
            assert m.mem_read(MAP,4*span) == pack(f"<{span}I", *want)
        m.mem_write(HASH, bytes(64))
        m.mem_write(STACK+0x408, words(DIM))
        m.mem_write(STACK+0x430, words(CTX))
        m.mem_write(STACK+0x380, words(0))
        if kernel.cached_join_plan:
            execute(4423, 4424)
            assert machine.u64(STACK+0x3d8) == CTX
        execute(1974, 4802, x10=HASH)
        assert machine.u64(STACK+0x380) == 1 and machine.u64(HASH+LIST) == HASH
        assert m.mem_read(HASH+8, 56) == words(0, 0, 0, 0, HI, LO & MASK, slots[0][1])
        # Mapping a later file re-enters this code for the same worker.
        # The preceding file may be the only source of either extreme.
        occupied = words(3, 2, 4, 0, (-99) & MASK, 103, slots[0][1])
        m.mem_write(HASH+8, occupied)
        execute(1974, 4802, x10=HASH)
        assert m.mem_read(HASH+8, 56) == occupied, "lost state on the next file"
        m.mem_write(HASH+8, words(0, 0, 0, 0, HI, LO & MASK, slots[0][1]))

    checks = Counter()
    for n in range(6):
        for keys in combinations(range(-3, 4), n):
            for weights in product((1, 3), repeat=n):
                build(list(zip(reversed(keys), weights)))
                checks["builds"] += 1
    special = [[LO], [HI], [LO, HI], [-1, 0, 1], [LO, LO+2, LO+1], [HI, HI-1], [-2, -1, 1]]
    special += [[first,first+span-1] for span in (131071,131072,131073)
                for first in (LO,-65536,HI+1-span)]
    if kernel.sparse:
        special.append(CLASH[:5])
        build([(LO, 2), (HI, 1)])
        checks["builds"] += 1
    for keys in special:
        build([(key, 2) for key in keys], grouped=True)
        build([(key, 2) for key in keys])
        checks["builds"] += 2
        if not (machine.u64(CTX+288) or machine.u64(CTX+312)):
            continue
        values = [LO, LO+1, LO+2, LO+3, -2, -1, 0, 1, 2, HI-2, HI-1, HI,
                  *keys, *CLASH[5:], *reversed(keys)]
        m.mem_write(KEYS, words(*(v & MASK for v in values)))
        rows = 0
        for cutoff, mask in product([LO, -1, 0, HI], range(16)):
            # Low three bits mean >, =, <. Null acceptance is irrelevant
            # on all-present pages. Logical row references must be 0 or 1.
            valid = [int(v in keys and mask & (1 if v>cutoff else 2 if v==cutoff else 4) != 0)
                     for v in values]
            size = 4*len(values)
            m.mem_write(REFS, b"\xa5"*(size+4))
            execute(1975, 2038, x0=KEYS, x7=103, x9=2, x10=mask, x11=len(values),
                    x13=REFS, x16=cutoff, x30=HASH)
            assert machine.x(0) == KEYS+len(values)*8 and machine.x(13) == REFS+len(values)*4
            assert m.mem_read(REFS, size+4) == pack(f"<{len(values)}I", *valid)+b"\xa5"*4
            rows += sum(valid)
            assert machine.u64(HASH+8) == rows and machine.x(7) == 103+sum(valid)
            checks["pages"] += 1
        # The fallback predicate loop has already approved a single key.
        for value in values:
            execute(123, 2038, x1=bucket(value), x4=1, x7=103, x9=3, x11=1, x13=REFS,
                    x14=1, x15=value, x17=MASK, x30=HASH)
            rows += value in keys
            assert m.mem_read(REFS, 4) == pack("<I", int(value in keys))
            assert machine.u64(HASH+8) == rows and machine.x(7) == 103+(value in keys)
            checks["generic"] += 1
    print(f"Range path matched the scalar model on {checks['builds']} builds, "
          f"{checks['pages']} pages and {checks['generic']} general probes.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--reader", type=Path, default=ROOT/".build/zeroduck-shared")
    test(parser.parse_args().reader)
