#!/bin/bash
# Keep experimental encodings separate from the signed-off table file.
set -euo pipefail
cd "$(dirname "$0")/.."
dir=.build/trials48
mkdir -p "$dir"
images=(count-tags worker-phases helper-phases bank-{four,peek,fold} compare-{lines,clash} reuse-both pair-{raw,span}
        follow-{index,word,trap}
        crew-{four,six,count4,count6,count8}
        lend-fixed direct-lend direct-pages
        window-{full,short,medium,lost,narrow,long,small,wide}
        sources-{order,late,early,wrong,read,wait}
        neighbor-{set,wide,all,hit,long,cell,wrong,split}
        adjacent-{wide,all,off,long,hit,wrong}
        counter-{wide,half,two,clash,hit,spill,lost,meter} meter-{base,wide,half}
        store-{high,split,both}
        block-{store,both,step,first,second,lost}
        last-{pair,twice,audit,one,wrong}
        lanes-{serial,pair,bound,hit,clash}
        append-{fall,stream,ahead,small,inner,tail,replay,spill}
        fold-{branch,long,wide,hit,clash}
        stripe-{simple,plain,dual,hit,portable,missing,clash,sample,trace,wrong}
        vector-{wide,full,long,hit,clash,trace,wrong}
        twin-{wide,full,long,hit,clash,trace,wrong}
        match-{stride,early,more,clash,hit,spill,drop,first,number,low,stale}
        lend-{pages,one,soon,start,child,finish,lost,stale,extra,fail,clean,dirty}
        lend-meter lent-{one,soon}
        share-{groups,one,soon,fail,child,start,write,drop,meter,loser,stale} shared-{one,soon}
        rank-head head-{alloc,parent,rank,must,partial,failed}
        early-{slot,relax,verify,wrong,stale,clash,same}
        stamp-{index,clear,clash,small,poison,shaped,unclear,reuse,spill,grow}
        session-{fresh,keys,slots,drop,limit,hit,decline,mixed,failed,race,poison}
        channel-{fresh,keys,small,all,edge}
        channel-{free,seen,miss,err,hard}
        channel-areas
        channel-{idle,advice,denied,unavailable}
        channel-{pool,reset,brief,nomap,limited,hitpool,dirty,badpool}
        channel-{bulk,bulkhit,maperr,quaderr,partial,unwind}
        channel-{poolnowipe,poolnohide,fourpool,pooltrace,forktrace}
        channel-split{pool,reset,brief,nomap,limited,hitpool,badpool,unwind,dirty,partial}
        channel-{log,punch,wipe,nolog,poison,hitlog,badlog}
        channel-{tightlog,forklog,fallbacklog,deniedlog}
        channel-{next,busy,cancel,clash}
        channel-{lend,pages,hitlend,hitpages}
        launch-{cli,frame,child}
        gather-{eight,sixteen,plain,any,partial,empty,full,guard,shift,past,over}
        measure-{ids,wide,adjacent,guard,narrow,hit,lookup,packed,jump,same}
        stream-{direct,runs,detect,zero}
        direct-{next,index,index-next,index-quiet,clash,small}
        fused-{sign,once,scalar,group,retry,forced}
        reach-{idle,refs,index,queue,extra}
        absent-{eight,lanes,both,read}
        plain-{cover,early,inline,hit}
        quotient-{wide,small,spread,hit,second,used,spill,fallback}
        reduce-{index,offset,index-clash,offset-clash,spill,small}
        read-{next,ready,fail,hit,route}
        first-{measure,check,zero,claim,duplicate,small,count}
        first-{late,guide,delayed,prefix,short}
        carry-{hash,plain,small,reject,clash,spill}
        slots-{four,two,one,clash,wrap,limit,replay}
        slots-{room,near,middle,turn} tally-{four,two,room,near,middle}
        offset-{four,eight}
        id-{refs,full,enter,repeat,eight,tail}
        id-{once,small,build,reuse,foreign,other}
        integer-{plane,batch,half,enter,burst}
        claim-{base,both,race,lost,zero,rank,must,part,fail}
        page-compared profile-{page-compared,compare-lines,direct-index,direct-index-next}
        joined-{pair,wide,lazy} clash-{pair,wide,lazy,partial}
        move-{tail,head,stream,short,stop} same-{tail,head,stream}
        start-{one,two} ahead-{next,two}
        unroll-{plain,next,miss,last,same,one,two,three,equal}
        admit-{two,four,hint,clash,wide,repeat,odd,turn}
        joint-{four,alloc,both,mixed,replay,part}
        vm-{pair,require,mixed,timeout,noalloc,nolog,small,part,parent}
        exact-{slim,sign,dense,limit,clash,indirect,plain}
        publish-{first,sign,dense,lost,retry,missing,store,ghost,seen,forced}
        helpers-{off,soon,burst} helpers-trace-{off,soon,burst}
        cycle-{page,probe,hit,sleep,resume,boundary,start,ready,check,guard,before,prior}
        observe-{cache,page,probe}
        full-{stock,recent,small,sample,hit,hot,real,used}
        active-{cache,span,hit,sleep,resume,batch,small,shared,nomap})
