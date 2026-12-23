"""Audit the optional inline scalar set, including three failure injections."""
from packed_image import Image, cs
import sys

old, main, busy, trap, require, fail = sys.argv[1:7]
old = Image(old,12080)
v = Image(main,12169,old)
changes={5394:12080,5810:12150,11547:12162,11557:12165}
assert v.diff(old)==set(changes)
assert len(list(cs.disasm(v.body[12080*4:],12080*4)))==89
v.targets(changes)
v.targets({
    11546:11548,11554:11569,11561:2496,11563:11560,
    12081:12088,12083:12088,12086:12090,12089:5676,
    12091:12088,12094:12098,12097:12100,12110:12112,
    12113:12132,12115:12140,12117:12144,12120:12112,12121:12088,
    12130:12112,12133:12114,12135:12112,12136:12141,12138:10060,
    12140:10060,12142:8353,12144:12141,12146:10060,12148:12145,12149:12137,
    12150:12160,12153:5818,12155:5818,12158:12154,12159:5817,
    12161:5811,12164:11548,12168:11560})
v.expect({2822:'ldr w9, [x0], #4',2826:'add x10, x0, x9',
          10050:'ldr w9, [x0], #4',10054:'add x10, x0, x9',
          5392:'cmp x9, #0x100, lsl #12',5536:'ldr x0, [sp, #0x618]',
          5537:'sub x9, x10, x0',5808:'ldr x15, [x0], #8',
          11545:'ldr x10, [sp, #0x640]',11562:'stlxr w12, x0, [x9]',
          12080:'cmp x9, #7',12082:'ldr x14, [sp, #0x640]',
          12084:'ldr x5, [sp, #0x630]',12085:'cmp x14, x5',
          12088:'mov x13, x9',12090:'ldr x14, [x14, #0x60]',
          12092:'neg x2, x9, lsl #3',12093:'cmp x9, #4',
          12095:'ldur x13, [x10, #-8]',12096:'lsr x13, x13, x2',
          12098:'ldur w13, [x10, #-4]',12099:'lsr w13, w13, w2',
          12100:'add x2, x9, #1',12101:'orr x13, x13, x2, lsl #56',
          12107:'and x15, x15, #0x3fffff',12108:'add x15, x14, x15, lsl #3',
          12109:'mov x2, #4',12111:'orr x13, x13, #0x8000000000000000',
          12112:'ldar x5, [x15]',12114:'eor x5, x5, x13',
          12116:'tst x5, #0x7fffffffffffffff',12118:'add x15, x15, #8',
          12119:'subs x2, x2, #1',12122:'sub x5, x15, x14',
          12123:'sub x5, x5, #0x20',12124:'sub x5, x5, x5, lsl #3',
          12125:'mov x15, #0x2000000',12126:'sub x15, x15, x5',
          12127:'add x15, x14, x15',12128:'mov x14, #0',
          12129:'mov x2, #0x80',12132:'ldaxr x5, [x15]',
          12134:'stlxr w5, x13, [x15]',12137:'add x7, x7, #1',
          12141:'add x15, x15, #1',12145:'ldxr x5, [x15]',
          12147:'stxr w5, x13, [x15]',12151:'sub x15, x15, #1',
          12152:'ldr x2, [x15]',12154:'ldxr x2, [x15]',
          12156:'orr x2, x2, #0x8000000000000000',12157:'stxr w3, x2, [x15]',
          12160:'sub x15, x15, #8',12162:'mov x1, #0x50000000',
          12163:'add x1, x1, #1, lsl #12',12165:'mov x1, #0x40000000',
          12166:'add x1, x0, x1',12167:'str x1, [x0, #0x60]'})
for pc,mnemonic in {11557:'cbnz',12081:'b.hi',12083:'cbz',12086:'b.eq',12091:'cbz',
        12094:'b.lo',12110:'cbnz',12113:'cbz',12115:'cbz',12117:'b.eq',12120:'b.ne',
        12121:'cbz',12133:'cbnz',12135:'cbnz',12136:'cbnz',12140:'cbz',
        12144:'cbnz',12148:'cbnz',12158:'cbnz'}.items():
    assert v.op(pc).mnemonic==mnemonic, pc
for pc in (12146,12153,12155):
    assert v.op(pc).mnemonic=='tbnz' and '#0x3f,' in v.op(pc).op_str
assert v.op(12150).mnemonic=='tbz' and v.op(12150).op_str.startswith('w15, #0, ')
# End-relative loads consume only the value and up to four length bytes.
encoded=set()
for n in range(8):
    size=4 if n<4 else 8
    assert n-size>=-4
    for b in (0,1,255):
        payload=bytes([b])*n
        raw=n.to_bytes(4,'little')+payload
        word=int.from_bytes(raw[-size:],'little')
        shifted=word >> ((-8*n) % (size*8))
        assert shifted==int.from_bytes(payload,'little')
        tag=shifted|((n+1)<<56)
        assert 0<tag<1<<63
        assert (tag^(tag|(1<<63)))==1<<63
        encoded.add(tag)
assert len(encoded)==22
assert 0x60+8 < 4<<20
entries=1<<22
assert (entries-1+4)*8 < 1<<28
assert (entries + 7*(entries-1) + 128)*8 <= (1<<28)+4096
busy, trap, require, fail = [Image(p,12169,v) for p in (busy,trap,require,fail)]
assert busy.diff(v)=={12107} and trap.diff(busy)=={12121,12131}
busy.expect({12107:'mov x15, #0'})
trap.targets({12121:12131,12131:73})
assert require.diff(v)=={12091,12131}
require.targets({12091:12131,12131:73})
assert fail.diff(v)=={11553}
fail.expect({11553:'mov x0, #-1'})
print('Verified packed lengths, first-use ownership, map bounds and collision controls')
