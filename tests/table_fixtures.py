"""Exercise the actual multi-file argv interface and compare ordered CSV to SQL."""
from decimal import Decimal
from query_fixtures import out, db, fixture

expected = out/'expected'
expected.mkdir(exist_ok=True)
cases = []
def check(names, col, op, value, agg, mode, predicate=None, *, prefix="", group=None,binary=False,
          materialize=False):
    paths = [f'{name}.parquet' for name in names.split()]
    idx = len(cases)
    cases.append((idx,col,op,value,agg,mode,' '.join(paths),prefix))
    file = expected/str(idx)
    if predicate is None:
        file.unlink(missing_ok=True)
        return
    key, val = f'"{col}"',f'"{agg}"'
    selection = f'count(*),sum({val}),count({val})'
    if mode not in ('simple','+','^'):
        selection += f',min({val}),max({val}),avg({val})'
    frequency=agg in ('*','*2','*4','*8','*a')
    if frequency: selection='count(*)'
    scalar_distinct=agg in ('%','%2','%4','%8')
    if scalar_distinct: selection=f"count(distinct {key})"
    distinct=mode.lstrip('+^').startswith('#d')
    composite=mode.lstrip('+^').startswith('#c')
    if distinct: selection=f'count(distinct {val})'
    suffix=''
    if mode.lstrip("+^").startswith("#"):
        selection=(group or key)+','+selection
        suffix=' GROUP BY 1 ORDER BY 1 NULLS LAST'
        if binary:
            selection="CASE WHEN "+group+" IS NULL THEN NULL ELSE '0x'||hex("+group+") END,"+selection.split(',',1)[1]
        if binary or frequency or distinct: suffix=' GROUP BY 1 ORDER BY 2 DESC'
        if composite:
            selection=f"{val},'0x'||hex({key}),count(*)"
            suffix=' GROUP BY 1,2 ORDER BY 3 DESC'
        limit=mode.lstrip('+^')[2 if distinct or composite else 1:]
        if limit: suffix+=' LIMIT '+str(int(limit.split(':')[-1]))
    second = prefix.split()[1] if prefix.startswith("--also ") else None
    if second:
        selection += f',sum("{second}"),count("{second}"),min("{second}"),max("{second}"),avg("{second}")'
    sql=f'SELECT {selection} FROM read_parquet(?) WHERE {predicate.replace("$",key)}'+suffix
    def exact(x): return format(x,"f") if isinstance(x,Decimal) else str(x)
    lines=[]
    params = [[str(out/p) for p in paths]]
    if materialize:
        db.execute('CREATE OR REPLACE TEMP TABLE decoded_input AS SELECT * FROM read_parquet(?)',params)
        sql,params = sql.replace('read_parquet(?)','decoded_input'),[]
    for row in db.execute(sql,params).fetchall():
        if not (distinct or scalar_distinct or frequency or composite) and mode not in ('simple','+','^'):
            row=list(row)
            for start in range(len(row)-10 if second else len(row)-5,len(row),5):
                total, count = row[start:start+2]
                if count:
                    assert abs(row[start+4]-float(total)/count)<=1e-14*max(1,abs(row[start+4]))
                row[start+4]=f'{exact(total)}/{count}' if count else None
        lines.append(','.join('NULL' if v is None else exact(v) for v in row))
    file.write_text(''.join(x+'\n' for x in lines))

layouts='snappydict uncompressedplain snappyplain uncompresseddict'
for op,v,p in [('ge','-3','$>=-3'),('ge','-3&lt10','$>=-3 AND $<10'),
               ('eq','1|eq3','$=1 OR $=3'), ('in','1,2,3,-5','$ IN (1,2,3,-5)'),
               ('nu','0','$ IS NULL'),('nn','0','$ IS NOT NULL'),
               ('nn','0|nu0','true'),('gt','10000','$>10000'),
               ('ge','-12&lt42|nu0','($>=-12 AND $<42) OR $ IS NULL')]:
    for mode in ("simple","@","#","#7","+#"):
        for a,b in [('delta','order value'),('order value','delta')]:
            check(layouts,a,op,v,b,mode,p)
