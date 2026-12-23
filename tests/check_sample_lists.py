"""Untimed controls for the independent shard-list comparison. No Parquet I/O."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/vm'))
import sample_lists as sample


def reject(fn,*args):
    try:
        fn(*args)
    except (AssertionError,ValueError,KeyError,FileExistsError):
        return
    raise AssertionError('accepted bad input')


def shell(script,*args,ok=True):
    prefix='''set -eu
export LC_ALL=C ORIGINAL=/tmp/fixture/hits
source benchmarks/vm/alternate_cases.sh
source benchmarks/vm/sample_cases.sh
'''
    run=subprocess.run(['bash','-c',prefix+script,'test',*args],text=True,capture_output=True)
    assert (run.returncode==0)==ok,(run.stdout,run.stderr,args)
    return run.stdout


def setup():
    assert sample.SAMPLES=={'adjacent':(61,62,63,64,65,66,67,68),'spaced':(5,16,27,38,49,60,71,82)}
    assert len({*sample.SAMPLES['adjacent'],*sample.SAMPLES['spaced'],*range(92,100)})==24
    for name,ids in sample.SAMPLES.items():
        runs=shell(r'''sample_files "$1"
shift
for key in "$@"; do
    alternate_setup "$key"
    printf '%s\t' "$key" "$sql" "$rank_rows" "$rank_field" "${args[@]}"
    printf '\n'
    sample_setup "$key"
    printf '%s\t' "$key" "$sql" "$rank_rows" "$rank_field" "${args[@]}"
    printf '\n'
done''',name,*sample.ALTERNATE).splitlines()
        for key,old,new in zip(sample.ALTERNATE,runs[::2],runs[1::2],strict=True):
            assert old.startswith(key+'\t')
            expected=old
            for old_id,move in zip(range(92,100),ids,strict=True):
                path=f'/tmp/fixture/hits/{old_id}.parquet'
                assert expected.count(path)==2
                expected=expected.replace(path,f'/tmp/fixture/hits/{move}.parquet')
            assert new==expected,(key,new,expected)
    shell('sample_files invalid',ok=False)
    # The entire section between the two clock requests must stay unchanged.
    def measured(stem):
        lines=(sample.VM/stem).read_text()
        assert lines.count('      clock_now\n')==2
        return lines.split('      clock_now\n')[1]
    assert measured('paired_lists.sh')==measured('sample_lists.sh')


def cutoffs(root):
    allowed=root/'allowed'
    actual=root/'actual'
    for n in (2,3):
        prefix='NULL,' if n==3 else ''
        high=[f'{prefix}0x{k:02X},{21-k}\n' for k in range(8)]
        tie=[f'{prefix}0x{k:02X},8\n' for k in range(8,23)]
        eligible=high+tie
        allowed.write_text(''.join(eligible))
        def test(rows,ok):
            actual.write_text(''.join(rows))
            shell('rank_field=$1; sample_members "$2" "$3"',str(n),allowed,actual,ok=ok)
        test(high+tie[:2],True)
        test(high+tie[-2:],True)
        test((high+tie[-2:])[::-1],True)  # The enclosing canonicalizer checks order first.
        test(high+tie[:1],False)
        test(high+tie[:3],False)
        test(high[1:]+tie[:3],False)
        test(high+[tie[1],tie[1]],False)
        test(high+[tie[2],tie[3].replace(',8',',7')],False)
        test(high+[tie[3],prefix+'0xFF,8\n'],False)
        test(high+[tie[4],'0xAA,1,8\n' if n==2 else '0xBB,8\n'],False)
        allowed.write_text(''.join(eligible+[tie[-1]]))
        test(high+tie[-2:],False)
        allowed.write_text(''.join(eligible+[prefix+'0xFF,7\n']))
        test(high+tie[-2:],False)


def log_control():
    data={}
    for name,ids in sample.SAMPLES.items():
        for side in ('a','b'):
            keys=list(sample.ALTERNATE)[::1 if side=='a' else -1]
            lines=['sample '+name+' 8000000','CROSSOVER '+' '.join(sample.ORDERS[side])]
            lines.extend(f'{i:064x}  /test/hits/{i}.parquet' for i in ids)
            for k in keys:
                size=20 if k in sample.ALL else 10 if k in sample.LIMITED else 1
                n=16 if k=='check-minor' else 10 if k in sample.LIMITED else 0
                lines.append(f'oracle {k} {"a"*64} {size} {n}')
                for exe in ('table','reader'):
                    for sched in '+^':
                        lines.append(f'verified {k} {exe} {sched}')
                if n>10:
                    lines+=['accepted-cutoff '+k+' '+'b'*64]*44
            args=name,'reader',keys,side
            ref=sample.reference(lines,*args)
            if side=='a':
                data[name]=ref
            else:
                assert data[name]==ref
            for i in (0,1,3,9,10,11,15,len(lines)-1,lines.index('accepted-cutoff check-minor '+'b'*64)):
                reject(sample.reference,lines[:i]+lines[i+1:],*args)
            reject(sample.reference,lines[:2]+lines[2:10][::-1]+lines[10:],*args)
            reject(sample.reference,[s.replace(' 10 16',' 10 10') for s in lines],*args)
            reject(sample.reference,[s.replace(' 10 10',' 9 10') for s in lines],*args)
            reject(sample.reference,[s.replace('reader ^','reader +') for s in lines],*args)
    # Independently known timings over two complete, simulated runs.
    sample_passes=[dict(direction=side,number=i,order=order,
                        times={k:(3.,4.,2.) for k in sample.ALTERNATE},
                        resources={j:(2250000,4194304,0) for j in range(3)})
                   for side in ['A','B'] for i,order in enumerate(sample.ORDERS[side.lower()]*2,1)]
    result=StringIO()
    orig=sample.summary
    try:
        sample.summary=lambda _:None
        with redirect_stdout(result):
            sample.report('model','reader',Path('model.json'),sample.datetime.now(sample.timezone.utc),
                          {n:(sample_passes,r,[]) for n,r in data.items()})
    finally:
        sample.summary=orig
    text=result.getvalue()
    assert text.count('| Both | reader | 2.000× | 2.000× | 28.00 | 56.00 | +0.00 | 2.000× | 24/24 |')==2
    assert text.count('1.500×, saving +14.00 ms')==2
    assert text.count('2.25 / 2.25 / 2.25')==48


def locking(root):
    path=root/'test.json'
    expected=sample.seal(path,'control-copy')
    assert expected[0]['binary']==sample.V47
    assert sample.seal(path,None)==expected
    reject(sample.seal,path,'control-copy')
    initial=json.loads(path.read_text())
    for key,value in [('reader','v47'),('binary','0'*64),('drivers',''),('rounds',6),('samples',{})]:
        path.write_text(json.dumps({**initial,key:value}))
        reject(sample.seal,path,None)


def fixture(raw):
    from goal_report import load
    keys=list(sample.ALTERNATE)
    lines=raw.with_suffix('.log').read_text().splitlines()
    name,=[line.split()[1] for line in lines if line.startswith('sample ')]
    ref=sample.reference(lines,name,'control-copy',keys,'a')
    assert ref['rows']==dict(adjacent=2432,spaced=3656)[name]
    expected=26 if name=='adjacent' else 10
    assert all(ref['eligible'][key]==expected for key in sample.LIMITED)
    data,answers,sig=load(raw,'control-copy')
    assert sig==(sample.V47,sample.DUCK,sample.V47,sample.TIMER)
    assert answers==ref['answers'] and list(data)==keys
    assert all(len(x)==sample.ROUNDS for x in data.values())
    print('Checked',name,'with',expected,'eligible rows per top ten and',
          3*(1+sample.ROUNDS)*len(keys),'timed and warmup calls')


if __name__=='__main__':
    assert __debug__
    setup()
    log_control()
    with TemporaryDirectory() as folder:
        cutoffs(Path(folder))
        locking(Path(folder))
    for raw in sys.argv[1:]:
        fixture(Path(raw))
    print('Verified both sets of 14 arguments and SQL, timing code, ties, schedules, reader selection and totals')
