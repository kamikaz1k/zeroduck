"""Deterministic barriers for overlapping immutable reads. No real network."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import patch
import unittest
from ice_inflight import JoinedReadWire
from ice_store import Wire


class Inflight(unittest.TestCase):
    def setUp(self):
        self.w=JoinedReadWire(None,'1'*16,'study')
        self.base=self.w.prefix
        self.path=self.base+'index/'+'a'*64+'.idx'
        self.h={'If-Match':'tag','Range':'bytes=0-7'}

    def pair(self,fail=False):
        started,joined,finish=Event(),Event(),Event()
        hits=[]
        def fetch(w,kind,key,verb,body=None,headers=None):
            hits.append((key,verb,headers))
            if len(hits)==1:
                started.set()
                if not finish.wait(10):raise TimeoutError('lock held over transport')
                if fail:raise FileNotFoundError('not yet published')
            return key,b'12345678'

        def meter(kind,**kw):
            Wire.meter(self.w,kind,**kw)
            if kw.get('joined'):joined.set()

        w=self.w
        with patch.object(Wire,'rpc',fetch),patch.object(w,'meter',meter),ThreadPoolExecutor(4) as pool:
            first=pool.submit(w.rpc,'page',self.path,'GET',headers=self.h)
            try:
                self.assertTrue(started.wait(5))
                second=pool.submit(w.rpc,'page',w.base+self.path,'GET',headers=dict(reversed(list(self.h.items()))))
                self.assertTrue(joined.wait(5))
                self.assertEqual(len(hits),1)
                # Another range, version, object or operation must proceed while
                # both first clients are still waiting, even at map capacity.
                for h in ({**self.h,'If-Match':'tag2'},{**self.h,'Range':'bytes=8-15'}):
                    self.assertEqual(pool.submit(w.rpc,'page',self.path,'GET',headers=h).result(3)[0],self.path)
                w.limit=1
                other=self.path.replace('a'*64,'b'*64)
                self.assertEqual(pool.submit(w.read,other,'page').result(3)[0],other)
                self.assertEqual(pool.submit(w.head,self.path,'page').result(3),self.path)
                self.assertEqual(len(w._active),1)
                self.assertFalse(first.done() or second.done())
                self.assertEqual(len(hits),5)
            finally:finish.set()
            if fail:
                for r in (first,second):
                    with self.assertRaises(FileNotFoundError):r.result(3)
            else:self.assertEqual(first.result(3),second.result(3))
            self.assertFalse(w._active)
            w.rpc('page',self.path,'GET',headers=self.h)
            self.assertEqual(len(hits),6)
            self.assertEqual(w.stats()['page']['joined'],1)

    def test_multiple_waiters_and_unrelated_reads(self):self.pair()
    def test_failure_cannot_poison_next_attempt(self):self.pair(True)

    def test_never_join_mutable_heads_query_data_or_another_readers_requests(self):
        a=self.w
        b=JoinedReadWire(None,'1'*16,'study')
        pg=self.base+'data/'+'a'*64+'.parquet'
        with patch.object(Wire,'rpc',return_value=(None,b'')):
            for role,key,expected in [
                    ('metadata',self.base+'metadata/new.avro',True),
                    ('metadata',self.base+'metadata/head.json',False),
                    ('part_root',self.base+'bundles/32/2.json',True),
                    ('catalog',self.base+'catalog.json',False),
                    ('query',pg,False),('header',pg,True),('footer',pg,True),
                    ('directory',self.path,True),('page',self.path,True),('other',self.path,False)]:
                self.assertEqual(a._eligible(key,role),expected)
            for role,key in [('page',self.path),('catalog',self.base+'catalog.json'),('query',pg)]:
                a._active[('GET',key,role,())]=object()
            a.read(pg,'query')
            a.read(self.base+'catalog.json','catalog')
            b.read(self.path,'page')
            self.assertFalse(a.stats() or b.stats())
            with self.assertRaisesRegex(ValueError,'read-only'):a.rpc('page',self.path,'PUT',b'w')
            with self.assertRaisesRegex(ValueError,'outside'):b.read('unrelated','page')


if __name__=='__main__':unittest.main()
