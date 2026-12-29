"""Exercise physical collection only on a dictionary of temporary test objects."""
import os,unittest
from guard_scale import T
from ice_parts import reconcile,DirectoryCache,PartitionReader
from ice_guest import guest,page_session
from ice_retention import Retention
from test_parts import Meter,batches,fake_file,fake_table,snap,expected


@unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','requires offline VM')
class Retirement(unittest.TestCase):
    def test_old_reader_and_shared_pages(self):
        for layout in (True,'regional'):
            with self.subTest(layout=layout):self.check_pins(layout)

    def check_pins(self,layout):
        w=Meter()
        registry=Retention()
        with guest('post') as folder,page_session() as proc:
            a_files=fake_table([fake_file(1,part=3),fake_file(2,part=8)])
            a=snap(1,a_files)
            a_doc,_=reconcile(w,T,a,32,a_files,{},None,folder,source=batches(a_files),packed_layout=True,
                              with_lists=layout)
            old=registry.add(w,T,a,32)
            first=w.prefix+'index/'+a_doc['lists'][0]+'.idx'
            self.assertIn(first,registry.roots[old])
            cache=DirectoryCache.for_guest(proc,adaptive=True)
            try:
                va=PartitionReader(w,T,a,32,cache,a_doc)
                va.lists.force=True
                with registry.pin(old):
                    removed=fake_table([fake_file(1,part=3)])
                    new=fake_table([fake_file(3,part=3)])
                    b_files=fake_table([fake_file(3,part=3),fake_file(2,part=8)])
                    b=snap(2,b_files)
                    with registry.activity():
                        b_doc,_=reconcile(w,T,b,32,new,removed,a_doc,folder,source=batches(new),packed_layout=True)
                        live=registry.add(w,T,b,32)
                        self.assertIn(w.prefix+'index/'+b_doc['lists'][0]+'.idx',registry.roots[live])
                        with self.assertRaises(ValueError):registry.mark(set(w.blobs),10,1)
                    self.assertTrue(registry.roots[old]&registry.roots[live])
                    registry.expire(old)
                    with self.assertRaises(ValueError),registry.pin(old):pass
                    self.assertFalse(registry.mark(set(w.blobs),100,1).obsolete)
                    self.assertFalse(registry.mark(set(w.blobs),200,1).obsolete)
                    cache.clear()
                    self.assertEqual(va.lookup(100).masks,expected(a_files,100))
                # Releasing the last pin starts the grace period.
                self.assertFalse(registry.mark(set(w.blobs),300,5).obsolete)
                pending=registry.mark(set(w.blobs),305,5)
                with registry.pin(live):
                    with self.assertRaises(ValueError):registry.confirm(pending,set(w.blobs),306,5)
                with self.assertRaises(ValueError):registry.mark(set(w.blobs)-{live},306,5)
                final=registry.mark(set(w.blobs),307,5)
                doomed=registry.confirm(final,set(w.blobs),308,5)
                self.assertIn(old,doomed)
                self.assertIn(first,doomed)
                self.assertFalse(doomed&registry.roots[live])
                for p in doomed:del w.blobs[p]
                cache.clear()
                vb=PartitionReader(w,T,b,32,cache,b_doc)
                vb.lists.force=True
                for key in (100,200,300,-1,400):
                    self.assertEqual(vb.lookup(key).masks,expected(b_files,key))
                self.assertTrue(registry.roots[live]<=set(w.blobs))
            finally:cache.pages.close()


if __name__=='__main__':unittest.main()
