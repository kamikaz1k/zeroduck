"""Stage the same Linux ARM64 worker for a command or an importable handler."""

import argparse
import hashlib
import shutil
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

BENCH = Path(__file__).resolve().parents[1]
FILES = (
    "scatter/worker.py",
    "scatter/native.py",
    "scatter/entry.py",
    "scatter/scatter_limits.py",
    "remote_stream/runtime.py",
    "remote_stream/r2_pages.py",
    "movielens/project_footer.py",
)


def stage(out):
    out.mkdir(parents=True)
    for name in FILES:
        shutil.copyfile(BENCH / name, out / Path(name).name)
    shutil.copyfile(BENCH.parent / ".build/vm-input/remote/partial", out / "partial")
    (out / "partial").chmod(0o755)
    rows = []
    for item in sorted(out.iterdir()):
        rows.append(hashlib.sha256(item.read_bytes()).hexdigest() + "  " + item.name + "\n")
    (out / "SHA256SUMS").write_text("".join(rows))


def archive(directory, path):
    # A root-level handler and an executable ELF in a reproducible Unix ZIP.
    # Keep the archive separate so it cannot include itself or fresh files.
    with ZipFile(path, "x") as packed:
        for name in sorted(["partial", "SHA256SUMS", *(Path(f).name for f in FILES)]):
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = (0o100755 if name == "partial" else 0o100644) << 16
            packed.writestr(entry, (directory / name).read_bytes(), compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("--zip", type=Path, help="Also write a new worker ZIP outside the staging folder")
    a = p.parse_args()
    if a.zip and a.zip.resolve().is_relative_to(a.directory.resolve()):
        p.error("Choose a ZIP path outside the staging folder")
    stage(a.directory)
    if a.zip:
        archive(a.directory, a.zip)
