"""Reproduce ZeroLang's whole-reader blockers and check the local controls."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import subprocess
from tempfile import mkdtemp

from images import digest, require, write
from reader.frontier import admission, check_elf
from reader.layout import EXPERIMENT, RELEASE, SEPARATED, audit, pack
from reader.reductions import controls, test_counts
from sql import elf_probe
from toolchain import ROOT, ZERO_VERSION, proof_env, zero


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Copy the checked JSON report here")
    parser.add_argument("--receipts", type=Path, help="Save the seven proof receipts and one refutation")
    parser.add_argument("--with-emulation", action="store_true",
                        help="Also run the actual instructions in Unicorn")
    parser.add_argument("--require-whole", action="store_true",
                        help="Exit 2 when the end-to-end proof is unavailable")
    opts = parser.parse_args()
    z = zero()
    env = proof_env(True)
    subprocess.run(["bash","tests/sql/layout.sh"], cwd=ROOT, check=True)
    work = Path(mkdtemp(prefix="proof-reader-", dir=ROOT/".build"))
    print(work, flush=True)
    release = (ROOT/".build/zeroduck-sql").read_bytes()
    original = elf_probe(z,work,release)
    separated = pack(z,EXPERIMENT,work/"separated")
    ins,landings,counts = audit(release,separated)
    layout = check_elf(z,work/"separated-elf",separated,landings,ins)
    probes = admission(z,work/"admission",ins)
    small = controls(z,env,work/"controls",opts.with_emulation)
    counts_test = test_counts(z,env,work/"reduction",release,opts.with_emulation)
    # Each negative control checks an explicit failure. A new tool result
    # requires review and a real end-to-end specification before changing this.
    scripts = [*sorted((ROOT/"verification/reader").glob("*.py")),
               *(ROOT/"verification"/(name+".py") for name in
                 ("whole","cases","emulate","images","proofs","receipts","specs","sql","toolchain"))]
    receipts = [json.loads(p.read_bytes()) for p in sorted(work.glob("*/*/receipt.json"))]
    require(Counter(r["verdict"] for r in receipts) ==
            {"PROVED":7,"REFUTED":1,"VERIFY_FAILED":3}, "check the control outcomes")
    solved = "".join(json.dumps(r,separators=(",",":"))+"\n" for r in receipts
                     if r["verdict"] in ("PROVED","REFUTED"))
    (work/"receipts.jsonl").write_text(solved)
    report = dict(zerolang=ZERO_VERSION, tool_sha256=digest(z.read_bytes()),
                  harness={str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in scripts},
                  whole_reader_proved=False,
                  release=dict(sha256=RELEASE,elf=original),
                  separated=dict(sha256=SEPARATED,audit=counts,elf=layout),
                  admission=probes, controls=small, diagnostic_counts=counts_test)
    write(work/"results.json",report)
    if opts.out:
        write(opts.out,report)
    if opts.receipts:
        opts.receipts.write_text(solved)
    print("Local checks passed. Whole reader BLOCKED at ELF decoding, policy and call modeling.")
    return 2 if opts.require_whole else 0


if __name__ == "__main__":
    raise SystemExit(main())
