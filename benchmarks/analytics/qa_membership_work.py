"""Reproduce isolated AArch64 instruction counts for the SF1 string filters.

Weights come from the original L_SHIPMODE column. No wall clock is involved.
This measures work per invocation, independent of predicate ordering.
"""

import argparse
import hashlib
import sys
import tempfile
from collections import Counter
from pathlib import Path

import pyarrow.compute as pc
import pyarrow.parquet as pq
from qa_cases import LOCAL_QUERIES
from qa_key_study import ROOT, payload
from qa_text_report import MEMBERSHIP, TYPED_DATA, check, digest, encode

sys.path.insert(0, str(ROOT / "tests/sql"))
from analytics_keys import IMAGE, Reader, uc


def distribution(inputs, data):
    check(digest(encode(data)) == TYPED_DATA["sf1"], "unexpected SF1 input")
    freq = Counter()
    for name in data["tables"]["lineitem"]:
        with inputs["objects/" + name].open("rb") as f:
            check(hashlib.file_digest(f, "sha256").hexdigest() == name, "file changed")
            f.seek(0)
            for batch in pq.ParquetFile(f).iter_batches(
                columns=["l_shipmode"], use_threads=False
            ):
                for row in pc.value_counts(batch.column(0)).to_pylist():
                    freq[row["values"].encode()] += row["counts"]
    check(freq.total() == 6_001_215, "missing rows")
    return freq


def measure(image, freq, terms):
    reader = Reader()
    check(len(image) <= 16384, "unexpected size")
    reader.cpu.mem_write(IMAGE, image.ljust(16384, b"\0"))
    visits = []

    def trace(cpu, address, size, user):
        visits.append(address)

    reader.cpu.hook_add(uc.UC_HOOK_CODE, trace)
    total = 0
    for value, count in sorted(freq.items()):
        visits.clear()
        reader.string_in(value, terms)
        total += len(visits) * count
    return total / freq.total()


def main(folder):
    check(__debug__, "enable comparison assertions")
    with tempfile.TemporaryDirectory() as temp:
        inputs, data = payload(folder, Path(temp), "membership")
        freq = distribution(inputs, data)
        for key, terms in (
            ("q12", ("MAIL", "SHIP")),
            ("alternate", ("AIR", "RAIL", "TRUCK")),
        ):
            clause = "l_shipmode IN (" + ", ".join(map(repr, terms)) + ")"
            check(clause in LOCAL_QUERIES[key], "shipping filter changed")
            for tag in ("base", "keys", "equal"):
                image = inputs[tag + "/qa-exec"].read_bytes()
                check(digest(image) == MEMBERSHIP[tag], "unrecognized program")
                count = measure(image, freq, tuple(s.encode() for s in terms))
                print(key, tag, f"{count:.2f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    main(parser.parse_args().folder)
