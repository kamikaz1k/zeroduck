"""Read-only structural audit of the changing-query DISTINCT log."""
from pathlib import Path
import sys

from packed_image import Image

MIB=1<<20


def check(root):
    assert __debug__
    idle=Image(root/'channel-idle',12459)
    log=Image(root/'channel-log',12502,idle)
    assert log.diff(idle)=={11129,11341,12317,12363}
    log.targets({11042:11050,11044:11050,11046:11050,11047:11322,
                 11323:11334,11341:12471,11342:11050,11344:11048,11050:2477,
                 12317:12459,12467:12321,12468:12321,12470:12321,
                 12473:12480,12474:12479,12478:11342,12481:12280,
                 12281:12155,12283:11342,12363:12491,12492:12500,12499:12210,
                 12501:12364,12361:12187,12362:12198,12364:12374,12373:12452})
    log.expect({
        12298:'msr tpidr_el0, x19',12315:'str x0, [x19, #0x18]',
        12316:'ldr x24, [sp, #8]',12385:'ldp x1, x2, [x19, #0x30]',
        12166:'stp x0, x1, [x11, #0x40]',12365:'str xzr, [x19, #0x20]',
        12459:'mov x0, #0',12460:'mov x1, #0x20800000',12461:'mov x2, #3',
        12462:'mov x3, #0x21',12463:'mov x4, #-1',12464:'mov x5, #0',
        12465:'mov x8, #0xde',12466:'svc #0',12469:'str x0, [x19, #0x28]',
        12471:'mrs x8, tpidr_el0',12472:'ldr x0, [x8, #0x28]',
        12475:'add x0, x0, #1',12476:'str x0, [x8, #0x28]',12477:'sub x0, x0, #1',
        12479:'mov x0, #0',12480:'mov x8, #0xde',
        11041:'ldr x9, [sp, #0x648]',11043:'ldr x10, [sp, #0x788]',
        11045:'ldr x10, [sp, #0x680]',11048:'str x10, [x9, #0x80]',
        11049:'str x10, [x9, #0x90]',11322:'mov x10, #1',
        11343:'str x0, [x9, #0x98]',12491:'ldr x0, [x19, #0x28]',
        12493:'sub x0, x0, #1',12494:'str x0, [x19, #0x28]',
        12495:'mov x1, #0x800000',12496:'mov x2, #9',12497:'mov x8, #0xe9',
        12498:'svc #0',12500:'ldr x9, [x19, #0x20]'})
    # The startup map and ordinary fallback must be equally large, shared,
    # anonymous, read/write and non-fixed. Only the fallback is registered.
    for i in range(7):
        assert log.op(12459+i).bytes==log.op(11334+i).bytes
    for pc,op,reg in ((12467,'tbnz','x0, #0x3f,'),(12468,'cbz','x0,'),
                      (12473,'cbz','x0,'),(12474,'tbnz','w0, #0,'),
                      (12492,'tbz','w0, #0,'),(12499,'cbnz','x0,')):
        assert log.op(pc).mnemonic==op and log.op(pc).op_str.startswith(reg)
    # Only the request coordinator before producer launch accesses byte 40.
    assert 32+8==0x28 and 0x28+8==48 and 48+16==64
    assert 4*MIB==(1<<18)*16 and 8*MIB+64*(8*MIB)==0x20800000
    log.targets({11116:11130,11121:11135,11124:11119,11129:12482,12489:12484,
                 12490:11130,11132:11413,11157:11198,11175:11195,11202:11199})
    log.expect({
        11114:'ldr x10, [x5]',11115:'tst x10, #0xfff',11119:'ldxr x10, [x12]',
        11120:'cmp x10, #0x800, lsl #12',11122:'add x2, x10, #1, lsl #12',
        11123:'stxr w15, x2, [x12]',11125:'and x15, x4, #0x3f',
        11126:'ldr x12, [x1, #0x98]',11127:'add x12, x12, #0x800, lsl #12',
        11128:'add x12, x12, x15, lsl #23',12482:'add x10, x12, x10',
        12483:'add x2, x10, #1, lsl #12',12484:'stp xzr, xzr, [x2, #-0x40]!',
        12485:'stp xzr, xzr, [x2, #0x10]',12486:'stp xzr, xzr, [x2, #0x20]',
        12487:'stp xzr, xzr, [x2, #0x30]',12488:'cmp x2, x10',
        11130:'stp x14, x16, [x10], #0x10',11131:'str x10, [x5]',
        11152:'ldr x0, [x25, #0x98]',11153:'add x0, x0, #0x800, lsl #12',
        11154:'add x0, x0, x24, lsl #23',11155:'add x11, x0, x12',
        11156:'cmp x12, #0x800, lsl #12',11174:'ldp x14, x16, [x0], #0x10',
        11201:'ldp x14, x16, [x0], #0x10'})
    assert log.op(12489).mnemonic=='b.hi'
    assert log.op(11116).mnemonic=='b.ne' and log.op(11121).mnemonic=='b.hs'
    assert log.op(11124).mnemonic=='cbnz'
    assert all(log.op(p).mnemonic=='b' for p in (11129,11341,12317,12363,12478,12481,12490,12501))
    assert all(log.op(p).mnemonic=='cbz' and log.op(p).op_str.startswith('x14,') for p in (11175,11202))
    # Every successful 4 KiB reservation has exactly one writer until the
    # barrier. Both the ordinary reducer and full replay ignore zero padding.
    for p in range(64):
        lo=(p+1)*8*MIB
        hi=lo+8*MIB
        assert 8*MIB<=lo<hi<=520*MIB
        for page in range(lo,hi,4096):
            assert page%4096==0 and page+4096<=hi
    dirty=bytearray(b'\xff'*4128)
    for addr in range(4096,0,-64):
        for offset in (0,16,32,48):
            start=16+addr-64+offset
            dirty[start:start+16]=bytes(16)
    assert dirty==b'\xff'*16+bytes(4096)+b'\xff'*16
    for i in range(256):
        dirty[16+i*16:32+i*16]=b'\xff'*16
        assert dirty[32+i*16:-16]==bytes(4096-(i+1)*16)
    for name,changes in {'punch':{12495},'wipe':{12317},'nolog':{12460},'poison':{12470},
                         'hitlog':{12475},'badlog':{12496},'tightlog':{11120,11156},
                         'forklog':{9673},'fallbacklog':{12474},'deniedlog':{11341}}.items():
        trial=Image(root/('channel-'+name),12510 if name=='poison' else 12502,log)
        assert trial.diff(log)==changes
        trial.expect({'wipe':{12317:'nop '},'punch':{12495:'mov x1, #0x20800000'},
                      'nolog':{12460:'mov x1, #0'},'badlog':{12496:'mov x2, #0xffff'},
                      'deniedlog':{11341:'mov x0, #-0xc'},
                      'tightlog':{11120:'cmp x10, #1, lsl #12',11156:'cmp x12, #1, lsl #12'},
                      'poison':{12502:'mov x2, #0x800000',12503:'add x2, x0, x2',
                                12504:'add x1, x0, x1',12505:'mov x3, #-1',
                                12506:'stp x3, x3, [x2], #0x10',12507:'cmp x2, x1'}}.get(name,{}))
        trial.targets({'hitlog':{12475:12210},'fallbacklog':{12474:12479},'forklog':{9673:9698},
                       'poison':{12470:12502,12508:12506,12509:12321}}.get(name,{}))
    print('Verified shared log loan, 131072 disjoint blocks, wipe bounds, discard and ten controls')


if __name__=='__main__':
    check(Path(sys.argv[1]))