for mode in ("@","#","+#"):
    check('empty','x','ne','-1','y',mode,'$<>-1')
    check('overflow overflow','x','ge','0','y',mode,'$>=0')
    check('extreme extreme','x','lt','0','x',mode,'$<0')
    check('allnull','x','gt','0','y',mode,'$>0')
    check('allnull','y','nu','0','x',mode,'$ IS NULL')
    check('extreme','x','nn','0','x',mode,'true')
fixture('collide','(i%100)*4294967296 k, i-500 amount',20001)
check('collide','k','nn','0','amount','#','true')
check('many','id','ge','0','amount','#20','$>=0')
check('sample '*80,'amount','ge','50','amount','@','$>=50')
fixture('drift','i x, i::integer y, i z',8)
for files in ['overflow drift','overflow missing','overflow empty','overflow broken21']:
    check(files,'x','ge','0','y','@')
for v in ['3&','2|xx3','2|gt','1,','-3,2,','1'*22,','.join(['1']*17)]:
    check('sample','amount','eq',v,'amount','simple')
for mode in ['#-1','#0','#131073','#1a']:
    check('sample','amount','eq','50','amount',mode)

import pyarrow as pa
import pyarrow.parquet as pq
print('PyArrow',pa.__version__)
for version in ['1.0','2.0']:
    for codec in ['snappy','none','zstd']:
        for kind in ['plain','dict','fallback']:
            name=f'arrow-{version}-{codec}-{kind}'
            data=pa.table({'id':pa.array([None if i%7==0 else i%53-21 for i in range(25063)],type=pa.int32()),
                           'amount':[None if i%13==0 else i*19-50000 for i in range(25063)]})
            pq.write_table(data,out/(name+'.parquet'),data_page_version=version,
                           row_group_size=8192,compression=codec,use_dictionary=kind!='plain',
                           dictionary_pagesize_limit=256 if kind=='fallback' else 2**20,data_page_size=4096)
            for mode in ("@","#","+#"):
                check(name,'id','ge','-3|nu0','amount',mode,'$>=-3 OR $ IS NULL')
for mode in ['+','+@']:
    for k in [1,2,3,7,8,9,17,64]:
        names=' '.join((layouts.split()*16)[:k])
        check(names,'delta','ge','-3','order value',mode,'$>=-3')
    for files in ['overflow drift','overflow missing','overflow empty']:
        check(files,'x','ge','0','y',mode)
    check('arrow-1.0-none-dict arrow-2.0-snappy-plain','id','lt','1','amount',mode,'$<1')
check('overflow overflow','x','ge','0','y','+@','$>=0')
check('extreme extreme','x','lt','0','x','+@','$<0')
fixture('bounds','(i//2048-2)::INTEGER k, i v',10240,group=2048)
for op,sql in [('lt','<'),('le','<='),('gt','>'),('ge','>='),('eq','='),('ne','!=')]:
    for v in [-3,0,3]:
        check('bounds','k',op,v,'v','@',f'$ {sql} {v}')
# Prove both pruning paths by making an accessed page fatal.
for name,field,op,val in [('skipgroup','k','gt',8),('skipmeasure','v','in','8,9')]:
    file=out/'bounds.parquet'
    first=db.execute("SELECT data_page_offset FROM parquet_metadata(?) WHERE path_in_schema=? AND row_group_id=0",[str(file),field]).fetchone()[0]
    raw=bytearray(file.read_bytes())
    raw[first]=255
    (out/(name+'.parquet')).write_bytes(raw)
    check(name,'k',op,val,'v','@','false')
    check(name,'k','ge',-2,'v','@')
