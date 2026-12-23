"""Audit byte-order eligibility across dictionary pages and the skip detector."""
from packed_image import Image, cs
import sys


def check_order(v):
    # Ignore archived metadata and constants before the dynamic decoder.
    # Capstone decodes three embedded strings as FP instructions.
    expected = {10613,10627,10640,10776,10796,10807,11934,11967,11982}
    accessed=set()
    watched={f'{c}{i}' for c in 'bhsdqv' for i in (27,29)}
    was=cs.skipdata
    try:
        cs.skipdata=True
        for op in cs.disasm(v.body,0):
            if not op.id:
                continue
            i=op.address//4
            if i in (552,569,882):
                assert op.bytes in (b'stom',b'moun')
                continue
            if watched & {op.reg_name(k) for regs in op.regs_access() for k in regs}:
                accessed.add(i)
    finally:
        cs.skipdata=was
    assert accessed==expected,accessed^expected
    v.expect({10613:'fmov d27, xzr',10627:'fmov d27, x16',10640:'fmov x4, d27',
              10776:'fmov d29, x4',10796:'fmov x2, d29',10807:'fmov x4, d29',
              11934:'fmov d29, xzr',11967:'fmov d29, x10',11982:'fmov x5, d29'})
    # The regular ID stream always initializes its own marker. D29 is
    # dead on return from the page predicate. No other aliases may touch
    # D27 between the primary column binding and subsequent page checks.
    v.targets({762:9004,763:834,836:11982,9032:11934,11976:763,11981:763,
               11983:11986,11985:837,10641:10679,10750:10772,10816:8818})


if __name__=='__main__':
    _, source, target, miss, hit=sys.argv
    old=Image(source,12080)
    new=Image(target,12080,old)
    assert new.diff(old)=={11934,11967,11982}
    check_order(new)
    for base,path in ((old,miss),(new,hit)):
        probe=Image(path,12080,base)
        assert probe.diff(base)=={10750}
        assert probe.op(10750).mnemonic=='b'
        probe.targets({10750:73})
    print('Byte order survives dictionary decoding. Both detectors stop at the same page acceptance edge')
