"""Move one equivalent equality-key restriction, leaving the rest of each query fixed."""
from itertools import permutations
from pathlib import Path

CASES = Path(__file__).with_name("cases.tsv")
KEYS = {"taxi": "f.PULocationID", "lineitem": "t.quantity", "hits": "f.RegionID"}
SIDES = ("dim", "fact", "both")


def variants():
    # Six projected cases. Each possible variant order occurs once, and the
    # guest also reverses the whole list for the second measurement.
    orders = iter(permutations(SIDES))
    for row in CASES.read_text().splitlines():
        name, facts, build, stmt = row.split("\t")
        if facts not in KEYS:
            continue
        prefix, clause = stmt.removesuffix(";").split(" WHERE ")
        predicate, sep, tail = clause.partition(" GROUP BY ")
        fact, dim = KEYS[facts], "d.dk"
        lhs, op, bound = predicate.split()
        assert lhs in (fact, dim) and op == "<" and bound.isdecimal()
        assert " ON "+fact+"="+dim in prefix or " ON "+dim+"="+fact in prefix
        filters = {"fact": fact+" < "+bound, "dim": dim+" < "+bound}
        filters["both"] = filters["fact"]+" AND "+filters["dim"]
        for side in next(orders):
            sql = prefix+" WHERE "+filters[side]+sep+tail+";"
            yield name+"."+side, facts, build, sql
    assert next(orders, None) is None


def manifest():
    return "".join("\t".join(row)+"\n" for row in variants())


if __name__ == "__main__":
    print(manifest(), end="")
