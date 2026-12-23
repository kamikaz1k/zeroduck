"""Verify the independent path witnesses and their single common exit."""
from pathlib import Path
import sys
from packed_image import Image

directory=Path(sys.argv[1])
candidate=Image(directory/'direct-index-next',12206)
idle=Image(directory/'reach-idle',12213,candidate)
assert not idle.diff(candidate)
idle.targets({12207:12212,12211:73,73:8993})
idle.expect({12168:'str x3, [x12, #0xf0]',12183:'lsr x9, x4, #6',
             12197:'prfm pldl1keep, [x14]',12203:'prfm pldl1keep, [x15, x5]',
             12206:'mov x0, #2',12208:'mov x2, #4',12209:'mov x8, #0x40',
             12210:'svc #0',9002:'mov x0, #2'})
assert idle.op(12207).op_str.startswith('x1, ')
assert idle.op(12207).mnemonic=='adr' and idle.op(12211).mnemonic=='b'
assert idle.body[12212*4:]==b'hit\n'
for name,pc in [('refs',12168),('index',12183),('queue',12197),('extra',12203)]:
    witness=Image(directory/('reach-'+name),12213,idle)
    assert witness.diff(idle)=={pc}
    witness.targets({pc:12206})
    assert witness.op(pc).mnemonic=='b'
print('Verified four independent branch witnesses, marker and status')
