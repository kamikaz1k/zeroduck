"""Verify the lifecycle of the optional fixed-argument ZeroLang sessions."""
from pathlib import Path
import sys

from packed_image import Image


assert __debug__
folder=Path(sys.argv[1])
base=Image(folder/'v47',12155)
def get(name):
    return Image(folder/('session-'+name),12417 if name=='poison' else 12401,base)

fresh=get('fresh')
keys=get('keys')
slots=get('slots')
drop=get('drop')
sites=[15,112,2474,3009,4602,5346,5775,5957,6385,6478,6593,7484,8067,8495,
       9707,10279,10832,11341,11553]
# v47 loads every syscall number for mmap at the immediately preceding word.
mappings=[]
for pc in range(1,12155):
    try:
        op=base.op(pc)
    except StopIteration:
        continue
    if op.mnemonic=='svc' and base.op(pc-1).op_str=='x8, #0xde':
        mappings.append(pc)
    assert 'tpidr' not in op.op_str
assert mappings==sites
assert fresh.diff(base)=={0,5575,5671,*sites}
assert keys.diff(fresh)=={11553}
assert slots.diff(keys)==drop.diff(keys)=={12367,12369}
fresh.targets({0:12288,5671:12176})
fresh.expect({5575:'stp x5, xzr, [x15]',12176:'str xzr, [x2, #8]',
              12177:'str w5, [x2, #0x10]'})
for n,pc in enumerate(sites):
    wrapper=12212+4*n
    fresh.targets({pc:wrapper,wrapper+1:12155,wrapper+3:pc+1})
    fresh.expect({pc-1:'mov x8, #0xde',wrapper:'str x30, [sp, #-0x10]!',
                  wrapper+2:'ldr x30, [sp], #0x10'})
    for i,code in enumerate(('str','bl','ldr','b')):
        assert fresh.op(wrapper+i).mnemonic==code
    assert fresh.op(pc).mnemonic=='b'

# Only a successful syscall can add a record. Each reservation is private
# until child exit and the parent waits before reading any of them.
fresh.expect({12155:'svc #0',12157:'stp x9, x10, [sp, #-0x20]!',
              12158:'stp x11, x12, [sp, #0x10]',12159:'mrs x9, tpidr_el0',
              12160:'ldaxr x10, [x9]',12162:'add x11, x10, #0x10',
              12163:'stlxr w12, x11, [x9]',12165:'add x11, x9, x10',
              12166:'stp x0, x1, [x11, #0x40]',12167:'ldp x11, x12, [sp, #0x10]',
              12168:'ldp x9, x10, [sp], #0x20',12169:'ret ',
              12187:'ldr x21, [x19]',12189:'sub x21, x21, #0x10',
              12190:'add x8, x19, x21',12191:'ldp x0, x1, [x8, #0x40]',
              12192:'mov x8, #0xd7',12193:'svc #0',12196:'str xzr, [x19]'})
fresh.targets({12156:12169,12161:12170,12164:12160,12170:73,12178:5672,
               12188:12197,12194:12210,12195:12189,12203:12210,12208:12210,
               12210:73,12211:70})
assert fresh.op(12156).op_str.startswith('x0, #0x3f,')
assert fresh.op(12161).op_str.startswith('w10, #0x13,')
assert 64+(1<<19)<1<<20

# Nothing touches the outer Linux stack or the argument strings. The copied
# input stack ends with argv[argc]. Its lower guard remains inaccessible.
fresh.expect({12289:'mov x1, #0x400000',12291:'mov x3, #0x22',12294:'mov x8, #0xde',
              12297:'mov x19, x0',12298:'msr tpidr_el0, x19',
              12299:'add x0, x19, #0x100, lsl #12',12300:'mov x1, #0x10000',
              12301:'mov x2, #0',12302:'mov x8, #0xe2',
              12306:'mov x1, #0x50400000',12308:'mov x3, #0x22',
              12314:'mov x23, x0',12315:'str x0, [x19, #0x18]',12316:'mov x24, sp',
              12317:'ldr x25, [x24]',12318:'add x25, x25, #2',
              12319:'cmp x25, #0x20, lsl #12',12321:'add x20, x19, #0x300, lsl #12',
              12325:'mov x8, #0x3f',12328:'cmp x0, #1',12331:'cmp w9, #0x2e',
              12334:'ldr x10, [x24, x9, lsl #3]',12335:'str x10, [x20, x9, lsl #3]',
              12337:'cmp x9, x25',12339:'mov x0, #0x111',12340:'mov x1, x20',
              12344:'mov x8, #0xdc',12345:'svc #0',12348:'mov x22, x0',
              12349:'mov x0, x22',12350:'add x1, x19, #0x10',12353:'mov x8, #0x104',
              12355:'cmn x0, #4',12357:'cmp x0, x22',12359:'ldr w9, [x19, #0x10]',
              12198:'add x0, x19, #0x110, lsl #12',12199:'mov x1, #0x1f0000',
              12200:'mov x2, #4',12201:'mov x8, #0xe9',12374:'mov w9, #0xa2e',
              12375:'strh w9, [x19, #8]',12378:'mov x2, #2',12379:'mov x8, #0x40',
              12381:'cmp x0, #2'})
