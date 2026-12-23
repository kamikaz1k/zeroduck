"""Verify the checked-ID producer and both consumers for integer measures."""
from collections import defaultdict
import sys
from packed_image import Image

_,base,plane,*paths=sys.argv
control=Image(base,12155)
original=Image(plane,12312,control)
ids,wide,adj,guard,narrow,hit,lookup,packed,jump,same=(
    Image(path,length,control) for path,length in zip(paths,
      (12343,12379,12382,12412,12343,12379,12379,12379,12379,12382),strict=True))
assert ids.diff(control)=={2089,11935}
assert wide.diff(ids)=={12172,12251,12252}
assert adj.diff(wide)==set(range(12319,12333))
assert guard.diff(wide)=={12314}
assert ids.body[12205*4:12241*4]==original.body[12205*4:12241*4]
assert ids.body[12242*4:12312*4]==original.body[12242*4:12312*4]
for trial,parent,pc in ((narrow,ids,12178),(hit,wide,12178),(lookup,wide,12318),
                        (packed,wide,12347),(jump,wide,12338),(same,adj,12326)):
    assert trial.diff(parent)=={pc}
    trial.targets({pc:12238 if trial==same else 73})
    assert trial.op(pc).mnemonic==('b.eq' if trial==same else 'b')

# Before any read from scratch the conventional path sets X17 to zero
# or a valid definition cursor. It is never formed from a file integer.
control.expect({2055:'csel x17, x12, xzr, ne',2064:'ldrb w14, [x17], #1',
                743:'str x12, [sp, #0x68]',11984:'ldr x12, [sp, #0x68]',
                47:'sub x12, x12, x11'})
