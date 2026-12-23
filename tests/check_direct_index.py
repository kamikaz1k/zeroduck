"""Verify composition after moving only the appended routines."""
from pathlib import Path
import sys
from packed_image import Image
from check_fingerprint import check_path


def equivalent(src,dst,old,new,n,edges):
    for rel in range(n):
        original=src.op(old+rel)
        op=dst.op(new+rel)
        if rel in edges:
            assert original.mnemonic==op.mnemonic and op.mnemonic in ('b','b.eq','cbz')
            assert original.op_str.rsplit('#',1)[0]==op.op_str.rsplit('#',1)[0]
            src.targets({old+rel:edges[rel]})
            dst.targets({new+rel:edges[rel]})
        else:
            assert original.bytes==op.bytes


def check(root):
    assert __debug__
    base=Image(root/'v47',12155)
    index=Image(root/'reduce-index',12169,base)
    direct=Image(root/'stream-direct',12183,base)
    hint=Image(root/'direct-next',12192,base)
    both=Image(root/'direct-index',12197,base)
    all3=Image(root/'direct-index-next',12206,base)
    assert direct.diff(base).isdisjoint(index.diff(base))
    assert both.diff(direct)==index.diff(base)
    assert both.body[12155*4:12183*4]==direct.body[12155*4:]
    for p in index.diff(base)-{11180,11186,11190}:
        assert both.op(p).bytes==index.op(p).bytes
    for pc,target in ((11180,12183),(11186,12185),(11190,12192)):
        assert both.op(pc).mnemonic==index.op(pc).mnemonic
        index.targets({pc:target-28})
        both.targets({pc:target})
    equivalent(index,both,12155,12183,14,{1:11453,7:11195,8:11187,13:11218})
    assert all3.diff(both)=={10537,11481}==hint.diff(direct)
    equivalent(hint,all3,12183,12197,9,{7:10538,8:11482})
    all3.targets({10537:12197,11481:12197,12200:12204})
    assert all(all3.op(pc).mnemonic=='b' for pc in (10537,11481))
    quiet=Image(root/'direct-index-quiet',12206,all3)
    assert quiet.raw[:120]==all3.raw[:120] and quiet.diff(all3)=={12203}
    assert quiet.op(12203).mnemonic=='nop' and quiet.op(12203).op_str==''
    assert all3.op(12203).mnemonic=='prfm'
    # Both addresses, primary prefetch and all branch locations stay put.
    quiet.targets({10537:12197,11481:12197,12200:12204,12204:10538,12205:11482})
    clash=Image(root/'direct-clash',12206,all3)
    small=Image(root/'direct-small',12206,all3)
    assert clash.diff(all3)=={11327,12183}
    clash.expect({11327:'mov x4, #0',12183:'mov x9, #0'})
    assert small.diff(all3)=={11120,11156}
    small.expect({11120:'cmp x10, #4, lsl #12',11156:'cmp x12, #4, lsl #12'})
    for v in (both,all3,quiet,clash,small):
        check_path(v)
    print('Direct byte offsets, four-byte index and optional prefetch verified')


if __name__=='__main__':
    check(Path(sys.argv[1]))