fresh.targets({**{i:12210 for i in (12296,12304,12313,12320,12329,12332,12347,
                                    12358,12360,12382)},12327:12211,12338:12334,
               12346:12385,12356:12349,12361:12187,12362:12198,12364:12374,
               12383:12322,12400:888})
for i,r in enumerate([*range(1,19,2),21,23,25,27,29,19]):
    fresh.expect({12385+i:f'ldp x{r}, x{r+1}, [x19, #0x30]'})
assert 0x110000+0x1f0000==0x300000
assert 0x300000+8*(0x20<<12)==0x400000

# Only the private arena selected after launch can be retained. A cancelled
# publication still reaches the same cleanup. Header and ranking arrays are
# discarded in both variants. Record and abandoned-tail counts are initialized
# before publication without relying on previously zero-filled pages.
keys.targets({11542:2496,11553:12171,12175:11554,11561:2496,11563:11560,
              12368:12205,12373:12205})
keys.expect({12171:'mrs x8, tpidr_el0',12172:'ldr x0, [x8, #0x18]',
             12173:'str x0, [x8, #0x20]',12174:'mov x8, #0xde',
             12363:'ldr x9, [x19, #0x20]',12365:'str xzr, [x19, #0x20]',
             12366:'mov x0, x23',12367:'mov x1, #0x8400000',12369:'nop ',
             12370:'mov x1, #0x40000000',12371:'add x0, x23, x1',
             12372:'mov x1, #0x10400000',12205:'mov x2, #4',12206:'mov x8, #0xe9'})
slots.expect({12367:'mov x1, #0x400000',12179:'add x1, x23, #0x400, lsl #12',
              12180:'mov x2, #0x8400000',12181:'add x2, x23, x2',
              12182:'movi v0.16b, #0',12183:'stp q0, q0, [x1], #0x20',
              12184:'cmp x1, x2'})
slots.targets({12369:12179,12185:12183})
drop.expect({12367:'mov x1, #0x50400000'})
drop.targets({12369:12374})
assert (0x8400000-0x400000)//4==1<<25
assert 0x40000000+0x10400000==0x50400000

limit,hit,decline,mixed,failed,race,poison=map(get,
    ('limit','hit','decline','mixed','failed','race','poison'))
assert limit.diff(keys)=={12161} and limit.op(12161).op_str.startswith('w10, #6,')
assert hit.diff(keys)==decline.diff(keys)=={12364}
for image,op in [(hit,'cbz'),(decline,'cbnz')]:
    assert image.op(12364).mnemonic==op
    image.targets({12364:12210})
assert mixed.diff(decline)=={11515} and failed.diff(decline)=={11553}
mixed.targets({11515:9698,9698:11533})
failed.expect({11553:'mov x0, #-1'})
assert race.diff(keys)=={11560,11573}
race.expect({11560:'mov x11, #0',11573:'mov x12, #1'})
assert poison.diff(keys)=={12366}
poison.targets({12366:12401,12404:12210,12407:12210,12412:12415,12414:12411,12416:12367})
poison.expect({12401:'ldr x2, [x23]',12402:'mov x1, #0x8400000',
               12405:'mov x8, #0x40000000',12410:'mov x0, #-1',12413:'str x0, [x1], #8'})
print('Session control, all 19 mmap sites, guard, 32,768 mapping limit and three cleanup paths verified')
