"""One private, disposable EKS Distro node in kind. No managed cluster."""

import json
import subprocess
import time

from lab import LAB, NS, image, kubectl, lab_id, origin, run, secret
from r2_pages import check, encode, integer

APP = "indexed-reader"
MATCH = {"app": APP}

# Only the disposable benchmark deployment installs this fault barrier.
# A local kubectl exec can arm it once. No request can ask for it.
TEST_SERVER = """
from pathlib import Path
import time, pod
real = pod.handler
def reply(event, context):
    result = real(event, context)
    marker = Path('/tmp/hold-test-reply')
    if marker.exists() and 'receipt' in result:
        marker.rename('/tmp/finished-test-task')
        time.sleep(35)
    return result
pod.handler = reply
pod.serve()
"""


def resources(n):
    integer(n, 1, 16)
    ns = {
        "apiVersion": "v1",
        "kind": "Namespace",
        "metadata": {"name": NS, "labels": {"pod-security.kubernetes.io/enforce": "restricted"}},
    }
    local = {"name": APP, "namespace": NS}
    auth = {
        "apiVersion": "v1",
        "kind": "Secret",
        "metadata": local,
        "type": "Opaque",
        "stringData": {"token": secret()},
    }
    worker = {
        "name": "reader",
        "image": image(),
        "imagePullPolicy": "Never",
        "command": ["/var/lang/bin/python", "-B", "-c", TEST_SERVER],
        "workingDir": "/var/task",
        "ports": [{"containerPort": 8080}],
        "env": [
            {"name": "ZD_ORIGIN", "value": encode(origin(worker=True)).decode()},
            {"name": "ZD_CONTROLS", "value": "1"},
            {
                "name": "ZD_WORKER_TOKEN",
                "valueFrom": {"secretKeyRef": {"name": APP, "key": "token"}},
            },
        ],
        "readinessProbe": {
            "httpGet": {"path": "/ready", "port": 8080},
            "periodSeconds": 2,
            "timeoutSeconds": 1,
            "failureThreshold": 3,
        },
        "securityContext": {
            "readOnlyRootFilesystem": True,
            "allowPrivilegeEscalation": False,
            "capabilities": {"drop": ["ALL"]},
        },
        "resources": {
            "requests": {"cpu": "100m", "memory": "96Mi", "ephemeral-storage": "16Mi"},
            "limits": {"cpu": "1", "memory": "640Mi", "ephemeral-storage": "400Mi"},
        },
        "volumeMounts": [{"name": "scratch", "mountPath": "/tmp"}],
    }
    pod = {
        "automountServiceAccountToken": False,
        "enableServiceLinks": False,
        "terminationGracePeriodSeconds": 20,
        "securityContext": {
            "runAsNonRoot": True,
            "runAsUser": 10001,
            "runAsGroup": 10001,
            "seccompProfile": {"type": "RuntimeDefault"},
        },
        "containers": [worker],
        "volumes": [{"name": "scratch", "emptyDir": {"sizeLimit": "340Mi"}}],
    }
    if (LAB / "worker-id").exists():
        pod["topologySpreadConstraints"] = [
            {
                "maxSkew": 1,
                "topologyKey": "kubernetes.io/hostname",
                "whenUnsatisfiable": "DoNotSchedule",
                "labelSelector": {"matchLabels": MATCH},
            }
        ]
    deployment = {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": local,
        "spec": {
            "replicas": n,
            "selector": {"matchLabels": MATCH},
            "template": {"metadata": {"labels": MATCH}, "spec": pod},
        },
    }
    service = {
        "apiVersion": "v1",
        "kind": "Service",
        "metadata": local,
        "spec": {
            "type": "NodePort",
            "selector": MATCH,
            "ports": [{"port": 8080, "targetPort": 8080, "nodePort": 30129}],
        },
    }
    return [ns, auth, deployment, service]


def ready(n):
    start = time.monotonic_ns()
    kubectl("rollout", "status", "deployment/" + APP, "--timeout=115s")
    for _ in range(120):
        data = json.loads(
            kubectl(
                "get",
                "endpointslice",
                "-l",
                "kubernetes.io/service-name=" + APP,
                "-o",
                "json",
            )
        )
        pods = [
            e["targetRef"]["name"]
            for part in data["items"]
            for e in part.get("endpoints", [])
            if e["conditions"]["ready"] and not e["conditions"].get("terminating")
        ]
        if len(pods) == n:
            return pods, time.monotonic_ns() - start
        time.sleep(0.25)
    raise RuntimeError("pod service not ready")


def load_node(suffix):
    cluster = lab_id()
    node = cluster + "-" + suffix
    check(
        run(
            "docker",
            "inspect",
            "--format",
            '{{index .Config.Labels "io.x-k8s.kind.cluster"}}',
            node,
        )
        == cluster,
        "local kind only",
    )
    kubectl("get", "node", node)
    # This EKS-D node ships containerd config v4. kind v0.30's image
    # loader only understands v2/v3. Stream into the same node's CRI store.
    ctr = ["docker", "exec", "-i", node, "ctr", "--namespace=k8s.io", "images"]
    if "docker.io/library/" + image() not in run(*ctr, "ls", "-q").splitlines():
        with subprocess.Popen(["docker", "save", image()], stdout=subprocess.PIPE) as src:
            subprocess.run(
                [*ctr, "import", "--platform", "linux/arm64", "-"],
                stdin=src.stdout,
                check=True,
                timeout=250,
                stdout=subprocess.DEVNULL,
            )
            check(src.wait(timeout=20) == 0, "worker export failed")


def deploy(n):
    for suffix in ["worker", "worker2"] if (LAB / "worker-id").exists() else ["control-plane"]:
        load_node(suffix)
    for resource in resources(n):
        kubectl("apply", "-f", "-", data=encode(resource))
    ready(n)


def scale(n):
    integer(n, 1, 16)
    start = time.monotonic_ns()
    kubectl("scale", "deployment/" + APP, f"--replicas={n}")
    pods, _ = ready(n)
    return pods, time.monotonic_ns() - start
