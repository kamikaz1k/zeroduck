"""Read-only control-flow, layout and measurement checks for fixed_work.hex."""
from pathlib import Path
import sys

from packed_image import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/vm'))
from work_diagnostic import interval,verify_driver,rho

assert __debug__
verify_driver()
program=Image(sys.argv[1],40)
program.targets({5:37,10:37,15:13,21:37,26:37,33:37})
program.expect({0:'sub sp, sp, #0x50',11:'mov x9, #0',12:'mov x10, #0x400000',
                13:'add x9, x9, x10',14:'subs x10, x10, #1',16:'str x9, [sp, #0x40]',
                27:'mov x0, #1',28:'mov x1, sp',29:'mov x2, #0x48',30:'mov x8, #0x40',
                32:'cmp x0, #0x48',34:'mov x0, #0',35:'mov x8, #0x5d',
                37:'mov x0, #2',38:'mov x8, #0x5d'})
assert program.op(15).mnemonic==program.op(33).mnemonic=='b.ne'
assert [i for i in range(40) if program.op(i).mnemonic=='svc']==[4,9,20,25,31,36,39]
for i,(start,mode) in enumerate([(1,1),(6,3),(17,3),(22,1)]):
    program.expect({start:f'mov x0, #{mode}',
                    start+1:f'add x1, sp, #{16*i:#x}' if i else 'mov x1, sp',
                    start+2:'mov x8, #0x71'})
    assert program.op(start+4).mnemonic=='cbnz' and program.op(start+4).op_str.startswith('x0,')
value=4194304*4194305//2
row=dict(start_s=7,start_ns=999000000,stop_s=8,stop_ns=1000000,
         cpu_start_s=1,cpu_start_ns=1000000,cpu_stop_s=1,cpu_stop_ns=2500000,sum=value)
assert interval(row)==(7999000000,8001000000,2,1.5)
for bad in (dict(sum=value-1),dict(cpu_start_ns=-1),dict(stop_ns=10**9),
            dict(cpu_stop_s=0),dict(start_s=10),dict(cpu_start_ns=2500000)):
    try:
        interval(row|bad)
    except AssertionError:
        continue
    raise AssertionError(bad)
assert rho([{'x':1,'y':2},{'x':2,'y':1}],'x','y')=='-1.00'
assert rho([{'x':1,'y':2},{'x':1,'y':1}],'x','y')=='—'
print('Fixed workload, sampled clocks, driver equivalence and six invalid records checked')
