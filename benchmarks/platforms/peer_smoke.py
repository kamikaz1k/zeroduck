"""Exercise the public containers, parser and CLI on the disposable local emulator."""

import json
import os
import subprocess
from contextlib import ExitStack
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from bundle import docker_context
from direct_lab import certificate, identity
from fixtures_lab import inputs
from fleet import disk
from lab import LAB, ROOT, UNIFORM, capacity, lab_id, origin, run
from laboratory import guard
from r2_pages import check, digest, encode
from relation_matrix import TIMED


def build(context, driver):
    stamp = docker_context(context, coordinator=driver, exchange=True)
    check(not (context / "app" / "duckdb").exists(), "benchmark package")
    for name in ("ordered", "relations", "route", "gather", "partial", "plan"):
        check(os.access(context / "app" / name, os.X_OK), "non-executable binary")
    tag = f"{lab_id()}-peer-{'cli' if driver else 'reader'}:{stamp[:16]}"
    run(
        "docker",
        "build",
        "--platform=linux/arm64",
        "--pull=false",
        "-q",
        "-t",
        tag,
        str(context),
        timeout=240,
    )
    return tag


def options(folder):
    uid = os.getuid() or 10001
    return [
        "docker",
        "run",
        "--rm",
        "--network",
        lab_id(),
        "--label",
        "org.zeroduck.study=" + lab_id(),
        "--platform",
        "linux/arm64",
        *capacity(*UNIFORM),
        "--user",
        f"{uid}:10001",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt",
        "no-new-privileges",
        "--env",
        "AWS_EC2_METADATA_DISABLED=true",
        "--env",
        "AWS_CONFIG_FILE=/dev/null",
        "--env",
        "AWS_SHARED_CREDENTIALS_FILE=/dev/null",
        "--mount",
        f"type=bind,src={folder.resolve()},dst=/cfg,readonly",
    ]


