"""The three startup probes never enter query execution."""
from pathlib import Path
import sys
from packed_image import Image

assert __debug__
root=Path(sys.argv[1])
cli=Image(root/'v47',12155)
session=Image(root/'channel-fresh',12441)
for name,base,pc,target in [('cli',cli,0,70),('frame',session,12339,12374),
                            ('child',session,12385,70)]:
    probe=Image(root/('launch-'+name),len(base.body)//4,base)
    assert probe.diff(base)=={pc} and probe.op(pc).mnemonic=='b'
    probe.targets({pc:target})
    probe.expect({70:'mov x0, #0',71:'mov x8, #0x5d',72:'svc #0'})
    if pc:
        probe.targets({12440:12339,12383:12322})
        probe.expect({12374:'mov w9, #0xa2e',12379:'mov x8, #0x40',12380:'svc #0'})
    if name=='child':
        probe.targets({12346:12385,12361:12187,12362:12198})
        probe.expect({12339:'mov x0, #0x111',12344:'mov x8, #0xdc',12345:'svc #0',
                      12353:'mov x8, #0x104',12354:'svc #0'})
print('Verified the CLI exit, framed acknowledgements and waited child diagnostic')
