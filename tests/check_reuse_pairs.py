"""Audit the direct and nullable grouped-measure loops and the recent-pair filter."""
import sys
from packed_image import Image


def check_live(v, registers, cache, *, cache_write=12105, raw=False, plain=False):
    # Traverse the actual decoder until reject, page completion or the reducer.
    # 11149 only enters the reducer during shared replay after the barrier.
    todo=[1191]
    done=set()
    seen=set()
    watch={'x6','x7','w6','w7'}|{t+str(r) for r in (18,19,22) for t in 'bhsdvq'}
    while todo:
        i=todo.pop()
        if i in seen: continue
        seen.add(i)
        if i in (11304,4886,11324): continue
        ins=v.op(i)
        ops={ins.reg_name(r) for group in ins.regs_access() for r in group}
        if watch & ops:
            done.add(i)
        if ins.mnemonic=='bl':
            assert i==7003
            v.targets({i:6976})
            for sub in range(6976,6987):
                op=v.op(sub)
                assert not watch & {op.reg_name(r) for group in op.regs_access() for r in group}
                assert op.mnemonic in ('fmov','fcmp','fadd','fsub','fcsel')
            assert v.op(6987).mnemonic=='ret'
        assert ins.mnemonic not in ('br','blr','ret','svc')
        if ins.mnemonic in ('b','tbz','tbnz','cbz','cbnz') or ins.mnemonic.startswith('b.'):
            target=ins.operands[-1].imm//4
            if target==11304: assert i==(5899 if registers else 2090)
            todo.append(target)
        if ins.mnemonic!='b':
            todo.append(i+1)
    expected=set() if plain else {1194,11110}
    if cache: expected.add(cache_write)
    if registers:
        expected.update((1195,1196,1197,5888,5889,5891,5892,5897,5898))
        expected.update((11420,11421,11423,11424) if raw else (11421,11422,11424,11425))
    assert {11304,11324,4886,5888,11416,2061,11130,11135,7003} <= seen
    assert done==expected,done^expected


def check_registers(v):
    v.targets({1199:11407,2090:5897,5890:2088,5893:6117,5899:11304,11423:11414,11426:6117})
    v.expect({1195:'fmov d18, x6',1196:'fmov d19, x7',1197:'mov x6, #0',
              1198:'sub x30, x30, #1',5897:'fmov x6, d18',5898:'fmov x7, d19'})
    for pc in (5888,11421):
        v.expect({pc:'cmp x6, x2',pc+1:'ccmp x7, x16, #0, eq',
                  pc+3:'mov x6, x2',pc+4:'mov x7, x16'})
        assert v.op(pc+2).mnemonic=='b.eq'


def check_filter(v):
    v.targets({11111:12080,11116:11130,11117:12096,12087:12091,
               12090:11113,12095:11413,12107:11118})
    assert v.op(11111).mnemonic=='tbnz' and v.op(11111).op_str.startswith('w10, #0, ')
    assert v.op(12087).mnemonic=='b.eq'
    v.expect({11109:'and x15, x4, #0x3f',11113:'add x5, x10, x15, lsl #3',
              12080:'sub x10, x10, #1',12081:'and x5, x4, #0xfff0',
              12082:'add x5, x10, x5',12083:'add x5, x5, #0x10, lsl #12',
              12084:'ldp x2, x15, [x5]',12085:'cmp x2, x14',
              12086:'ccmp x15, x16, #0, eq',12088:'stp x14, x16, [x5]',
              12089:'and x15, x4, #0x3f',12091:'ldr w12, [x10, #0x200]',
              12092:'subs w12, w12, #8',12093:'csel w12, w12, wzr, hs',
              12094:'str w12, [x10, #0x200]',12096:'sub x10, x5, x15, lsl #3',
              12097:'ldr w12, [x10, #0x200]',12098:'add w12, w12, #0x100',
              12099:'cmp w12, #8, lsl #12',12100:'mov w2, #-0x20000',
              12101:'csel w12, w2, w12, ge',12102:'str w12, [x10, #0x200]',
              12103:'tst w12, #0x80000000',12104:'cinc x10, x10, pl',
              12105:'fmov d22, x10',12106:'add x10, x1, #1, lsl #12'})
    # The cursor and 32-bit balance precede the 64 KiB exact-pair cache.
    # The lower integer identity buffer ends at 42.5 MiB, followed by
    # cursor words at 44 MiB. References start at 48 MiB.
    assert 64*8+4 < 65536
    assert (44<<20)+65536+0xfff0+16 < 48<<20


if __name__=='__main__':
    _,base,prepare,regs,bit,both,hit,suspend,resume,small,shared,fail=sys.argv
    src=Image(base,12080)
    prepare,regs=(Image(n,12080,src) for n in (prepare,regs))
    bit,both=(Image(n,12108,src) for n in (bit,both))
    assert prepare.diff(src)=={*range(1192,1198),*range(11110,11117)}
    assert bit.diff(src)=={*range(1192,1198),11110,11111,11112,11117}
    assert regs.diff(prepare)==both.diff(bit)=={*range(1195,1200),2090,*range(5888,5900),*range(11421,11429)}
    for v,have_regs,have_cache in ((prepare,False,False),(regs,True,False),(bit,False,True),(both,True,True)):
        v.expect({1192:'mov x5, #0x2c00000',1193:'add x5, x30, x5',
                  1194:'fmov d22, x5',11110:'fmov x10, d22'})
        check_live(v,have_regs,have_cache)
        if have_regs: check_registers(v)
        if have_cache: check_filter(v)
        else: v.targets({11114:11130})
    hit,suspend,small,shared,fail=(Image(p,12108,both) for p in (hit,suspend,small,shared,fail))
    resume=Image(resume,12111,both)
    assert hit.diff(both)=={12091} and suspend.diff(both)==resume.diff(both)=={12101}
    hit.targets({12091:4886})
    suspend.targets({12101:4886})
    assert suspend.op(12101).mnemonic=='b.ge'
    resume.targets({12101:12108,12108:4886,12110:12102})
    assert resume.op(12108).mnemonic=='cbz'
    assert resume.op(12109).bytes==both.op(12101).bytes
    assert small.diff(both)=={11120,11156}
    small.expect({11120:'cmp x10, #1, lsl #12',11156:'cmp x12, #1, lsl #12'})
    assert shared.diff(both)=={11158} and shared.op(11158).mnemonic=='b'
    shared.targets({11158:11198})
    assert fail.diff(both)=={11341}
    fail.expect({11341:'mov x0, #-0xc'})
    print('Verified page register lifetimes, worker cache bounds, admission controls and fallbacks')
