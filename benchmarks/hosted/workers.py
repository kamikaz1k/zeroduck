"""Count child processes in two separate, untimed calls to each ZeroDuck image."""
from hashlib import sha256
from pathlib import Path
from subprocess import Popen, PIPE, run
from time import monotonic, sleep

ROOT = Path(__file__).resolve().parents[2]
BENCH = ROOT / "benchmarks"


def select(path, label):
    row, = [line for line in (BENCH/path).read_text().splitlines() if line.startswith(label+"\t")]
    return row.split("\t")[1:]


def sample(reader, sql, dimension, files, digest):
    argv = [ROOT/".build/binset"/reader, "--sql", sql, "", dimension, *files]
    # Both results are a single short CSV line. Do this after all timings.
    with Popen(argv, stdout=PIPE, cwd="/store/parquet") as process:
        # Some kernels omit /proc/<pid>/task/<pid>/children. Use procps to
        # select only the direct children of this process by parent PID.
        peak = 0
        deadline = monotonic() + 120
        while process.poll() is None:
            children = run(["ps", "--ppid", str(process.pid), "-o", "pid="],
                           stdout=PIPE, check=False)
            assert children.returncode in (0, 1)
            peak = max(peak, len(children.stdout.split()))
            if monotonic() > deadline:
                process.kill()
                raise TimeoutError(reader)
            sleep(.001)
        output, _ = process.communicate(timeout=5)
        assert process.returncode == 0 and sha256(output).hexdigest() == digest
        return peak


def main():
    sql, paths = select("results/sql/archive.tsv", "google100")
    expected, _ = select("sql/cases.tsv", "google100")
    kind, dim, join = select("sql/joins/cases.tsv", "clickbench")
    assert kind == "hits" and len(paths.split()) == 100
    dimfile = ROOT / ".build/stage" / (dim+".parquet")
    answers = dict(line.split() for line in (BENCH/"sql/joins/answers.txt").read_text().splitlines())
    print("reader,case,peak_children")
    for reader, cap in [("sql-compact", 8), ("sql-four", 4)]:
        for case, query, dimension, digest in [("google100", sql, "", expected),
                                              ("clickbench", join, dimfile, answers["clickbench"])]:
            count = sample(reader, query, dimension, paths.split(), digest)
            print(reader, case, count, sep=",", flush=True)
            assert count == cap, (reader, case, count)


if __name__ == "__main__":
    main()
