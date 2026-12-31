"""Local-only replay tools. No AWS API, kubeconfig discovery or host mounts in workers."""

import argparse
import json
import os
import re
import secrets
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory

from bundle import docker_context
from endpoints import INVOKE, Endpoint
from fleet import disk
from r2_pages import check, encode, hexword, integer

ROOT = Path(__file__).resolve().parents[2] / ".build/platforms"
LAB = ROOT / "lab"
BUCKET = "zeroduck-emulator-lab"
NS = "zd-workers"
PORT = 54389
UNIFORM = (1, 256, 340)  # CPUs, MiB RAM and MiB tmpfs per container


def capacity(cpus, memory, temp):
    return [
        f"--cpus={cpus}", f"--memory={memory}m", f"--memory-swap={memory}m",
        "--tmpfs", f"/tmp:rw,size={temp}m",
    ]


def lab_id():
    name = (LAB / "id").read_text().strip()
    check(re.fullmatch(r"zd-aws-[a-f0-9]{4,12}", name), "local lab name")
    check(
        os.environ.get("DOCKER_HOST", "").startswith("unix://")
        and not os.environ.get("DOCKER_CONTEXT"),
        "local Docker only",
    )
    return name


def run(*args, data=None, timeout=120):
    p = subprocess.run(
        args,
        input=data,
        capture_output=True,
        check=False,  # Redact provider output before any exception.
        timeout=timeout,
    )
    if p.returncode:
        # Never include inline Secret or client configuration bodies in errors.
        if data is None:
            print(p.stderr.decode(errors="replace")[-512:])
        raise RuntimeError(f"{args[0]} {args[1]} failed ({p.returncode})")
    return p.stdout.decode().strip()


def kubectl(*args, data=None, timeout=150):
    context = "kind-" + lab_id()
    config = ROOT / "kube.config"
    check(os.environ.get("KUBECONFIG") == str(config), "local configuration required")
    cmd = ["kubectl", "--kubeconfig", str(config), "--context", context]
    endpoint = run(
        *cmd,
        "config",
        "view",
        "--minify",
        "-o",
        "jsonpath={.clusters[0].cluster.server}",
    )
    check(re.fullmatch(r"https://127\.0\.0\.1:[0-9]+", endpoint), "local Kubernetes only")
    return run(*cmd, "--namespace", NS, *args, data=data, timeout=timeout)


def origin(*, worker=False):
    cfg = {
        "mode": "emulator",
        "authority": (LAB / "store-port").read_text().strip(),
        "bucket": BUCKET,
        "ca": (LAB / "ca.pem").read_text(),
    }
    if worker:
        cfg["route"] = [(LAB / "store-ip").read_text().strip(), 9297]
    return cfg


def config():
    return {
        "origin": origin(),
        "key_file": str(LAB / "emulator_credentials"),
        "ca_file": str(LAB / "ca.pem"),
    }


def image():
    tag = (LAB / "image").read_text().strip()
    check(re.fullmatch(lab_id() + r"-worker:[0-9a-f]{16}", tag), "local worker image name")
    return tag


def build():
    disk()
    with TemporaryDirectory(dir=ROOT) as tmp:
        ctx = Path(tmp) / "build"
        stamp = docker_context(ctx, controls=True)
        tag = f"{lab_id()}-worker:{stamp[:16]}"
        run(
            "docker",
            "build",
            "--pull=false",
            "--platform=linux/arm64",
            "-q",
            "-t",
            tag,
            str(ctx),
            timeout=240,
        )
        (LAB / "image").write_text(tag)
        print("Test image", tag)


def lambda_name(i):
    return f"{lab_id()}-lambda-{integer(i, 0, 15)}"


