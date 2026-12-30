"""Run a SQL query with the standalone release images and no comparison executable."""

import json
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

from bundle import docker_context, package
from endpoints import INVOKE
from fixtures_lab import inputs
from fleet import disk
from lab import LAB, ROOT, lab_id, origin, run
from native import Partial, image_sha
from r2_pages import check, encode, hexword

# This bootstrap supplies ephemeral configuration over stdin to the
# coordinator only. It then replaces itself with the actual CLI.
DRIVER = """
import json,os,sys
from pathlib import Path
os.umask(0o077)
os.chdir("/tmp")
request=json.load(sys.stdin)
for name in ("reader","ca"):
    Path(name).write_text(request[name])
for name in ("config","ticket"):
    Path(name).write_text(json.dumps(request[name]))
args=["/var/lang/bin/python","-B","/var/task/pool_cli.py","--native-dir","/var/task",
      "--worker-pool","config","--pin","ticket","--stats","--readers","auto","--deadline-ms","350",
      "-q",request["sql"]]
os.execv(args[0],args)
"""


def stage(root, label, coordinator):
    ctx = root / label
    fingerprint = docker_context(ctx, coordinator=coordinator)
    check(not (ctx / "app/duckdb").exists(), "unexpected benchmark executable")
    image = f"{lab_id()}-{label}:{fingerprint[:16]}"
    run(
        "docker",
        "build",
        "--pull=false",
        "-q",
        "--platform=linux/arm64",
        "-t",
        image,
        str(ctx),
        timeout=300,
    )
    return image


def check_zip(root):
    path = root / "worker.zip"
    second = root / "second.zip"
    package(path)
    package(second)
    check(path.read_bytes() == second.read_bytes(), "different ZIP bytes")
    app = root / "reader/app"
    with ZipFile(path) as archive:
        check(set(archive.namelist()) == {p.name for p in app.iterdir()}, "wrong ZIP entries")
        for item in app.iterdir():
            check(archive.read(item.name) == item.read_bytes(), "different installed bytes")
        check(archive.getinfo("partial").external_attr >> 16 == 0o100755, "worker not executable")
    return path.stat().st_size, image_sha(path)


def test(root):
    disk()
    reader = stage(root, "reader", False)
    driver = stage(root, "cli", True)
    size, sha = check_zip(root)
    cluster = lab_id()
    flags = [
        "--platform",
        "linux/arm64",
        "--network",
        cluster,
        "--read-only",
        "--user",
        "10001:10001",
        "--cpus",
        "1",
        "--memory=640m",
        "--memory-swap=640m",
        "--tmpfs",
        "/tmp:rw,size=400m",
        "--cap-drop=ALL",
        "--security-opt",
        "no-new-privileges",
        "--label",
        "org.zeroduck.study=" + cluster,
    ]
    ident = hexword(
        run(
            "docker",
            "run",
            "-d",
            "--rm",
            *flags,
            "-e",
            "ZD_ORIGIN=" + encode(origin(worker=True)).decode(),
            reader,
        )
    )
    try:
        fmt = '{{with index .NetworkSettings.Networks "' + cluster + '"}}{{.IPAddress}}{{end}}'
        address = run("docker", "inspect", "--format", fmt, ident)
        cfg = {
            "origin": origin(worker=True),
            "ca_file": "ca",
            "key_file": "reader",
            "workers": [{"url": "http://127.0.0.1:8080" + INVOKE, "route": [address, 8080]}],
        }
        for dataset, key in (
            ("pin1", "winner"),
            ("pin2", "winner"),
            ("holdout", "absent"),
            ("holdout", "spread"),
        ):
            pin, queries = inputs(dataset)
            request = {
                "config": cfg,
                "ticket": pin,
                "sql": queries[key]["sql"],
                "ca": (LAB / "ca.pem").read_text(),
                "reader": (LAB / "emulator_credentials").read_text(),
            }
            p = subprocess.run(
                [
                    "docker",
                    "run",
                    "--rm",
                    "-i",
                    *flags,
                    "-e",
                    "AWS_EC2_METADATA_DISABLED=true",
                    "--entrypoint",
                    "/var/lang/bin/python",
                    driver,
                    "-B",
                    "-c",
                    DRIVER,
                ],
                input=encode(request),
                capture_output=True,
                check=False,
                timeout=80,
            )
            if p.returncode:
                if p.stderr.startswith(b"ZeroDuck worker-pool query failed ("):
                    print(p.stderr.decode()[:96])
                raise RuntimeError("isolated CLI failed")
            row = json.loads(p.stderr)
            check(
                row["worker"] == Partial.binary_sha and row["storage_mode"] == "emulator",
                "unexpected worker",
            )
            check(p.stdout == queries[key]["answer"]["preview"].encode(), "CLI result mismatch")
            check(
                not row["scan"]
                and b"X-Amz" not in p.stderr
                and all(v["put"] == 0 for v in row["traffic"].values()),
                "query IO",
            )
            print(dataset, key, "passed", row["tasks"], "tasks", flush=True)
        print("Reproducible ZIP", size, "bytes", sha, flush=True)
    finally:
        run("docker", "stop", "-t", "3", ident)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        test(Path(temp))