.tools/zero pack --file engine/table-v47.hex --out "$dir/v47" --executable >/dev/null
for file in "${images[@]}"; do
    .tools/zero pack --file "experiments/$file.hex" --out "$dir/$file" --executable >/dev/null
done
.venv/bin/python tests/check_bank_counters.py "$dir"/{v47,count-tags}
.venv/bin/python tests/check_follow_tags.py "$dir"/{v47,follow-{index,word,trap}}
.venv/bin/python tests/check_window_pair.py "$dir"
.venv/bin/python tests/check_sources.py "$dir"
.venv/bin/python tests/check_store_order.py "$dir"/{v47,store-{high,split,both}}
.venv/bin/python tests/check_block.py "$dir"
.venv/bin/python tests/check_last_pair.py "$dir"/{v47,last-{pair,twice,audit,one,wrong}}
.venv/bin/python tests/check_lanes.py "$dir"
.venv/bin/python tests/check_append.py "$dir"
.venv/bin/python tests/check_fold.py "$dir"
.venv/bin/python tests/check_stripe.py "$dir"
.venv/bin/python tests/check_vector_hash.py "$dir"
.venv/bin/python tests/check_twin_hash.py "$dir"
.venv/bin/python tests/check_match.py "$dir"
.venv/bin/python tests/check_lend.py "$dir"
.venv/bin/python tests/check_share.py "$dir"
.venv/bin/python tests/check_rank_head.py "$dir"/{v47,rank-head,head-{alloc,parent,rank,must,partial,failed}}
.venv/bin/python tests/check_early_slot.py "$dir"/{v47,early-{slot,relax,verify,wrong,stale,clash,same}}
.venv/bin/python tests/check_stamp.py "$dir"/{reduce-index,stamp-{index,clear,clash,small,poison,shaped,unclear,reuse,spill,grow}}
.venv/bin/python tests/check_session.py "$dir"
.venv/bin/python tests/check_channel.py "$dir"
.venv/bin/python tests/check_free.py "$dir"
.venv/bin/python tests/check_areas.py "$dir"
.venv/bin/python tests/check_idle.py "$dir"
.venv/bin/python tests/check_selected.py "$dir"
.venv/bin/python tests/check_pool.py "$dir"
.venv/bin/python tests/check_channel_log.py "$dir"
.venv/bin/python tests/check_channel_next.py "$dir"
.venv/bin/python tests/check_channel_lend.py "$dir"
.venv/bin/python tests/check_launch_cost.py "$dir"
.venv/bin/python tests/check_gather.py "$dir"/{v47,gather-{eight,sixteen,plain,any,partial,empty,full,guard,shift,past,over}}
.venv/bin/python tests/check_worker_phases.py "$dir"/{v47,worker-phases}
.venv/bin/python tests/check_helper_phases.py "$dir"/{worker-phases,helper-phases}
.venv/bin/python tests/check_helper_launch.py "$dir"/{v47,helper-phases,helpers-{off,soon,burst},helpers-trace-{off,soon,burst}}
.venv/bin/python tests/check_vm_pairs.py "$dir"/{v47,vm-{pair,require,mixed,timeout,noalloc,nolog,small,part,parent}}
.venv/bin/python tests/check_exact_marker.py "$dir"/{v47,exact-{slim,sign,dense,limit,clash,indirect,plain}}
.venv/bin/python tests/check_publish_first.py "$dir"/{v47,exact-{sign,dense},publish-{first,sign,dense,lost,retry,missing,store,ghost,seen,forced}}
.venv/bin/python tests/check_bank_runs.py "$dir"/{v47,bank-four,bank-peek,bank-fold}
.venv/bin/python tests/check_compare_lines.py "$dir"/{v47,compare-lines,compare-clash}
.venv/bin/python tests/check_joined.py "$dir"
.venv/bin/python tests/check_move.py "$dir"
.venv/bin/python tests/check_stream_direct.py "$dir"/{v47,stream-direct,stream-runs,stream-detect,stream-zero}
.venv/bin/python tests/check_reduce_index.py "$dir"/{v47,reduce-index,reduce-offset,reduce-index-clash,reduce-offset-clash,reduce-spill,reduce-small}
.venv/bin/python tests/check_read_ready.py "$dir"/{v47,read-next,read-ready,read-fail,read-hit,read-route}
.venv/bin/python tests/check_first_measure.py "$dir"/{v47,first-{measure,check,zero,claim,duplicate,small,count}}
.venv/bin/python tests/check_late_measure.py "$dir"/first-{measure,late,guide,delayed,prefix,short}
.venv/bin/python tests/check_carry_hash.py "$dir"/{v47,carry-{hash,plain,small,reject,clash,spill}}
.venv/bin/python tests/check_pair_slots.py "$dir"/{v47,slots-{four,two,one,clash,wrap,limit,replay}}
.venv/bin/python tests/check_slot_ranges.py "$dir"/{slots-{four,two,room,near,middle,turn},tally-{four,two,room,near,middle}}
.venv/bin/python tests/check_offset_saturation.py "$dir"/{v47,offset-{four,eight}}
.venv/bin/python tests/check_id_references.py "$dir"/{v47,id-{refs,full,enter,repeat,eight,tail}}
.venv/bin/python tests/check_chunk_refs.py "$dir"/id-{full,once,small,build,reuse,foreign,other}
.venv/bin/python tests/check_integer_plane.py "$dir"/{id-full,integer-{plane,batch,half,enter,burst}}
.venv/bin/python tests/check_measure_ids.py "$dir"/{v47,integer-plane,measure-{ids,wide,adjacent,guard,narrow,hit,lookup,packed,jump,same}}
.venv/bin/python tests/check_initial_counts.py "$dir"/{v47,claim-{base,both,race,lost,zero,rank,must,part,fail}}
.venv/bin/python tests/check_joint.py "$dir"/{v47,slots-four,claim-base,vm-pair,joint-{four,alloc,both,mixed,replay,part}}
.tools/zero pack --file benchmarks/sampler-v45.hex --out "$dir/profile45" --executable >/dev/null
for name in page-compared compare-lines direct-index direct-index-next; do
    .venv/bin/python tests/check_rank_sampler.py "$dir"/{"$name",profile45,"profile-$name"}
