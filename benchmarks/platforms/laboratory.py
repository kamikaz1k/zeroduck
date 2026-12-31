"""Create or stop this checkout's isolated AWS emulator and EKS-D node."""

import argparse
import os
import secrets
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bundle import BASE
from fleet import disk
from lab import LAB, ROOT, lab_id, run, stop_lambda
from r2_pages import check, hexword

NODE_IMAGE = "public.ecr.aws/eks-anywhere/kubernetes-sigs/kind/node@sha256:1f4a3ba89916ee3fd2c5caadd54e862e639646801d928fe50e1fcde32258de1e"
HERE = Path(__file__).resolve().parent


def guard():
    check(
        os.environ.get("KUBECONFIG") == str(ROOT / "kube.config")
        and os.environ.get("DOCKER_HOST")
        == "unix://" + str(Path.home() / ".docker/run/docker.sock")
        and os.environ.get("DOCKER_CONFIG") == str(ROOT / "clean-docker")
        and not os.environ.get("DOCKER_CONTEXT"),
        "source the local platform environment first",
    )
    os.umask(0o077)


def start(multinode=False, *, lambda_only=False, mirror_only=False):
    disk()
    check(sum((multinode,lambda_only,mirror_only))<=1, "conflicting lab modes")
    check(not LAB.exists() and not Path(os.environ["KUBECONFIG"]).exists(), "lab already exists")
    check(
        mirror_only or ((ROOT / "bin/aws-emulator").is_file() and (lambda_only or (ROOT / "bin/kind").is_file())),
        "install local runtimes first",
    )
    LAB.mkdir(mode=0o700)
    (LAB / "id").write_text("zd-aws-" + secrets.token_hex(4))
    name = lab_id()
    store = name + "-store"
    label = "org.zeroduck.study=" + name
    if mirror_only:
        # Range trials already have their own read-only HTTPS fixture.
        # No cloud emulator, published ports, loopback or Kubernetes node.
        identity = run("docker","network","create","--internal","--label",label,name)
        (LAB / "network-id").write_text(hexword(identity))
        (LAB / "mirror-only").touch(exist_ok=False)
        print("Created", name, "for offline read-only mirrors")
        return
    for filename, network, extra in [
        ("network-id", name, ["--internal"]),
        ("net-loop-id", name + "-loop", []),
    ]:
        identity = run("docker", "network", "create", *extra, "--label", label, network)
        (LAB / filename).write_text(hexword(identity))
    ident = run(
        "docker",
        "run",
        "--rm",
        "-d",
        "--name",
        store,
        "--label",
        label,
        "--network",
        name + "-loop",
        "--platform",
        "linux/arm64",
        "--cpus",
        "2",
        "--memory=2g",
        "--memory-swap=2g",
        "--read-only",
        "--user",
        "10001:10001",
        "--cap-drop",
        "ALL",
        "--tmpfs",
        "/tmp:rw,size=64m",
        "-e",
        "HOME=/tmp",
        "-p",
        "127.0.0.1::9297",
        "-v",
        str(ROOT / "bin/aws-emulator") + ":/emulator:ro",
        "--entrypoint",
        "/emulator",
        BASE,
        "--bind",
        "0.0.0.0",
        "--telemetry",
        "off",
        "--idle-timeout",
        "21600",
    )
    (LAB / "container-id").write_text(hexword(ident))
    run("docker", "network", "connect", name, store)
    (LAB / "store-port").write_text(run("docker", "port", store, "9297/tcp"))
    (LAB / "store-ip").write_text(
        run(
            "docker",
            "inspect",
            "--format",
            '{{with index .NetworkSettings.Networks "' + name + '"}}{{.IPAddress}}{{end}}',
            store,
        )
    )
    base = "/tmp/.aws/emulator/9297/"
    for _ in range(45):
        if (
            run(
                "docker",
                "exec",
                store,
                "/var/lang/bin/python",
                "-c",
                "import os; print(os.path.exists('" + base + "emulator_credentials'))",
            )
            == "True"
        ):
            break
        time.sleep(1)
    for file in ("ca.pem", "emulator_credentials"):
        # Use stdout directly as bytes for the two local, ephemeral files.
        text = run(
            "docker",
            "exec",
            store,
            "/var/lang/bin/python",
            "-c",
            "from pathlib import Path; print(Path('" + base + file + "').read_text())",
        )
        with (LAB / file).open("x") as f:
            f.write(text + "\n")
    if lambda_only:
        (LAB / "lambda-only").touch(exist_ok=False)
        print("Created", name, "for local Lambda emulators only")
        return
    layout = LAB / "cluster.yaml"
    layout.write_text(
        (HERE / "cluster.yaml").read_text().rstrip()
        + "\n"
        + ("- role: worker\n- role: worker\n" if multinode else "")
    )
    run(
        str(ROOT / "bin/kind"),
        "create",
        "cluster",
        "--name",
        name,
        "--kubeconfig",
        str(ROOT / "kube.config"),
        "--config",
        str(layout),
        "--image",
        NODE_IMAGE,
        "--wait",
        "145s",
        timeout=300,
    )
    for suffix in ["control-plane", "worker", "worker2"] if multinode else ["control-plane"]:
        node = name + "-" + suffix
        (LAB / (suffix + "-id")).write_text(
            hexword(run("docker", "inspect", "--format", "{{.Id}}", node))
        )
        run("docker", "network", "connect", name, node)
    print("Created", name, "with loopback endpoints")


