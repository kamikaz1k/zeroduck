"""Start a local ARM64 coordinator on the private lab bridge. No shared data mount."""

import argparse
import contextlib
import fcntl
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from bundle import docker_context
from fleet import disk
from lab import LAB, ROOT, UNIFORM, capacity, lab_id, lambda_name, origin, run, workers
from native import Partial
from r2_pages import check, digest, encode, integer
from trials import scenario, summarize


def build():
    disk()
    with TemporaryDirectory(dir=ROOT) as tmp:
        ctx = Path(tmp) / "driver"
        fingerprint = docker_context(ctx, controls=True, coordinator=True)
        harness = Path(__file__).with_name("lab_session.py")
        budget = harness.with_name("lab_budget.py")
        version = digest(harness.read_bytes() + budget.read_bytes())[:8]
        name = f"{lab_id()}-driver:{fingerprint[:12]}-{version}"
        for file in (harness, budget):
            shutil.copyfile(file, ctx / "app" / file.name)
            (ctx / "app" / file.name).chmod(0o644)
        with (ctx / "Dockerfile").open("a") as dockerfile:
            dockerfile.write("RUN mkdir -m 0700 /retained && chown 10001:10001 /retained\n")
        run(
            "docker",
            "build",
            "--pull=false",
            "--platform=linux/arm64",
            "-q",
            "-t",
            name,
            str(ctx),
            timeout=300,
        )
        (LAB / "driver").write_text(name)
        print("Runner", name, flush=True)


def setup(width):
    cluster = lab_id()
    pods = not (LAB / "lambda-only").exists()
    names = [lambda_name(i) for i in range(width)]
    if pods:
        names.append(cluster + "-control-plane")
    fmt = '{{with index .NetworkSettings.Networks "' + cluster + '"}}{{.IPAddress}}{{end}}'
    ips = run("docker", "inspect", "--format", fmt, *names).splitlines()
    check(len(ips) == len(names) and all(ips), "private addresses")
    task = workers("lambda", width)["workers"]
    instances = [
        {"url": item["url"], "route": [ip, 8080]} for item, ip in zip(task, ips[:width], strict=True)
    ]
    pod_pool = []
    if pods:
        pod = {"url": workers("pod", 1)["workers"][0]["url"], "route": [ips[-1], 30129]}
        pod_pool = [pod] * width
    return {
        "origin": origin(worker=True),
        "workers": {"pod": pod_pool, "lambda": instances},
        "ca": (LAB / "ca.pem").read_text(),
        "reader": (LAB / "emulator_credentials").read_text(),
        "token": (LAB / "pod-token").read_text() if pods else "",
    }


@contextlib.contextmanager
def coordinator(width, *, retained=False, memory_mib=960, uniform=False):
    integer(memory_mib, 256, 960)
    limits = UNIFORM if uniform else (2, memory_mib, 600)
    cfg = setup(width)
    name = (LAB / "driver").read_text()
    cluster = lab_id()
    check(name.startswith(cluster + "-driver:"), "unexpected coordinator image")
    cmd = [
        "docker",
        "run",
        "--rm",
        "-i",
        "--label",
        "org.zeroduck.study=" + cluster,
        "--network",
        cluster,
        "--platform",
        "linux/arm64",
        *capacity(*limits),
        "--read-only",
        "--user",
        "10001:10001",
        "--cap-drop=ALL",
        "--security-opt",
        "no-new-privileges",
        *(["--volume", "/retained"] if retained else []),
        "-e",
        "AWS_EC2_METADATA_DISABLED=true",
        "-e",
        "AWS_SHARED_CREDENTIALS_FILE=/dev/null",
        "-e",
        "AWS_CONFIG_FILE=/dev/null",
        "--entrypoint",
        "/var/lang/bin/python",
        name,
        "-B",
        "/var/task/lab_session.py",
    ]
    with contextlib.ExitStack() as stack:
        for i in range(width):
            fd = stack.enter_context((LAB / f"lambda-{i}.id").open("rb"))
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        proc = stack.enter_context(
            subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        )

        def call(request):
            disk()
            proc.stdin.write(encode(request) + b"\n")
            proc.stdin.flush()
            raw = proc.stdout.readline(1 << 18)
            check(raw and raw.endswith(b"\n"), "short coordinator response")
            return json.loads(raw)

        try:
            info = call(cfg)
            check(info["image"] == Partial.binary_sha, "wrong coordinator")
            print(
                "Read-only ARM64 coordinator, setup", round(info["boot_ns"] / 1e6), "ms", flush=True
            )

            def query(runtime, data, key, spec, answer, **extra):
                row = call(dict(runtime=runtime, spec=spec, **extra))
                check(not row["scan"] and row["answer"] == answer, "changed native answer")
                result = summarize(runtime, data, key, spec, row, row["rpc"])
                return dict(result, sdk_ns=row["sdk_ns"])

            query.mix = call
            yield query
        finally:
            proc.stdin.close()
            proc.wait(timeout=60)
        check(proc.returncode == 0, "native session failure")


def smoke():
    with coordinator(2) as query:
        for runtime in ("lambda", "pod"):
            for engine in ("zero", "duckdb"):
                spec, answer = scenario("pin1", "winner", engine, 2)
                r = query(runtime, "pin1", "winner", spec, answer)
                print(
                    runtime, engine, "checked", r["tasks"], round(r["ns"] / 1e6), "ms", flush=True
                )
                result = query.mix({"runtime": runtime, "uncertain": spec})
                check(result["answer"] == answer and not result["writes"], "held-slot recovery")
                print(
                    runtime,
                    engine,
                    "recovered with one slot held, refused with two",
                    result["two"]["held_bytes"],
                    "bytes held",
                    flush=True,
                )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--build", action="store_true")
    if p.parse_args().build:
        build()
    smoke()
