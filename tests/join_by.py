"""Extend join_fixtures.py with independent dimension attributes and SQL answers."""
from pathlib import Path
import random
import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
db=duckdb.connect(config={'threads':2})
base=Path('.build/join-tests')
out=base/'by'
out.mkdir(exist_ok=True)
rng=random.Random(311)
cases=[]
def write(name,keys,attrs,bits=64,codec='snappy',version='1.0',dictionary=True):
    tab=pa.table({'dk':pa.array(keys,type=pa.int64()),'attr':pa.array(attrs,type=pa.int32() if bits==32 else pa.int64())})
    pq.write_table(tab,base/name,row_group_size=113 if len(keys)<10000 else 65536,
                   data_page_version=version,compression=codec,use_dictionary=dictionary)
def check(dim,files,dp=('nn','0','IS NOT NULL'),fp=('nn','0','IS NOT NULL'),attr='attr',error=False):
    idx=len(cases)
    if not error:
        sql=f"""SELECT {attr}, count(*),sum(amount),count(amount),min(amount),max(amount),
                 sum(amount)::varchar||'/'||count(amount)::varchar
                 FROM read_parquet(?) d INNER JOIN read_parquet(?) f ON dk=fk
                 WHERE (dk {dp[2]}) AND (fk {fp[2]}) GROUP BY 1 ORDER BY 1 NULLS LAST"""
        rows=db.execute(sql,[str(base/dim),[str(base/f) for f in files]]).fetchall()
        with (out/str(idx)).open('w') as target:
            for row in rows:
                print(','.join('NULL' if x is None else str(x) for x in row),file=target)
    for mode in ('#','+#','^#'):
        cases.append(('ERROR' if error else str(idx),'--by',attr,dim,'dk',*dp[:2],'fk',*fp[:2],'amount',mode,*files))
lo,hi=-(1<<63),(1<<63)-1
write('collideattr',[0,1<<26,1<<26,2<<26],[None,1,None,2])
check('collideattr',['collisionfact']*8)
write('wrapattrs',[208899+i*(1<<26) for i in (0,1,2,3,2)],[1,2,None,-7,1],
      codec='none',dictionary=False)
check('wrapattrs',['wrapfact']*8)
# Each file fits in isolation, but their union must fail before output.
write('splitattrs',[0]*65536+[1]*65537,range(131073))
check('splitattrs',['split0','split1'],error=True)
write('maxplusnull',[0]*65536+[1]*65537,[*range(-65536,65536),None])
check('maxplusnull',['split0','split1'])
write('attributes',[None,0,0,0,0,1,-1,-1,2,3,1<<26,hi,lo],
      [17,None,1,1,-9,7,None,1<<26,7,-9,0,hi,lo])
for op,val,sql in [('nn','0','IS NOT NULL'),('nu','0','IS NULL'),('eq','0','=0'),('eq','5','=5'),
                   ('in','1,2,3','IN (1,2,3)'),('ge','-1&lt3','BETWEEN -1 AND 2'),('eq','1|eq3','=1 OR fk=3')]:
    check('attributes',['fact','fact'],fp=(op,val,sql))
    check('attributes',['fact'],dp=(op,val,sql.replace('fk','dk')))
check('attributes',['fact'],attr='dk')
write('allnullattr',[0,0,1,2,None],[None]*5)
check('allnullattr',['fact'])
for i in range(12):
    keys=rng.choices([None,-7,-1,0,1,2,3,5,11,17,42,1<<26],k=1309)
    attrs=rng.choices([None,-1,0,1,2,1<<26],k=len(keys))
    dim=f'attributes{i}'
    write(dim,keys,attrs,32 if i%2 else 64,['snappy','zstd','none'][i%3],
          '2.0' if i%4<2 else '1.0',i%3!=2)
    fs=[f'f{i}-{j}' for j in range(3)]
    check(dim,fs)
    check(dim,fs,('lt','10','<10'),('ge','-1','>=-1'))
    check(dim,fs,('ge','-1|nu0','>=-1 OR dk IS NULL'),('nn','0','IS NOT NULL'))
for f in [['fact','missing'],['fact','f0-0']]: check('attributes',f,error=True)
check('attributes',['fact'],attr='missing',error=True)
for n in [131072,131073]:
    write('groups'+str(n),[0]*n,range(n))
    check('groups'+str(n),['fact'],error=n>131072)
# Same key in every row isolates record capacity from distinct-key limits.
for n in [1048576,1048577]:
    write('rows'+str(n),[1]*n,[7]*n)
    check('rows'+str(n),['fact'],error=n>1048576)
(out/'cases').write_text(''.join('\t'.join(row)+'\n' for row in cases))
print(len(cases),'grouped join cases')
