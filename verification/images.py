"""Bind checks to the selection records and inspect the actual ELF headers."""
from hashlib import sha256
import json
import struct
import subprocess
import sys

from specs import TARGET
from toolchain import ROOT

sys.path.insert(0, str(ROOT/"tests"))

IMAGES = {"v47": "engine/table.hex", "direct-index-next": "experiments/direct-index-next.hex",
          "channel-idle": "experiments/channel-idle.hex"}
LEAVES = {"footer": "39ef4c804e504ac867eab08453b8d11c159632ac79f814adbda1f08730f087d0",
          "count_ge": "e8b51687068635527961a28a792a50b2061123b4d3cf76cadd554a0d94077b69"}
HEADER = 120
LEAF_ABI = "zerolang-leaf-arm64-v1"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def digest(raw):
    return "sha256:"+sha256(raw).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, indent=2)+"\n")


def invoke(cmd, cwd, *, ok=True, env=None, output=None, timeout=120):
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, timeout=timeout)
    response = p.stdout or p.stderr
    if output is not None:
        output.write_bytes(response)
    # Fragment directories are temporary. The first 400 bytes of a v2
    # receipt omit the individual solver outcomes and timings. Keep an
    # inconclusive receipt in the local check log before raising.
    if b'"UNKNOWN"' in response and b'"zerolang-proof-receipt-v2"' in response:
        print(response.decode("utf-8", errors="replace").strip(), file=sys.stderr, flush=True)
    require((p.returncode == 0 if ok else p.returncode > 0),
            f"{cmd[1:3]} exited {p.returncode} in {cwd}  {response[:400]!r}")
    obj = json.loads(response)
    require(obj.get("ok") is ok, f"unexpected verdict for {cmd[1:3]} in {cwd}")
    return obj


def stack_probe(zero, folder, name, raw):
    # The CLI requires a project. Leave its ranges empty to make no
    # claims about which bytes are code, inline constants or ABI leaves.
    project = folder/(name+"-headers")
    (project/"tests").mkdir(parents=True)
    (project/"intent.md").write_text("Check the unchanged standalone image header.\n")
    write(project/"tests/public.json", dict(cases=[]))
    write(project/"project.json", dict(schema="zerolang-project-v1", target=TARGET,
                                       abi=LEAF_ABI, ranges=[]))
    (project/"app").write_bytes(raw)
    report = invoke([zero, "verify-elf", "--elf", folder/name, "--project", project,
                     "--layout", "standalone", "--json"], project, ok=False,
                    output=project/"report.json")
    require(report["code"] == "elf-stack" and report["offset"] == 64 and
            report["violatedInvariant"] == "stack permissions" and
            report["elf"]["sha256"] == digest(raw), f"{name} unexpected ELF verdict")
    return dict(ok=False, code=report["code"], offset=report["offset"],
                invariant=report["violatedInvariant"])


def check_header(raw):
    require(raw[:6] == b"\x7fELF\x02\x01", "expected ELF64 little-endian")
    kind, machine, _, entry, phoff = struct.unpack_from("<HHIQQ", raw, 16)
    stride, count = struct.unpack_from("<HH", raw, 54)
    require((kind, machine, entry, phoff, stride, count) == (2, 183, 0x400000+HEADER, 64, 56, 1),
            "ELF layout or entry changed")
    ph = struct.unpack_from("<IIQQQQQQ", raw, phoff)
    require(ph == (1, 5, 0, 0x400000, 0x400000, len(raw), len(raw), 4096),
            "expected a single read/execute PT_LOAD covering this file")


def check_boundaries(directory):
    from packed_image import Image

    # Specific control-flow assumptions just outside the SMT ranges.
    # In particular, the direct slot would wrap at distance 2^20.
    for name in IMAGES:
        path = directory/name
        code = Image(path, (path.stat().st_size-HEADER)//4)
        code.expect({5: "cmp x0, #0xc", 9972: "mov w3, #0x4150",
                     5392: "cmp x9, #0x100, lsl #12", 10561: "cmp x9, #8",
                     9409: "uaddlp v5.4h, v4.8b"})
        code.targets({6: 73, 9973: 18, 21: 73, 25: 73, 27: 73, 30: 73, 33: 9974,
                      79: 73, 84: 89, 88: 73, 1341: 1243, 9343: 9359,
                      5393: 4886, 8991: 5422, 8992: 5704, 5704: 10143,
                      10145: 10561, 10153: 5422, 10154: 5452,
                      10562: 5413, 10572: 5452, 10573: 5422})
        if name == "direct-index-next":
            code.expect({11120: "cmp x10, #0x800, lsl #12", 11156: "cmp x12, #0x800, lsl #12",
                         11174: "ldp x14, x16, [x0], #0x10", 11218: "str w9, [x5]"})
            code.targets({11121: 11135, 11157: 11198, 11186: 12185, 11190: 12192,
                          12190: 11195, 12191: 11187, 12196: 11218})


def prepare(zero, directory):
    require(__debug__, "assertions must be enabled for the existing layout checks")
    records = {}
    for name, source in IMAGES.items():
        packed = invoke([zero, "pack", "--file", ROOT/source, "--out", directory/name,
                         "--executable"], directory)
        raw = (directory/name).read_bytes()
        require(packed["sha256"] == digest(raw), "packer digest mismatch")
        check_header(raw)
        symbols = invoke([zero, "symbols", "--elf", directory/name, "--json"], directory)
        require(symbols["elf_sha256"] == digest(raw) and symbols["target"] == TARGET
                and symbols["symbols"] == [] and symbols["reloc_count"] == 0, "image metadata changed")
        probe = stack_probe(zero, directory, name, raw)
        records[name] = dict(source=source, sha256=digest(raw), bytes=len(raw), verify_elf=probe)
        print(f"{name}  verify-elf REFUSED  {probe['code']}  no PT_GNU_STACK", flush=True)
    subprocess.run([sys.executable, ROOT/"tests/check_selected.py", directory],
                   cwd=ROOT, check=True, timeout=60)
    check_boundaries(directory)
    write(directory/"images.json", records)
    return records


def source(o):
    return ROOT/("kernels/"+o.name+".hex" if o.start is None else IMAGES[o.image])


def code_for(o, directory):
    if o.start is None:
        code = bytes.fromhex(source(o).read_text())
        require(sha256(code).hexdigest() == LEAVES[o.name], f"{o.name} changed")
        return code
    section = slice(HEADER+o.start*4, HEADER+o.end*4)
    code = (directory/o.image).read_bytes()[section]
    require(len(code) == (o.end-o.start)*4 and code, "truncated code")
    if o.image == "v47":
        for name in IMAGES:
            require(code == (directory/name).read_bytes()[section], f"{name} differs at {o.name}")
    return code