for codec in ['snappy','uncompressed','zstd']:
    for kind in ['dict','plain']:
        name='strings'+codec+kind
        fixture(name,"""if(i%7=0,NULL,['','a','aa','b','blue','red','yellow','zürich','zzzzzzzz'][1+i%9]) s, i-12000 v""",
                25063,codec,extra=', DICTIONARY_SIZE_LIMIT 1' if kind=='plain' else '')
        for op,sql in [('lt','<'),('le','<='),('gt','>'),('ge','>='),('eq','='),('ne','!=')]:
            for value in ('','a','blue','zzzzzzzz','zürich'):
                check(name,'s',op,':'+value,'v','@',f"$ {sql} '{value}'")
        check(name,'s','eq','1','v','@')
        check(name,'s','eq',':blue','v','#')
fixture('stamp',"timestamp '1969-12-31' + i * interval 1 minute ts, i v",10000)
check('stamp','ts','ge','0','v','@',"$>=timestamp '1970-01-01'")
check('stamp','ts','lt','-123456789','v','@',"epoch_us($)<-123456789")
check('stamp','v','lt','0','ts','@')
check('stamp','v','lt',':z','v','@')
fixture('days',"if(i%11=0,NULL,date '1970-01-01'+(i%101-50)::INT) d, i v",25001)
for mode in ('@','+@','^@'):
    for arg,sql in [('-1&lt1',"$>=date '1969-12-31' AND $<date '1970-01-02'"),
                    ('0',"$>=date '1970-01-01'"),('51','false')]:
        check('days days','d','ge',arg,'v',mode,sql)
    check('days','d','nu',0,'v',mode,'$ IS NULL')
    check('days','v','ge',0,'d',mode)
    check('days','d','ge',0,'d',mode)
# Vary entropy, dictionary widths and number of compressed blocks.
for j,expr in enumerate(('i%10','i*73%2000003-1000000','i','i%2','hash(i)>>1','42','i//1000')):
    for n in (10,2000,100000):
        name=f'zstd-{j}-{n}'
        db.execute(f"COPY (SELECT ({expr})::BIGINT k FROM range({n}) t(i)) TO '{out/name}.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)")
        check(name,'k','ge',0,'k','@','$>=0')
for codec in ('uncompressed','snappy','zstd'):
    for size in range(8):
        name=f'packed-{codec}-{size}'
        fixture(name,"if(i%13=0 OR i%8192 BETWEEN 2000 AND 4095,NULL,i-3000) k",16400+size,codec)
        for mode in ('simple','@','+@'):
            check(name+' '+name,'k','lt',43,'k',mode,'$<43')
# Large four-stream literal section must stay disjoint from the Huffman table.
db.execute(f"""COPY (SELECT if(hash(i,53)%5=0,NULL,(i*73)%2000003-1000000)::BIGINT revenue,
          i::BIGINT unused, if(hash(i,17)%10=0,NULL,(i*7919)%1000003-499000)::INTEGER buyer
          FROM range(122880) t(i)) TO '{out}/wide-zstd.parquet'
          (FORMAT PARQUET, ROW_GROUP_SIZE 122880, COMPRESSION zstd)""")
check('wide-zstd','buyer','ge',1000,'revenue','simple','$>=1000')
# Bad magic or a checksum flag must reject the query without partial output.
import struct
name='zstd-2-100000'
data=(out/(name+'.parquet')).read_bytes()
pos=data.index(struct.pack('<I',0xfd2fb528))
for offset in (0,4):
    bad=bytearray(data)
    bad[pos+offset]^=4
    shard=f'broken-frame-{offset}'
    (out/(shard+'.parquet')).write_bytes(bad)
    check(name+' '+shard,'k','ge',0,'k','+@')
# Replace just the root schema element. Column offsets remain unchanged.
raw=(out/'sample.parquet').read_bytes()
nbytes=int.from_bytes(raw[-8:-4],'little')
footer=raw[-8-nbytes:-8]
assert footer[4:8]==bytes([53,0,24,13])
# Older Arrow writers used a nonzero ColumnChunk.file_offset.
# Data pages retain their actual offsets in ColumnMetaData.
pos=footer.index(bytes.fromhex('26001c15'))+1
for label,value in [('legacy',bytes([218,208,36])),('negative',bytes([1])),('unterminated',bytes([128])*10)]:
    new=footer[:pos]+value+footer[pos+1:]
    name='chunk-offset-'+label
    (out/(name+'.parquet')).write_bytes(raw[:-8-nbytes]+new+len(new).to_bytes(4,'little')+raw[-4:])
    check(name,'amount','ge',50,'amount','@','$>=50' if label=='legacy' else None)
