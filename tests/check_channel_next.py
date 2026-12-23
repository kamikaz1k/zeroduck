"""Check that the session wrapper composes with each validated direct-query path."""
from pathlib import Path
import sys
from packed_image import Image


def check(root):
    assert __debug__
    release=Image(root/'v47',12155)
    direct=Image(root/'direct-index-next',12206,release)
    idle=Image(root/'channel-idle',12459,release)
    candidate=Image(root/'channel-next',12510,idle)
    busy,failed,clash=[Image(root/('channel-'+suffix),12510,candidate)
                       for suffix in ('busy','cancel','clash')]
    assert busy.diff(candidate)=={12455}
    assert failed.diff(candidate)=={12443}
    assert clash.diff(candidate)=={11327,12487}
    for control,pc,source,ref in [(busy,12455,'channel-advice',12455),
                                  (failed,12443,'channel-denied',12443),
                                  (clash,11327,'direct-clash',11327),
                                  (clash,12487,'direct-clash',12183)]:
        known=Image(root/source,12459 if source.startswith('channel') else 12206,release)
        assert control.op(pc).bytes==known.op(ref).bytes
    changes=direct.diff(release)
    assert not changes&idle.diff(release)
    assert candidate.diff(idle)==changes
    shift=12459-12155
    hooks={10057:12171,10059:12176,10531:12155,10537:12197,10540:12168,
           10546:12181,10560:12181,11180:12183,11186:12185,11190:12192,11481:12197}
    tail={12156:10081,12167:10047,12170:10541,12173:10060,12175:5392,12176:10066,
          12180:10554,12181:9883,12182:10107,12184:11453,12190:11195,12191:11187,
          12196:11218,12204:10538,12205:11482}
    for pc in sorted(changes|set(range(12155,12206))):
        new=pc if pc<12155 else pc+shift
        before=direct.op(pc)
        after=candidate.op(new)
        if pc in hooks or pc in tail:
            old_target=hooks[pc] if pc in hooks else tail[pc]
            new_target=old_target+shift if pc in hooks else old_target
            direct.targets({pc:old_target})
            candidate.targets({new:new_target})
            assert before.mnemonic==after.mnemonic
            assert before.op_str.rsplit('#',1)[0]==after.op_str.rsplit('#',1)[0]
        else:
            assert before.bytes==after.bytes,(pc,new,before.op_str,after.op_str)
    candidate.targets({12475:12478,12504:12508,12173:12441,12373:12452})
    print('Verified all 51 appended instructions, 11 control transfers, idle advice and forced collisions')


if __name__=='__main__':
    check(Path(sys.argv[1]))
