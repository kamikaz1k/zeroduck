"""Executable bridge from compressed group keys to SQL planner decisions.

Exercise the real ZeroLang builder, fold, probe and native SQL selector on
all 256 positions. Keep the oracle independent of masks and word extraction.
There is no R2 access, Parquet transfer or final aggregate in this test.
"""
from pathlib import Path
import argparse,os,unittest

from common import write
from guard_scale import Store
from ice_guest import guest,page_session
from ice_index import checked_build
from ice_merge import History
from ice_pages import checked_fold,pack_pages
from ice_ranges import Pack
from native_pipe import relay
from native_reader import word
from test_creation import compressed,frame,MIN,MAX
from test_native import A,B


def audit():
    # One unique marker at every position, two dense keys, alternating membership,
    # an all-zero word and complete misses at each signed extreme's neighbour.
    rows=[{i-128,MIN,MAX}|({-999} if i%2 else set()) for i in range(256)]
    keys=[*range(-128,128),MIN,MAX,-999,MIN+1,MAX-1]
    retired={i for i in range(len(rows)) if i%5==0}
    live=sorted(set(range(256))-retired)
    expect=lambda i:frame(*sorted(rows[i]))
    checks=probes=wrong_lane=0
    with guest('build') as builder,guest('post') as folder,page_session() as pages,relay() as pipe:
        frames=bytearray()
        for start in range(0,256,30):
            batch=rows[start:start+30]
            raw=b''.join(compressed(*sorted(values,reverse=True),MIN) for values in batch)
            frames.extend(checked_build(builder,len(batch),raw))
        assert frames==b''.join(map(expect,range(256)))
        first=checked_fold(folder,256,bytes(frames))
        store=Store()
        packer=Pack(store)
        objects=[packer.capture(data,p) for data,p in pack_pages(first,256)]
        packer.finish()
        node=dict(objects=objects,n=256,parts=[(str(i),0,i,1) for i in live])
        history=History(store,None)
        recovered=list(history.recover([node]))
        assert [int(path) for path,*_ in recovered]==live
        assert all(offset==0 and len(group)==1 and item==expect(int(path))
                   for path,offset,group,item in recovered)
        second=checked_fold(folder,len(live),b''.join(x[3] for x in recovered))
        pages.load_page(0,first)
        pages.load_page(1,second)
        for key in keys:
            sql=f"select count(*) from t where feature_id = {key}"
            with pipe.session(sql) as z:
                assert z.key==key and z.pin(B,A,A,2*(256+len(live)))
                masks=pages.probe_pages([0,1],z.key)
                for current,mask in zip([range(256),live],masks,strict=True):
                    truth={n for n,i in enumerate(current) if key in rows[i]}
                    assert mask==sum(1<<n for n in truth)
                    probes+=1
                    # A 32-bit offset in a 64-bit lane would pick the wrong half.
                    wrong_lane+=sum(bool(word(mask,n)[0]>>(n&31)&1)!=(n in truth)
                                    for n in range(len(current)))
                    records=[((*word(mask,n),flag),(n,flag))
                             for n in range(len(current)) for flag in (0,1,2)]
                    selected=list(z.select(4,records))
                    assert selected==[(n,flag) for n in range(len(current)) for flag in (0,1,2)
                                      if flag==2 or flag==0 and n in truth]
                    checks+=len(records)
                    # The old mask after excluding retirements and the
                    # recovered/repacked mask must return the same file IDs.
                    actual=list(z.select(3,(((*word(mask,n),int(i in retired)),i)
                                            for n,i in enumerate(current))))
                    assert actual==[i for i in live if key in rows[i]]
                    checks+=len(current)
                assert z.policy(0,1,0,500)==0
                assert z.plan([])==([],0)
        pages.drop_page(0)
        pages.drop_page(1)
    assert wrong_lane>0 and history.merged==len(live)
    return dict(slots=256,retired=len(retired),retained=len(live),keys=len(keys),probes=probes,
                slot_decisions=checks,wrong_offset_differences=wrong_lane,
                scope='Synthetic signed INT32 dictionaries through native slot selection. No final SQL aggregation.')


@unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','needs the offline Linux ARM64 guest')
class Membership(unittest.TestCase):
    def test_all_slots_before_and_after_merge(self):
        self.assertEqual(audit()['slot_decisions'],4*261*(256+204))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',type=Path)
    a=p.parse_args()
    result=audit()
    if a.save:write(a.save,result)
    print(result)