for j,root in enumerate([bytes([72,13])+footer[8:24],
                         bytes([53,0,24,130,1])+b'x'*130+footer[21:24]]):
    name=f'root-{j}'
    new=footer[:4]+root+footer[24:]
    (out/(name+'.parquet')).write_bytes(raw[:-8-nbytes]+new+len(new).to_bytes(4,'little')+raw[-4:])
    check(name,'amount','ge',50,'amount','@','$>=50')
for pos in (0,1,2,3,4,5,6,7,21,22,23):
    name=f'bad-root-{pos}'
    data=bytearray(raw)
    data[-8-nbytes+pos]=255
    (out/(name+'.parquet')).write_bytes(data)
    check(name,'amount','ge',50,'amount','@')
# SIMD selection, signed measure widening, partial groups, extreme values.
for j in range(8):
    name=f'simd-{j}'
    fixture(name,"(i%317-101)::INTEGER k, if(i%3=0,-2147483648,2147483647)::INTEGER v",
            32768+j,'snappy')
    for op,sql in [('lt','<'),('ge','>='),('ne','<>')]:
        check(name,'k',op,21,'v','simple',f'$ {sql} 21')
        check(name,'k',op,21,'v','+',f'$ {sql} 21')
# Extended compact lists, varint boundaries, dynamic descriptors and inherited schema.
for width in (14,15,19,105,119,120,126,127,128,256,1024,4097,16384):
    name=f'cols-{width}'
    fixture(name,','.join(f'i+{j} c{j}' for j in range(width)),2033 if width<512 else 17)
    for mode in ('simple','+@'):
        check(name,f'c{width-1}','gt',1100,'c0',mode,'$>1100')
    if width>=127:
        check(name+' '+name,'c0','ge',2,f'c{width-1}','+#','$>=2')
        check(name+' '+name,f'c{width-1}','ge',2,'c0','simple','$>=2')
# Independent writer with mixed physical types, nullability and multiple groups.
width=4096
fields=[pa.field('p'+str(i),pa.int64() if i%2 else pa.int32(),nullable=bool(i%2))
        for i in range(width)]
cols=[pa.array([i, None if i%2 else 0, -i, 42, 12],type=field.type)
      for i,field in enumerate(fields)]
pq.write_table(pa.Table.from_arrays(cols,schema=pa.schema(fields)),
               out/'arrow-wide.parquet',row_group_size=3,compression='snappy')
for mode in ('simple','+@','+#'):
    check('arrow-wide arrow-wide','p4095','nu',0,'p4088',mode,'$ IS NULL')
    check('arrow-wide','p2048','lt',42,'p4095',mode,'$<42')
fixture('wide-drift',','.join(f'i+{j} c{j}' for j in range(1023))+',i different',17)
for mode in ('simple','+','+#'):
    check('cols-1024 wide-drift','c0','ge',2,'c1',mode)
    check('cols-1024 cols-14','c0','ge',2,'c1',mode)
# Nine-bit dictionary gather, partial final groups, and repeatable partitions.
for groups in (1,2,7,8,9,17):
    name=f'partition-{groups}'
    fixture(name,'if(i%13=0,NULL,(i*19)%301) k, if(i%7=0,NULL,(i*5)%263) v',
            groups*8192-5,'zstd',group=8192)
    for mode in ('+','+@','+#'):
        check(name,'k','lt',100,'v',mode,'$<100')
        check(name,'k','nu',0,'v',mode,'$ IS NULL')
        check(name,'k','ge',200,'k',mode,'$>=200')
# Offset zero is a real hash slot. Force collisions at zero, NULL groups,
# runs of eight absent keys and unequal page boundaries in both columns.
fixture('tag-edges','''case when i%37<11 then NULL
    when i%4=0 then 0 else (i%4)*67108864 end k,
    if(i%5=0,NULL,i-42000) v''',93001,'snappy',group=32768)
