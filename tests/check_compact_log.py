"""Bound packed 96-bit pairs and check all probe and replay edges."""
import sys

from packed_image import Image
from check_reuse_pairs import check_live


def verify(v,tight=False,bulk=False):
    # A group is always the full counter pointer. For integers, including
    # NULL and zero, it is in the second map. For byte keys the interner
    # provides a stable address in the lower GiB of the byte arena.
    v.expect({11071:'ldr x4, [sp, #0x608]',11077:'add x5, x5, #8',
              11079:'ldr x5, [x1, #0x98]',11086:'mov x12, #0x40000',
              11087:'and x4, x4, #0x3ffff',11088:'add x10, x5, x4, lsl #4',
              11100:'add x5, x10, #8',11104:'add x14, x2, #8',
              12080:'ldr x5, [x1, #0x98]',12081:'add x5, x5, #0x400, lsl #12',
              12084:'ldr x2, [sp, #0x608]',12086:'ldr x2, [x1, #0x98]',
              12087:'add x10, x1, #0xa0',12088:'ldaxr x12, [x10]',
              12090:'stlxr w12, x2, [x10]',12093:'clrex ',12094:'cmp x12, x2',
              12096:'add x10, x1, #1, lsl #12'})
    v.targets({11072:11104,11075:12080,11076:11101,11078:11101,
               12082:11076,12083:12096,12085:12087,12089:12093,12091:12088,
               12092:12096,12095:4886,12097:11121 if tight else 11118})
    for i,op in [(12083,'cbnz'),(12085,'cbnz'),(12089,'cbnz'),(12091,'cbnz'),(12095,'b.ne')]:
        assert v.op(i).mnemonic==op
    p=11121 if tight else 11118
    w=11115 if tight else 12098
    q=11113 if tight else 11115
    v.expect({p:'add x12, x10, x15, lsl #3',p+1:'ldxr x10, [x12]',
              p+2:'cmp x10, #0x600, lsl #12',
              p+4:'add x2, x10, #3, lsl #12' if bulk else 'add x2, x10, #0xc00',
              p+5:'stxr w15, x2, [x12]',p+7:'and x15, x4, #0x3f',
              p+8:'ldr x12, [x1, #0x98]',p+9:'add x12, x12, #0x800, lsl #12',
              p+10:'add x12, x12, x15, lsl #23',
              q:'tst x10, #0xfff' if bulk else 'tst x10, #0x3ff',
              w:'ldr x2, [x1, #0xa0]',w+1:'sub w2, w14, w2',
              w+2:'str w2, [x10, #8]',w+3:'str x16, [x10], #0xc',
              11119 if tight else 11131:'str x10, [x5]'})
    v.targets({p+3:11135,p+6:p+1,11120 if tight else 11132:11413})
    if tight:
        check_live(v,False,False)
        v.targets({11114:12083,11132:12098,12099:11115})
        v.expect({1192:'mov x5, #0x2c00000',1193:'add x5, x30, x5',1194:'fmov d22, x5',
                  11110:'fmov x10, d22',12098:'add x10, x12, x10'})
        assert v.op(11114).mnemonic=='b.eq'
    else:
        v.targets({11116:11130,11117:12083,11130:12098,12102:11131})
        v.expect({11129:'add x10, x12, x10'})
    # The reducer must reconstruct every full pointer including shared
    # replay. Even the lookahead must fit all 12 bytes of the future pair.
    v.expect({11152:'ldr x0, [x25, #0x98]',12103:'ldr x18, [x25, #0xa0]',
              12104:'add x0, x0, #0x800, lsl #12',11154:'add x0, x0, x24, lsl #23',
              11155:'add x11, x0, x12',11156:'cmp x12, #0x600, lsl #12',
              11159:'mov x13, #0x1000',12106:'add x5, x13, x13, lsr #1',
              12107:'cmp x5, x12, lsl #1',11164:'add x5, x26, x13, lsl #1',
              11165:'lsr x13, x13, #3',11166:'sub x13, x13, #1',
              11453:'add x10, x0, #0x54',11454:'cmp x10, x11',
              11456:'ldr x12, [x10]',11457:'ldr w10, [x10, #8]',
              11458:'add x10, x18, x10',12118:'prfm pstl1keep, [x10]'})
    v.targets({11153:12103,12105:11154,11157:11198,11158:11198,
               11160:12106,12108:11161,11161:11164,11163:11160,
               11180:12109,12111:11453,11196:11174,11201:12112,12116:11203,
               11455:11326,11464:12117,12119:11326,11330:11181,11333:11105})
    assert v.op(11455).mnemonic=='b.hs'
    for k,dest in [(11174,11195),(12112,11199)]:
        v.expect({k:'ldr w14, [x0, #8]',k+1:'ldr x16, [x0], #0xc',
                  k+3:'add x14, x18, x14'})
        v.targets({k+2:dest})
        assert v.op(k+2).mnemonic=='cbz'
    # After the producer barrier, logging is off and grouped DISTINCT
    # counts are canonical. Neither group ranking nor composite mode runs.
    pending=[12104]
    reached=set()
    known={11108:6180,11138:11141,11146:11147,11148:11149,7826:11145,7829:6124}
    v.targets({11108:6180,11138:11141,11146:2088,11148:2088,7826:11145,7829:6124})
    assert [v.op(pc).mnemonic for pc in known]==['cbz','cbnz','cbz','cbnz','cbz','cbz']
    while pending:
        pc=pending.pop()
        if pc in reached: continue
        reached.add(pc)
        if pc in (4886,10286): continue
        op=v.op(pc)
        assert not set(map(op.reg_name,op.regs_access()[1])) & {'w18','x18'}, (pc,op.op_str)
        assert op.mnemonic not in ('bl','ret','br','svc'),pc
        if pc in known:
            pending.append(known[pc])
            continue
        if op.mnemonic in ('b','tbz','tbnz','cbz','cbnz') or op.mnemonic.startswith('b.'):
            pending.append(op.operands[-1].imm//4)
        if op.mnemonic!='b': pending.append(pc+1)
    assert {11177,11458,12115,11184,11218,6180,11324}<=reached


def geometry():
    mib=1<<20
    assert 1<<18==4*mib//16
    assert 4*mib-8<4*mib<4*mib+8<8*mib
    assert 8*mib+63*(8*mib)+6*mib<=520*mib
    # Every limit is reached exactly. The low bits are zero only at
    # block boundaries despite the 12-byte stride.
    for mask,block in [(1023,3072),(4095,12288)]:
        assert 6*mib%block==0 and block%12==0
        assert [p for p in range(0,2*block+1,12) if not p&mask]==[0,block,block*2]
        for used in range(block,6*mib+1,block):
            capacity=4096
            while capacity+(capacity>>1)<2*used: capacity*=2
            assert 2*(used//12)<=capacity//8 and capacity*2<=16*mib
            for distance in range(12,181,12):
                if (used-distance)+84<used:
                    assert (used-distance)+84+12<=used
    for base in [0x400000, 0xfffffff000, 0x7ffffffffff000]:
        for n in [8,4*mib-8,4*mib,4*mib+8,132*mib+8,1024*mib-24]:
            assert 0<((base+n)-base)&0xffffffff==n


if __name__=='__main__':
    _,base,slim,tight,bulk,*controls=sys.argv
    src=Image(base,12080)
    slim,tight,bulk=(Image(p,12120,src) for p in (slim,tight,bulk))
    assert slim.diff(src)=={11075,11115,11117,11120,11122,11130,11153,11156,11160,
                           *range(11174,11179),11180,11201,11202,11453,
                           *range(11456,11460),*range(11461,11465)}
    assert tight.diff(slim)=={*range(1192,1198),*range(11110,11133),*range(12097,12103)}
    assert bulk.diff(tight)=={11113,11125}
    verify(slim)
    verify(tight,True)
    verify(bulk,True,True)
    small,shared,failure,short,reject=[Image(p,12120,tight) for p in controls]
    assert small.diff(tight)=={11123,11156}
    small.expect({11123:'cmp x10, #0xc00',11156:'cmp x12, #0xc00'})
    assert shared.diff(tight)=={11158}
    shared.targets({11158:11198})
    assert failure.diff(tight)=={11341}
    failure.expect({11341:'mov x0, #-0xc'})
    assert short.diff(tight)=={11326}
    short.expect({11326:'mov x8, #1'})
    assert reject.diff(tight)=={12094}
    reject.expect({12094:'cmp x12, xzr'})
    geometry()
    print('Verified compact log sizes, boundary arithmetic, pointer recovery, prefetch and replay')
