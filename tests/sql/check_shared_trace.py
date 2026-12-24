"""Compare actual ARM64 instruction paths from SQL entry through one join worker."""
from argparse import ArgumentParser
from array import array
from hashlib import sha256
import json
from pathlib import Path
from struct import iter_unpack
from tempfile import TemporaryDirectory

from check_join_worker import run
from kernel_offsets import BUFFERED, KERNEL, Kernel, positions
from machine import BASE, READER, ROOT, SQL, uc


def canonical(image):
    # Match addresses in the old source numbering. Map copies to their
    # common helper, ignoring only direct, unconditional B and NOP.
    kernel = Kernel(image)
    keep = positions("shared")
    original = list(kernel.index) if kernel.index else range(kernel.words)
    table = []
    for i,(word,) in enumerate(iter_unpack("<I",image.read_bytes())):
        if word >> 26 == 5 or word == 0xd503201f:
            index = 0
        elif 4*i < KERNEL:
            index = i
        else:
            site = original[i-KERNEL//4]
            index = (KERNEL if site in keep else READER-BASE)//4 + site
        table.append(index)
    return table


def trace(image, folder):
    table, cases = canonical(image), {}
    def record(name, worker, until):
        raw = array("H")
        def observe(machine, pc, size, data):
            raw.append(table[(pc-BASE)//4])
        hook = worker.m.hook_add(uc.UC_HOOK_CODE, observe)
        worker.run(start=SQL,until=until)
        worker.m.hook_del(hook)
        sequence = array("H",filter(None,raw))
        assert name not in cases and 0 < len(sequence) <= len(raw)
        cases[name] = (len(raw), sequence, worker.calls)
    run(image, folder, trace=record)
    assert len(cases)==15
    return cases


def compare(folder):
    report = dict(images={},cases={})
    for layout, filename in (("buffered","joins"),("decoder","decoder"),("shared","shared")):
        image = ROOT/".build"/("zeroduck-"+filename)
        digest = sha256(image.read_bytes()).hexdigest()
        if layout == "buffered":
            assert digest == BUFFERED
        else:
            assert Kernel(image).name == layout
        report["images"][layout] = digest
        cases = trace(image,folder)
        if layout == "buffered":
            control = cases
        assert cases.keys() == control.keys()
        for name, (total, sequence, calls) in cases.items():
            first, expected, syscalls = control[name]
            assert sequence == expected and calls == syscalls, (layout,name)
            assert total <= first, (layout,name,total,first)
            row = report["cases"].setdefault(name, dict(operations=len(sequence),
                path_sha256=sha256(sequence).hexdigest(),syscalls=len(calls)))
            row[layout] = total
        print(layout, sum(t for t,_,_ in cases.values()), "instruction dispatches")
    return report


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path)
    args = parser.parse_args()
    with TemporaryDirectory(dir=ROOT/".build") as tmp:
        report = compare(Path(tmp))
    if args.out:
        args.out.write_text(json.dumps(report,indent=2)+"\n")
    print("All 15 normalized paths and syscall sequences matched across all three layouts.")
