"""Producer overlap, failure propagation and optional digest-cost measurement."""
from pathlib import Path
from threading import Event
from time import thread_time_ns
from unittest.mock import patch
import argparse,unittest
import pyarrow as pa

from common import now,read,write
from ice_catalog import SCHEMA
from ice_rewrite import compact
from ice_store import clock,digest


class Upload:
    root='in-memory'
    def __init__(self,fail=None):
        self.closed=Event()
        self.uploaded=[]
        self.staged=[]
        self.fail=fail

    def put(self,path,raw,kind,identical):
        if not self.closed.wait(5):raise AssertionError('staging waited on the upload')
        if self.fail=='upload':raise OSError('injected upload failure')
        assert kind=='rewrite_write' and identical
        assert path==self.root+'/data/'+digest(raw)+'.parquet'
        self.uploaded.append(path)

    def add(self,path,body):
        self.closed.set()
        if self.fail=='stage':raise OSError('injected stage failure')
        if path!=self.root+'/data/'+digest(body)+'.parquet':raise AssertionError('different output')
        self.staged.append(path)


def tiny(w,*,stage=True,share_name=True):
    if not stage:w.closed.set()
    data=[pa.table([[i],[i*2],[1]],schema=SCHEMA) for i in range(65)]
    record={}
    with patch('ice_rewrite.new_groups',return_value=iter(data)):
        files=compact(w,[],SCHEMA,3,lambda *_:None,capture=w if stage else None,
                      profile=record,share_name=share_name)
    return files,record


class Handoff(unittest.TestCase):
    def test_overlapping_and_control(self):
        a,b=Upload(),Upload()
        with patch('ice_rewrite.digest',wraps=digest) as measured:
            result,row=tiny(a)
        self.assertEqual(row['files'],3)
        for timer in ('reading_ns','encoding_ns','reference_ns','name_cpu_ns','capture_wait_ns','upload_wait_ns'):
            self.assertGreater(row[timer],0)
        self.assertEqual(sum(c.args[0][:4]==b'PAR1' for c in measured.call_args_list),3)
        self.assertEqual([q['path'] for q in result],a.staged)
        self.assertCountEqual(a.staged,a.uploaded)
        control,profile=tiny(b,stage=False)
        self.assertEqual(control,result)
        self.assertEqual(profile['capture_wait_ns'],0)
        self.assertFalse(b.staged)

    def test_independent_naming_control(self):
        baseline=Upload()
        with patch('ice_rewrite.digest',wraps=digest) as measured:
            result,_=tiny(baseline,share_name=False)
        self.assertEqual(sum(c.args[0][:4]==b'PAR1' for c in measured.call_args_list),6)
        self.assertEqual([r['path'] for r in result],baseline.staged)
        self.assertCountEqual(baseline.uploaded,baseline.staged)
        self.assertEqual(tiny(Upload())[0],result)

    def test_failure_never_returns_a_candidate(self):
        for problem in ('upload','stage'):
            with self.assertRaisesRegex(OSError,problem):tiny(Upload(problem))

    def test_name_failure_reaches_both_tasks(self):
        def bad(raw):
            if raw[:4]==b'PAR1':raise ValueError('identity failure')
            return digest(raw)
        with patch('ice_rewrite.digest',side_effect=bad),self.assertRaisesRegex(ValueError,'identity failure'):
            tiny(Upload())


def profile(area):
    names=read(area/'outputs.json',{})['order']
    base=read(area/'result.json',{})
    if len(names)!=base['output_files'] or not base.get('finished'):raise ValueError('incomplete fixture')
    started=clock()
    cpu=wall=size=0
    for filename in names:
        raw=(area/'closed'/filename).read_bytes()
        at=clock()
        begin=thread_time_ns()
        h=digest(raw)
        cpu+=thread_time_ns()-begin
        wall+=clock()-at
        if h!=filename:raise ValueError('retained bytes differ')
        size+=len(raw)
    if size!=base['output_bytes']:raise ValueError('missing bytes')
    return dict(at=now(),method='one additional naming pass over retained closed bytes, file reads outside digest timer',
                files=len(names),size=size,wall_ns=wall,cpu_ns=cpu,total_ns=clock()-started)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--area',type=Path,required=True)
    p.add_argument('--save',type=Path,required=True)
    a=p.parse_args()
    if a.save.exists():raise FileExistsError(a.save)
    sample=profile(a.area)
    write(a.save,sample)
    print(sample)
