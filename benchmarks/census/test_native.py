"""Black-box tests for the actual experimental ZeroLang SQL protocol."""
from random import Random
from struct import pack
import os,unittest
from ice_limits import Budget,CapacityError
from native_io import Rejected,session
from planning import plan as reference

UUID='d2688ca4-8045-4891-a7f6-b5c721c7747f'
A=dict(uuid=UUID,snapshot='138',sequence=1,manifest='34'*32,field=2)
B=dict(A,snapshot='254',sequence=2,manifest='56'*32)
QUERY='SELECT count(*), sum(value_count) FROM t WHERE feature_id = -2'


@unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','needs Apple Linux guest')
class Protocol(unittest.TestCase):
    def test_bind_and_empty(self):
        for projection,code,empty in [('count(*)',1,'0'),('sum(value_count)',2,'NULL'),
                                      ('count(*),sum(value_count)',3,'0,NULL')]:
            for key in (-(1<<31),-1,0,2147483647):
                q=f'select {projection} FROM t where feature_id = {key}'
                with session(q) as z:
                    self.assertEqual((z.key,z.projection),(key,code))
                    self.assertFalse(z.pin(A,A,A,31))
                    self.assertFalse(z.policy(0,1,100,2000))
                    self.assertEqual(z.plan([]),([],0))
                    self.assertEqual(z.empty,empty)

    def test_refuse_other_plans(self):
        queries=[QUERY+' OR feature_id = 42',QUERY+' AND value_count = 3',
                 QUERY.replace('= -2','IN (1,2)'),QUERY.replace('= -2','> -2'),
                 QUERY.replace('-2','2147483648'),QUERY.replace('-2','-2147483649'),
                 QUERY.replace('feature_id','cell_id'),QUERY.replace('value_count','cell_id'),
                 QUERY.replace('sum','avg'),QUERY.replace('count(*)','count(value_count)'),
                 'select count(distinct feature_id) from t where feature_id=1',
                 'select count(*) from t','select sum(value_count) from t where cell_id is null',
                 'select feature_id,count(*) from t where feature_id=7 group by feature_id']
        for q in queries:
            with self.subTest(q=q),self.assertRaises(Rejected),session(q):
                self.fail('incorrectly admitted')

    def test_epoch_mismatch(self):
        for target,base,root,flags in [
            (A,A,B,0),(A,B,B,0),(dict(A,snapshot='222'),A,A,0),(B,A,dict(A,manifest=B['manifest']),0),
            (B,A,dict(A,field=3),0),(A,A,A,1),(dict(B,snapshot=A['snapshot']),A,A,0),
            (dict(B,uuid='01000000-0000-0000-0000-000000000000'),A,A,0)]:
            with self.assertRaises(Rejected),session(QUERY) as z:
                z.pin(target,base,root,100,flags=flags)
                self.fail('bad snapshot admitted')

    def test_signed_routes_bits_lag_and_budgets(self):
        r=Random(8716)
        ranges=[(-2147483648,-3),(-2,-2),(-2,7),(0,1),(-23,2147483647)]
        for _ in range(16384):ranges.append(tuple(sorted([r.randrange(-9,9),r.randrange(-9,9)])))
        records=[(r.getrandbits(64),i%64,r.randrange(3)) for i in range(16792)]
        with session(QUERY) as z:
            self.assertTrue(z.pin(B,A,A,50000))
            self.assertEqual(list(z.select(2,((v,i) for i,v in enumerate(ranges)))),
                             [i for i,(lo,hi) in enumerate(ranges) if lo<=-2<=hi])
            self.assertEqual(list(z.select(4,((v,i) for i,v in enumerate(records)))),
                             [i for i,(word,bit,f) in enumerate(records) if f==2 or (f==0 and word>>bit&1)])
            self.assertEqual(z.policy(3000000000,30000,300,1000),300)
        for hits,bytes_,wait,remain,expected in [
                (10,3000000000,300,1000,0),(9,3000000000,300,1000,300),
                (0,3000000000,300,300,0),(0,3000000000,0,500,0),
                (0,1000,1,500,0),(0,30000,1,500,0),(0,30010,1,500,1)]:
            with session(QUERY) as z:
                self.assertTrue(z.pin(B,A,A,10))
                self.assertEqual(len(list(z.select(4,(((1023,i,1),i) for i in range(hits))))),0)
                self.assertEqual(z.policy(bytes_,30000,wait,remain),expected)
                if not expected:z.plan([])

    def test_ranges_match_independent_planner(self):
        r=Random(249)
        for n,g,prob in [(1,1,1),(16,75,.49),(11,1930,.95),(41,31,.2)]:
            groups=[]
            files=[]
            positions=[]
            mask=0
            for i in range(n):
                first=len(groups)
                start=4
                for j in range(g):
                    lo=start+r.choice([0,12,8192,8193,23,11] if g<1000 else [0,32,77])
                    start=lo+r.randrange(1,4096)
                    groups.append(dict(lo=lo,hi=start))
                    if r.random()<prob:mask|=1<<(j+first)
                files.append(dict(first=first,groups=g,bytes=start+103))
                rows=[(i,j,start+103,groups[j+first]['lo'],groups[j+first]['hi'])
                      for j in range(g) if (mask>>(first+j))&1]
                if rows:positions.append(rows)
            want=reference(dict(groups=groups,files=files),mask)
            with session(QUERY) as z:
                z.pin(A,A,A,len(groups))
                self.assertEqual(z.policy(0,300,0,0),0)
                spans,nbytes=z.plan(positions)
                self.assertEqual(spans,want)
                self.assertEqual(nbytes,sum(b-a for _,a,b in want))

    def test_table_scale_and_transfer_limits_are_independent(self):
        # The snapshot can name millions of groups. Enforce one extent,
        # whole-query bytes and request count as three independent limits.
        size=8<<20
        for groups in (7_812_500,15_625_000,31_250_000):
            for files,length,extra,ok in [
                    (512,2_517_820,0,True),(512,size,0,True),(1,size+1,0,False),
                    (1024,size,0,True),(1024,size,1,False),
                    (4096,4,0,True),(4096,4,4,False)]:
                with self.subTest(groups=groups,files=files,length=length,extra=extra):
                    frames=[[(i,0,512_000_000,4,4+length)] for i in range(files)]
                    if extra:frames.append([(files,0,512_000_000,4,4+extra)])
                    sending=False
                    try:
                        with session(QUERY) as z:
                            self.assertFalse(z.pin(A,A,A,groups))
                            self.assertEqual(z.policy(0,1,0,0),0)
                            sending=True
                            selected,amount=z.plan(frames)
                            self.assertTrue(ok)
                            self.assertEqual(selected,[(i,4,4+length) for i in range(files)])
                            self.assertEqual(amount,files*length)
                    except Rejected:
                        if ok or not sending:raise

    def test_reject_bad_frames(self):
        ok=(0,1,999,4,44)
        bad=[[(0,1,999,4,1000)],[(0,1,999,3,44)],[(0,4096,999,4,44)],
             [(65536,1,999,4,44)],[ok,ok],[ok,(0,2,999,24,64)],
             [ok,(0,2,1000,44,64)],[(0,0,1<<24,4,(1<<23)+5)]]
        for rows in bad:
            with self.assertRaises(Rejected),session(QUERY) as z:
                z.pin(A,A,A,3)
                z.policy(0,1,0,0)
                z.plan([rows])
                self.fail('bad range admitted')
        for op,body in [(2,(1,0)),(3,(2,64,0)),(4,(1,1,3))]:
            with self.assertRaises(Rejected),session(QUERY) as z:
                z.pin(A,A,A,3)
                list(z.select(op,[(body,1)]))
                self.fail('bad selector admitted')
        for limit,rows in [(Budget(data=39),[ok]),(Budget(reads=1),[ok,(1,1,999,4,44)]),
                           (Budget(data=63),[ok,(0,2,999,52,68)])]:
            with self.assertRaises(Rejected),session(QUERY) as z:
                z.pin(A,A,A,2,budget=limit)
                z.policy(0,1,0,0)
                z.plan([rows],limit)
                self.fail('exceeded limit')


if __name__=='__main__':unittest.main()
