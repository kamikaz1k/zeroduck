"""Differential DOUBLE, conversion, cancellation and mixed-type tests."""
import math
from pathlib import Path
import random
import struct
import subprocess
import sys
import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

root=Path(__file__).resolve().parents[1]
out=root/'.build'/'floating'
out.mkdir(exist_ok=True)
db=duckdb.connect(config={'threads':1})
tests=[]

def add(name,args,sql=None,expected=None):
    paths=[p+'.parquet' for p in name.split()]
    if sql:
        expected=db.execute(sql,[[str(out/p) for p in paths]]).fetchall()
    tests.append((args.split()+paths,expected))

def agg(c):
    return f'sum({c}),count({c}),min({c}),max({c}),avg({c})'

ids=range(19873)
values=pa.table({
    'k':pa.array([None if i%11==0 else i%9 for i in ids],type=pa.int32()),
    'v':[None if i%7==2 else (i-9000)/100 for i in ids],
    'd':[None if i%13==3 else (i%11-7)/10 for i in ids],
    'z':pa.nulls(len(ids),type=pa.float64()),
    'f':pa.array([None if i%23==0 else i/3 for i in ids],type=pa.float32())})
for index,(codec,dictionary,v2,crc) in enumerate([
        ('none',False,False,False),('snappy',True,False,True),
        ('zstd',False,True,True),('snappy',True,True,False)]):
    name=f'floats{index}'
    pq.write_table(values,out/(name+'.parquet'),row_group_size=2049,data_page_size=2048,
                   write_batch_size=257,compression=codec,use_dictionary=dictionary,
                   data_page_version='2.0' if v2 else '1.0',write_page_checksum=crc)
    for mode in ('@','+@','^@'):
        for condition,pred in [('ge 2','k>=2'),('nu 0','k is null'),('gt 30','false')]:
            add(name+' '+name,f'--also d k {condition} v {mode}',
                f'SELECT count(*),{agg("v")},{agg("d")} FROM read_parquet(?) WHERE {pred}')
        add(name,f'--also v k nn 0 z {mode}',
            f'SELECT count(*),{agg("z")},{agg("v")} FROM read_parquet(?) WHERE k IS NOT NULL')
        add(name+' '+name,f'--also v --by k k nn 0|nu0 d {mode[:-1]}#',
            f'SELECT k,count(*),{agg("d")},{agg("v")} FROM read_parquet(?) GROUP BY 1 ORDER BY 1 NULLS LAST')
        add(name+" "+name,f"--also d k ge 1 f {mode}",
            f"SELECT count(*),{agg('f')},{agg('d')} FROM read_parquet(?) WHERE k>=1")
        add(name+" "+name,f"--also f --by k k nn 0 v {mode[:-1]}#",
            f"SELECT k,count(*),{agg('v')},{agg('f')} FROM read_parquet(?) WHERE k IS NOT NULL GROUP BY 1 ORDER BY 1")
    for bad in ('v ge 0 k #','--by v k ge 0 d #','k ge 0 v',
                '--also v k ge 0 d #','--also d --by k k ge 0 v #d'):
        add(name,bad)

# Use exact fractional output for the integer side of a mixed pair.
# Swap both the physical order and the measure order across files.
pq.write_table(values.select(['f','z','d','v','k']),out/'permuted.parquet',
               compression='snappy',write_page_checksum=True,row_group_size=1151)
exact='sum(k),count(k),min(k),max(k),sum(k)::VARCHAR || \'/\' || count(k)::VARCHAR'
for mode in ('@','+@','^@','#','+#','^#'):
    grouped=mode.endswith('#')
    key='k,' if grouped else ''
    group=' GROUP BY 1 ORDER BY 1 NULLS LAST' if grouped else ''
    by='--by k ' if grouped else ''
    for a,b,x,y in [('k','v',exact,agg('v')),('v','k',agg('v'),exact)]:
        add('floats0 permuted floats1',f'--also {b} {by}k nn 0|nu0 {a} {mode}',
            f'SELECT {key}count(*),{x},{y} FROM read_parquet(?){group}')