done
.venv/bin/python tests/check_probe_starts.py "$dir"/{v47,start-one,start-two,ahead-next,ahead-two}
.venv/bin/python tests/check_direct_next.py "$dir"
.venv/bin/python tests/check_direct_index.py "$dir"
.venv/bin/python tests/check_crew.py "$dir"
.venv/bin/python tests/check_direct_lend.py "$dir"
.venv/bin/python tests/check_crew_sweep.py
.venv/bin/python tests/check_fused_sign.py "$dir"
.venv/bin/python tests/check_reach.py "$dir"
.venv/bin/python tests/check_neighbor.py "$dir"
.venv/bin/python tests/check_adjacent_group.py "$dir"
.venv/bin/python tests/check_counter_ways.py "$dir"
.venv/bin/python tests/check_absent.py "$dir"
.venv/bin/python tests/check_unroll.py "$dir"
.venv/bin/python tests/check_plain.py "$dir"
.venv/bin/python tests/check_quotient.py "$dir"
.venv/bin/python tests/check_admit.py "$dir"/{v47,admit-{two,four,hint,clash,wide,repeat,odd,turn}}
.venv/bin/python tests/check_span_pairs.py "$dir"/{v47,reuse-both,pair-raw,pair-span,active-{cache,span,hit,sleep,resume,batch,small,shared,nomap}}
.venv/bin/python tests/check_filter_window.py "$dir"/{active-cache,cycle-{page,probe,hit,sleep,resume,boundary,start,ready,check,guard,before,prior}}
.venv/bin/python tests/check_observed_pairs.py "$dir"/{active-cache,cycle-{page,probe},observe-{cache,page,probe}}
.venv/bin/python tests/check_full_cursor.py "$dir"/{v47,active-cache,full-{stock,recent,small,sample,hit,hot,real,used}}
if [[ ${1:-} == --stage ]]; then
    mkdir -p .build/runtime-bin
    # Timing control with a different name and identical executable bytes.
    if [[ ! -e .build/runtime-bin/control-copy ]]; then
        cp "$dir/v47" .build/runtime-bin/control-copy
    fi
    cmp "$dir/v47" .build/runtime-bin/control-copy
    for file in v47 "${images[@]}"; do
        if [[ -e .build/runtime-bin/$file ]]; then
            cmp "$dir/$file" ".build/runtime-bin/$file"
        else
            cp "$dir/$file" ".build/runtime-bin/$file"
        fi
    done
fi
