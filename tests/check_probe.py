"""Ensure timing controls actually execute the reader, up to the named hooks."""
from pathlib import Path
import capstone
cs=capstone.Cs(capstone.CS_ARCH_ARM64,0)
cs.detail=True
def check(base,variant,branches,extra=0):
    a,b=[(Path('.build')/name).read_bytes()[120:] for name in (base,variant)]
    assert len(b)==len(a)+4*extra
    assert {i//4 for i in range(0,len(a),4) if a[i:i+4]!=b[i:i+4]}=={i for i in branches if i<len(a)//4}
    for i,target in branches.items():
        op=next(cs.disasm(b[4*i:4*i+4],4*i))
        assert op.mnemonic=='b' and op.operands[-1].imm==target*4,(variant,i,op.op_str)
for name in ['join','reduced']:
    check(name,'build-'+name+'-scalar',{4792:2587})
    check(name+'-by','build-'+name+'-grouped',{4792:2587})
    check(name,'worker-after' if name=='join' else 'worker',{2513:4880,4901:4435},30)
check('join','profile-join',{0:4880,4901:4750},30)
for name in ['join','join-by']:
    a,b=[(Path('.build')/n).read_bytes() for n in (name,'nohint-'+name)]
    i=120+1322*4
    assert a[:i]==b[:i] and a[i+4:]==b[i+4:] and b[i:i+4].hex()=='00008092'
print('Build stops, parent and child samplers match corresponding packed readers')