for mode in ('@','+@','^@'):
    add('floats0 permuted floats1',f'--and v ge -0.75 --and d lt 0.2 --and f ge -3 k ge 1 v {mode}',
        f'SELECT count(*),{agg("v")} FROM read_parquet(?) WHERE k>=1 AND v>=-0.75 AND d<0.2 AND f>=-3')
# Check both argument orders and same-column filters on differently paged files.
for mode in ('@','+@','^@'):
    paths='floats0 floats1 floats2 floats3 permuted'
    for pred,where in [('v ge -3.5&lt2.5','v>=-3.5 AND v<2.5'),
                       ('f in 0,1.0,5.333333,100.0','f IN (0,1.0,5.333333,100.0)'),
                       ('v nu 0','v IS NULL'),('d eq -0.1','d=-0.1'),
                       ('--or d gt 0.1 f lt 0.01','d>0.1 OR f<0.01'),
                       ('--and v le 3.35 v gt -1.25','v<=3.35 AND v> -1.25'),
                       ('--and f ge 5.75 k lt 4','f>=5.75 AND k<4')]:
        add(paths,f'--also f {pred} v {mode}',
            f'SELECT count(*),{agg("v")},{agg("f")} FROM read_parquet(?) WHERE {where}')
    add(paths,f'--also f --by k --and f gt 5.5 v lt 4.75 v {mode[:-1]}#',
        f'SELECT k,count(*),{agg("v")},{agg("f")} FROM read_parquet(?) WHERE f>5.5 AND v<4.75 GROUP BY 1 ORDER BY 1 NULLS LAST')
    add(paths,f'd gt 0.1 * {mode}', 'SELECT count(*) FROM read_parquet(?) WHERE d>0.1')
    add(paths,f'f ge 0.1 f {mode}', f'SELECT count(*),{agg("f")} FROM read_parquet(?) WHERE f>=0.1')
    add(paths,f'z gt -1 z {mode}', f'SELECT count(*),{agg("z")} FROM read_parquet(?) WHERE z> -1')
for bad in ('v eq nanx v @','v eq i v @','v eq in v @','v eq -nan v @',
            'v ge 1.2e3 v @','v eq 900719925474099.3 v @','k eq nan v @',
            'v nn 0 % @','v nn 0 * #','--by f k gt 1 d #','--and d eq :bad k ge 1 f @'):
    add('floats1',bad)
# Independent integer measures make expected results exact on nonfinite keys.
for kind in ('float','double'):
    typ=pa.float32() if kind=='float' else pa.float64()
    vs=[None,-math.inf,-3.,-0.1,-0.,0.,0.1,0.25,3.,math.inf,math.nan,-math.nan]
    for dictionary in (True,False):
        name=kind+str(dictionary)
        pq.write_table(pa.table({'v':pa.array(vs*103,type=typ),'k':list(range(len(vs)))*103}),
                       out/(name+'.parquet'),use_dictionary=dictionary,compression='snappy',row_group_size=221)
        required=name+'-required'
        schema=pa.schema([pa.field('v',typ,nullable=False),pa.field('k',pa.int64(),nullable=False)])
        pq.write_table(pa.table({'v':vs[1:]*103,'k':list(range(1,len(vs)))*103},schema=schema),
                       out/(required+'.parquet'),use_dictionary=dictionary,compression='none',row_group_size=307)
        for op,literal,sql in [('gt','inf',"> 'inf'"),('le','inf',"<= 'inf'"),('eq','-inf',"= '-inf'"),
                ('eq','nan',"= 'nan'"),('ne','nan',"<> 'nan'"),('eq','0','= 0'),('eq','-0.0','= 0'),
                ('eq','0.1','= 0.1'),('lt','0','< 0'),('ge','-0.1','>= -0.1'),
                ('in','-inf,inf,nan,0.1',"IN ('-inf'::TYPE,'inf'::TYPE,'nan'::TYPE,0.1::TYPE)"),
                ('nu','0','IS NULL'),('nn','0','IS NOT NULL')]:
            for data in (name,required):
                where=sql.replace('TYPE',kind)
                add(data+' '+data,f'v {op} {literal} k +@',
                    f'SELECT count(*),{exact} FROM read_parquet(?) WHERE v '+where)
                add(data,f'v {op} {literal} v @',
                    f'SELECT count(*),{agg("v")} FROM read_parquet(?) WHERE v '+where)
