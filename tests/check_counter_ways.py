"""Verify composite counter maps and the independent worker event counters."""
from pathlib import Path
import sys

from packed_image import Image


def check(root):
    base=Image(root/'v47',12155)
    wide=Image(root/'counter-wide',12155,base)
    half=Image(root/'counter-half',12161,base)
    two=Image(root/'counter-two',12161,base)
    assert wide.diff(base)=={11293,11310}
    assert two.diff(base)=={11294,11298,11310}
    assert half.diff(two)=={11293,11310}
    for reader,bits,ways,trace in [(base,10,1,'meter-base'),(wide,11,1,'meter-wide'),
                                   (half,9,2,'meter-half'),(two,10,2,'counter-meter')]:
        end=16*ways*(1<<bits)
        assert end in (16384,32768)
        reader.expect({11289:'mov x2, #0x2c00000',11290:'add x2, x2, x30',
                       11291:'add x2, x2, #1',11292:'eor x4, x10, x10, lsr #13',
                       11295:'ldp x4, x5, [x2]',11297:'cmp x4, x10',11299:'add x5, x5, #1',
                       11300:'stp x10, x5, [x2]',11302:'ldxr x5, [x10]',
                       11307:'mov x2, #0x2c00000',11308:'add x2, x2, x30',
                       11309:'add x2, x2, #1',11311:'ldp x10, x5, [x2]',
                       11313:'ldxr x12, [x10]',11314:'add x12, x12, x5',
                       11315:'stxr w14, x12, [x10]',11317:'stp xzr, xzr, [x2]',
                       11318:'add x2, x2, #0x10',11319:'cmp x2, x4',
                       7833:'add x5, x5, #1',7834:'stxr w12, x5, [x10]'})
        assert reader.op(11293).mnemonic=='ubfx'
        assert reader.op(11293).op_str.startswith('x4, x4, #5, ')
        assert reader.op(11293).operands[-1].imm==bits
        assert reader.op(11294).op_str==f'x2, x2, x4, lsl #{3+ways}'
        assert reader.op(11310).op_str==f'x4, x2, #{end//4096}, lsl #12'
        for pc in (11294,11310):
            assert reader.op(pc).mnemonic=='add'
        reader.targets({11258:7832,7832:11289,7835:11302,7836:12082,11296:11299,
                        11298:12155 if ways==2 else 11302,11301:12082,11303:7833,
                        11306:537,11312:11318,11316:11313,11320:11311,11321:537})
        assert reader.op(11298).mnemonic=='b.ne'
        if ways==2:
            reader.expect({12155:'add x2, x2, #0x10',12156:'ldp x4, x5, [x2]',12158:'cmp x4, x10'})
            reader.targets({12157:11299,12159:11302,12160:11299})
            assert reader.op(12157).mnemonic=='cbz' and reader.op(12157).op_str.startswith('x4, ')
            assert reader.op(12159).mnemonic=='b.ne'
        # Group base at +544 MiB. The measure loop uses group base minus one.
        start=(544<<20)-1+0x2c00000+1
        assert start==(588<<20) and start+end<589<<20
        offsets=[start+16*(i*ways+w) for i in range(1<<bits) for w in range(ways)]
        assert offsets==list(range(start,start+end,16))
        # The meters change no reader instruction outside the five hooks.
        sampled=Image(root/trace,12199,reader)
        assert sampled.diff(reader)=={7836,10249,11289,11298,11317}
        assert sampled.op(11298).mnemonic=='b.ne'
        sampled.targets({7836:12181,10249:12187,11289:12161,11298:12175,11317:12168,
                         12167:11290,12174:11318,12180:12155 if ways==2 else 11302,
                         12186:12082,12196:12188,12198:10250})
        for pc,original in [(12166,11289),(12173,11317),(12197,10249)]:
            assert sampled.op(pc).bytes==base.op(original).bytes
        for i,p in enumerate((12161,12168,12175,12181)):
            addr,val=('x12','x14') if i==1 else ('x4','x5')
            field=f'[{addr}, #{0x340+i*8:#x}]'
            sampled.expect({p:f'ldr {addr}, [sp, #0x3a8]',p+2:f'ldr {val}, {field}',
                            p+3:f'add {val}, {val}, #1',p+4:f'str {val}, {field}'})
            sampled.targets({p+1:p+5})
            assert sampled.op(p+1).mnemonic=='cbz'
            assert sampled.op(p+1).op_str.startswith(addr+', ')
        source=Image(root/'first-count',12217)
        assert sampled.body[12187*4:12198*4]==source.body[12205*4:12216*4]
    clash=Image(root/'counter-clash',12161,two)
    assert clash.diff(two)=={11293}
    clash.expect({11293:'mov x4, #0'})
    for mode,pc,target in [('hit',12160,73),('spill',11302,73),('lost',12160,12082)]:
        witness=Image(root/('counter-'+mode),12161,clash)
        assert witness.diff(clash)=={pc}
        witness.targets({pc:target})
        assert witness.op(pc).mnemonic=='b'
    print('Verified composite counter addresses, flush boundaries, retries and worker meters')


if __name__=='__main__':
    assert __debug__
    check(Path(sys.argv[1]))
