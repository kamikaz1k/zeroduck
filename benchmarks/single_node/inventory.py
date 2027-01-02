"""Describe the actual ELF files and verify every Parquet input in the guest."""
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile

from cases import BASE, additional, cases, digest, file_hash, require
from collect import WORK, binaries, read_env


def output(*cmd):
    return subprocess.check_output(cmd, stderr=subprocess.PIPE)


def executable(p):
    b = p.read_bytes()
    require(b[:6] == b"\x7fELF\x02\x01" and int.from_bytes(b[18:20],"little") == 183,
            "expected 64-bit Linux/AArch64 executable")
    phoff, shoff = struct.unpack_from("<QQ", b, 32)
    size, n = struct.unpack_from("<HH", b, 54)
    load = code = 0
    for i in range(n):
        kind, flags, offset, _, _, length, _, _ = struct.unpack_from("<II6Q", b, phoff+i*size)
        if kind == 1:
            require(offset+length <= len(b), "invalid load range")
            load += length
            if flags & 1:
                code += length
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        stripped = len(b)
        if shoff:
            name = Path(tmp)/"stripped"
            output("strip", "--strip-all", "-o", name, p)
            stripped = name.stat().st_size
    deps = re.findall(r"\(NEEDED\).*?\[(.*?)\]", output("readelf", "-Wd", p).decode())
    return dict(bytes=len(b), sha=digest(b), stripped=stripped, load=load, executable=code,
                gzip=len(output("gzip","-9nc",p)), libs=deps)


def manifests():
    refs = {}
    for filename, base in (("vm/files.sha256", Path.cwd()), ("arm-scan/apple-holdout.sha256",Path.cwd()),
                           ("sql-joins/timings/fixtures.sha256", WORK/"joins")):
        for s in (BASE/"results"/filename).read_text().splitlines():
            sha, name = s.split()
            refs[(base/name).resolve()] = sha
    return refs


def data_inventory():
    refs = manifests()
    files = {}
    batches = {}
    for c in [*cases(WORK), *additional()]:
        names = []
        paths = [*c["paths"]]
        if "dimension" in c:
            paths.append(c["dimension"])
        for p in map(lambda x: Path(x).resolve(), paths):
            name = str(p).replace(str(WORK)+"/", "fixtures/").removeprefix(str(Path.cwd())+"/")
            name = name.removeprefix("/tmp/")
            if name not in files:
                sha = file_hash(p)
                require(p == WORK/"orders.parquet" or refs.get(p) == sha, f"fixture mismatch {name}")
                files[name] = dict(bytes=p.stat().st_size, sha=sha)
            names.append(name)
        require(len(names) == len(set(names)), "duplicate input")
        sql = c["sql"].replace(str(WORK)+"/", "fixtures/")
        batches[c["key"]] = dict(suite=c["suite"], sql=digest(sql.encode()), answer=c["sha"],
                                  inputs=names, bytes=sum(files[p]["bytes"] for p in names))
    return dict(files=files, cases=batches)


def main():
    require(binaries(WORK)["zero"] == WORK / "bin/zeroduck", "expected standalone CLI")
    # Only the session lane needs the prompt. Cold starts time the ELF alone.
    prompt = WORK / "engine/repl.sh"
    support = {"engine/repl.sh": dict(bytes=prompt.stat().st_size, sha=file_hash(prompt))}
    result = dict(policy=read_env(), images={e:executable(p) for e,p in binaries(WORK).items()},
                  support=support, **data_inventory())
    result["tools"] = {cmd:output(cmd, "--version").decode().splitlines()[0]
                       for cmd in ("gcc", "strip", "gzip")}
    print(json.dumps(result, separators=(",",":")))


if __name__ == "__main__":
    main()
