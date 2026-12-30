"""Non-installing checks for the exact tools used by the workspace."""

import json
import platform
import re
import subprocess
import sys
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def output(*args):
    return subprocess.check_output(args, cwd=ROOT, text=True, timeout=30).strip()


def host():
    # Do not run the installer. In particular, leave the 0.14.1 packer alone.
    sys.path.insert(0, str(ROOT / "verification"))
    import toolchain

    setup = (ROOT / "examples/setup.sh").read_text()
    machine = platform.system() + " " + platform.machine()
    pin = re.search(r"'" + re.escape(machine) + r"'\).*? sha=([a-f0-9]{64})", setup)
    packer = ROOT / ".tools/zero"
    require(pin and pin[1] == sha256(packer.read_bytes()).hexdigest(), "unexpected packer")
    sys.path.insert(0, str(ROOT / ".tools/proof-python"))
    import unicorn

    packages = {name: version(name) for name in ("duckdb", "pyarrow", "numpy", "capstone")}
    packages["unicorn"] = unicorn.__version__
    require(packages["duckdb"] == "2.0.1", "qualification requires DuckDB 2.0.1")
    require(packages["pyarrow"] == "26.0.1", "SQL comparisons use PyArrow 26.0.1")
    require(packages["unicorn"] == "2.1.4", "unexpected proof emulator")
    # The release ZIP on macOS needs the project's solver-local MPFR shim.
    solver = toolchain.bitwuzla()
    z3 = output("z3", "-version")
    require(z3.startswith("Z3 version 5.1.0 "), "receipts use Z3 5.1.0")
    return dict(
        host=machine,
        python=platform.python_version(),
        packer=output(packer, "--version"),
        prover=output(toolchain.zero(), "--version"),
        z3=z3,
        bitwuzla=output(solver, "--version"),
        **packages,
    )


def guest():
    # Only inspect the existing VM. No credentials, data reads or provisioning.
    command = ["container", "exec", "zerolang-parquet"]
    target = output(*command, "uname", "-sm")
    db = output(*command, "/store/parquet/duckdb", "-version")
    require(target == "Linux aarch64" and db.startswith("v2.0.1 "), "wrong guest or DuckDB")
    output("container", "image", "inspect", "rust:1.90-slim-bookworm")
    output(*command, "test", "-x", "/tmp/zd-remote-meter")
    for part in ("reader", "plan", "schema.parquet", "empty.parquet"):
        expected = sha256((ROOT / ".build/vm-input/remote" / part).read_bytes()).hexdigest()
        got = output(*command, "sha256sum", "/inputs/remote/" + part).split()[0]
        require(got == expected, "guest file differs from host " + part)
    return {"target": target, "duckdb": db, "inputs": "four mounted files matched"}


if __name__ == "__main__":
    print(json.dumps(guest() if sys.argv[1:] == ["--guest"] else host(), sort_keys=True))
