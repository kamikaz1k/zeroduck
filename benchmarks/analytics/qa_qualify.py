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
    print("CLI result, stats and no output on failure confirmed")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