# Independent value oracle, including all exponent classes and both signs.
rng=random.Random(11473)
samples=[0.,-0.,math.ulp(0.),-math.ulp(0.),sys.float_info.min,sys.float_info.max,
         -sys.float_info.max,math.inf,-math.inf,math.nan,0.1,-0.75,1.,1e18,1e-30]
for _ in range(80):
    samples.append(struct.unpack('>d',rng.getrandbits(64).to_bytes(8,'big'))[0])
pq.write_table(pa.table({'k':range(len(samples)),'v':samples}),out/'bits.parquet',use_dictionary=False)
add('bits','k ge 0 v #',expected=[(i,1,v,1,v,v,v) for i,v in enumerate(samples)])
for case,vals in enumerate(([1e16,1.,-1e16],[math.inf,-math.inf],[math.nan,3.,-1.],
                             [-math.inf,-2.],[1e308,1e308],[None,None],[2**-1074,2**-1074])):
    name='special'+str(case)
    pq.write_table(pa.table({'k':[1]*len(vals),'v':pa.array(vals,type=pa.float64())}),
                   out/(name+'.parquet'),row_group_size=1)
    for mode in ('@','+@','^@'):
        if case==0:
            add(name,f'k ge 1 v {mode}',expected=[(3,math.fsum(vals),3,-1e16,1e16,1/3)])
        else:
            add(name,f'k ge 1 v {mode}',f'SELECT count(*),{agg("v")} FROM read_parquet(?)')
# Cancel across files and worker slots. Each file has its own local reduction.
for i,v in enumerate([1e16,1.,-1e16]):
    pq.write_table(pa.table({'k':[1],'v':[v]}),out/f'part{i}.parquet')
for mode in ('@','+@','^@','#','+#','^#'):
    add('part0 part1 part2',f'k eq 1 v {mode}',expected=[((1,) if '#' in mode else ())+ (3,1.,3,-1e16,1e16,1/3)])

cmd=['docker','run','--rm','-i','--network','none','--read-only','--cap-drop=ALL',
     '--security-opt=no-new-privileges','--user','65534:65534','--platform','linux/arm64',
     '-v',str(root/'.build')+':/bench:ro','-w','/bench/floating','rust:1.90-slim-bookworm',
     'bash','-c','while IFS=$\'\\t\' read -ra args; do timeout 12 /bench/table "${args[@]}"; echo "status=$?"; done']
payload=''.join('\t'.join(args)+'\n' for args,_ in tests)
result=subprocess.run(cmd,input=payload,text=True,capture_output=True,check=True)
answers=iter(result.stdout.splitlines())
for args,expected in tests:
    rows=[]
    for line in answers:
        if line.startswith('status='):break
        rows.append(line.split(','))
    assert line==('status=2' if expected is None else 'status=0'),(args,line,result.stderr[:200])
    assert len(rows)==len(expected or []),(args,len(rows),len(expected or []))
    for got,want in zip(rows,expected or []):
        assert len(got)==len(want),(args,got,want)
        for i,(a,b) in enumerate(zip(got,want)):
            if b is None or isinstance(b,(str,int)):
                ok=a==('NULL' if b is None else str(b))
            elif math.isnan(b):
                ok=math.isnan(float(a))
            elif args[-1]=='bits.parquet' or (i-(len(got)%5))%5 in (2,3):
                ok=float(a)==b
            else:
                ok=math.isclose(float(a),b,abs_tol=1e-10,rel_tol=1e-10)
            assert ok,(args,i,a,b,got,want)
assert not list(answers)
print(len(tests),'floating-point checks passed including',len(samples),'binary64 round trips')