def stop():
    import mirror_volume

    with mirror_volume.lease():
        mirror_volume.remove()
        _stop()


def _stop():
    name = lab_id()
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(stop_lambda, range(16)))
    node = name + "-control-plane"
    if run("docker", "ps", "-aq", "--filter", "name=^/" + node + "$"):
        check(
            run(
                "docker",
                "inspect",
                "--format",
                '{{index .Config.Labels "io.x-k8s.kind.cluster"}}',
                node,
            )
            == name,
            "wrong cluster",
        )
        for suffix in ("control-plane", "worker", "worker2"):
            record = LAB / (suffix + "-id")
            if record.exists():
                check(
                    run("docker", "inspect", "--format", "{{.Id}}", name + "-" + suffix)
                    == record.read_text(),
                    "wrong node",
                )
        run(
            str(ROOT / "bin/kind"),
            "delete",
            "cluster",
            "--name",
            name,
            "--kubeconfig",
            str(ROOT / "kube.config"),
            timeout=180,
        )
    record = LAB / "container-id"
    if record.exists():
        ident = hexword(record.read_text().strip())
        if run("docker", "ps", "-aq", "--filter", "id=" + ident):
            check(
                run("docker", "inspect", "--format", "{{.Id}}", name + "-store") == ident,
                "wrong emulator",
            )
            run("docker", "stop", "-t", "4", ident)
    for key, net in (("network-id", name), ("net-loop-id", name + "-loop")):
        if (LAB / key).exists() and run(
            "docker", "network", "ls", "-q", "--filter", "name=^" + net + "$"
        ):
            identity = hexword((LAB / key).read_text().strip())
            check(
                run("docker", "network", "inspect", "--format", "{{.Id}}", net) == identity,
                "wrong network",
            )
            run("docker", "network", "rm", identity)
    archive = ROOT / ("finished-" + name)
    check(not archive.exists(), "existing trial archive")
    for fn in ("emulator_credentials", "pod-token"):
        (LAB / fn).unlink(missing_ok=True)
    if (ROOT / "kube.config").exists():
        # This kubeconfig was isolated at creation. Never touch ~/.kube.
        (ROOT / "kube.config").rename(LAB / "stopped-kube.config")
    LAB.rename(archive)
    print("Stopped", name, "and retained local receipts in", archive.name)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["start", "stop"])
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--multinode", action="store_true", help="Add two local Kubernetes worker nodes")
    mode.add_argument("--mirror-only",action="store_true",help="Only an internal network for read-only mirror trials")
    mode.add_argument("--lambda-only", action="store_true", help="Skip the Kubernetes cluster")
    args = p.parse_args()
    guard()
    if args.command == "start":
        start(args.multinode, lambda_only=args.lambda_only, mirror_only=args.mirror_only)
    else:
        stop()
