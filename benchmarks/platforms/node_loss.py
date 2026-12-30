"""Two local EKS Distro workers. Stop only a recorded lab node with a reply in flight."""

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor

from lab import LAB, NS, kubectl, lab_id, run
from lab_kube import APP, MATCH, ready
from laboratory import guard
from native_lab import coordinator
from r2_pages import check, encode, hexword
from trials import scenario, summarize


def ensure_nodes():
    name = lab_id()
    nodes = []
    for suffix in ("worker", "worker2"):
        node = name + "-" + suffix
        ident = hexword((LAB / (suffix + "-id")).read_text())
        info = run(
            "docker",
            "inspect",
            "--format",
            '{{.Id}} {{index .Config.Labels "io.x-k8s.kind.cluster"}} {{index .Config.Labels "io.x-k8s.kind.role"}}',
            node,
        )
        check(info == ident + " " + name + " worker", "wrong test cluster")
        nodes.append((node, ident))
    return nodes


def route():
    service = {
        "apiVersion": "v1",
        "kind": "Service",
        "metadata": {"name": APP + "-per-node", "namespace": NS},
        "spec": {
            "type": "NodePort",
            "selector": MATCH,
            "externalTrafficPolicy": "Local",
            "ports": [{"port": 8080, "targetPort": 8080, "nodePort": 30130}],
        },
    }
    kubectl("apply", "-f", "-", data=encode(service))


def members(nodes):
    pods, _ = ready(2)
    items = json.loads(kubectl("get", "pods", "-l", "app=" + APP, "-o", "json"))["items"]
    owners = {
        p["spec"]["nodeName"]: p["metadata"]["name"] for p in items if p["metadata"]["name"] in pods
    }
    check(
        len(owners) == 2 and set(owners) == {n for n, _ in nodes},
        "expected one ready reader per node",
    )
    fmt = '{{with index .NetworkSettings.Networks "' + lab_id() + '"}}{{.IPAddress}}{{end}}'
    return [
        (owners[node], ident, run("docker", "inspect", "--format", fmt, ident))
        for node, ident in nodes
    ]


def trial(driver, engine, instances, stop):
    # One file per task so that the surviving endpoint must take later waves.
    spec, answer = scenario("pin1", "winner", engine, 2, batch=1)
    request = {"nodes": [s[2] for s in instances], "spec": spec}
    pod, ident, _ = instances[0]

    def query():
        row = driver.mix(request)
        check(not row["scan"] and row["answer"] == answer, "changed query answer")
        item = summarize("pod", "pin1", "winner", spec, row, row["rpc"])
        item["reservations"] = row["reservations"]
        return item

    clean = query()
    check(clean["rpc"]["instances"] == 2 and not clean["retries"], "check both node routes")
    print(engine, "clean", clean["tasks"], "tasks across two nodes", flush=True)
    if not stop:
        return
    kubectl(
        "exec",
        pod,
        "--",
        "/var/lang/bin/python",
        "-c",
        "from pathlib import Path; Path('/tmp/hold-test-reply').touch()",
    )
    halted = False
    try:
        with ThreadPoolExecutor(1) as executor:
            before = time.monotonic_ns()
            result = executor.submit(query)
            status = kubectl(
                "exec",
                pod,
                "--",
                "/var/lang/bin/python",
                "-c",
                "from pathlib import Path\nimport time\nfor i in range(50):\n"
                " if Path('/tmp/finished-test-task').exists():print('held');break\n time.sleep(.05)",
            )
            check(status == "held" and not result.done(), "no blocked reply")
            cutoff = time.monotonic_ns()
            # The exact ID and both kind labels were checked when opening the experiment.
            check(ident in [i for _, i in ensure_nodes()], "unexpected node")
            run("docker", "stop", "-t", "1", ident)
            halted = True
            check(
                run("docker", "inspect", "--format", "{{.State.Running}}", ident) == "false",
                "node still active",
            )
            measured = result.result(timeout=45)
            after = time.monotonic_ns()
        held = measured["reservations"]
        check(
            measured["retries"] == 1
            and held["held_slots"] == 1
            and held["peak_slots"] == 2
            and measured["tasks"] == clean["tasks"]
            and measured["plan_sha"] == clean["plan_sha"]
            and held["held_bytes"] == measured["charged_bytes"] - clean["charged_bytes"] > 0,
            "wrong node-loss accounting",
        )
        if engine == "zero":
            check(measured["partial_sha"] == clean["partial_sha"], "wrong node-loss partials")
        print(
            engine,
            "recovered in",
            round((after - cutoff) / 1e6),
            "ms incl stop and retry,",
            held["held_bytes"],
            "lost range bytes charged",
            flush=True,
        )
        return {
            "clean": clean,
            "recovered": measured,
            "setup_ns": cutoff - before,
            "recovery_ns": after - cutoff,
        }
    finally:
        if halted:
            run("docker", "start", ident)


def main(stop):
    guard()
    nodes = ensure_nodes()
    route()
    time.sleep(2)
    with coordinator(2) as reader:
        for i, engine in enumerate(("zero", "duckdb")):
            path = LAB / ("node-loss-" + engine + ".json")
            if stop and path.exists():
                continue
            members_now = members(nodes if i == 0 else nodes[::-1])
            report = trial(reader, engine, members_now, stop)
            if stop:
                with path.open("xb") as f:
                    f.write(encode(report) + b"\n")
                # Require two distinct working nodes again before the next test.
                kubectl("wait", "--for=condition=Ready", "nodes", "--all", "--timeout=90s")
                ready(2)
                time.sleep(3)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stop-lab-node", action="store_true")
    main(p.parse_args().stop_lab_node)
