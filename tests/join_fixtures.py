"""DuckDB oracle and deterministic independent writer fixtures for the inner join."""
import random
from pathlib import Path
import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

root=Path('.build/join-tests')
root.mkdir(exist_ok=True)
db=duckdb.connect(config={'threads':2})
rng=random.Random(774)
cases=[]
def write(name, keys, vals=None, bits=64, version='1.0', codec='snappy', dictionary=True):
    data={'dk' if vals is None else 'fk':pa.array(keys,type=pa.int64() if bits==64 else pa.int32())}
    if vals is not None: data['amount']=pa.array(vals,type=pa.int64())
    pq.write_table(pa.table(data),root/name,compression=codec,use_dictionary=dictionary,
                   data_page_version=version,row_group_size=4096 if len(keys)>20000 else 151)
def check(d,fs,dp=('nn',0,'IS NOT NULL'),fp=('nn',0,'IS NOT NULL')):
    rows=db.execute(f"""SELECT count(*), sum(amount), count(amount), min(amount), max(amount)
       FROM read_parquet(?) d JOIN read_parquet(?) f ON d.dk=f.fk
       WHERE (dk {dp[2]}) AND (fk {fp[2]})""",[str(root/d),[str(root/f) for f in fs]]).fetchone()
    answer=','.join('NULL' if x is None else str(x) for x in rows)+','+(f'{rows[1]}/{rows[2]}' if rows[2] else 'NULL')
    for mode in ('#','+#','^#'):
        cases.append((answer,d,'dk',*dp[:2],'fk',*fp[:2],'amount',mode,*fs))
low,high=-(1<<63),(1<<63)-1
write('dim',[None,0,0,0,1,-1,-1,2,3,1<<26,high,low])
write('fact',[None,0,0,1,-1,-1,2,5,1<<26,high,low],[42,high,high,None,low,-2,None,19,-37,high,low])
for op,value,sql in [('eq',0,'=0'),('eq',-1,'=-1'),('ge',-2,'>=-2'),('lt',0,'<0'),
                     ('eq',1,'=1'),('nu',0,'IS NULL'),('eq',5,'=5'),('nn',0,'IS NOT NULL'),
                     ('ge','-1&lt2','BETWEEN -1 AND 1'),('in','-1,0,2','IN (-1,0,2)')]:
    check('dim',['fact','fact'],fp=(op,value,sql))
    check('dim',['fact'],dp=(op,value,sql))
# Leave holes before a repeatedly probed key in the worker's private hash.
write('collide',[0,1<<26,1<<26,2<<26])
write('collisionfact',[2<<26,1<<26,1<<26,0,3<<26,None]*150,[None,high,low,9,17,0]*150)
check('collide',['collisionfact']*8)
# Last slot, then wrap to zero. Probe through private holes in both orders.
end=208899
mixed=end^(end<<2)
assert (mixed^(mixed>>8))&262143==262143
wrap=[end+i*(1<<26) for i in range(5)]
write('endkeys',wrap[:-1]+[wrap[2]])
write('wrapfact',wrap[::-1]*100,[9,None,high,low,1]*100,codec='none',dictionary=False)
check('endkeys',['wrapfact']*8)
# An uncompressed PLAIN INT64 page has no separate decoder end pointer.
for n in (16383,16384):
    name=f'rawkeys{n}'
    write(name,[None]+list(range(n)),codec='none',dictionary=False)
    check(name,['fact','collisionfact'])
write('split0',[0],[1])
write('split1',[1],[2])
write('many',range(150000),range(150000))
write('large',range(131073))
write('limit',range(131072))
check('dim',['many'])
check('limit',['fact'])
write('nulls',[None]*513)
check('nulls',['fact'])
for i in range(12):
    pool=[None,-7,-1,0,1,2,3,5,11,17,42,1<<26]
    d=f'd{i}'
    write(d,rng.choices(pool,k=343),bits=32 if i%2 else 64,version='2.0',codec='zstd')
    fs=[]
    for j in range(3):
        name=f'f{i}-{j}'
        fs.append(name)
        n=713+j
        write(name,rng.choices(pool+[100,103],k=n),rng.choices([None,-34,0,1,5,77,99],k=n),
              bits=64 if i%2 else 32,version='1.0' if i%3 else '2.0',
              codec=['snappy','zstd','none'][i%3],dictionary=i%4!=1)
    check(d,fs)
    check(d,fs,('gt',-7,'>-7'),('le',11,'<=11'))
    check(d,fs,('ne',0,'<>0'),('eq','1|eq3','=1 OR fk=3'))
for mode in ('#','+#','^#'):
    for d,fs in [('large',['fact']),('missing',['fact']),('dim',['fact','missing']),('dim',['fact','f0-0'])]:
        cases.append(('ERROR',d,'dk','nn',0,'fk','nn',0,'amount',mode,*fs))
# Closed-form check avoids asking the oracle to materialize 4.9 billion pairs.
write('repeat',[7]*70000)
write('negative',[7]*70000,[low]*70000)
for mode in ('#','+#','^#'):
    n=70000**2
    cases.append((f'{n},{low*n},{n},{low},{low},{low*n}/{n}','repeat','dk','nn',0,'fk','nn',0,'amount',mode,'negative'))
for mode in ('+','@','#1','+#1','^','x'):
    cases.append(('ERROR','dim','dk','nn',0,'fk','nn',0,'amount',mode,'fact'))
(root/'cases').write_text(''.join('\t'.join(map(str,row))+'\n' for row in cases))
print(len(cases),'join cases, DuckDB',duckdb.__version__)
# Benchmark dimensions are generated, all fact files are unchanged.
for name,n in [('zones',266),('regions',100),('discounts',11)]:
    write(name,list(range(n)),bits=32)
    write(name+'-dup',[k for k in range(n) for _ in range(k%4+1)]+[None],bits=32)
