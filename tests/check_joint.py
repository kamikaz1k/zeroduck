"""Compare every packed instruction with the separately audited components."""
import sys
from packed_image import Image

v=Image(sys.argv[1],12155)
slots=Image(sys.argv[2],12155,v)
claim=Image(sys.argv[3],12180,v)
mapping=Image(sys.argv[4],12217,v)
four=Image(sys.argv[5],12180,v)
alloc=Image(sys.argv[6],12217,v)
both,mixed,replay,part=(Image(p,12242,v) for p in sys.argv[7:])

slot_edits=slots.diff(v)
claim_edits=claim.diff(v)
map_edits=mapping.diff(v)
assert not (slot_edits&claim_edits or slot_edits&map_edits or claim_edits&map_edits)
for reader,component in ((four,claim),(alloc,mapping)):
    assert reader.diff(component)==slot_edits and reader.diff(slots)==component.diff(v)
    assert reader.body[12155*4:]==component.body[12155*4:]
assert both.diff(alloc)==claim_edits=={5575,11254,11263,11646,11719,11725}
assert both.op(11254).bytes==four.op(11254).bytes
for pc in claim_edits-{11254}:
    old=four.op(pc)
    assert both.op(pc).mnemonic==old.mnemonic=='b'
    both.targets({pc:old.operands[-1].imm//4+62})
for pc in range(12155,12180):
    # All branch operands targeting within the block retain the old
    # relative displacement. For the six jumps back into the reader,
    # compare absolute branch targets and exact condition codes.
    old,new=claim.op(pc),both.op(pc+62)
    if pc in (12159,12164,12165,12168,12171,12177,12179):
        assert old.mnemonic==new.mnemonic and old.mnemonic in ('b','b.eq')
        both.targets({pc+62:old.operands[-1].imm//4})
    else:
        assert old.bytes==new.bytes
assert both.body[12155*4:12217*4]==mapping.body[12155*4:]
assert mixed.diff(both)=={6180,6190,11515}
mixed.expect({6180:'mov x4, #0',6190:'mov x4, #0x1ffffff'})
mixed.targets({11515:9698})
assert mixed.op(11515).mnemonic=='cbnz' and mixed.op(11515).op_str.startswith('x20, ')
assert replay.diff(both)=={11120,11156,11553}
replay.expect({11120:'cmp x10, #4, lsl #12',11156:'cmp x12, #4, lsl #12',11553:'mov x0, #-1'})
assert part.diff(both)=={11637,11638,11641,11679}
part.expect({11637:'cmp x5, #0',11641:'mov x5, #0x8400000',11679:'cmp x14, #3'})
assert part.op(11638).mnemonic=='b.eq'
part.targets({11638:11644})
print('Verified combined pair slots, private mapping, first count, all returns and failure controls')
