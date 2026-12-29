"""Check the private adapter and the study's explicit refusal of python -O."""
from dataclasses import replace
from io import BytesIO
from tempfile import TemporaryFile
from types import SimpleNamespace as NS
from unittest.mock import Mock,call,patch
import os
import subprocess
import sys
import unittest

from guest import Reader
from ice_catalog import replace as rewrite,validate_snapshot
from ice_guest import Guest
from ice_sql import fetch
from ice_store import Object,Wire,digest


class Transport(unittest.TestCase):
    def setUp(self):
        self.w=Wire(NS(mode='test'),'b'*16,'study')
        self.raw=b'abcdefgh'
        self.path=self.w.prefix+'metadata/fixture.avro'
        self.h={'x-storage':'test','x-size':'8','etag':'tag','x-source':digest(self.raw)}
        self.obj=Object(self.path,8,digest(self.raw),'tag')
        self.headers=self.h|{'content-range':'bytes 2-4/8'}

    def test_campaign_refuses_disabled_assertions(self):
        # Historical checks elsewhere in this experiment still use assert.
        child=subprocess.run([sys.executable,'-B','-O','-c','import common'],
                             cwd=os.path.dirname(__file__),capture_output=True,text=True,timeout=15)
        self.assertNotEqual(child.returncode,0)
        self.assertIn('Run with Python assertions enabled.',child.stderr)

    def test_range_is_bound_to_the_exact_object_and_byte_numbers(self):
        # A data range uses the immutable content-addressed name. The
        # transport checks the name before handing bytes back to each pin.
        obj=replace(self.obj,key=self.w.prefix+'data/'+self.obj.sha+'.parquet')
        def grab():return self.w.span(obj,2,5,'page')
        with patch('ice_store.request',return_value=(206,self.headers,b'cde')):
            self.assertEqual(grab(),b'cde')
        cases=[(200,self.h,self.raw), (206,self.headers,b'cdef'),(206,self.headers,b'cd'),
               (206,self.headers|{'content-range':'bytes 3-5/8'},b'def'),
               (206,self.headers|{'etag':'different'},b'cde'),
               (206,self.headers|{'x-source':digest(b'another!')},b'cde')]
        for status,h,body in cases:
            with self.subTest(code=status,h=h,body=body),patch('ice_store.request',return_value=(status,h,body)):
                with self.assertRaises(ValueError):grab()
        self.assertEqual(self.w.stats()['page']['failed'],len(cases))

    def test_missing_bytes_do_not_become_success(self):
        with patch('ice_store.request',return_value=(200,self.h,self.raw)):
            self.assertEqual(self.w.read(self.path),(self.obj,self.raw))
        with patch('ice_store.request',return_value=(200,self.h,self.raw[:-1])):
            with self.assertRaises(ValueError):self.w.read(self.path)
        with patch('ice_store.request',return_value=(206,self.headers,b'cde')):
            with self.assertRaises(ValueError):self.w.read(self.path)
        with patch.object(self.w,'rpc',return_value=(replace(self.obj,size=9),b'cde')):
            with self.assertRaises(ValueError):self.w.span(self.obj,2,5,'page')

    def test_write_requires_matching_acknowledgement(self):
        for code,h in [(200,self.h),(201,self.h|{'x-size':'7'}),
                       (201,self.h|{'x-source':digest(b'something else')}),(201,self.h|{'etag':''})]:
            with self.subTest(status=code,h=h),patch('ice_store.request',return_value=(code,h,b'')):
                with self.assertRaises(ValueError):self.w.put(self.path,self.raw,'metadata')
        with patch('ice_store.request',return_value=(201,self.h,b'')):
            self.assertEqual(self.w.put(self.path,self.raw,'metadata'),self.obj)

    def test_retry_only_on_transient_failure(self):
        with patch('ice_store.sleep'),patch('ice_store.request',side_effect=[
                (503,{},b''),(206,self.headers,b'cde')]):
            self.assertEqual(self.w.span(self.obj,2,5,'page'),b'cde')
        m=self.w.stats()['page']
        self.assertEqual((m['GET'],m['retries'],m['failed'],m['rx']),(2,1,1,3))

    def test_check_projection_writes(self):
        def get(fd):
            return fetch(self.w,[(0,2,5)],[{'path':'A'}],{'A':(self.obj,)},{0:fd})
        with TemporaryFile() as f,patch('ice_store.request',return_value=(206,self.headers,b'cde')):
            self.assertEqual(get(f.fileno()),3)
            self.assertEqual(os.pread(f.fileno(),5,0),b'\0\0cde')
            with patch('ice_sql.os.pwrite',return_value=2),self.assertRaises(OSError):
                get(f.fileno())

    def test_guest_commands_always_run(self):
        with patch.object(Reader,'exchange',side_effect=[['ready','1','1'],['pinned']]) as cmd:
            r=Reader(None,{'groups':[None],'files':[None],'cases':[]})
            r.pin(1)
            self.assertEqual(cmd.call_args_list,[call(None),call('P 1')])
        g=Guest.__new__(Guest)
        g.submit=Mock(return_value=['installed'])
        g.install(1,b'input',0,2)
        g.submit.assert_called_once_with('I',1,b'input',0,2)
        g.proc=NS(stdin=BytesIO())
        g.exchange=Mock(side_effect=[['loaded'],['dropped']])
        g.load_page(4,b'x'*16)
        g.drop_page(4)
        self.assertEqual(g.exchange.call_args_list,[call(None),call('D 4')])

    def test_no_commit_after_bad_inventory(self):
        f=NS(file_path='A',record_count=1,file_size_in_bytes=12)
        t=Mock()
        with self.assertRaises(ValueError):rewrite(t,[f],['A'])
        t.transaction.assert_not_called()
        t.current_snapshot.return_value.summary={'total-data-files':1,'total-records':1,'total-files-size':12}
        with patch('ice_catalog.descriptors',return_value=({'A':f},{})):
            for tasks in ([],[NS(file=f,delete_files=['rows'])],[NS(file=f,delete_files=[])]*2):
                t.scan.return_value.plan_files.return_value=tasks
                with self.subTest(tasks=tasks),self.assertRaises(ValueError):
                    validate_snapshot(t)
