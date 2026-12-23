"""Shared pair tags must preserve exact equality, wraparound and capacity."""
import sys

from packed_image import Image

_, ref, four, two, one, clash, wrap, limit, replay=sys.argv
base=Image(ref,12155)
v=Image(four,12155,base)
assert v.diff(base)=={*range(5904,5910),5912,5913,*range(5915,5920),5983,5984,
                      6010,6016,6018,7830}
v.targets({5906:5995,5909:5915,5914:6016,5916:5987,5919:7831,
           5985:5997,5986:5904,5988:5995,5991:5995,5994:7825,5996:6184,
           6000:6011,6005:4886,6015:5910,6017:5982,6019:6016,6020:7828,
           6183:5982,6186:6192,6193:5982,7829:6124,7830:5917})
v.expect({
    5904:'eor w12, w10, w16',5905:'tst w12, #0x7f',
    5907:'lsr w10, w10, #7',5908:'add x10, x1, x10, lsl #5',
    5910:'str x16, [x10, #0x10]',5911:'sub x10, x10, x1',
    5912:'lsl w10, w10, #2',5913:'bfxil w10, w16, #0, #7',
    5915:'ldr x12, [x10]',5917:'lsr w10, w10, #7',5918:'add x10, x1, x10, lsl #5',
    5982:'add x5, x1, #0x400, lsl #12',5983:'add x5, x5, x4, lsl #2',
    5984:'ldar w10, [x5]',5987:'cmp x12, x14',5989:'ldr x12, [x10, #8]',
    5990:'cmp x12, x15',5992:'ldr x12, [x10, #0x10]',5993:'cmp x12, x16',
    5995:'add x4, x4, #1',6002:'add x12, x10, #8, lsl #12',
    6003:'mov x5, #0x40000000',6009:'add x5, x1, #0x400, lsl #12',
    6010:'add x5, x5, x4, lsl #2',6011:'add x12, x10, #0x20',
    6014:'stp x14, x15, [x10]',6016:'ldaxr w12, [x5]',6018:'stlxr w12, w10, [x5]',
    6181:'add x12, x4, #4',6182:'str x12, [sp, #0x618]',
    6184:'ldr x12, [sp, #0x618]',6185:'cmp x4, x12',6187:'sub x4, x4, #4',
    6189:'sub x4, x12, x4',6191:'str xzr, [sp, #0x618]',
    6192:'and x4, x4, #0x1ffffff',7831:'add x10, x10, #0x18'})
for pc,m in {5906:'b.ne',5985:'cbz',5988:'b.ne',5991:'b.ne',
             5994:'b.eq',6017:'cbnz',6019:'cbnz',6186:'b.ne'}.items():
    assert v.op(pc).mnemonic==m

start=260<<20
slots=1<<25
assert (4<<20)+4*slots<=start
assert ((1<<30)-start)//32==25034752<slots
for address in (start,start+32,(1<<30)-32):
    for value in (0,1,127,128,-(1<<63),1<<49,(1<<63)-1,-1):
        encoded=(address<<2)|(value&127)
        assert 0<encoded<1<<32 and (encoded>>7)<<5==address
        assert not ((encoded^value)&127)

for path,bits in ((four,22),(two,21),(one,20)):
    trial=Image(path,12155,v)
    assert trial.diff(v)==(set() if bits==22 else {6180,6188,6190})
    initial=1<<bits
    shift=25-bits
    trial.expect({6180:f'and x4, x4, #{initial-1:#x}',
                  6188:f'lsl x12, x4, #{shift}',
                  6190:f'add x4, x4, #{initial>>12:#x}, lsl #12'})
    stride=(1<<shift)-1
    assert initial+initial*stride==slots
    for i in (0,initial//2,initial-1):
        assert 0<i+4<slots
        assert initial<=initial+(i<<shift)-i<slots

forced=Image(clash,12155,v)
assert forced.diff(v)=={6180}
forced.expect({6180:'mov x4, #0'})
end=Image(wrap,12155,forced)
assert end.diff(forced)=={6190}
end.expect({6190:'mov x4, #0x1ffffff'})
short=Image(limit,12155,v)
assert short.diff(v)=={6003}
short.expect({6003:'mov x5, #0x10410000'})
small=Image(replay,12155,v)
assert small.diff(v)=={11120,11156}
small.expect({11120:'cmp x10, #4, lsl #12',11156:'cmp x12, #4, lsl #12'})
print('Verified packed pair slots, tag checks, counter addresses, wrap, capacity and replay')
