"""Stage the existing local CELLxGENE study for the read-only VM mount."""

import argparse
import os
import shutil
from pathlib import Path

from r2_pages import Directory, Local, check, read_ticket

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--study", type=Path, default=Path(".build/remote-stream"))
    p.add_argument("--source", type=Path, default=Path(".build/census/stage-large1/closed"))
    p.add_argument("--out", type=Path, default=Path(".build/vm-input/sg-real"))
    a = p.parse_args()
    local = a.study / "local"
    d = Directory(Local(local / "objects", a.source), read_ticket(local / "pin"))
    objects = {f.name for f in a.source.iterdir() if f.is_file()}
    check(
        d.count == len(objects) == 45 and {d.locate(i)[0].sha for i in range(d.count)} == objects,
        "the independent physical inventory differs from the prepared snapshot",
    )
    a.out.mkdir()
    shutil.copyfile(local / "pin", a.out / "pin")
    shutil.copyfile(a.study / "reference.json", a.out / "reference.json")
    shutil.copytree(local / "objects", a.out / "objects")
    target = a.out / "data"
    target.mkdir()
    for name in objects:
        os.link(a.source / name, target / name)
    print("Staged 45 local data links and a private index for the read-only VM.")
