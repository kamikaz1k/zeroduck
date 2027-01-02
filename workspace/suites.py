"""The runnable index. No shell parsing or live object-store jobs."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Check:
    key: str
    group: str
    what: str
    command: str
    needs: tuple[str, ...] = ()
    receipt: str = ""


# Commands are split into argv *before* expanding {out}. Paths are relative
# to the repository root. The saved reference files are never output targets.
PY = ".venv/bin/python -B"
STD = "python3 -B -S"
BUILD = ("layout",)
SOLVERS = ("tools",)
VM = ("vm", "layout")
CHANNEL_TESTS = {"remote-protocol", "remote-physical", "ice-publication", "replay", "index-tests"}
CHECKS = [
    Check("facts", "audit", "Reader defaults, proof controls, capability page", f"{STD} workspace/facts.py"),
    Check(
        "sql-conformance", "audit", "Select the SQL test runtime from the ELF target and host architecture",
        f"{STD} tests/sql/test_conformance.py -v",
    ),
    Check(
        "analytics-capacity",
        "audit",
        "Verify the three-engine boundary matrix, fallback resources and review register",
        f"{STD} benchmarks/analytics/test_capacity.py -v",
    ),
    Check(
        "analytics-report",
        "audit",
        "Recompute analytical benchmark pairs, resource profiles and dashboard values",
        f"{STD} benchmarks/analytics/test_receipt.py -v",
    ),
    Check(
        "workspace",
        "audit",
        "Detect drift, skipped checks and mismatched receipts",
        f"{STD} workspace/test_workspace.py -v",
    ),
    Check(
        "roadmap",
        "audit",
        "Roadmap, dependencies, references and exports",
        f"{STD} benchmarks/movielens/test_roadmap.py -v",
    ),
    Check(
        "sql-archive", "audit", "Local SQL and join result archive", f"{STD} benchmarks/sql/joins/compact.py"
    ),
    Check(
        "tpch-archive", "audit", "TPC-H sample and lookup archive", f"{STD} benchmarks/tpch/report.py --check"
    ),
    Check(
        "spill-archive",
        "audit",
        "Spill timings and dashboard",
        f"{STD} benchmarks/stream/report.py --check-dashboard",
    ),
    Check(
        "remote-archive",
        "audit",
        "R2 trials and dashboard",
        f"{STD} benchmarks/remote_stream/report.py --check-dashboard",
    ),
    Check(
        "report-controls",
        "audit",
        "Reject damaged benchmark records",
        f"{STD} benchmarks/remote_stream/test_report.py -v",
    ),
    Check(
        "scatter-report",
        "audit",
        "Verify S13 against DuckDB, original masks, limits and dashboard",
        f"{STD} benchmarks/scatter/report.py --check-dashboard",
    ),
    Check(
        "scatter-controls",
        "audit",
        "Reject incomplete local comparisons and chart drift",
        f"{STD} benchmarks/scatter/test_report.py -v",
    ),
    Check(
        "elastic-report",
        "audit",
        "Check S14 and S12 plans, R2 traffic, recovery and dashboard against saved observations",
        f"{STD} benchmarks/elastic/audit.py --check-dashboard",
    ),
    Check(
        "elastic-controls",
        "audit",
        "Reject missing requests, incorrect answers, mixed profiles and stale dashboard data",
        f"{STD} benchmarks/elastic/test_audit.py -v",
    ),
    Check(
        "elastic-protocol",
        "audit",
        "Exercise disk and R2 checkpoint ownership, attempts, limits and recovery offline",
        f"{STD} benchmarks/elastic/test_protocol.py -v",
    ),
    Check(
        "elastic-binding",
        "audit",
        "Verify only pinned input reads can reach the default R2 binding",
        "node benchmarks/elastic/test_read_binding.mjs",
    ),
    Check(
        "pool-report",
        "audit",
        "Check Lambda emulator and EKS Distro trials, sizing, faults and diagram values",
        f"{STD} benchmarks/platforms/evidence.py --check-dashboard",
    ),
    Check(
        "peer-protocol",
        "audit",
        "Check partition identity, owner coverage, resource caps and retry fencing",
        f"{STD} benchmarks/platforms/test_exchange.py -v",
    ),
    Check(
        "ice-report",
        "audit",
        "Check physical inventory, update lag, paired reads and dashboard against the archived ledger",
        f"{STD} benchmarks/platforms/writer_evidence.py",
    ),
    Check(
        "rounds-protocol",
        "audit",
        "Check staged coverage, input sides, delayed release, compression limits and recovery",
        f"{STD} benchmarks/platforms/test_rounds.py -v",
    ),
    Check(
        "capacity-protocol",
        "audit",
        "Check admission, stale replies, retirement and bounded range scheduling",
        f"{STD} benchmarks/platforms/test_membership.py -v",
    ),
    Check(
        "capacity-report",
        "audit",
        "Recompute paired read, network and recovery metrics and reject inconsistent receipts",
        f"{STD} benchmarks/platforms/test_capacity_receipts.py -v",
    ),
    Check(
        "mirror-storage",
        "audit",
        "Check mirror isolation, digest reuse, capacity, rollback and teardown without Docker",
        f"{STD} benchmarks/platforms/test_mirror.py -v",
    ),
    Check(
        "spill-protocol",
        "audit",
        "Check disk caps, expiry, final streams, digest failures and cancelled attempts",
        f"{STD} benchmarks/platforms/test_spill.py -v",
    ),
    Check(
        "spill-report",
        "audit",
        "Verify matched SQL results, memory caps, local disk traffic and read-only object requests",
        f"{STD} benchmarks/platforms/external_evidence.py",
    ),
    Check(
        "rounds-report",
        "audit",
        "Verify staged reads, complete SQL answers, identical resources, recovery and message bytes",
        f"{STD} benchmarks/platforms/round_evidence.py",
    ),
    Check(
        "peer-report",
        "audit",
        "Verify paired one, two and four reducer results and the measured dashboard",
        f"{STD} benchmarks/platforms/exchange_evidence.py",
    ),
    Check(
        "relation-report",
        "audit",
        "Check distributed SQL results, operator bindings, identical limits, retries and network bytes",
        f"{STD} benchmarks/platforms/relation_evidence.py",
    ),
    Check(
        "pool-protocol",
        "audit",
        "Check request bounds, range assignment, slot leases, retries and concurrency budgets",
        f"{STD} benchmarks/platforms/test_pool.py -v",
    ),
    Check(
        "pool-sharing",
        "audit",
        "Check overlapping queries, admission, shared budgets, fairness and lease cleanup",
        f"{STD} benchmarks/platforms/test_shared.py -v",
    ),
    Check(
        "pool-budget",
        "audit",
        "Single-writer pool ledger, kill boundaries, changed limits and failed disk updates",
        f"{STD} benchmarks/platforms/test_budget.py -v",
    ),
    Check(
        "pool-budget-report",
        "audit",
        "Ledger restarts, two sets of 896 local answers, request counts and dashboard figures",
        f"{STD} benchmarks/platforms/budget_trials.py --check-dashboard",
    ),
    Check(
        "pool-controls",
        "audit",
        "Reject incomplete trials, incorrect answers, unpaired access and false cost claims",
        f"{STD} benchmarks/platforms/test_evidence.py -v",
    ),
    Check(
        "tools",
        "build",
        "Pinned packer, prover, solvers and Python packages",
        f"{PY} workspace/environment.py",
    ),
    Check("layout", "build", "Build positional and SQL readers, check memory maps", "bash tests/layout.sh"),
    Check(
        "adaptive-report", "audit",
        "Verify matched answers, trial order, capacity boundaries and strategy timings",
        f"{STD} benchmarks/single_node/adaptive_report.py",
    ),
    Check(
        "partitioned-report", "audit",
        "Recheck native spill, startup, wider plan boundaries, balanced runs and comparison controls",
        f"{STD} benchmarks/single_node/test_partitioned_report.py -v",
    ),
    Check(
        "external-report", "audit",
        "Replay all native SQL spill receipts and reject broken comparisons",
        f"{STD} benchmarks/single_node/external_report.py",
    ),
    Check(
        "external-audit-tests", "audit",
        "Reject wrong, unbalanced or incomplete native spill receipts",
        f"{STD} benchmarks/single_node/test_external_report.py",
    ),
    Check(
        "single-node",
        "build",
        "Check startup page residency, SQL answers and three-engine single-node timings",
        f"{PY} benchmarks/single_node/test_single_node.py -v",
        ("tools",),
    ),
    Check(
        "analytics-layout",
        "build",
        "Pack analytical SQL, audit image pins, branch targets and memory layout",
        "bash engine/sql/analytics/build.sh",
    ),
    Check(
        "analytics-keys", "build", "Guarded comparisons, memo collisions and independent worker labels",
        f"{PY} tests/sql/analytics_keys.py", ("tools", "analytics-layout"),
    ),
    Check(
        "mirror-generation",
        "build",
        "Regenerate the 4,097-file fixture in memory and check all file spans and posting boundaries",
        f"{PY} benchmarks/platforms/mirror_fixture.py",
        ("tools",),
    ),
    Check(
        "variants",
        "build",
        "Historical join layouts and corruption controls",
        "bash tests/sql/layout.sh --stages",
        BUILD,
    ),
    Check(
        "images",
        "build",
        "Match actual ELF bytes to archived CPU instruction claims",
        f"{STD} workspace/facts.py --images",
        BUILD,
    ),
    Check("wide-build", "build", "Pack 64-bit index study", "bash benchmarks/tpch/pack.sh"),
    Check(
        "wide-layout",
        "build",
        "64-bit index layouts and pins",
        f"{PY} benchmarks/tpch/layout.py",
        ("wide-build",),
    ),
    Check(
        "sql-plans",
        "build",
        "Emulate SQL plan selection",
        f"{PY} tests/sql/check_plans.py --reader .build/zeroduck-shared",
        ("tools", "layout"),
    ),
    Check(
        "text-copy", "build", "Bounded Zstandard copies and four unsafe mutations",
        f"{PY} tests/sql/text_copy.py", ("tools", "layout"),
    ),
    Check(
        "text-offsets", "build", "Hybrid dictionary IDs, PLAIN queues and numeric gather exits",
        f"{PY} tests/sql/text_offsets.py", ("tools", "layout"),
    ),
    Check(
        "text-plans", "build", "Check plans in the packed text image",
        f"{PY} tests/sql/check_plans.py --reader .build/zeroduck-text", ("tools", "layout"),
    ),
    Check(
        "stream-io",
        "build",
        "Emulate short, interrupted and failed local I/O",
        f"{PY} verification/stream_io.py .build/zeroduck-stream --save {{out}}/stream-io.json",
        ("tools", "layout"),
        "stream/io.json",
    ),
    Check(
        "remote-io",
        "build",
        "Emulate remote file handoff and failure",
        f"{PY} verification/remote_io.py --save {{out}}/remote-io.json",
        ("tools", "layout"),
        "remote_stream/reader-io.json",
    ),
]

for stage in ("plans", "range", "attributes", "worker"):
    CHECKS.append(
        Check(
            "join-" + stage,
            "build",
            "Join " + stage + " emulation",
            f"{PY} tests/sql/check_join_{stage}.py --reader .build/zeroduck-shared",
            ("tools", "layout"),
        )
    )
    CHECKS.append(
        Check(
            "sparse-join-" + stage,
            "build",
            "Sparse join " + stage + " emulation",
            f"{PY} tests/sql/check_join_{stage}.py --reader .build/zeroduck-sparse",
            ("tools", "layout"),
        )
    )

CHECKS.append(Check("sparse-hash", "build", "Check six hash sites, distribution and wrapped group references",
                    f"{PY} tests/sql/check_sparse.py", ("tools", "layout")))
for reader in ("adaptive","external"):
    for stage in ("plans", "range", "attributes", "worker"):
        CHECKS.append(Check(f"{reader}-join-{stage}", "build", f"{reader.title()} join {stage} emulation",
                            f"{PY} tests/sql/check_join_{stage}.py --reader .build/zeroduck-{reader}",
                            ("tools", "layout")))
    CHECKS.extend((
        Check(f"{reader}-plans","build","Verify SQL binding, page eligibility and scheduling",
              f"{PY} tests/sql/check_plans.py --reader .build/zeroduck-{reader}",("tools","layout")),
        Check(f"{reader}-hash","build","Recheck inherited join probes and wrapped references",
              f"{PY} tests/sql/check_sparse.py --reader .build/zeroduck-{reader}",("tools","layout")),
    ))
CHECKS.extend((
    Check("adaptive-paths","build","Trace strategy choices, sort parity, replay, overflow and window partitioning",
          f"{PY} tests/sql/check_adaptive.py",("tools","layout")),
    Check("external-paths","build","Check sorted runs, NULLs, tournaments, I/O faults and capacity replay",
          f"{PY} tests/sql/check_external.py",("tools","layout")),
    Check("native-argv", "build", "Check the standalone Linux CLI and exact SQL entry arguments",
          f"{PY} tests/sql/test_native_argv.py -v", ("tools","layout")),
    Check("native-overflow", "build", "Check parallel spill reservations, retry races and partial I/O",
          f"{PY} tests/sql/test_incremental.py -v", ("tools","layout")),
))

# Run both SMT solvers on the archived contracts, including refutations.
# Missing proofs and verifier refusals must remain visible in the evidence.
PROOFS = [
    (
        "analytics",
        "Posting masks, Zstandard match bounds, dictionary slots, text tags, aggregates and NULL logic",
        "verification/analytics_proofs.py --save",
        "partitioned/analytics-proofs.json",
    ),
    (
        "native-spill",
        "Spill arithmetic, partition routing and long IN probes in both local readers",
        "verification/native_proofs.py --save",
        "partitioned/native-proofs.json",
    ),
    (
        "frontend",
        "Original SQL slices and NULL controls",
        "verification/sql.py --with-emulation --out",
        "sql/release-proofs.json",
    ),
    (
        "joins",
        "Shared join kernels",
        "verification/joins.py --shared --with-emulation --out",
        "sql-compact/checks/shared-proof.json",
    ),
    (
        "sparse",
        "Join kernels including both sparse probes and the group reference store index",
        "verification/joins.py --sparse --with-emulation --out",
        "sql-compact/checks/sparse-proof.json",
    ),
    (
        "adaptive",
        "Direct SQL radix buffers, join strategies, window advancement and aggregate merging",
        "verification/joins.py --adaptive --with-emulation --out",
        "adaptive/proof.json",
    ),
    (
        "external-sql",
        "Direct SQL including distinct counts, cursor bounds, NULLs, grouping and joins",
        "verification/joins.py --external --with-emulation --out",
        "external/proof.json",
    ),
    (
        "buffer",
        "Shared scheduler, CSV and Snappy slices",
        "benchmarks/sql/joins/profile/prove.py .build/zeroduck-shared",
        "sql-compact/checks/shared-buffer.json",
    ),
    (
        "stream",
        "Streaming counter and merge contracts",
        "verification/stream_proofs.py --save",
        "stream/proofs.json",
    ),
    (
        "remote",
        "Remote planner and reader contracts",
        "verification/remote_stream.py --save",
        "remote_stream/proofs.json",
    ),
    (
        "scatter",
        "Worker and gatherer arithmetic and memory contracts",
        "verification/scatter.py --save",
        "scatter/proofs.json",
    ),
    (
        "exchange",
        "Peer hash ownership, bucket offsets and cursor positions",
        "verification/exchange.py --save",
        "scatter/exchange-proofs.json",
    ),
    (
        "relations",
        "Join count arithmetic, shared cursor and decimal overflow checks",
        "verification/relations.py --save",
        "scatter/relations-proofs.json",
    ),
    (
        "disk-merge",
        "Bounded frame, heap slots, page cursor and count overflow predicates",
        "verification/disk_merge.py --save",
        "scatter/disk-merge-proofs.json",
    ),
    (
        "writer",
        "Index extraction and membership",
        "verification/index_creation.py --save",
        "census/index_creation.json",
    ),
    (
        "selector",
        "Earlier index planner",
        "verification/index_protocol.py --save",
        "census/index_protocol.json",
    ),
    (
        "wide",
        "64-bit key and directory arithmetic",
        "verification/index_wide.py --save",
        "tpch/wide-proof.json",
    ),
]
for key, what, script, receipt in PROOFS:
    needs = ("tools", "layout") if key in ("frontend", "joins", "sparse", "adaptive", "external-sql", "buffer") else SOLVERS
    CHECKS.append(Check(key, "proofs", what, f"{PY} {script} {{out}}/{key}.json", needs, receipt))

CHECKS.append(Check("model-adaptive", "proofs", "Check commit and retry, matching pairs, sorting and sum range",
                    f"{PY} verification/adaptive_model.py --save {{out}}/model-adaptive.json",
                    SOLVERS, "adaptive/model.json"))
CHECKS.append(Check("model-external", "proofs", "Check member union, sort order, live-file limits and failure priority",
                    f"{PY} verification/external_model.py --save {{out}}/model-external.json",
                    SOLVERS, "external/model.json"))

for model in ("publication", "catalog", "lineage", "manifests", "membership", "regions"):
    CHECKS.append(
        Check(
            "model-" + model,
            "proofs",
            "Abstract " + model + " model",
            f"{PY} verification/index_{model}.py --save {{out}}/model-{model}.json",
            SOLVERS,
            f"census/index_{model}.json",
        )
    )

CHECKS += [
    Check(
        "reader-archive",
        "proofs",
        "Historical verifier diagnostics and stored counterexamples",
        f"{PY} tests/sql/check_reader.py",
        SOLVERS,
    ),
    Check(
        "reader-boundary",
        "proofs",
        "Reproduce the whole-reader refusal on the original SQL control",
        f"{PY} verification/whole.py --with-emulation --out {{out}}/reader-boundary.json",
        ("tools", "layout"),
        "verification/reader.json",
    ),
]

# TLC checks the expected counterexamples too. The JAR is pinned by the driver.
CHECKS.append(
    Check(
        "retirement",
        "proofs",
        "TLA+ cleanup model and counterexamples",
        f"{STD} verification/retirement/check_retirement.py --jar .build/tla/tla2tools-1.8.0.jar --check verification/retirement/model.json",
    )
)

CHECKS.append(
    Check(
        "scatter-model",
        "proofs",
        "TLA+ local delivery model, seven counterexamples and completion witness",
        f"{STD} verification/scatter/check_protocol.py --check verification/scatter/model.json",
    )
)

CHECKS.append(
    Check(
        "recovery-model",
        "proofs",
        "TLA+ durable prefix and takeover, seven counterexamples and a completion witness",
        f"{STD} verification/scatter/check_protocol.py --recovery --check verification/scatter/recovery.json",
    )
)

CHECKS.append(
    Check(
        "sharing-model",
        "proofs",
        "TLA+ overlapping queries, timeouts, conservative reservations and eight broken rules",
        f"{STD} verification/scatter/check_protocol.py --shared --check verification/scatter/shared.json",
    )
)

CHECKS.append(
    Check(
        "ledger-model",
        "proofs",
        "TLA+ read budgets and unresolved attempts during process replacement",
        f"{STD} verification/scatter/check_protocol.py --ledger --check verification/scatter/ledger.json",
    )
)

CHECKS.append(
    Check(
        "confirmation-model",
        "proofs",
        "TLA+ exact invocation confirmation, two restarts and six unsafe changes",
        f"{STD} verification/scatter/check_protocol.py --confirmation --check verification/scatter/confirmation.json",
    )
)

CHECKS.append(
    Check(
        "exchange-model",
        "proofs",
        "TLA+ two-input exchange, retries, missing partitions and nine broken rules",
        f"{STD} verification/scatter/check_protocol.py --exchange --check verification/scatter/exchange.json",
    )
)

CHECKS.append(
    Check(
        "rounds-model",
        "proofs",
        "TLA+ rolling prefix, charged replay and nine unsafe policies",
        f"{STD} verification/scatter/check_protocol.py --rounds --check verification/scatter/rounds.json",
    )
)

CHECKS.append(
    Check(
        "capacity-model",
        "proofs",
        "TLA+ reader retirement across two incarnations with eight broken rules",
        f"{STD} verification/scatter/check_protocol.py --membership --check verification/scatter/membership.json",
    )
)

# The guest is already prepared, offline, and controlled by the user.
# No credential lookup, download, upload or dataset generation on R2.
CHECKS += [
    Check(
        "vm",
        "guest",
        "Check isolated ARM64 guest and DuckDB reference",
        f"{PY} workspace/environment.py --guest",
    ),
    Check(
        "capabilities",
        "guest",
        "Compare examples and explicit refusals with DuckDB",
        f"{PY} tests/sql/check_capabilities.py --apple --reader shared --out {{out}}/capabilities.json",
        VM,
        "sql-compact/checks/shared-capabilities.json",
    ),
    Check(
        "sql-fuzz",
        "guest",
        "SQL differential cases, seed 918284",
        f"{PY} tests/sql/check_queries.py --apple --reader .build/zeroduck-shared --seed 918284",
        VM,
    ),
    Check(
        "join-fuzz",
        "guest",
        "Join differential cases, seed 93811",
        f"{PY} tests/sql/check_joins.py --apple --reader .build/zeroduck-shared --seed 93811",
        VM,
    ),
    Check(
        "join-codec",
        "guest",
        "Shared Parquet decoder and joins",
        f"{PY} tests/sql/check_join_codec.py --apple --reader .build/zeroduck-shared",
        VM,
    ),
    Check(
        "text-capabilities",
        "guest",
        "Check all SQL examples and expected refusals on the text build",
        f"{PY} tests/sql/check_capabilities.py --apple --reader text",
        VM,
    ),
    Check(
        "text-sql-fuzz",
        "guest",
        "Run the same SQL differential cases on the text build",
        f"{PY} tests/sql/check_queries.py --apple --reader .build/zeroduck-text --seed 918284",
        VM,
    ),
    Check(
        "text-join-fuzz",
        "guest",
        "Run the same join differential cases on the text build",
        f"{PY} tests/sql/check_joins.py --apple --reader .build/zeroduck-text --seed 93811",
        VM,
    ),
    Check(
        "text-join-codec",
        "guest",
        "Exercise both shared Zstandard entries on the text build",
        f"{PY} tests/sql/check_join_codec.py --apple --reader .build/zeroduck-text",
        VM,
    ),
    Check(
        "sparse-capabilities", "guest", "SQL examples and expected refusals on the sparse reader",
        f"{PY} tests/sql/check_capabilities.py --apple --reader sparse", VM,
    ),
    Check(
        "sparse-sql-fuzz", "guest", "Replay single-table SQL differential cases on the sparse reader",
        f"{PY} tests/sql/check_queries.py --apple --reader .build/zeroduck-sparse --seed 918284", VM,
    ),
    Check(
        "sparse-join-fuzz", "guest", "Replay join differential cases on the sparse reader",
        f"{PY} tests/sql/check_joins.py --apple --reader .build/zeroduck-sparse --seed 93811", VM,
    ),
    Check(
        "sparse-join-codec", "guest", "Check both shared Zstandard entries on the sparse reader",
        f"{PY} tests/sql/check_join_codec.py --apple --reader .build/zeroduck-sparse", VM,
    ),
    Check(
        "adaptive-capabilities", "guest", "SQL examples and expected refusals on the adaptive reader",
        f"{PY} tests/sql/check_capabilities.py --apple --reader adaptive", VM,
    ),
    Check(
        "adaptive-sql-fuzz", "guest", "Single-table SQL differential replay on the adaptive reader",
        f"{PY} tests/sql/check_queries.py --apple --reader .build/zeroduck-adaptive --seed 918284", VM,
    ),
    Check(
        "adaptive-join-fuzz", "guest", "Join SQL replay including previously rejected build and output limits",
        f"{PY} tests/sql/check_joins.py --apple --reader .build/zeroduck-adaptive --seed 93811", VM,
    ),
    Check(
        "adaptive-join-codec", "guest", "Both Zstandard entries on the adaptive reader",
        f"{PY} tests/sql/check_join_codec.py --apple --reader .build/zeroduck-adaptive", VM,
    ),
    Check(
        "adaptive-boundaries", "guest", "Compare automatic, forced and spilled strategies with the exact oracle",
        "bash benchmarks/single_node/adaptive.sh check", VM,
    ),
    Check(
        "native-cli", "guest", "Standalone SQL, limits, joins, prompt and adapter on Linux ARM64",
        "bash tests/sql/native.sh --apple", VM,
    ),
    Check(
        "native-boundaries", "guest", "Match incremental spill under competing budgets and shuffled inputs",
        "bash benchmarks/single_node/partitioned.sh check", VM,
    ),
    Check(
        "native-plans", "guest", "Match long SQL, wide results and IN lists on direct and counted-file readers",
        "bash benchmarks/single_node/partitioned.sh plans", VM,
    ),
    Check(
        "indexed-plans", "guest", "Check paged plans, worker binding, wide spill and complete output",
        "bash benchmarks/single_node/partitioned.sh indexed", (*VM, "analytics-layout"),
    ),
    Check(
        "external-capabilities", "guest", "Examples and expected refusals on direct SQL with external runs",
        f"{PY} tests/sql/check_capabilities.py --apple --reader external", VM,
    ),
    Check(
        "external-sql-fuzz", "guest", "Single-table SQL differential replay on the default reader",
        f"{PY} tests/sql/check_queries.py --apple --reader .build/zeroduck-external --seed 918284", VM,
    ),
    Check(
        "external-join-fuzz", "guest", "Join differential replay on the default reader",
        f"{PY} tests/sql/check_joins.py --apple --reader .build/zeroduck-external --seed 93811", VM,
    ),
    Check(
        "external-join-codec", "guest", "Zstandard at both join entries on the default reader",
        f"{PY} tests/sql/check_join_codec.py --apple --reader .build/zeroduck-external", VM,
    ),
    Check(
        "external-boundaries", "guest", "Compare automatic and forced DISTINCT spill, quotas and CLI refusals",
        "bash benchmarks/single_node/external.sh check", VM,
    ),
    Check(
        "join-transforms", "guest", "180 data transformations and four dimension boundary cases against an independent oracle",
        "bash benchmarks/single_node/sparse.sh check", VM,
    ),
    Check(
        "stream-cli",
        "guest",
        "Public file-list CLI, spill and rejection behavior",
        "bash tests/sql/stream.sh",
        VM,
    ),
    Check(
        "ice-publication",
        "guest",
        "Stream Iceberg v2, rebuild changed pages and query old pins on local disk and local R2",
        f"{PY} -m unittest -v test_writer_pages test_writer",
        VM,
    ),
    Check(
        "remote-protocol",
        "guest",
        "Remote protocol on local data, both engines",
        f"{PY} benchmarks/remote_stream/test_streaming.py -v",
        VM,
    ),
    Check(
        "remote-physical",
        "guest",
        "Real Parquet and faults on local storage",
        f"{PY} benchmarks/remote_stream/test_physical.py -v",
        VM,
    ),
    Check(
        "scatter-guest",
        "guest",
        "Pinned local scatter/gather, retries, damaged frames and worker packaging",
        "bash benchmarks/scatter/qualify.sh",
        VM,
    ),
    Check(
        "analytics-guest",
        "guest",
        "Analytical SQL, signed expressions, schema, index pruning, spill and cancellation",
        "bash benchmarks/analytics/qualify.sh",
        (*VM, "analytics-layout"),
    ),
    Check(
        "peer-guest",
        "guest",
        "Test native partitioning, ordering, SQL binding, join multiplicities and overflow",
        "bash benchmarks/scatter/qualify.sh --peers",
        VM,
    ),
    Check(
        "replay",
        "guest",
        "Replay deletion races with the index writer",
        f"{PY} verification/retirement/replay.py",
        VM,
    ),
    Check(
        "index-tests",
        "guest",
        "Iceberg, index creation, publishing and reader races",
        f"{PY} -m unittest discover -s benchmarks/census -p test_*.py -v",
        VM,
    ),
]

GROUPS = ("audit", "build", "proofs", "guest")
