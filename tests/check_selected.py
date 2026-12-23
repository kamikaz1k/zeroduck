"""Validate the installed CLI and the two frozen experimental readers."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import subprocess
import sys

from check_layout import validate

ROOT=Path(__file__).resolve().parents[1]
GOAL=ROOT/'benchmarks/results/goal'


def static_check(folder):
    chosen=json.loads((GOAL/'sample48-selection.json').read_text())
    live=json.loads((GOAL/'sample48-open-selection.json').read_text())
    assert chosen['reader']=='direct-index-next' and live['reader']=='channel-idle'
    for name,digest in [('v47',chosen['v47']),(chosen['reader'],chosen['binary']),
                        (live['reader'],live['executable'])]:
        image=folder/name
        assert sha256(image.read_bytes()).hexdigest()==digest,name
        validate(image,table=True,session=name==live['reader'])
        # A direct syscall and its session trampoline must never be interchangeable.
        try:
            validate(image,table=True,session=name!=live['reader'])
        except ValueError as exc:
            assert 'schema' in str(exc)
        else:
            raise AssertionError('wrong schema allocation path accepted')
        print(name,digest)


def smoke(folder):
    source='examples/orders.parquet'
    def call(reader,*args):
        env=os.environ.copy()
        if reader=='default':
            env.pop('ZEROLANG_READER',None)
        else:
            env['ZEROLANG_READER']=reader
        return subprocess.run(['./table',*args,source],cwd=ROOT,env=env,
                              text=True,capture_output=True,timeout=90)
    for name in ('default','direct-index-next'):
        scalar=call(name,'region','starts_with',':C','amount','@')
        assert scalar.returncode==0 and scalar.stdout=='3,200,2,80,120,200/2\n',scalar
        ranked=call(name,'--by','region','region','starts_with',':','customer_id','+#d10')
        assert ranked.returncode==0 and sorted(ranked.stdout.splitlines())==['0x4341,2','0x5553,2'],ranked
        failed=call(name,'absent','eq','1','amount','@')
        assert failed.returncode==2 and not failed.stdout,failed
        print(name,'filtered aggregate, two tied distinct groups and missing column verified')
    invalid=call('channel-idle','region','starts_with',':C','amount','@')
    assert invalid.returncode==2 and not invalid.stdout and 'ZEROLANG_READER' in invalid.stderr
    assert (ROOT/'.build/table').read_bytes()==(folder/'v47').read_bytes()
    assert (ROOT/'.build/table-direct-index-next').read_bytes()==(folder/'direct-index-next').read_bytes()
    print('Default and experimental caches match the frozen binaries. Session input rejected by the CLI selector.')


if __name__=='__main__':
    assert __debug__
    if len(sys.argv)==2:
        static_check(Path(sys.argv[1]))
    else:
        with TemporaryDirectory() as path:
            folder=Path(path)
            for name in ('v47','direct-index-next','channel-idle'):
                hexfile=ROOT/('engine/table.hex' if name=='v47' else 'experiments/'+name+'.hex')
                subprocess.run([ROOT/'.tools/zero','pack','--file',hexfile,'--out',folder/name,'--executable'],
                               check=True,capture_output=True)
            static_check(folder)
            smoke(folder)
