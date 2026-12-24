"""Check schema binding and the hand-off from native SQL to the join kernel."""
from argparse import ArgumentParser
from pathlib import Path
from kernel_offsets import Kernel
from machine import BASE, PlanMachine, ROOT, STACK

IMAGE = ROOT / ".build/zeroduck-shared"
DIM = ROOT / "examples/customer_segments.parquet"
GROUPED = ("SELECT d.segment_id, count(*), sum(f.amount) FROM t f JOIN d USING(customer_id) "
           "WHERE f.customer_id>=1000 AND d.customer_id BETWEEN 1 AND 1200 GROUP BY 1 ORDER BY 1")
SCALAR = "SELECT count(*) FROM t f JOIN t b ON f.customer_id=b.customer_id"
KEY = "customer_id"


def run(sql, files=None, dim=DIM):
    stop = BASE + Kernel(IMAGE).offset(4776)
    plan = PlanMachine(sql, dimension=dim, executable=IMAGE, files=files).run(until=stop)
    assert plan.status is not None or plan.pc == stop
    return plan


def inspect(p, grouped):
    assert p.status is None
    base = p.sp
    assert base % 16 == 0 and base == STACK - 16*((len(p.paths)+13)//2)
    assert p.u64(base) == len(p.paths)+10
    dim = p.dimension if grouped else p.paths[0]
    assert p.opened == [p.paths[0], dim] and p.calls[-2:] == [215, 215]
    # Before applying any filter, both schema mappings have gone away.
    assert p.u64(base+16) == dim
    vector = [p.u64(base+8*i) for i in range(1, 11)]
    fields = [p.text(v) if v else None for v in vector]
    assert fields[0] == ("segment_id" if grouped else None)
    mode = "^#" if len(p.paths) <= 16 else "+#"
    assert fields[2:] == ([KEY, "ge", "1&le1200", KEY, "ge", "1000", "amount", mode] if grouped else
                          [KEY, "nn", "0", KEY, "nn", "0", KEY, mode])
    assert p.u64(vector[-1]+2040) == 0  # No pending output before the first row.
    assert p.m.mem_read(vector[-1]+256, 3) == (b"\0\1\2" if grouped else b"\1\0\0")
    assert p.u64(vector[-1]+0x98) == (0 if grouped else 16)
    assert p.u64(vector[-1]+0x2f8) == p.u64(vector[-1]+0x5f8) == 0
    assert p.m.mem_read(base-1104, 1104) == bytes(1104)
    assert [p.u64(base+88+i*8) for i in range(len(p.paths)+1)] == [*p.paths, 0]


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    inspect(run(SCALAR, dim=None), False)
    inspect(run(SCALAR), False)
    inspect(run(GROUPED, ["a b", "b", "a b"]), True)
    inspect(run(GROUPED.replace("USING(customer_id)", "ON d.customer_id=f.customer_id")), True)
    for count in (16, 17, 65535):
        inspect(run(GROUPED, ["x"]*count), True)
    inspect(run(GROUPED.ljust(131071)), True)
    bad = [(GROUPED, ["x"]*65536, DIM), (GROUPED.ljust(131072), None, DIM),
           (GROUPED, None, None), (SCALAR, ["a", "b"], DIM),
           (GROUPED.replace("segment_id", "amount"), None, DIM),
           (GROUPED.replace("USING(customer_id)", "ON customer_id=f.customer_id"), None, DIM),
           (GROUPED.replace("WHERE", "WHERE f."), None, DIM)]
    for sql, files, dim in bad:
        assert run(sql, files, dim).status == 2, sql[:100]
    # The join reuses the single-table lexer. A bound d and unused new
    # keywords in literals must not change ordinary single-table planning.
    p = PlanMachine("SELECT count(*) FROM t WHERE region='join'", dimension=DIM, executable=IMAGE).run()
    assert p.opened == [p.paths[0]] and p.args()[:3] == ["region", "eq", ":join"]
    print("Join plan fields, dual schemas, order, 65,535 shards, statement size, stack clearing and rejections passed.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--reader", type=Path, default=IMAGE)
    IMAGE = parser.parse_args().reader
    main()
