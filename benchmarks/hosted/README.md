# Native Linux comparisons

[Public explorer](https://kamikaz1k.github.io/zeroduck/benchmarks.html) ·
[Primary workload](../single_node/README.md) ·
[Cloud results](../results/hosted/README.md) ·
[Holdout and spacing results](../results/holdout/README.md) ·
[Iceblood analysis](../single_node/ICEBLOOD.md) ·
[Generalization review](../single_node/GENERALIZATION.md)

## Run one study

The GitHub-hosted runner executes native ARM64 programs. Each workflow
runs manually from `master`, with a fresh runner, read-only repository
access and no project secrets. It uploads measurements for review. It
does not update the history or publish a website. Use one command per
study in an authorized checkout.

The primary workflow builds the same [standalone CLI](../../engine/sql/native/README.md)
as the local guest. Only the repeated-request test stages the prompt
helper. The frozen holdout and spacing experiments retain the original
`text` image and its internal argument format.

```sh
gh workflow run benchmarks.yml --ref master
gh workflow run controls.yml --ref master -f experiment=holdout
gh workflow run controls.yml --ref master -f experiment=spacing
```

| Study | Cases | What it measures |
|---|---:|---|
| [Primary](../../.github/workflows/benchmarks.yml) | 50 plus a startup probe | Cold files, cached files, direct native execution on one and four CPUs, four repeated requests and binary sizes. |
| [Holdout](HOLDOUT.md) | 30 | Four statements on new power data written four ways, and two joins across seven layouts. |
| [Spacing](SPACING.md) | 18 | Post-hoc diagnosis on nine synthetic key mappings. This has its own history and VM. |

`ubuntu-24.04-arm` supplies a fresh Linux ARM64 VM. The
[setup](setup.sh) checks the platform and requires 25 GiB free before
downloading. Record and compare the CPU model, kernel, image, actual
affinity and cgroup settings. A hosted runner label alone does not ensure
identical hardware. Treat separate models and the eight-CPU Apple guest
as separate series. Repeated runs on different VMs can change in absolute
time. Use the same-VM, same-query measurements for ratios.

Only the preparation steps fetch data. The primary run recreates 201
local Parquet files with 15.39 GiB of distinct on-disk inputs, including
100 original ClickBench files. Generated projections and the 60 join
fixtures must match their published file hashes. For the holdout, fetch
the public [UCI meter archive](https://doi.org/10.24432/C58K54),
verify its checksum, generate the fixtures and compare against the
[precomputed independent answers](catalog.json). The spacing follow-up
only needs synthetic data. Neither workflow uses R2. During measurement
the timed process group has no external network interface. The results
are local file reads with local temporary writes. Downloads, upload of
receipts and setup are outside the clocks.

## Run rules

- Run [ZeroDuck, DuckDB and Iceblood](../single_node/cases.py) one at a
  time in a transient service limited to CPUs 0–3, a four-CPU quota,
  5 GiB memory and no swap. On the single-core path all descendants
  inherit CPU 0 affinity. The observer runs on the last CPU during
  startup. DuckDB uses 3 GiB internally, Iceblood gets `--memory 3072`,
  ZeroDuck uses its own fixed buffers. Total limits match. Internal
  worker counts and memory consumption can differ.
- Verify actual release archives and executables by SHA-256. Prepare
  data with separate pinned packages. Do not use emulation for timing.
- Start with a small cold-launch check before downloading the large
  dataset. A [first attempt](https://github.com/kamikaz1k/zeroduck/actions/runs/53219390232)
  caught the startup selector also enumerating unavailable join data.
  No score was produced. The collector now opens just the startup case
  for this step. Cold here means Linux verified zero resident file pages
  on the private executable and five-row input. The original shell
  measurements additionally covered relevant scripts.
- Use the [same timers and result checks](../single_node/README.md) on
  both hosts. Cloud sessions retain requests 1, 2, 3 and 4 separately
  with one process per engine, case and round. Each series has six
  rounds. The first request may include pending connection work. The
  second measures a repeat, comparable in protocol to the Apple session.
  The third and fourth can expose different cache admission behavior.
  A timing change alone does not identify which cache is responsible.
- A complete primary run now has 5,292 scored checks. The former
  6,588 included shell startup and an extra four-way comparison with
  the launcher. Keep those historical recordings separate. Report
  startup separately from new processes and continuing sessions.
  Scores sum per-query medians within one suite.
- Missing or incorrect primary results invalidate the run. Preserve
  failed run links and their error context. The separate controlled
  experiments keep unsupported cases, timeouts, errors and answer
  disagreements visible. If a case does not match across all three
  engines, report the status without a speed ranking.

## Verify offline

A Linux x86-64 cloud agent can reproduce all checked results without
downloading the datasets or running the ARM binaries. Use Python 3.12+
and install [the repository's pinned packages](../../tests/requirements.txt).
No large fixtures, VM manager or proof toolchain is necessary for these
direct checks. The complete workspace suite has additional dependencies.

```sh
.venv/bin/python -B benchmarks/single_node/test_single_node.py -v
.venv/bin/python -B benchmarks/single_node/report.py --check
.venv/bin/python -B benchmarks/single_node/cloud.py --check
.venv/bin/python -B benchmarks/single_node/controls.py --check
.venv/bin/python -B benchmarks/single_node/controls.py --spacing --check
.venv/bin/python -B benchmarks/hosted/buckets.py
```

The [bucket model](buckets.py) replays the frozen dimension keys. On a
checkout with the packed reference image, add `--image .build/zeroduck-text`
to check the corresponding AArch64 instruction bytes. This is a local
check, distinct from the unresolved [whole-reader proof](../../verification/README.md).

## Admit a recording and refresh Pages

Use `gh run view RUN_ID` to verify the repository, workflow, commit
and conclusion. Match the run attempt and the recorded checksums to
the build under review. An artifact alone cannot authenticate who ran it.
Download only this project's successful, reviewed jobs. The two
`controls.yml` modes deliberately use different recording directories.

```sh
# Set RUN to the run ID reported by gh. Use a new directory each time.
dest=".build/hosted-import/$RUN"
gh run download "$RUN" -n arm64-results -D "$dest"
.venv/bin/python -B benchmarks/single_node/cloud.py --record "$dest"/export/*.json.gz --run "$RUN"

# For a controls job instead, use its own run ID. Add --spacing for the follow-up.
gh run download "$RUN" -n arm64-controls -D "$dest"
.venv/bin/python -B benchmarks/single_node/controls.py --record "$dest/controls.json" --run "$RUN"
```

The import verifies answers, order, inputs and limits before admitting a
recording, then recreates its report. Run the offline checks above. Review
the host, all failures, and any changes in engine release or protocol
before using a new run to claim progress. The two diagnostic protocols
pin the original image for replication. Version a new protocol before
using them to test a different build.

The public static site is the root of the `gh-pages` branch in a separate
worktree. Use the existing worktree when available. From `master` run

```sh
.venv/bin/python -B benchmarks/single_node/pages.py ../zeroduck-site
.venv/bin/python -B benchmarks/single_node/pages.py ../zeroduck-site --check
```

The page reads `benchmark-data.js` from its own directory. This file is
generated from the same archived receipts used for offline verification.
Keep the old recordings. Commit reviewed evidence on `master` and the
updated static assets on `gh-pages`. Check the public page after deployment.
