"""Audit packed Darwin images. The host also pins the full SHA-256."""
from pathlib import Path
import re
import capstone as cs

decoder=cs.Cs(cs.CS_ARCH_ARM64,0)
expected={67:4,72:1,75:1,112:197,1508:4,1513:1,2474:197,2481:2,
          2502:7,2589:1,3009:197,4602:197}
for name in ('darwin','darwin-lookup','darwin-inline','darwin-v14'):
    image=(Path('.build')/name).read_bytes()[120:]
    calls={}
    previous=None
    # Inline data may stop a linear disassembly. Inspect every aligned word.
    for offset in range(0,len(image),4):
        ins=next(decoder.disasm(image[offset:offset+4],offset),None)
        if ins:
            assert not re.search(r'\b[xw]18\b',ins.op_str),(name,offset)
            if ins.mnemonic=='svc':
                assert ins.op_str=='#0x80' and previous.mnemonic=='mov'
                assert previous.op_str.startswith('x16, #')
                calls[offset//4]=int(previous.op_str.split('#')[1],0)
        previous=ins
    assert calls==expected,(name,calls)
    print(name,'Darwin syscall sites verified, no reserved x18 operands')
