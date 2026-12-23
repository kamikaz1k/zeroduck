"""Independently replay withheld events across ties, collisions and PLAIN eligibility."""
from collections import Counter
from random import Random
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import zlib

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
sys.path.insert(0,'benchmarks/vm')
import topk_bounds as model


def reference(rows,threshold,bits,k,reverse,forced):
    withheld={}
    counts=Counter()
    visited=set()
    bucket=lambda key:0 if forced else zlib.crc32(key)%(1<<bits)
    for i in (reversed(range(len(rows))) if reverse else range(len(rows))):
        key,m,plain=rows[i]
        if plain and len(key)>=threshold:
            visited.add(key)
            if bucket(key) not in withheld:
                withheld[bucket(key)]=(key,m,i)
                continue
        counts[key,m]+=1
    def cutoff(scores):
        return sorted(scores.values(),reverse=True)[k-1] if len(scores)>=k else 0
    lower=cutoff(counts)
    wanted={bucket(v) for (v,m),n in counts.items() if n+1>=lower and len(v)>=threshold}
    replay=[]
    for h,(v,m,i) in withheld.items():
        if lower<=1 or h in wanted:
            replay.append(i)
            counts[v,m]+=1
    oracle=Counter((v,m) for v,m,p in rows)
    winners=lambda values:{g:n for g,n in values.items() if n>=cutoff(values)}
    assert winners(counts)==winners(oracle)
    saved={v for v,m in oracle}-{v for v,m in counts}
    return dict(eligible=len(visited),occupied=len(withheld),skipped=len(saved),lower=lower,
                cutoff=cutoff(oracle),winners=len(winners(oracle)),replay=len(replay),
                avoided=sum((max(12,len(v))+27)//8*8 for v in saved),
                touched=4096*len({v//1024 for v in withheld}),pages=2*len(replay)+bool(replay),
                read=sum(20+2*i for i in replay)+(60 if replay else 0))


def check(rows,k,threshold,bits,forced=False):
    keys=list(dict.fromkeys(key for key,m,p in rows))
    measures=list(dict.fromkeys(m for key,m,p in rows)) or [None]
    ids=lambda items:np.array(items,dtype=np.int32)
    directory=[(False,60,40,None)]
    for i,(_,_,p) in enumerate(rows):
        directory.extend([(p,10+i,8+i,None),(False,10+i,8+i,0)])
    stream=model.Events(keys,measures,
        ids([keys.index(v) for v,_,_ in rows]),ids([measures.index(m) for _,m,_ in rows]),
        ids([2*i+1 for i in range(len(rows))]),ids([2*i+2 for i in range(len(rows))]),
        directory,len(rows)).prepare()
    for direction in model.ORDERS:
        actual=stream.measure(direction,bits,threshold,k,forced)
        expected=reference(rows,threshold,bits,k,direction=='reverse',forced)
        for column,value in expected.items():
            assert actual[column]==value,(column,actual[column],value,direction,threshold,bits,k)


def main():
    assert __debug__
    check([],10,1,4)
    check([(bytes([i]),i,True) for i in range(200)],10,1,24)
    check([(b'Z',0,True)]*8+[(b'A',None,True)]*9+[(b'X',7,True)]*8,2,1,0,True)
    # A contender at L-1 ties the current leader only after replay.
    check([(b'X',1,False)]*5+[(b'Y',2,True)]*5,1,1,24)
    # A colliding, unrelated hidden event cannot increase the contender.
    check([(b'Y',-5,True)]+[(b'X',7,True)]*6+[(b'X',None,True)]*5,1,1,1,True)
    values=[None,-(1<<63),(1<<63)-1,2,0,-1]
    rand=Random(8409)
    alphabet=[bytes([i])*j for i,j in enumerate(range(1,195,8))]
    for run in range(160):
        choices=alphabet[:rand.randint(1,len(alphabet))]
        rows=[(rand.choice(choices),rand.choice(values[:1+run%6]),run%3==0 or bool(rand.getrandbits(1)))
              for _ in range(rand.randint(2,200))]
        check(rows,rand.choice([1,2,10,64]),rand.choice([1,32,128,256]),rand.choice([1,2,18,21]),run%7==0)
    with TemporaryDirectory() as folder:
        inputs=[]
        for i in range(2):
            path=Path(folder)/f'values{i}.parquet'
            pq.write_table(pa.table({'OriginalURL':pa.array([None,b'',b'a',b'\0',b'xyz',b'a']*4,type=pa.binary()),
                                    'SearchEngineID':pa.array(values*4,type=pa.int64())}),
                           path,row_group_size=11,use_dictionary=bool(i),compression='snappy',
                           write_statistics=False,data_page_version='1.0')
            inputs.append(path)
        stream=model.read(inputs,'OriginalURL','SearchEngineID').prepare()
        assert stream.rank(stream.totals,10)==model.exact(inputs,'OriginalURL','SearchEngineID')
        assert stream.rows==48 and len(stream.groups)==32
        assert stream.measure('forward',21,1,10)['net']<=0
    print('330 rankings including ties, collisions, NULL, signed limits, empty input and mixed page encodings passed')


if __name__=='__main__':
    main()