for op,value,pred in [('nn','0|nu0','true'),('eq',0,'$=0'),('nu',0,'$ IS NULL'),
                      ('gt',0,'$>0'),('ge','0&lt67108865','$>=0 AND $<67108865')]:
    for mode in ('#','+#'):
        check('tag-edges','k',op,value,'v',mode,pred)
        check('tag-edges tag-edges','k',op,value,'k',mode,pred)
# Unequal groups, repeated paths, more files than workers and late errors.
for count in (2,7,8,9,12,16,25):
    files=' '.join('partition-'+str((1,9,2,7,17)[i%5]) for i in range(count))
    for mode in ('+', '+@', '+#'):
        check(files,'k','ge',200,'v',mode,'$>=200')
    check(files+' cols-14','k','ge',200,'v','+')
# Corrupt the extended schema length without changing any page offsets.
raw=(out/'cols-128.parquet').read_bytes()
start=len(raw)-8-int.from_bytes(raw[-8:-4],'little')
assert raw[start+3:start+6]==bytes.fromhex('fc8101')
for label,enc in [('huge',b'\xff'*7+b'\x7f'),('short',b'\x0e'),('wrong',b'\x80\x01')]:
    bad=bytearray(raw)
    bad[start+4:start+4+len(enc)]=enc
    name='bad-width-'+label
    (out/(name+'.parquet')).write_bytes(bad)
    for mode in ('simple','+','^'):
        check(name,'c0','ge',1,'c1',mode)
# Arrow emits a zero-length dictionary and zero-bit IDs for an all-null chunk.
for codec in ('zstd','snappy','none'):
    name='absent-'+codec
    pq.write_table(pa.table({'k':range(27041),'v':pa.nulls(27041,pa.int64())}),
                   out/(name+'.parquet'),compression=codec,row_group_size=8192)
    check(name,'k','lt',12000,'v','+@','$<12000')
    check(name,'v','nu',0,'k','@','$ IS NULL')
# Odd and even bit widths, signed gathered values, partial final bytes,
# transitions between long repeats and packed runs, both Arrow page formats.
for bits in range(1,18):
    limit=(1<<(bits-1))+1
    rows=max(4099,limit*2+3)
    name=f'idbits-{bits}'
    arrow=pa.table({
        'k':pa.array([i%limit-3 for i in range(rows)],type=pa.int32()),
        'v':pa.array([None if i%79==0 else (-23 if i%513<45 else i%limit-100)
                      for i in range(rows)],type=pa.int64())})
    pq.write_table(arrow,out/(name+'.parquet'),data_page_version='2.0' if bits%2 else '1.0',
                   row_group_size=rows,compression='zstd' if bits%3 else 'snappy',
                   data_page_size=262144,dictionary_pagesize_limit=2097152)
    check(name,'k','ge',-2,'v','@','$>=-2')
    check(name,'v','lt',-21,'k','simple','$ < -21')
