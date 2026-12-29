"""Adversarial ordering and lineage checks on a tiny routed directory."""
from types import SimpleNamespace as S
from copy import deepcopy
from struct import pack
import os,unittest
from guard_scale import Store,T,SNAP
from ice_guest import guest,page_session
from ice_cache import PageCache,reader
from ice_limits import Budget,CapacityError
from ice_pages import update,validate_pages

@unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','offline guest')
class Routes(unittest.TestCase):
    def test_retired_bits_and_partial_stripes(self):
        # Two files share each leaf, with one common and one unique ID per group.
        w=Store()
        f=S(file_size_in_bytes=65536,record_count=256,split_offsets=list(range(128)))
        files={str(i):f for i in range(12)}
        budget=Budget(index_reads=3)
        def source(paths):
            for p in paths:
                body=b''.join(pack('<I4sii',12,b'ZDK1',-1,128*int(p)+j) for j in range(128))
                yield p,0,[2]*128,body
        with guest('post') as builder,page_session() as proc:
            def make(s,paths,last=None):
                return update(w,T,s,paths,last,None,builder,budget=budget,source=source)['result']
            def open_at(s,paths,cache):
                return reader(w,T,s,paths,cache=cache,budget=cache.budget)
            self.assertEqual(make(SNAP,files)['routes'],1)
            cache=PageCache(proc,budget)
            old=open_at(SNAP,files,cache)
            # A frequent key exceeds the leaf budget even after routing.
            # Only the first level can be read before we know that.
            before=w.gets
            with self.assertRaises(CapacityError):old.lookup(-1)
            self.assertEqual(w.gets,before+1)
            self.assertEqual(old.lookup(4*128+33)['4'],1<<33)
            keep={str(i):f for i in range(3,16)}
            s=S(sequence_number=2,snapshot_id=10002)
            delta=make(s,keep,old.doc)
            self.assertEqual(delta['rebuilt'],512)
            self.assertEqual((delta['routes'],delta['reused_routes']),(2,1))
            cur=open_at(s,keep,cache)
            for i in range(16):
                for j in (0,73,127):
                    query=i*128+j
                    before=old.lookup(query)
                    after=cur.lookup(query)
                    self.assertEqual({k:v for k,v in before.items() if v},
                                     {str(i):1<<j} if str(i) in files else {})
                    self.assertEqual({k:v for k,v in after.items() if v},
                                     {str(i):1<<j} if str(i) in keep else {})
            bad=deepcopy(cur.doc)
            bad['routes'][0]['members'][0][2]='0'*64
            with self.assertRaisesRegex(ValueError,'routing member'):validate_pages(bad,T,s,keep)
            bad=deepcopy(cur.doc)
            bad['routes'][0]['members']*=2
            with self.assertRaises(ValueError):validate_pages(bad,T,s,keep)
            cache.close()
            tiny=PageCache(proc,Budget(index_reads=1))
            bound=open_at(SNAP,files,tiny)
            before=w.gets
            with self.assertRaises(CapacityError):bound.lookup(123)
            self.assertEqual(w.gets,before+1)
            # Now the parent is warm. The entire new budget is available.
            self.assertEqual(bound.lookup(123)['0'],1<<123)
            tiny.close()
            cold=PageCache(proc,Budget(index_bytes=1))
            before=w.gets
            with self.assertRaises(CapacityError):open_at(SNAP,files,cold).lookup(123)
            self.assertEqual(before,w.gets)
            cold.close()

if __name__=='__main__':unittest.main()