for v in (ids,wide,adj,guard):
    v.targets({2089:12312,11935:12155,12155:12177,12156:12177,12158:12177,
               12160:12177,12162:12177,12165:12177,12166:12177,12169:12172,
               12171:12177,12173:12177,12176:12205,12177:11981,12201:12314,
               12241:12178,12312:12314,12313:2061,12317:12333,
               12334:2088,12337:2088,12342:12333})
    v.expect({749:'cmp x9, #0x18',751:'ldr x10, [sp, #0x50]',
              752:'ldr x11, [sp, #0x58]',759:'ldr x12, [sp, #0x10]',
              760:'mov x13, #0x2000000',761:'add x12, x12, x13',
              9004:'mov x13, x24',12157:'ldr x4, [sp, #0x648]',
              12159:'ldr x4, [sp, #0x78]',12161:'ldr x4, [sp, #0x268]',
              12163:'ldr x4, [sp, #0x70]',12164:'cmp x4, x24',
              12167:'ldr x4, [sp, #0x780]',12168:'cmp x4, #2',
              12170:'cmp x4, #4',12172:'cmp x9, #0x10' if v==ids else 'cmp x9, #0x18',
              12174:'ldr x5, [sp, #0xc0]',12175:'cmp x5, x4',
              12188:'ldr x17, [sp, #0xc0]',12189:'neg x17, x17',
              12197:'ldr x1, [sp, #0x648]',12198:'ldr x10, [sp, #0x50]',
              12199:'fmov d29, x10',12200:'mov x15, #0',
              12315:'add x13, x13, #1',12316:'add x0, x0, #4',
              12318:'ldur w16, [x0, #-4]',12333:'cmp x11, #5',
              12335:'ldp x4, x5, [x3]',12336:'orr x4, x4, x5',
              12338:'add x0, x0, #0x10',12339:'add x3, x3, #0x10',
              12340:'add x13, x13, #4',12341:'sub x11, x11, #4'})
    for pc in (12155,12156,12158,12160,12162,12166,12317):
        assert v.op(pc).mnemonic=='cbz'
    for pc,name in ((2089,'b.ne'),(11935,'cbnz'),(12165,'b.ne'),(12169,'b.eq'),
                    (12171,'b.ne'),(12173,'b.hi'),(12176,'b.eq'),(12312,'tbnz'),
                    (12334,'b.lo'),(12337,'cbnz')):
        assert v.op(pc).mnemonic==name
    assert v.op(12312).op_str.startswith('x17, #0x3f, ')
    for pc,prior in enumerate([837,838,839,840,841,46,49,1700,2052,2053],12178):
        assert v.op(pc).bytes==control.op(prior).bytes
    for pc,prior in enumerate([2056,2057,2058,2059,1191,1192,1193],12190):
        assert v.op(pc).bytes==control.op(prior).bytes
    if v!=guard:
        v.expect({12314:'ldr w2, [x3], #4'})
    if v!=adj:
        v.targets({12320:12323,12322:12324,12325:12089,12331:2088,12332:11426})
        v.expect({12319:'fmov x4, d29',12321:'ldrsw x16, [x4, x16, lsl #2]',
                  12323:'ldr x16, [x4, x16, lsl #3]',12324:'ldr x4, [sp, #0x788]'})
        assert v.op(12320).mnemonic=='tbz' and v.op(12320).op_str.startswith('w17, #1, ')
        assert v.body[12326*4:12331*4]==control.body[11420*4:11425*4]
    # Verify register lifetimes on the baseline and direct paths, including
    # failed publication and overflow in the shared pair table.
    todo=[1191,12314]
    seen=set()
    writes=defaultdict(set)
    while todo:
        pc=todo.pop()
        if pc in seen: continue
        seen.add(pc)
        if pc in (4886,11304,11324,12238): continue
        op=v.op(pc)
        for reg in op.regs_access()[1]:
            writes[op.reg_name(reg)].add(pc)
        assert op.mnemonic not in ('br','blr','ret','svc')
        if op.mnemonic=='bl':
            assert pc==7003
            v.targets({pc:6976})
            for j in range(6976,6987):
                sub=v.op(j)
                assert sub.mnemonic in ('fmov','fcmp','fadd','fsub','fcsel')
                for reg in sub.regs_access()[1]:
                    writes[sub.reg_name(reg)].add(j)
            assert v.op(6987).mnemonic=='ret'
        elif op.mnemonic in ('b','tbz','tbnz','cbz','cbnz') or op.mnemonic.startswith('b.'):
            todo.append(op.operands[-1].imm//4)
        if op.mnemonic!='b': todo.append(pc+1)
    assert {2088,2089,2061,12082,11413,12312,12318,11132,11304,11324,4886}<=seen
    assert writes['x17']=={2064} and not writes['w17']
    assert not any(writes[r+'29'] for r in 'vbdhsq')
    assert writes['x0']=={2065,2070,11418,11435,11819,12087,12098,12316,12338}
    assert writes['x3']=={1191,2061,11416,11436,11820,12085,12099,12339,12410 if v==guard else 12314}
    assert not (writes['w0']|writes['w3'])
    assert writes['x13']=={2062,11417,11437,11821,12086,12100,12315,12340}

wide.targets({12251:12343,12344:12292,12346:12253,12352:12365,
              12361:12365,12363:12343,12364:12310,12375:12238})
for a,b,count in ((12347,11768,5),(12353,11774,8),(12365,11785,10),(12376,12283,2)):
    src=control if b<12155 else ids
    assert wide.body[a*4:(a+count)*4]==src.body[b*4:(b+count)*4]
wide.expect({12343:'cmp x15, #8',12345:'cmp x9, #0x10',12362:'subs x15, x15, #8',12378:'ret '})
assert wide.op(12344).mnemonic=='b.lo' and wide.op(12346).mnemonic=='b.ls'
assert wide.op(12375).mnemonic=='b.hs'
adj.targets({12320:12329,12326:2088,12330:12379,12332:12380,12380:12089,12381:6117})
adj.expect({12319:'ldr x4, [sp, #0x788]',12327:'fmov d0, x2',12328:'fmov d1, x16',
            12329:'fmov x5, d29',12331:'ldrsw x16, [x5, x16, lsl #2]',
            12379:'ldr x16, [x5, x16, lsl #3]'})
assert adj.op(12320).mnemonic==adj.op(12380).mnemonic=='cbnz'
assert adj.op(12330).mnemonic=='tbz' and adj.op(12330).op_str.startswith('w17, #1, ')
assert adj.body[12321*4:12326*4]==control.body[11420*4:11425*4]
guard.targets({12314:12379,12411:12315,**{i:12238 for i in [12384,12390,12396,12401,12405,12408,12409]}})
guard.expect({12380:'sub x4, x4, x11',12389:'cmp x5, x0',12395:'cmp x16, x30',
              12400:'cmp x5, x3',12404:'cmp x4, x5',12407:'cmn x5, x17',
              12410:'ldr w2, [x3], #4'})
# Four-byte IDs fit the original scratch for 2^24 eight-byte values.
assert (32<<20)+(4<<24)<=(160<<20)
for width in range(17,25):
    for i,(offset,shift) in enumerate(((0,0),(width>>2,2*(width&3)),
                                       (width>>1,4*(width&1)),(width-8,(-2*width)&63))):
        assert 0<=offset<=width-8 and shift+2*width<=64
        assert offset*8+shift==2*i*width
for kind in (2,4):
    assert bool((-kind)&2)==(kind==2)
for count in (1,2,4,5,9,10,31,32,33,65536,1<<24):
    step=4*((count-1)//4)
    assert 1<=count-step<=4 and step*4+4<=count*4
print('Verified ID scratch, sparse signed gathers, duplicate handling, page cursor guards and wide lanes')
