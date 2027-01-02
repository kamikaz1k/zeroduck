"""Run a staged SQL case directory against a trusted Linux reader."""
from pathlib import Path
import platform
import subprocess

ROOT = Path(__file__).resolve().parents[2]
MACHINES = {62: "amd64", 183: "arm64"}
HOSTS = {"x86_64": "amd64", "amd64": "amd64", "aarch64": "arm64", "arm64": "arm64"}


def reader_arch(reader):
    # Only identify the target. Binary integrity belongs to the layout checks.
    with reader.open("rb") as stream:
        header = stream.read(64)
    if len(header) != 64 or header[:7] != b"\x7fELF\x02\x01\x01":
        raise ValueError(f"{reader}: expected a little-endian ELF64 reader")
    machine = int.from_bytes(header[18:20], "little")
    if machine not in MACHINES:
        raise ValueError(f"{reader}: unsupported ELF machine {machine}")
    return MACHINES[machine]


def worker_command(root, apple, system, machine):
    target = reader_arch(root / "reader")
    if apple:
        if target != "arm64":
            raise ValueError("--apple requires an ARM64 reader")
        rel = "/inputs/" + root.name
        return ["benchmarks/vm/guests.sh", "apple", "bash", rel + "/worker.sh", rel]
    if system == "Linux" and HOSTS.get(machine.lower()) == target:
        return ["bash", str(root / "worker.sh"), str(root)]
    return ["docker", "run", "--rm", "--network", "none", "--read-only",
            "--cap-drop=ALL", "--security-opt=no-new-privileges", "--user", "65534:65534",
            "--tmpfs", "/tmp:rw,exec,size=8m", "--platform", "linux/" + target,
            "-v", f"{root}:/case:ro", "rust:1.90-slim-bookworm", "bash", "/case/worker.sh", "/case"]


def execute(root, apple):
    cmd = worker_command(root, apple, platform.system(), platform.machine())
    return subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, timeout=420).stdout.splitlines()