def lambda_worker(i, *, uniform=False):
    name = lambda_name(i)
    network = lab_id()
    record = LAB / f"lambda-{i}.id"
    limits = UNIFORM if uniform else (1, 640, 340)
    if record.exists():
        check(
            run("docker", "inspect", "--format", "{{.Id}}", name) == record.read_text().strip(),
            "different container",
        )
        check(
            run("docker", "inspect", "--format", "{{.Config.Image}}", name) == image(),
            "rotate existing lab first",
        )
        check(
            int(run("docker", "inspect", "--format", "{{.HostConfig.Memory}}", name))
            == limits[1] << 20,
            "stop the previous worker before changing its resource limits",
        )
    else:
        ident = run(
            "docker",
            "run",
            "-d",
            "--name",
            name,
            "--label",
            "org.zeroduck.study=" + network,
            "--network",
            network + "-loop",
            "--platform",
            "linux/arm64",
            *capacity(*limits),
            "--read-only",
            "--user",
            "10001:10001",
            "--cap-drop=ALL",
            "--security-opt",
            "no-new-privileges",
            "-e",
            "ZD_ORIGIN=" + encode(origin(worker=True)).decode(),
            "-e",
            "ZD_CONTROLS=1",
            "-e",
            "AWS_LAMBDA_FUNCTION_TIMEOUT=180",
            "-p",
            "127.0.0.1::8080",
            image(),
        )
        record.write_text(hexword(ident))
        run("docker", "network", "connect", network, name)
    address = run("docker", "port", name, "8080/tcp")
    check(re.fullmatch(r"127\.0\.0\.1:\d+", address), "local worker only")
    # A local Runtime Interface Emulator has one execution slot. CLI and
    # benchmark coordinators on this host lease its local identifier file.
    item = {"url": "http://" + address + INVOKE, "lease_file": str(record)}
    (LAB / f"lambda-{i}.json").write_bytes(encode(item))
    return item


def stop_lambda(i):
    record = LAB / f"lambda-{integer(i, 0, 15)}.id"
    if record.exists():
        ident = hexword(record.read_text().strip())
        name = lambda_name(i)
        if run("docker", "ps", "-aq", "--no-trunc", "--filter", "id=" + ident):
            check(
                run("docker", "inspect", "--format", "{{.Id}}", name) == ident,
                "different container",
            )
            run("docker", "stop", "-t", "2", ident)
            if run("docker", "ps", "-aq", "--no-trunc", "--filter", "id=" + ident):
                run("docker", "rm", ident)
        record.unlink()
        (LAB / f"lambda-{i}.json").unlink(missing_ok=True)


def pod_address():
    return {"url": f"http://127.0.0.1:{PORT}/task", "token_file": str(LAB / "pod-token")}


def workers(kind, n):
    integer(n, 1, 16)
    check(kind in ("lambda", "pod"), "lab target")
    pool = (
        [json.loads((LAB / f"lambda-{i}.json").read_bytes()) for i in range(n)]
        if kind == "lambda"
        else [pod_address()] * n
    )
    return dict(config(), workers=pool)


def prepare(kind, n, *, uniform=False):
    check(kind in ("lambda", "pod"), "lab target")
    check(not uniform or kind == "lambda", "uniform trials use the Lambda emulators")
    integer(n, 1, 16)
    disk()
    if kind == "lambda":
        with ThreadPoolExecutor(min(n, 4)) as p:
            list(p.map(partial(lambda_worker, uniform=uniform), range(n)))
    else:
        from lab_kube import deploy

        deploy(n)
    cfg = workers(kind, n)
    (LAB / f"{kind}.json").write_bytes(encode(cfg))
    return cfg


def ping(item):
    client = Endpoint(item, emulator=True)
    expiry = time.monotonic() + 30
    while True:
        try:
            check(
                json.loads(client.send(b"{}", expiry)) == {"rpc": "ZDN1", "error": "refused"},
                "worker failed",
            )
            return
        except (OSError, RuntimeError):
            if time.monotonic() > expiry:
                raise
            time.sleep(0.25)


def secret():
    token = LAB / "pod-token"
    if not token.exists():
        with open(token, "x", opener=lambda f, flags: os.open(f, flags, 0o600)) as f:
            f.write(secrets.token_hex(32))
    return hexword(token.read_text().strip())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["build", "lambda", "pod", "stop-lambda"])
    p.add_argument("count", nargs="?", type=int, default=1, choices=range(1, 17))
    p.add_argument("--cold", action="store_true")
    p.add_argument("--uniform", action="store_true", help="Use the S19 256 MiB Lambda workers")
    a = p.parse_args()
    if a.action == "build":
        build()
    elif a.action == "stop-lambda":
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(stop_lambda, range(a.count)))
    else:
        cfg = prepare(a.action, a.count, uniform=a.uniform)
        if not a.cold:
            with ThreadPoolExecutor(4) as pool:
                list(pool.map(ping, cfg["workers"]))
        print("Ready", a.action, a.count, "cold" if a.cold else "checked")
