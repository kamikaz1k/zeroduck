"""Re-check the actual packed remote reader and planner, not the prior ELF."""

import argparse
from dataclasses import replace
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory

import index_protocol
import stream_proofs
from cases import Case
from images import digest, write
from index_creation import fragment, images, run
from specs import add, buf, eq, le, load, lt, param, result
from toolchain import ZERO_VERSION, proof_env, zero

START = 14208
PLAN = 15008
MAX = (1 << 63) - 1
PROGRAMS = {
    "stream": (
        ["../sql/remote/source.sh", "reader"],
        "b528573ebb6e88a9b026177041e3121b31052f317a50acc50d368ec6dd59aef3",
    ),
    "planner": (
        ["../sql/remote/source.sh", "plan"],
        "4d4f8ad70c2342aff802c0229e47a40ee1eba74bebfd601504ba13208929e3e1",
    ),
}


def checks():
    # The stream variant increments an acknowledgement counter instead
    # of decrementing a known count. The original consume-one no longer
    # describes those instructions. The remaining reducer code is shared.
    ack = load("control", 56, 64)
    sample = (0, 1, 65535, 65536, 1953125, 7812500, MAX - 1)
    yield fragment(
        "stream",
        "release-next",
        START + 800,
        START + 802,
        [(buf("control", 64), "x28")],
        dict(serial="x9"),
        [lt(ack, MAX)],
        [eq(result("serial"), add(ack, 1)), lt(ack, result("serial")), le(result("serial"), MAX)],
        [Case(dict(control=bytes(56) + pack("<Q", x)), dict(serial=x + 1)) for x in sample],
    )
    yield fragment(
        "stream",
        "release-store",
        START + 803,
        START + 804,
        [(buf("control", 64, "readwrite"), "x28"), ("value", "x9")],
        dict(serial="x9"),
        [eq(param("value"), add(ack, 1)), lt(ack, MAX)],
        [
            eq(load("control", 56, 64, "post"), param("value")),
            eq(result("serial"), add(ack, 1)),
            *[eq(load("control", j, 64, "post"), load("control", j, 64)) for j in range(0, 56, 8)],
        ],
        [
            Case(
                dict(control=bytes(range(56)) + pack("<Q", x), value=x + 1),
                dict(serial=x + 1),
                post=dict(control=bytes(range(56)) + pack("<Q", x + 1)),
            )
            for x in sample
        ],
    )
    file = param("ordinal")
    yield fragment(
        "planner",
        "next-file",
        PLAN + 413,
        PLAN + 414,
        [("ordinal", "x10")],
        dict(minimum="x16"),
        [lt(file, MAX)],
        [eq(result("minimum"), add(file, 1)), lt(file, result("minimum"))],
        [Case(dict(ordinal=x), dict(minimum=x + 1)) for x in (*sample, 4096, 16384, 1 << 32)],
    )
    for o, examples in index_protocol.checks():
        diff = PLAN - index_protocol.BASE
        yield (
            replace(o, start=o.start + diff, end=o.end + diff, exits=tuple(x + diff for x in o.exits)),
            examples,
        )
    for o, examples in stream_proofs.checks():
        if o.name != "consume-one":
            yield o, examples


def verify(tmp):
    z, env = zero(), proof_env(True)
    binaries = images(z, tmp, PROGRAMS)
    local = []
    for spec, examples in checks():
        local.append(run(z, env, tmp, binaries, spec, examples))
        if spec.name == "next-file":
            # Reusing the previous ordinal could double count a page at a boundary.
            bad = replace(spec, spec={**spec.spec, "ensures": [eq(result("minimum"), param("ordinal"))]})
            control = run(z, env, tmp, binaries, bad, [], negative=True)
    return dict(
        zero=ZERO_VERSION,
        images={k: digest(b) for k, (_, b) in binaries.items()},
        local=local,
        negative_control=control,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", type=Path)
    a = p.parse_args()
    with TemporaryDirectory() as folder:
        report = verify(Path(folder))
    if a.save:
        write(a.save, report)
    print(
        len(report["local"]), "proved fragments,", sum(v["cases"] for v in report["local"]), "spec examples"
    )