def smoke():
    guard()
    disk()
    pin, refs = inputs("pin1")
    src = origin(worker=True)
    token = token_hex(32)
    peers = [f"{lab_id()}-{token_hex(4)}-p{i}" for i in range(4)]
    cert = certificate(peers)
    with TemporaryDirectory(dir=ROOT) as root, ExitStack() as cleanup:
        local = Path(root)
        worker = build(local / "build-worker", False)
        driver = build(local / "build-cli", True)

        def config(slot):
            path = local / str(slot)
            path.mkdir(mode=0o700)
            (path / "token").write_text(token)
            (path / "worker-ca").write_text(cert["cert"])
            return path

        for i, name in enumerate(peers):
            path = config(i)
            cfg = dict(
                slot=i,
                peers=peers,
                origin=src,
                ca_file="worker-ca",
                cert_file="worker-ca",
                key_file="peer-key",
                token_file="token",
            )
            (path / "peer-key").write_text(cert["key"])
            (path / "peer.json").write_bytes(encode(cfg))
            ident = run(
                *options(path),
                "--name",
                name,
                "-d",
                "--entrypoint",
                "/var/lang/bin/python",
                worker,
                "-B",
                "/var/task/peer_worker.py",
                "/cfg/peer.json",
            )
            cleanup.callback(run, "docker", "stop", "-t", "2", ident)
            check(identity(name) == ident, "unrecognized test worker")
        folder = config("coordinator")
        workers = [
            dict(url=f"https://{h}:8080/task", ca_file="worker-ca", token_file="token")
            for h in peers
        ]
        cfg = dict(
            origin=src,
            key_file="reader",
            ca_file="storage-ca",
            workers=workers,
            dedicated_peers=True,
        )
        (folder / "pool.json").write_bytes(encode(cfg))
        (folder / "pin").write_bytes(encode(pin))
        (folder / "other").write_bytes(encode(inputs("pin2")[0]))
        (folder / "wrong").write_bytes(
            encode(dict(pin, root=["f" * 64, *pin["root"][1:]]))
        )
        (folder / "reader").write_bytes((LAB / "emulator_credentials").read_bytes())
        (folder / "storage-ca").write_bytes((LAB / "ca.pem").read_bytes())
        command = options(folder) + [
            driver,
            "--pin",
            "/cfg/pin",
            "--worker-pool",
            "/cfg/pool.json",
            "--batch-files",
            "1",
            "--stats",
        ]
        for h in peers:
            end = monotonic() + 10
            while True:
                probe = subprocess.run(
                    [
                        "docker",
                        "exec",
                        identity(h),
                        "/var/lang/bin/python",
                        "-B",
                        "-c",
                        "import socket;socket.create_connection(('127.0.0.1',8080),0.2).close()",
                    ],
                    capture_output=True,
                    check=False,
                    timeout=4,
                )
                if probe.returncode == 0:
                    break
                check(monotonic() < end, "worker startup")
                sleep(0.1)
        dist = ["--distributed-sql", "--reducers", "4"]
        dual = [*dist, "--pin", "/cfg/other", "--right-pin", "/cfg/pin"]
        pair = (
            "SELECT COUNT(*) FROM t a JOIN u b ON a.cell_id=b.cell_id "
            "WHERE a.feature_id=7 AND b.feature_id=7"
        )
        # Compare exactly what the end user gets on stdout. Failed jobs
        # must not expose a partial answer, pin or credential.
        for flags, sql, want in [
            (["--reducers", "2"], refs["winner"]["sql"], "42,48\n"),
            (
                dist,
                TIMED["emulator"]["cross"].sql,
                "0,475\n1,384\n2,395\n3,300\n4,405\n5,372\n",
            ),
            (dist, "SELECT COUNT(DISTINCT cell_id) FROM t WHERE feature_id=7", "12\n"),
            (
                dist,
                (
                    "SELECT COUNT(*) FROM t a JOIN t b ON a.cell_id=b.cell_id "
                    "WHERE a.feature_id=7 AND b.feature_id=7"
                ),
                "2709\n",
            ),
            (
                dist,
                "SELECT cell_id FROM t WHERE feature_id=8 ORDER BY 1 LIMIT 1",
                "NULL\n",
            ),
            (
                dist,
                "SELECT DISTINCT cell_id FROM t WHERE feature_id=123 ORDER BY 1",
                "",
            ),
            (dist, "SELECT cell_id FROM t WHERE feature_id=7 ORDER BY 1 DESC", None),
            (dist, pair, None),
            (dual, pair.replace("JOIN u", "JOIN t"), None),
            ([*dist, "--right-pin", "/cfg/wrong"], pair, None),
            (dual, pair, "2709\n"),
            (
                [
                    *dual,
                    "--stage-tasks",
                    "2",
                    "--peer-replay",
                    "--peer-timeout-s",
                    "120",
                ],
                pair.replace("COUNT(*)", "COUNT(DISTINCT a.cell_id)"),
                "12\n",
            ),
            (
                [*dist, "--stage-tasks", "1"],
                TIMED["emulator"]["cross"]
                .sql.replace("a.cell_id,COUNT(*) n", "a.cell_id")
                .replace("GROUP BY 1 ORDER BY 1", "ORDER BY 1 LIMIT 3"),
                "0\n0\n0\n",
            ),
            (
                [*dual, "--stage-tasks", "3"],
                pair.replace("COUNT(*)", "DISTINCT a.cell_id") + " ORDER BY 1 LIMIT 3",
                "0\n1\n2\n",
            ),
            (
                [*dual, "--stage-tasks", "2"],
                pair.replace("b.cell_id", "b.value_count"),
                "288\n",
            ),
            (
                dist,
                "SELECT DISTINCT value_count FROM t WHERE feature_id=7 ORDER BY 1",
                "-3\n1\n",
            ),
            (
                dist,
                "SELECT COUNT(DISTINCT value_count) FROM t WHERE feature_id=8",
                "0\n",
            ),
            (dual, pair.replace("COUNT(*)", "a.value_count") + " ORDER BY 1", None),
            (
                [*dist, "--stage-tasks", "1"],
                "SELECT a.cell_id,COUNT(*) n FROM t a JOIN t b ON a.cell_id=b.cell_id "
                "WHERE a.feature_id=7 AND b.feature_id=7 GROUP BY 1 ORDER BY n DESC,1 LIMIT 1",
                "42,2304\n",
            ),
            ([*dual, "--stage-tasks", "1025"], pair, None),
            ([*dual, "--peer-replay", "--attempts", "1"], pair, None),
            (
                [*dist, "--pin", "/cfg/other"],
                pair.replace("JOIN u", "JOIN t"),
                "42709\n",
            ),
            ([*dist, "--reads", "2"], TIMED["emulator"]["cross"].sql, None),
            (dist, "SELECT COUNT(DISTINCT cell_id) FROM t WHERE feature_id=8", "0\n"),
        ]:
            p = subprocess.run(
                [*command, *flags, "-q", sql],
                capture_output=True,
                check=False,
                timeout=90,
            )
            check(
                token.encode() not in p.stderr and pin["run"].encode() not in p.stderr,
                "unexpected private diagnostic",
            )
            if want is None:
                check(
                    p.returncode != 0 and not p.stdout and b"query failed" in p.stderr,
                    "fail closed",
                )
                print("refused with empty stdout", flush=True)
            else:
                check(p.returncode == 0 and p.stdout == want.encode(), "CLI result")
                row = json.loads(p.stderr)
                check(
                    row["answer"]["sha"] == digest(p.stdout)
                    and row["engine"] == "zero"
                    and all(v["put"] == 0 for v in row["traffic"].values()),
                    "CLI stats",
                )
                x = row["exchange"]
                if "--stage-tasks" in flags:
                    size = int(flags[flags.index("--stage-tasks") + 1])
                    check(
                        x["folds"] >= 1
                        and x["peak_window"] <= size
                        and x["folded_tasks"] + x["final_window"] == row["tasks"],
                        "staging in installed CLI",
                    )
                if "--peer-replay" in flags:
                    check(
                        row["replay"]["previous"] == []
                        and row["reserved_storage_gets"]
                        == row["index_gets"] + row["data_gets"],
                        "replay ledger",
                    )
                check(
                    row["known_network_bytes"]
                    == sum(r["rx"] for r in row["traffic"].values())
                    + row["rpc"]["request_bytes"]
                    + row["rpc"]["response_bytes"]
                    + x["peer_bytes"]
                    + x["peer_requests"],
                    "transfer total",
                )
                print(
                    "complete",
                    row["answer"]["rows"],
                    "rows",
                    row["known_network_bytes"],
                    "B",
                    flush=True,
                )


if __name__ == "__main__":
    os.umask(0o077)
    smoke()
