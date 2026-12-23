#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .build
.tools/zero pack --file engine/table.hex --out .build/table --executable
.tools/zero pack --file engine/table-v6.hex --out .build/negative-layout >/dev/null
.venv/bin/python tests/check_layout.py .build/table .build/negative-layout
.tools/zero pack --file engine/table-v14.hex --out .build/control-v14 --executable >/dev/null
.tools/zero pack --file engine/table-v24.hex --out .build/control-v24 --executable >/dev/null
.tools/zero pack --file engine/table-v28.hex --out .build/v28 --executable >/dev/null
.tools/zero pack --file engine/table-v29.hex --out .build/v29 --executable >/dev/null
.tools/zero pack --file engine/table-v30.hex --out .build/v30 --executable >/dev/null
.tools/zero pack --file engine/table-v31.hex --out .build/v31 --executable >/dev/null
.tools/zero pack --file engine/table-v32.hex --out .build/v32 --executable >/dev/null
.tools/zero pack --file engine/table-v33.hex --out .build/v33 --executable >/dev/null
.tools/zero pack --file engine/table-v34.hex --out .build/v34 --executable >/dev/null
.tools/zero pack --file engine/table-v35.hex --out .build/v35 --executable >/dev/null
.tools/zero pack --file engine/table-v36.hex --out .build/v36 --executable >/dev/null
.tools/zero pack --file engine/table-v37.hex --out .build/v37 --executable >/dev/null
.venv/bin/python tests/check_interior.py .build/v31 .build/v32
.venv/bin/python tests/check_strings.py
.venv/bin/python tests/check_columns.py
.venv/bin/python tests/check_predicates.py
.venv/bin/python tests/check_filtered.py
.venv/bin/python tests/check_writer.py
bash tests/rank_layout.sh
cmp .build/v32 .build/rank/v32
.tools/zero pack --file benchmarks/pages-v32.hex --out .build/pages-v32 --executable >/dev/null
.tools/zero pack --file benchmarks/sampler-v33.hex --out .build/profile33 --executable >/dev/null
.venv/bin/python tests/check_pages.py .build/v32 .build/v33 .build/rank/rank-v32 .build/pages-v32 .build/profile33
.tools/zero pack --file benchmarks/sampler-v34.hex --out .build/profile34 --executable >/dev/null
.venv/bin/python tests/check_vectors.py .build/v33 .build/v34 .build/profile34 .build/profile33
.tools/zero pack --file experiments/snap-dict.hex --out .build/commands --executable >/dev/null
.venv/bin/python tests/check_commands.py .build/v34 .build/commands
.tools/zero pack --file benchmarks/sampler-v35.hex --out .build/profile35 --executable >/dev/null
.venv/bin/python tests/check_scans.py .build/commands .build/v35 .build/profile35 .build/profile34
.venv/bin/python tests/check_intern.py .build/v35 .build/v36
.tools/zero pack --file benchmarks/sampler-v37.hex --out .build/profile37 --executable >/dev/null
.venv/bin/python tests/check_partitions.py .build/v36 .build/v37 .build/profile37 .build/profile35
.tools/zero pack --file benchmarks/sampler-v38.hex --out .build/profile38 --executable >/dev/null
.tools/zero pack --file engine/table-v38.hex --out .build/v38 --executable >/dev/null
.venv/bin/python tests/check_balance.py .build/v37 .build/v38 .build/profile38 .build/profile37
.tools/zero pack --file engine/table-v39.hex --out .build/v39 --executable >/dev/null
.venv/bin/python tests/check_bounds.py .build/v38 .build/v39
.tools/zero pack --file experiments/chain-strict.hex --out .build/chain-strict --executable >/dev/null
.tools/zero pack --file experiments/chain-fallback.hex --out .build/chain-fallback --executable >/dev/null
.tools/zero pack --file benchmarks/sampler-v40.hex --out .build/profile40 --executable >/dev/null
.tools/zero pack --file engine/table-v40.hex --out .build/v40 --executable >/dev/null
.venv/bin/python tests/check_sharing.py .build/v39 .build/v40 .build/chain-strict .build/chain-fallback .build/profile40 .build/profile38
for control in reuse-none reuse-part reuse-empty reuse-fail reuse-private; do
  .tools/zero pack --file "experiments/$control.hex" --out ".build/$control" --executable >/dev/null
done
.tools/zero pack --file engine/table-v41.hex --out .build/v41 --executable >/dev/null
.venv/bin/python tests/check_reuse.py .build/v40 .build/v41 .build/reuse-{none,part,empty,fail,private}
for control in device-failed normal-failed; do
  .tools/zero pack --file "experiments/$control.hex" --out ".build/$control" --executable >/dev/null
