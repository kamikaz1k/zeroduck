"""Freeze numeric predicates and exact CSV oracles before benchmarking.

The guest receives one request stream and an independent answers stream.
The keys are prebound by the workload generator for the external-routing
experiment. No index masks, paths, per-layout answers or plans in requests.
"""
from hashlib import sha256
import itertools
import numpy as np
from live import WORK, RESULTS, write
CUT = 1451606400
LABELS = dict(rare="1–5 ratings",tail="6–50",mid="51–500",head="501+",top="Top 1%",weighted="Weighted",
    union="Rare IN",mixed="Mixed IN",since="Since 2016",user="User",hit="Pair hit",absent="Pair miss",
    missing="No movie",total="Full sum",either="OR control")
STRATA=list(LABELS)[:5]
def run():
    from prepare import COLS, TARGET, GROUP, N
    u,m,x,t=(np.load(WORK/(k+".npy"),mmap_mode="r") for k in COLS)
    fc=np.bincount(m); fs=np.bincount(m,weights=x).astype(np.int64)
    uc=np.bincount(u); us=np.bincount(u,weights=x).astype(np.int64)
    recent=t>=CUT
    rc=np.bincount(m[recent],minlength=len(fc))
    rs=np.bincount(m[recent],weights=x[recent],minlength=len(fc)).astype(np.int64)
    ids=np.flatnonzero(fc)
    def rank(v,tag="movie"):
        return sha256(f"42/{tag}/{int(v)}".encode()).hexdigest()
    hold=lambda k: int(rank(k),16)%5==0
    ids=np.array(sorted(ids,key=lambda v:(-fc[v],v)))
    buckets={s:[] for s in STRATA}
    for i,k in enumerate(ids):
        buckets["top" if i*100<len(ids) else "rare" if fc[k]<=5 else "tail" if fc[k]<=50 else "mid" if fc[k]<=500 else "head"].append(int(k))
    coverage=np.zeros((len(fc),4),dtype=np.int32)
    for col,stride in enumerate([8,2,1,256]):
        for start in range(0,N,stride*GROUP):
            coverage[np.unique(m[start:start+stride*GROUP]),col]+=1
    summary={}
    for family,keys in buckets.items():
        v=coverage[keys]
        summary[family]={"movies":len(keys),"ratings":int(fc[keys].sum()),"avg_files32":v[:,0].mean(),
            "avg_files128":v[:,1].mean(),"avg_groups":v[:,2].mean(),
            "min":int(fc[keys].min()),"max":int(fc[keys].max())}
    print(summary,flush=True)
    for split in ["dev","hold"]:
        ishold=split=="hold"
        rng=np.random.default_rng(43 if ishold else 42)
        by={s:sorted([k for k in keys if hold(k)==ishold],key=lambda v:rank(v,"order")) for s,keys in buckets.items()}
        assert set(itertools.chain.from_iterable(by.values()))==set(k for k in ids if hold(k)==ishold)
        req=[]; ans={}
        def add(f,pred,keys,n,total):
            num=sum(r[1]==f for r in req)
            i=f+str(num).zfill(3)
            req.append((i,f,','.join(map(str,keys)) or '-',pred or '-'))
            ans[i]=(int(n),int(total) if n else "NULL")
        for family in STRATA:
            for k in by[family][:10 if ishold else 40]:
                add(family,f"movie_id = {k}",[k],fc[k],fs[k])
        pool=np.array(list(itertools.chain.from_iterable(by.values())))
        for k in rng.choice(pool,50,p=fc[pool]/fc[pool].sum()):
            add("weighted",f"movie_id = {k}",[k],fc[k],fs[k])
        for j in range(10):
            for f,keys in (("union",by["rare"][50+j*8:58+j*8]),
                           ("mixed",[by[s][50+j] for s in STRATA]+by["rare"][150+j*3:153+j*3])):
                assert len(keys)==len(set(keys))==8
                add(f,"movie_id IN ("+",".join(map(str,keys))+")",keys,fc[keys].sum(),fs[keys].sum())
            k=by[STRATA[j%5]][65+j]
            add("since",f"movie_id = {k} AND rated_at >= {CUT}",[k],rc[k],rs[k])
            while True:
                row=int(rng.integers(N))
                if hold(m[row])==ishold and (int(rank(u[row],"user"),16)%5==0)==ishold:break
            user=int(u[row]); movie=int(m[row])
            pos=m[np.searchsorted(u,user):np.searchsorted(u,user,side="right")]
            missing=next(a for a in by["tail"][100+j:] if a not in pos)
            add("user",f"user_id = {user}",[],uc[user],us[user])
            add("hit",f"movie_id = {movie} AND user_id = {user}",[movie],1,x[row])
            add("absent",f"movie_id = {missing} AND user_id = {user}",[missing],0,0)
            add("either",f"movie_id = {movie} OR user_id = {user}",[],fc[movie]+uc[user]-1,fs[movie]+us[user]-x[row])
        add("total","",[],N,x.sum())
        k=len(fc)+int(ishold)
        add("missing",f"movie_id = {k}",[k],0,0)
        req.sort(key=lambda r:(list(LABELS).index(r[1]),r[0]))
        for suffix,lines in [("tsv",req),("answers",[(i,*ans[i]) for i,*_ in req])]:
            data="".join("\t".join(map(str,r))+"\n" for r in lines).encode()
            (TARGET/f"{split}.{suffix}").write_bytes(data)
            summary[split+"_"+suffix]=dict(rows=len(lines),sha256=sha256(data).hexdigest())
    write(RESULTS/"workload.json",summary)
if __name__=="__main__":run()
