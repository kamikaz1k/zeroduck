"""Only alter the intended launch, publication and ranking failure edges."""
import sys
from packed_image import Image

root, *files = sys.argv[1:]
assert len(files) == 9
base = Image(root,12065)
require, mixed, failed, cancel, rank, must, clone, partial, status = [
    Image(path,12065,base) for path in files]
assert require.diff(base)=={11542,11554,11561}
require.targets({11542:11537,11554:11537,11561:11537,11538:11569,11571:2496})
require.expect({11537:'mov x26, #1',11541:'cmp x10, #1'})
for pc in (11542,11554,11561):
    assert base.op(pc).mnemonic==require.op(pc).mnemonic
    assert base.op(pc).op_str.rsplit('#',1)[0]==require.op(pc).op_str.rsplit('#',1)[0]
assert mixed.diff(base)=={11515}
mixed.targets({11515:9698,9698:11533})
assert mixed.op(11515).mnemonic=='cbnz' and mixed.op(11515).op_str.startswith('x20, ')
assert failed.diff(base)=={11553} and cancel.diff(base)=={11573}
failed.expect({11553:'mov x0, #-1'})
cancel.expect({11573:'mov x12, #1'})
cancel.targets({11579:11588,11590:11574,11592:11588})
assert rank.diff(base)=={11637,11638,11641}
rank.expect({11637:'cmp x5, #0',11641:'mov x5, #0x8400000'})
rank.targets({11638:11644,11640:11644,11643:11646})
assert rank.op(11638).mnemonic=='b.eq'
assert must.diff(rank)=={11644,11698}
must.targets({11644:11703,11698:11703,11703:73})
assert (must.op(11644).mnemonic,must.op(11698).mnemonic)==('b','b.ne')
for image,pc,op in [(clone,11674,'mov x0, #-1'),(partial,11679,'cmp x14, #3'),
                    (status,11755,'mov x0, #2')]:
    assert image.diff(rank)=={pc}
    image.expect({pc:op,11697:'cmp x14, #8'})
    image.targets({11676:11681,11680:11656,11682:11694,11698:11644,11645:5594})
print('Verified byte arena and ranking controls including partial launches and failed children')