done
.tools/zero pack --file engine/table-v42.hex --out .build/v42 --executable >/dev/null
.venv/bin/python tests/check_device.py .build/v41 .build/v42 .build/device-failed .build/normal-failed
.tools/zero pack --file engine/table-v43.hex --out .build/v43 --executable >/dev/null
.venv/bin/python tests/check_membership.py .build/v42 .build/v43
pair_tests=()
for suffix in small probe replay private scratch memory first partial late; do
  control=pairs44-$suffix
  .tools/zero pack --file "experiments/$control.hex" --out ".build/$control" --executable >/dev/null
  pair_tests+=(".build/$control")
done
.tools/zero pack --file engine/table-v44.hex --out .build/v44 --executable >/dev/null
.venv/bin/python tests/check_grouped_pairs.py .build/v43 .build/v44 "${pair_tests[@]}"
.tools/zero pack --file benchmarks/sampler-v44.hex --out .build/profile44 --executable >/dev/null
.tools/zero pack --file benchmarks/sampler-v45.hex --out .build/profile45 --executable >/dev/null
.tools/zero pack --file engine/table-v45.hex --out .build/v45 --executable >/dev/null
.venv/bin/python tests/check_batch_keys.py .build/v44 .build/v45 .build/profile44 .build/profile40 .build/profile45
for control in gate-ready compact-scatter compact-limit span-int profile-span-int \
               slot-end slot-wrap slot-eight slot-sixteen slot-near slot-double slot-twin \
               tier-16 tier-4 tier-32 tier-trap count-tier4 count-tier16 count-tier32 \
               tag-wide tag-four tag-eight tag-sixteen \
               inline-seven inline-collide inline-trap inline-required inline-noalloc \
               v46-{require,mixed,fallback,cancel,rank,must,clone,partial,status}; do
  .tools/zero pack --file "experiments/$control.hex" --out ".build/$control" --executable >/dev/null
done
.venv/bin/python tests/check_key_workers.py .build/v45 .build/gate-ready
.venv/bin/python tests/check_compact_records.py .build/gate-ready .build/compact-scatter .build/compact-limit
.venv/bin/python tests/check_span_mix.py .build/compact-scatter .build/span-int
.venv/bin/python tests/check_rank_sampler.py .build/span-int .build/profile45 .build/profile-span-int
.venv/bin/python tests/check_slot_paths.py .build/{span-int,slot-end,slot-wrap,slot-eight,slot-sixteen,slot-near,slot-double,slot-twin}
.venv/bin/python tests/check_worker_controls.py .build/slot-double .build/v46-{require,mixed,fallback,cancel,rank,must,clone,partial,status}
.venv/bin/python tests/check_tiered.py .build/{slot-double,tier-16,tier-4,tier-32,tier-trap,count-tier4,count-tier16,count-tier32}
.venv/bin/python tests/check_fingerprint.py .build/{span-int,tier-4,tier-16,tag-wide,tag-four,tag-sixteen,tag-eight}
.venv/bin/python tests/check_inline_bytes.py .build/{tier-16,inline-seven,inline-collide,inline-trap,inline-required,inline-noalloc}
.tools/zero pack --file engine/table-v46.hex --out .build/v46 --executable >/dev/null
cmp .build/v46 .build/tag-four
.tools/zero pack --file benchmarks/sampler-v46.hex --out .build/profile46 --executable >/dev/null
.venv/bin/python tests/check_rank_sampler.py .build/v46 .build/profile45 .build/profile46
for control in composite-{fast,offsets,look} offsets-only null-marker marker-{small,shared,fail} \
               page-{order,early-miss,early-hit,offsets,marker,match,compared} cover-match; do
  .tools/zero pack --file "experiments/$control.hex" --out ".build/$control" --executable >/dev/null
done
.tools/zero pack --file engine/table-v47.hex --out .build/v47 --executable >/dev/null
cmp .build/v47 .build/page-marker
.venv/bin/python tests/check_page_order.py .build/{v46,page-order,page-early-miss,page-early-hit}
.venv/bin/python tests/check_composite_stream.py .build/{tag-eight,composite-fast,composite-offsets,composite-look,offsets-only}
.venv/bin/python tests/check_null_marker.py .build/{composite-offsets,null-marker,marker-small,marker-shared,marker-fail}
.venv/bin/python tests/check_page_controls.py .build/{page-order,composite-offsets,null-marker,cover-match,page-offsets,v47,page-match,page-compared}
.tools/zero pack --file benchmarks/sampler-v47.hex --out .build/profile47 --executable >/dev/null
.venv/bin/python tests/check_rank_sampler.py .build/v47 .build/profile45 .build/profile47
cmp .build/table .build/v47
.tools/zero pack --file benchmarks/monotonic.hex --out .build/monotonic --executable >/dev/null
.venv/bin/python tests/check_clock.py .build/monotonic
bash tests/sql/layout.sh
