#!/bin/bash
# Rebuild the unscored trials and verify their changes against the actual bases.
set -euo pipefail
cd "$(dirname "$0")/.."
dir=.build/trials47
mkdir -p "$dir"
readers=(tag-eight composite-{fast,offsets,look} parts-{128,256,512,small,shared,fail}
         tag-{range,split,divide,divide-trap} cover-{copy,match,both,clash}
         sn-broadcast sn-periodic page-order page-early-miss page-early-hit
         page-broadcast page-periodic offsets-only null-marker marker-{small,shared,fail}
         log-hint{16,64,256,-fail,-hit} tag-{late,ahead,scout}
         grow-{near,wide,hash,near-all,wide-all,hash-all,early}
         reuse-{prepare,reg,bit,both,hit,sleep,resume,small,shared,no-map}
         profile-log-hint64 profile-gap-fast profile-log-tight page-{offsets,marker,match,compared}
         grow-{seven,span,seven-all,span-all,blend,blend-all}
         gap-{index,fast,flush,rank,must,clone,partial,status}
         log-{slim,tight,bulk,small,shared,no-map,short,reject})
.tools/zero pack --file engine/table-v46.hex --out "$dir/v46" --executable >/dev/null
for reader in "${readers[@]}"; do
    .tools/zero pack --file "experiments/$reader.hex" --out "$dir/$reader" --executable >/dev/null
done
.venv/bin/python tests/check_composite_stream.py "$dir"/{tag-eight,composite-fast,composite-offsets,composite-look,offsets-only}
.venv/bin/python tests/check_pair_partitions.py "$dir"/{tag-eight,parts-{128,256,512,small,shared,fail}}
.venv/bin/python tests/check_tag_range.py "$dir"/{tag-eight,tag-range,tag-split,tag-divide,tag-divide-trap}
.venv/bin/python tests/check_cover.py "$dir"/{v46,cover-copy,cover-match,cover-both,cover-clash}
.venv/bin/python tests/check_snappy_overlaps.py "$dir"/{v46,sn-broadcast,sn-periodic}
.venv/bin/python tests/check_page_order.py "$dir"/{v46,page-order,page-early-miss,page-early-hit}
.venv/bin/python tests/check_snappy_overlaps.py "$dir"/{page-order,page-broadcast,page-periodic}
.venv/bin/python tests/check_null_marker.py "$dir"/{composite-offsets,null-marker,marker-small,marker-shared,marker-fail}
.venv/bin/python tests/check_log_hint.py "$dir"/{tag-eight,log-hint16,log-hint64,log-hint256,log-hint-fail,log-hint-hit}
.venv/bin/python tests/check_byte_hints.py "$dir"/{tag-eight,tag-late,tag-ahead,tag-scout}
.venv/bin/python tests/check_growth.py "$dir"/{v46,grow-near,grow-wide,grow-hash,grow-near-all,grow-wide-all,grow-hash-all,grow-early}
.venv/bin/python tests/check_reuse_pairs.py "$dir"/{v46,reuse-prepare,reuse-reg,reuse-bit,reuse-both,reuse-hit,reuse-sleep,reuse-resume,reuse-small,reuse-shared,reuse-no-map}
.tools/zero pack --file benchmarks/sampler-v45.hex --out "$dir/profile45" --executable >/dev/null
.venv/bin/python tests/check_rank_sampler.py "$dir"/{log-hint64,profile45,profile-log-hint64}
.venv/bin/python tests/check_rank_sampler.py "$dir"/{gap-fast,profile45,profile-gap-fast}
.venv/bin/python tests/check_rank_sampler.py "$dir"/{log-tight,profile45,profile-log-tight}
.venv/bin/python tests/check_page_controls.py "$dir"/{page-order,composite-offsets,null-marker,cover-match,page-offsets,page-marker,page-match,page-compared}
.venv/bin/python tests/check_rotation.py
.venv/bin/python tests/check_growth_ranges.py "$dir"/grow-{hash,seven,span,seven-all,span-all,blend,blend-all}
.venv/bin/python tests/check_deferred_padding.py "$dir"/{v46,gap-{index,fast,flush,rank,must,clone,partial,status}}
.venv/bin/python tests/check_compact_log.py "$dir"/{v46,log-{slim,tight,bulk,small,shared,no-map,short,reject}}
if [[ ${1:-} == --stage ]]; then
    mkdir -p .build/runtime-bin
    for reader in v46 "${readers[@]}"; do
        if [[ -e .build/runtime-bin/$reader ]]; then
            cmp "$dir/$reader" ".build/runtime-bin/$reader"
        else
            cp "$dir/$reader" ".build/runtime-bin/$reader"
        fi
    done
fi
