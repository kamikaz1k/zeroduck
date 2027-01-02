"""One guest process for the offline native, catalog and CLI regressions."""

import json
import subprocess
import sys
from pathlib import Path

import qa_codec_guest
import qa_guest
import qa_index_guest
import qa_join_guest
import qa_key_guest
import qa_protocol_guest
import qa_values_guest
from qa_oracle import compare, parse


def main(root, folder):
    if not __debug__:
        raise RuntimeError("qualification requires assertions")
    qa_guest.main(root, folder)
    qa_codec_guest.main(root, folder)
    qa_key_guest.main(root, folder)
    qa_index_guest.main(root, folder)
    qa_protocol_guest.main(root, folder)
    qa_values_guest.main(root, folder)
    qa_join_guest.main(root, folder)
    case = json.loads((folder / "tests.json").read_bytes())["cases"][0]
    args = [
        sys.executable,
        "-B",
        "-S",
        str(Path(__file__).with_name("qa_cli.py")),
        "--pin",
        folder / "pin.json",
        "--native-dir",
        root,
        "--objects",
        folder / "objects",
        "--stats",
        "--groups",
        "16",
        "-q",
    ]

    def invoke(query):
        return subprocess.run([*args, query], capture_output=True, timeout=30, check=False)

    live = invoke(case["sql"])
    assert live.returncode == 0 and json.loads(live.stderr)["pruned"], live.stderr
    compare(parse(live.stdout, case["types"]), case)
    invalid = invoke("select nonexistent from sales")
    assert invalid.returncode == 2 and not invalid.stdout and b"invalid" in invalid.stderr
    total = invoke("select count(*) from sales")
    hit = invoke("select count(*) from sales where account=1")
    assert total.returncode == hit.returncode == 0 and total.stdout and hit.stdout
    for statement, expected in (
        ("select " + ",".join(["count(*)"] * 257) + " from sales", b",".join([total.stdout.strip()] * 257) + b"\n"),
        ("select count(*) from sales where " + " and ".join(["account=1"] * 4097), hit.stdout),
        ("select count(*) from sales where account in (" + ",".join(["1"] * 8193) + ")", hit.stdout),
        ("select SUM(" + "+".join(["account"] * 2049) + ") from sales", invoke("select SUM(account*2049) from sales").stdout),
    ):
        expanded = invoke(statement)
        assert expected and expanded.returncode == 0 and expanded.stdout == expected, expanded.stderr
    for limit, statement in (
        (b"1024 nested", "select " + "(" * 1025 + "account" + ")" * 1025 + " from sales"),
    ):
        rejected = invoke(statement)
        assert rejected.returncode == 2 and not rejected.stdout and limit in rejected.stderr, rejected.stderr
    args[args.index("--pin") + 1] = folder / "answer.json"
    live = invoke("select s from sales")
    assert live.returncode == 0 and len(live.stdout) == (8 << 20) + 1, live.stderr
    assert json.loads(live.stderr)["output_spill"] == 1
    for flag, limit in (("--output-mib", "8"), ("--scratch-mib", "0"), ("--partial-mib", "4")):
        failed = subprocess.run([*args[:-1], flag, limit, "-q", "select s from sales"],
                                capture_output=True, timeout=20, check=False)
        assert failed.returncode == 2 and not failed.stdout and b"capacity" in failed.stderr, failed.stderr
    print("CLI result, stats and no output on failure confirmed")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
