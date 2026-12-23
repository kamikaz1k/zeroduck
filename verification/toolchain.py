"""Install the separate proof tools on this host. Never replace .tools/zero."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import platform
import shlex
import shutil
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT/".tools"
HOST = (platform.system(), platform.machine())
ZERO_VERSION = "0.17.0"
BIT_VERSION = "0.11.1"
# Digests from the vercel-labs/zerolang v0.17.0 and bitwuzla/bitwuzla 0.11.1 releases.
ZERO = {
    ("Darwin", "arm64"): ("darwin-arm64", "ad1d1b29c473a9b83f6051dc4d68f3463a9ed17e03322a1d04e28ecda7e56254"),
    ("Darwin", "x86_64"): ("darwin-x64", "7125a619dd44a7d1e58857f9966a510678b91de18a0914062552109dfb317337"),
    ("Linux", "aarch64"): ("linux-arm64", "acac0fb10bf5051389ea98ffee68a3cf758a53118aa0601bccd000a1fb14027e"),
    ("Linux", "x86_64"): ("linux-x64", "843dbc6943963b39f6dd826c5421cc4631925fb280a64c25c424e89a0aeac7d0"),
}
BIT = {
    ("Darwin", "arm64"): ("macOS-arm64", "3fd4d94b30c1bfd0b61a735519b1d4a10af9991c2270424f19d7240085eaf4de"),
    ("Linux", "aarch64"): ("Linux-arm64", "e44163ff95be98cbaf787990db9a38a7076e2b84dbdafda9007c366e6e031ddd"),
    ("Linux", "x86_64"): ("Linux-x86_64", "d826fd0ea337f30f988657b44ce3e4867fc81f093f54c8b92178093fad3b4cbb"),
}
BIT_DIR = TOOLS/f"bitwuzla-{BIT_VERSION}"


def asset(repo, tag, path, digest, install):
    if install and not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["gh", "release", "download", tag, "--repo", repo,
                        "--pattern", path.name, "--dir", path.parent], check=True)
    if not path.is_file():
        raise SystemExit(f"Missing {path}. Run .venv/bin/python verification/toolchain.py")
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"Release checksum mismatch for {path}")


def zero(install=False):
    arch, digest = ZERO[HOST]
    path = TOOLS/f"zero-{ZERO_VERSION}"/f"zero-{arch}"
    asset("vercel-labs/zerolang", "v"+ZERO_VERSION, path, digest, install)
    if install:
        path.chmod(0o755)
    return path


def bitwuzla(install=False, mpfr_dir=None):
    if HOST not in BIT:
        raise SystemExit("No pinned Bitwuzla build for this host. Use --z3-only.")
    arch, digest = BIT[HOST]
    archive = BIT_DIR/f"Bitwuzla-{arch}-static.zip"
    asset("bitwuzla/bitwuzla", BIT_VERSION, archive, digest, install)
    with ZipFile(archive) as z:
        exe = z.read(archive.stem+"/bin/bitwuzla")
    path = BIT_DIR/"bitwuzla"
    if install:
        if not path.exists():
            path.write_bytes(exe)
        path.chmod(0o755)
    if path.read_bytes() != exe:
        raise SystemExit("Bitwuzla binary differs from the checked release")
    # Some macOS releases dynamically load libmpfr even in the static zip.
    # Scope any user-selected fallback to the solver process alone.
    launcher = BIT_DIR/"bin"/"bitwuzla"
    if install and mpfr_dir:
        if HOST[0] != "Darwin" or not (mpfr_dir/"libmpfr.6.dylib").is_file():
            raise SystemExit("Expected a macOS directory containing libmpfr.6.dylib")
        launcher.parent.mkdir(exist_ok=True)
        launcher.write_text("#!/bin/sh\nexport DYLD_FALLBACK_LIBRARY_PATH=" +
                            shlex.quote(str(mpfr_dir.resolve())) + '\nexec "${0%/*}/../bitwuzla" "$@"\n')
        launcher.chmod(0o755)
    if launcher.is_file():
        path = launcher
    if subprocess.check_output([path, "--version"], text=True).strip() != BIT_VERSION:
        raise SystemExit("Unexpected Bitwuzla version")
    return path


def proof_env(crosscheck):
    if not shutil.which("z3"):
        raise SystemExit("Install Z3 on PATH outside this project")
    env = os.environ.copy()
    if crosscheck:
        env["PATH"] = str(bitwuzla().parent) + os.pathsep + env["PATH"]
    return env


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--z3-only", action="store_true")
    parser.add_argument("--mpfr-dir", type=Path)
    args = parser.parse_args()
    print("ZeroLang", zero(install=True))
    if not args.z3_only:
        print("Bitwuzla", bitwuzla(install=True, mpfr_dir=args.mpfr_dir))
    proof_env(not args.z3_only)
    subprocess.run(["uv", "pip", "install", "--python", sys.executable,
                    "--target", TOOLS/"proof-python", "--only-binary", ":all:",
                    "unicorn==2.1.4"], check=True)
