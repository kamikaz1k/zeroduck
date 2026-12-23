"""A fresh paired experiment must be chosen before either CLI sample."""
from contextlib import redirect_stdout
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'benchmarks/vm'))
import sample_open as app
from check_sample_lists import reject
from check_connected import check


def selection(root):
    identity=root/'cli.json'
    path=root/'open.json'
    _,start=app.cli.seal(identity,'control-copy')
    reject(app.lock,identity,path,'direct-index-next')
    spec,when=app.lock(identity,path,'channel-next')
    assert spec['reader']=='channel-next' and when>=start
    assert (spec,when)==app.lock(identity,path,None)
    reject(app.lock,identity,path,'channel-idle')
    original=json.loads(path.read_text())
    for field,wrong in [('reader','channel-idle'),('executable','0'*64),('drivers',''),
                        ('schedules',{}),('when',(start-timedelta(seconds=1)).isoformat())]:
        path.write_text(json.dumps({**original,field:wrong}))
        reject(app.lock,identity,path,None)
    path.write_text(json.dumps(original))
    identity.write_text(identity.read_text()+'\n')
    reject(app.lock,identity,path,None)
    clock=root/'clock.csv'
    for delta in (-3,1):
        t=when+timedelta(seconds=delta)
        clock.write_text('point,utc\nstart,'+t.isoformat()+'\n')
        if delta<0:
            reject(app.began,clock,when)
        else:
            app.began(clock,when)


def verify(root,tag,sample,controlled=False):
    engine,panel,rounds,*keys=(root/f'{tag}-sample-open.txt').read_text().split()
    assert sample==panel and keys==list(app.ALTERNATE) and int(rounds)==app.ROUNDS
    check(tag,root,extra=True)
    if not controlled:
        return
    cli_lines=(root/f'fixture48-{sample}.log').read_text().splitlines()
    expected=app.cli.reference(cli_lines,sample,'control-copy',keys,'a')
    for side,order in [('a',keys),('b',keys[::-1])]:
        transcript=(root/f'{tag}-{side}.log').read_text()
        ref,_=app.oracle(transcript,sample,'control-copy',order,side)
        assert [v for v,p in ref.pop('input')]==[v for v,p in expected['input']]
        assert ref=={k:v for k,v in expected.items() if k!='input'}
        assert ref['rows']=={'adjacent':2432,'spaced':3656}[sample]
        for prefix in ('verified ','sample ','oracle ',app.cli.V47,'SAMPLE'):
            lines=transcript.splitlines(keepends=True)
            del lines[next(i for i,line in enumerate(lines) if line.startswith(prefix))]
            reject(app.oracle,''.join(lines),sample,'control-copy',order,side)
        tied=[r for r in transcript.splitlines(keepends=True) if r.startswith('accepted-cutoff ')]
        if sample=='adjacent':
            assert len(tied)==31*len(app.cli.LIMITED)
            reject(app.oracle,transcript.replace(tied[0],'',1),sample,'control-copy',order,side)
        else:
            assert not tied


def fixture(prefix):
    assert prefix.startswith('live-fixture') and prefix.replace('-','').isalnum()
    root=app.TRACES
    for name in app.SAMPLES:
        tag=f'{prefix}-{name}'
        for side in 'ab':
            transcript=(root/f'{tag}-{side}.log').read_text()
            assert f'sample {name} '+str(dict(adjacent=2432,spaced=3656)[name])+'\n' in transcript
        reader='channel-next'
        data,spans={},{}
        for side in 'ab':
            path=root/f'{tag}-{side}.csv'
            keys=list(app.ALTERNATE)[::1 if side=='a' else -1]
            transcript=path.with_suffix('.log').read_text()
            ref,extra=app.oracle(transcript,name,'control-copy',keys,side)
            events,spans[side],_=app.connected.read(path,reader,side,app.ROUNDS,keys,ref['answers'],sample_log=extra)
            data.update(events)
        with (root/f'{tag}-sample-open.txt').open('w') as out:
            print(reader,name,app.ROUNDS,*app.ALTERNATE,file=out)
        with (root/f'{tag}.md').open('w') as out,redirect_stdout(out):
            app.connected.report(tag,data,spans,reader,app.ALTERNATE,protocol='sample-open',
                description='Synthetic protocol check only. Exclude this test from performance results.')
        verify(root,tag,name,controlled=True)
        paths=[root/f'{tag}-sample-open.txt',root/f'{tag}.md',app.VM/'sample_open_fixture.sh',
               app.VM/'connected.sh',app.VM/'sample_cases.sh',app.VM/'sample_open.py']
        for side in 'ab':
            paths.extend(root/f'{tag}-{side}{suffix}' for suffix in
                         ('.csv','.log','-load.csv','-load-start.txt','-load-end.txt'))
        (root/f'{tag}-evidence.sha256').write_text(app.hashes(paths))


if __name__=='__main__':
    assert __debug__
    with TemporaryDirectory() as tmp:
        selection(Path(tmp))
    if len(sys.argv)==3 and sys.argv[1]=='--fixture':
        fixture(sys.argv[2])
    else:
        for stem in sys.argv[1:]:
            for name in app.SAMPLES:
                verify(app.TRACES,f'{stem}-{name}',name)
    print('Verified selected readers, signed protocol, both directions and start time checks')
