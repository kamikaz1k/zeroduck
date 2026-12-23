"""Generate trusted DuckDB fixtures and independent SQL answers for the ARM64 ELF."""
from pathlib import Path
import shutil
import duckdb

root = Path(__file__).resolve().parents[1]
out = root / '.build/query-tests'
out.mkdir(parents=True, exist_ok=True)
db = duckdb.connect(config={'threads': 1})
cases = []
table_answers = {}
def fixture(name, fields, rows, codec='snappy', group=8192, extra=''):
    path = out / (name+'.parquet')
    db.execute(f"COPY (SELECT {fields} FROM range({rows}) t(i)) TO '{path}' "
               f"(FORMAT PARQUET, COMPRESSION {codec}, ROW_GROUP_SIZE {group}, DATA_PAGE_SIZE_LIMIT 16384 {extra})")

def expect(name, col, op, value, agg):
    sqlop = dict(eq='=', ne='!=', lt='<', le='<=', gt='>', ge='>=')[op]
    path = out / (name+'.parquet')
    result = db.execute(f'SELECT count(*),sum("{agg}"),count("{agg}") FROM read_parquet(?) WHERE "{col}" {sqlop} ?', [str(path),value]).fetchone()
    cases.append((name, col, op, value, agg, ','.join('NULL' if x is None else str(x) for x in result)))

def reject(name, col='amount',op='ge',value='50',agg='amount'):
    cases.append((name,col,op,value,agg,'reject'))

shutil.copyfile(root/'sample.parquet',out/'sample.parquet')
expect('sample','amount','ge',50,'amount')
for codec in ('snappy','uncompressed'):
    for kind in ('plain','dict'):
        name = codec+kind
        fields = """if(i%7=0,NULL,i%109-54)::INT AS delta,
                    i::DOUBLE AS ignored,
                    if(i%5=0,NULL,(i%83)-42)::BIGINT AS "order value",
                    (i%17)::VARCHAR AS label,
                    (i-4000)::BIGINT AS seq"""
        fixture(name,fields,25063,codec,extra=', DICTIONARY_SIZE_LIMIT 1' if kind=='plain' else '')
        for op in ('eq','ne','lt','le','gt','ge'):
            for col,agg in [('delta','order value'),('order value','delta'),('delta','delta'),('seq','order value')]:
                expect(name,col,op,-3,agg)
        # The archived single-file reader still rejects DOUBLE predicates.
        expect(name,'ignored','eq',1,'delta')
        answer=cases.pop()
        table_answers[len(cases)]=answer
        reject(name,'ignored','eq',1,'delta')
        reject(name,'delta','eq',1,'label')
# Damage only the third selected candidate. The other pair must still work.
source = out/'snappyplain.parquet'
offset = db.execute("SELECT data_page_offset FROM parquet_metadata(?) WHERE path_in_schema='seq' AND row_group_id=0", [str(source)]).fetchone()[0]
damaged = bytearray(source.read_bytes())
damaged[offset] = 255
(out/'pruned.parquet').write_bytes(damaged)
expect('snappyplain','delta','ge',-3,'order value')
cases[-1] = ('pruned', *cases[-1][1:])
reject('pruned','seq','ge',0,'delta')
fixture('single','-2147483648::BIGINT AS x, 42::INT AS y',1,'uncompressed')
expect('single','y','eq',42,'x')
for v in (-2**63,2**63-1):
    expect('snappydict','delta','ge',v,'order value')
shutil.copyfile(root/'examples/orders.parquet',out/'demo.parquet')
expect('demo','customer_id','ge',1000,'amount')
expect('demo','amount','lt',100,'customer_id')
fixture('empty','i x, i::int y',0)
expect('empty','x','lt',1,'y')
reject('empty','missing','lt',1,'y')
fixture('allnull','i x, NULL::integer y',6000)
expect('allnull','x','gt',0,'y')
expect('allnull','y','ne',2,'x')
fixture('extreme',"""CASE i WHEN 0 THEN '-9223372036854775808'::BIGINT WHEN 1 THEN 9223372036854775807 ELSE 0 END AS x, i y""",3)
for v in [-2**63,-1,0,2**63-1]:
    for op in ['ge','le','gt','lt','eq','ne']: expect('extreme','x',op,v,'x')
fixture('overflow','i x, 9223372036854775807-i y',2)
reject('overflow','x','ge',0,'y')
fixture('wide',','.join(f'i+{i} c{i}' for i in range(13)),4099)
expect('wide','c12','gt',2100,'c0')
fixture('many','i id, if(i%3=0,NULL,i-2000) amount',130001,group=2048)
expect('many','amount','ge',1000,'id')
fixture('text', 'i id, (i::varchar) ignored, i::integer amount',10000)
expect('text','id','ge',123,'amount')
for value in ['-','+1','-9223372036854775809','9223372036854775808','18446744073709551616','12a','3.1']:
    reject('sample',value=value)
for op in ['g','xx','gte','GT']: reject('sample',op=op)
for bad in ['Amount','missing','amoun','amount2']:
    reject('sample',col=bad)
    reject('sample',agg=bad)
# Known sample block starts at byte 21: length, literal, copy, literal.
sample = (root/'sample.parquet').read_bytes()
for pos,value in [(21,52),(22,255),(30,0),(31,0),(32,0),(33,255)]:
    bad=bytearray(sample)
    bad[pos]=value
    if bad==sample: continue
    name=f'broken{pos}'
    (out/(name+'.parquet')).write_bytes(bad)
    reject(name)
(out/'cases').write_text(''.join('|'.join(map(str,row))+'\n' for row in cases))
(out/'table-stdin').write_text(''.join('|'.join(map(str,table_answers.get(i,row)))+'\n'
                                     for i,row in enumerate(cases)))
print(len(cases),'cases with DuckDB',duckdb.__version__)