# Enough repetition to exercise the direct dictionary comparison, including
# a packed tail after a repeated run. The measure has independent nulls.
for bits in (1,9,12,16):
    size=(1<<(bits-1))+1
    for width in (32,64):
        name=f'lookup-{bits}-{width}'
        low=-(1<<(width-1))
        values=[low]+list(range(1-size//2,size-size//2))
        keys=values*5+[low]*83+values[:7]
        arrow=pa.table({'k':pa.array(keys,type=pa.int32() if width==32 else pa.int64()),
                        'v':[None if i%17==0 else i%151-75 for i in range(len(keys))]})
        pq.write_table(arrow,out/(name+'.parquet'),use_dictionary=['k'],
                       data_page_version='1.0' if width==32 else '2.0',
                       data_page_size=2**21,max_rows_per_page=262144,compression='snappy')
        for op,sql in zip(('eq','ne','lt','le','gt','ge'),('=','<>','<','<=','>','>=')):
            bound=low if op in ('eq','ne') else 0
            check(name,'k',op,bound,'v','simple',f'$ {sql} {bound}')
        check(name,'k','ge','-2&lt7','v','@','$>=-2 AND $<7')
# Required V2 fields, optional field IDs, tied bounds and absent statistics.
# Repeated paths intentionally test one shared ordinal across file boundaries.
for stats in (True,False):
    for version in ('1.0','2.0'):
        name=f'fieldids-{version}-{stats}'
        schema=pa.schema([pa.field('key',pa.int32(),nullable=False,metadata={b'PARQUET:field_id':b'183'}),
                          pa.field('measure',pa.int64(),nullable=False,metadata={b'PARQUET:field_id':b'9'})])
        keys=[-12]*1024+[0]*1024+[1,2,3,4,5]*617
        tab=pa.Table.from_arrays([keys,list(range(len(keys)))],schema=schema)
        pq.write_table(tab,out/(name+'.parquet'),row_group_size=1024,write_statistics=stats,
                       compression='snappy',data_page_version=version,use_dictionary=['key'])
        for mode in ('simple','@','#','+','+#','^','^@','^#'):
            check(' '.join([name]*3),'key','ge',0,'measure',mode,'$>=0')
        check(name,'measure','lt',2050,'key','^#','$<2050')
        check(name,'key','eq',-12,'measure','^#','$=-12')
        check(name,'key','nu',0,'measure','^#','$ IS NULL')
# Insert a list<KeyValue> immediately before field 9 of ColumnMetaData.
# Parquet uses delta-encoded field tags, so offset 0x26 becomes 0x16.
plain=out/'fieldids-1.0-False.parquet'
raw=plain.read_bytes()
footer=int.from_bytes(raw[-8:-4],'little')
body,meta=raw[:-8-footer],raw[-8-footer:-8]
pos=meta.index(b'\x19\x18\x03key\x15\x02')+8
for _ in range(3):
    assert meta[pos]==0x16
    pos+=1
    while meta[pos]&128: pos+=1
    pos+=1
assert meta[pos]==0x26
meta=meta[:pos]+b'\x19\x2c\x18\x03foo\x18\x03bar\x00\x18\x01k\x00\x16'+meta[pos+1:]
(out/'kv.parquet').write_bytes(body+meta+len(meta).to_bytes(4,'little')+b'PAR1')
check('kv','key','ge',0,'measure','#','$>=0')
check('kv kv','measure','ge',11,'key','^@','$>=11')
for mode in ('^','^@','^#'):
    check('cols-1024 wide-drift','c0','ge',2,'c1',mode)
    check('arrow-wide arrow-wide','p4095','nu',0,'p4088',mode,'$ IS NULL')
from string_filters import exercise
exercise(out,check)
from column_filters import exercise_columns,byte_groups
exercise_columns(out,check)
byte_groups(out,check)
from decimal_filters import exercise_decimal
exercise_decimal(out,db,check)
from column_filters import predicate_chains
predicate_chains(out,check)
from measures import exercise_measures
exercise_measures(out,db,check)
from writer import exercise_writer
exercise_writer(out,check)
from scan_interior import interior
interior(out,check)
from packed_stats import packed_stats
packed_stats(out,check)
from worker_sets import worker_sets
worker_sets(out,check)
from partition_sets import partition_sets
partition_sets(out,check)
from byte_counts import byte_counts
byte_counts(out,check)
from balance import balance
balance(out,check)
from page_bounds import page_bounds
page_bounds(out,check)
from mixed_pages import mixed_pages
mixed_pages(out,check)
from batch_keys import batch_keys
batch_keys(out,check)
from wide_ids import wide_ids
wide_ids(out,check)
from masked_ids import masked_ids
masked_ids(out,check)
from substring_probes import substring_probes
substring_probes(out,check)
from dictionary_groups import dictionary_groups
dictionary_groups(out,check)
(out/'table-cases').write_text(''.join('\t'.join(map(str,row))+'\n' for row in cases))
print(len(cases),'total table cases')
