"""Trace SQL, both real Parquet scans and one child through local join reduction."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import pyarrow as pa
import pyarrow.parquet as pq

from machine import BASE, PlanMachine, REGISTER, ROOT, SQL, uc
from kernel_offsets import Kernel

U64 = (1 << 64)-1
HIGH = (1 << 63)-1
LOW = -(1 << 63)


class Worker(PlanMachine):
    def __init__(self, image, sql, fact, dim, kernel=None):
        kernel = kernel or Kernel(image)
        self.mappings, self.seen = [], Counter()
        super().__init__(sql, path=fact, dimension=dim, executable=image)
        self.m.hook_add(uc.UC_HOOK_MEM_READ_UNMAPPED | uc.UC_HOOK_MEM_WRITE_UNMAPPED, self.lazy)
        paths = (1992, 5377, 5385, 5396, 5420) if kernel.sparse else ()
        for index in (1975, 2004, 4762, 4792, 4804, 4855, 4860, 4923, 5033, 5043, 5044,
                      5053, 5064, 5070, 5084, 5100, 5112, 5153, 5185,
                      5254, 5256, 5270, 5278, 5305, 5324, 5343, 5356, *paths):
            pc = BASE+kernel.offset(index)
            self.m.hook_add(uc.UC_HOOK_CODE, self.hit, index, begin=pc, end=pc)

    def hit(self, m, pc, size, data):
        self.seen[data] += 1
        if data == 1992 and self.seen[4792]:
            self.seen["fact_hash"] += 1

    def lazy(self, m, kind, addr, size, value, data):
        page = addr & ~4095
        assert any(lo <= page < hi for lo, hi in self.mappings), hex(addr)
        self.map(page, 4096)
        return True

    def syscall(self, m, cause, data):
        nr = self.x(8)
        if nr == 222 and self.x(3) & 0x20 and self.x(1) >= 1 << 20:
            # Map the small SQL context eagerly. All subsequent large
            # anonymous workspaces fault in on first touch.
            if not self.mappings and self.x(1) == 2 << 20:
                return super().syscall(m, cause, data)
            start = self.start
            self.start += (self.x(1)+8191) & ~4095
            self.mappings.append((start, self.start-4096))
            m.reg_write(REGISTER[0], start)
        elif nr == 220:
            assert self.x(0) == 17 and self.x(1) == 0
            m.reg_write(REGISTER[0], 0)  # Take the child path, no simulated parent.
        else:
            return super().syscall(m, cause, data)
        self.calls.append(nr)


def run(image, folder, trace=None):
    fact, dim = folder/"fact", folder/"dim"
    keys = [-3, -2, -1, 0, 1, 2, 3, 4, LOW, HIGH]*4
    keys[17] = None
    values = [None, 4, LOW, -5, HIGH, 0, -100, 2]*5
    pq.write_table(pa.table({"k": keys, "v": values}), fact, row_group_size=10)
    kernel = Kernel(image)
    reduced = kernel.words > 5136
    attributes = kernel.words > 5192
    bounded = kernel.words > 5340
    wide_reader = kernel.sparse
    extra = [
        ("wide-uniform", [LOW,HIGH,LOW,HIGH], "", lambda k: True),
        ("wide-uneven", [LOW,HIGH,LOW], "", lambda k: True),
        ("wide-after-filter", [LOW,LOW,HIGH,HIGH,1], " WHERE d.dk<>1", lambda k: k!=1),
        ("group-wide", [LOW,HIGH,0], " GROUP BY d.attr", lambda k: True),
        ("group-wide-duplicate", [LOW,HIGH,LOW,HIGH], " GROUP BY d.attr", lambda k: True),
    ] if wide_reader else []
    for name, build, suffix, accept in [
        *extra,
        ("uniform", [0,-1,1,1,0,-1,None], "", lambda k: True),
        ("cutoff", [-1,0,1], " WHERE t.k<0", lambda k: k<0),
        ("compound", [0,-1,1,2], " WHERE t.k BETWEEN 0 AND 1", lambda k: 0 <= k <= 1),
        ("filtered", [-1,0,1,88], " WHERE d.dk<4", lambda k: k<4),
        ("gap", [1,-1], "", lambda k: True),
        ("weights", [-1,0,1,-1], "", lambda k: True),
        ("endpoints", [LOW,HIGH], "", lambda k: True),
        ("grouped", [-1,0,1], " GROUP BY d.attr", lambda k: True),
        ("group-cutoff", [-1,0,1], " WHERE t.k<0 GROUP BY d.attr", lambda k: k<0),
        ("group-gaps", [-1,0,2], " GROUP BY d.attr", lambda k: True),
        ("group-duplicates", [-1,0,1,-1,0,1], " GROUP BY d.attr", lambda k: True),
        ("push", [-1,-1,1,4], " WHERE d.dk<4", lambda k: k<4),
        ("keep", [-1,-1,1,4], " WHERE d.dk<4 AND t.k=1", lambda k: k==1),
        ("between", [-1,-1,1,4], " WHERE d.dk BETWEEN -2 AND 2", lambda k: -2<=k<=2),
        ("both", [-1,-1,1,4], " WHERE d.dk<4 AND t.k IS NOT NULL AND t.k<>1", lambda k: k<4 and k!=1),
    ]:
        pq.write_table(pa.table({"dk": build, "attr": list(range(len(build)))}), dim, row_group_size=2)
        sql = "SELECT count(*),sum(t.v) FROM t JOIN d ON t.k=d.dk"+suffix
        p = Worker(image, sql, fact, dim, kernel)
        grouped = name.startswith("group")
        until = BASE+kernel.offset(4923 if grouped else 4849)
        if trace is None:
            p.run(start=SQL, until=until)
        else:
            trace(name, p, until)
        assert p.pc == until and p.status is None, (name, hex(p.pc), p.status, p.seen)
        assert p.calls.count(220) == 1 and p.seen[4792] == p.seen[4762] == 1
        assert p.opened[:3] == [p.paths[0], p.dimension, p.dimension], p.opened
        assert p.opened[3:] and set(p.opened[3:]) == {p.paths[0]}, p.opened
        dense = name in ("uniform", "cutoff", "compound", "filtered")
        sparse = bounded and name in ("gap","group-gaps")
        wide = wide_reader and name in ("endpoints", "wide-uniform", "wide-after-filter", "group-wide")
        if wide_reader:
            # k4855 also sees inserts. k4860 specifically probes for a
            # worker's private slot, including true fallback joins.
            assert bool(p.seen[4860]) == (not (dense or sparse or wide or name in ("grouped","group-cutoff"))), (name,p.seen)
            direct = dense or sparse or name in ("grouped","group-cutoff")
            assert bool(p.seen["fact_hash"]) == (not direct), (name,p.seen)
            assert p.seen[5377] == int(wide), (name,p.seen)
            assert p.seen[5385] == (2 if name in ("wide-uniform","wide-after-filter") else 0)
            assert bool(p.seen[5396]) == bool(p.seen[5420]) == wide, (name,p.seen)
        mapped = (attributes and name in ("grouped", "group-cutoff")) or (sparse and grouped)
        assert p.seen[5044] == int(dense or (mapped and not sparse)), (name, p.seen)
        scalar = dense or ((sparse or wide) and not grouped)
        assert p.seen[5053] == int(scalar), (name, p.seen)
        assert p.seen[5343] == int(sparse) and p.seen[5356] == (len(build) if sparse and not grouped else 0)
        assert bool(p.seen[4855]) and bool(p.seen[5070]) == (dense or mapped or sparse), (name, p.seen)
        if reduced:
            assert bool(p.seen[5153]) == scalar and p.seen[5185] == int(name=="push"), (name, p.seen)
        if grouped:
            assert p.seen[5254] == p.seen[5256] == p.seen[5270] == (len(build) if mapped or wide else 0), (name, p.seen)
            assert bool(p.seen[5278]) == mapped, (name, p.seen)
            assert bool(p.seen[5305]) == (mapped and name=="group-cutoff"), (name, p.seen)
            assert bool(p.seen[5324]) == (mapped and name!="group-cutoff"), (name, p.seen)
            continue
        rows = [v for k,v in zip(keys, values) for dk in build if k is not None and k==dk and accept(k)]
        valid = [v for v in rows if v is not None]
        expected = [len(rows), sum(valid)&U64, len(valid), (sum(valid)>>64)&U64, min(valid)&U64, max(valid)&U64]
        assert [p.x(i) for i in range(7,13)] == expected, (name, expected, [p.x(i) for i in range(7,13)], p.seen)
        if name == "cutoff":
            assert p.seen[5084] and not p.seen[5100]
        if name == "uniform":
            assert p.seen[5100] and not p.seen[5084]
        if name == "compound":
            assert not p.seen[5112]
    print(f"{15+len(extra)} SQL-to-worker traces verified eligibility, both scans, probes, filter placement and scalar results.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--reader", type=Path, default=ROOT/".build/zeroduck-shared")
    with TemporaryDirectory(dir=ROOT/".build") as tmp:
        run(parser.parse_args().reader, Path(tmp))
