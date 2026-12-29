"""Exercise real page reads on other layouts and writer options. No MovieLens data."""
import csv, hashlib, io, subprocess, sys
import duckdb
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from prepare import TARGET, digest
from live import WORK, RESULTS, ROOT, write
from pages import header

SEED=934051
DEST=TARGET/'synthetic'
def prepare():
    DEST.mkdir(exist_ok=True)
    rng=np.random.default_rng(SEED)
    tables=[]; files=[]; spans=[]; page_counts=[]; odd=[]
    # Unequal files, optional columns, masks beyond a single word, arbitrary
    # page boundaries, and a few completely empty membership segments.
    for j,(count,codec,version,dictionary) in enumerate([
        (4,'snappy','1.0',True),(7,'snappy','1.0',False),(8,'none','1.0',False),
        (3,'snappy','2.0',True),(5,'none','2.0',False),(9,'snappy','1.0',True)]):
        path=DEST/f'f{j}.parquet'
        groups=[]
        for g in range(count):
            n=int(rng.choice([401,997,5123,8159,11101]))
            k=rng.integers(-20,24,n,dtype=np.int32)
            m=rng.integers(-100,150,n,dtype=np.int32)
            other=rng.integers(0,19,n,dtype=np.int32)
            key=9000+j*100+g
            k[rng.integers(0,n,4)]=key
            k[[0,-1]]=(-2147483648,2147483647)
            nulls=rng.random(n)<.13
            nulls[k==key]=False
            if not (j or g):nulls[:]=True
            else:odd.append(key)
            measure=rng.random(n)<.27
            if j==1 and g==1:measure[k==key]=True
            groups.append(pa.table(dict(movie_id=pa.array(k,mask=nulls),
                rating_x2=pa.array(m,mask=measure),other=other)))
        t=pa.concat_tables(groups)
        with pq.ParquetWriter(path,t.schema,compression=codec,use_dictionary=dictionary,
                  data_page_version=version,write_batch_size=64,data_page_size=256,
                  write_statistics=j%2==0,write_page_checksum=True) as w:
            for part in groups:w.write_table(part)
        f=pq.ParquetFile(path)
        assert f.num_row_groups==count and f.read().equals(t)
        # Record the number of physical predicate pages to ensure collisions.
        with path.open('rb') as src:
            for i in range(count):
                col=f.metadata.row_group(i).column(0)
                begin=col.dictionary_page_offset if col.has_dictionary_page else col.data_page_offset
                end=begin+col.total_compressed_size
                src.seek(col.data_page_offset);pages=0
                while src.tell()<end:
                    h=header(src)
                    assert h[1] in (0,3)
                    src.seek(h[3],1)
                    pages+=1
                assert src.tell()==end
                page_counts.append(pages)
        tables.append(t);files.append(path);spans.append(count)
    # Check the separate signed-ascending writer against raw Arrow values.
    # Include an entirely null file as well as the null group in f0.
    null_table=pa.table(dict(movie_id=pa.nulls(31,pa.int32()),rating_x2=pa.array([2]*31,pa.int32())))
    pq.write_table(null_table,DEST/'null.parquet',compression='snappy')
    keychecks=[]
    for i,t in enumerate([*tables,null_table]):
        keys=np.unique(t['movie_id'].drop_null().to_numpy()).astype('<i4')
        keychecks.append(hashlib.sha256(b'ZDK1'+keys.tobytes()).hexdigest()+f'  k{i}\n')
    (DEST/'sorted.sha256').write_text(''.join(keychecks))
    assert max(page_counts)>8 and sum(spans)>32
    order=[5,0,2,4,1,3,0,2]
    data=pa.concat_tables([tables[i] for i in order])
    (DEST/'sample.list').write_text(''.join(f'{digest(files[i])}  synthetic/{files[i].name}\n' for i in order))
    (DEST/'sample.list.spans').write_text(''.join(f'{spans[i]}\n' for i in order))
    db=duckdb.connect()
    db.register('t',data)
    queries=[];answers={}
    def add(pred,keys=()):
        name='case'+str(len(queries)).zfill(3)
        queries.append((name,'synthetic',','.join(map(str,keys)) or '-',pred))
        row=db.execute('SELECT count(*),sum(rating_x2) FROM t WHERE '+pred).fetchone()
        answers[name]=','.join('NULL' if v is None else str(v) for v in row)
    for k in odd+[-2147483648,2147483647,0,90123]:
        add(f'movie_id = {k}',[k])
        add(f'other >= 9 AND movie_id = {k}',[k])
    for j in range(60):
        keys=rng.choice(odd if j%3 else odd+[-10,0,15],size=2+j%7,replace=True)
        where='movie_id IN ('+','.join(map(str,keys))+')'
        add(where,keys)
        add(where+' AND other < 11',keys)
    for k in odd[::4]:
        add(f'movie_id = {k} OR other = 12')
        add(f'movie_id = {k} AND other <> 1 AND rating_x2 >= -50',[k])
    for pred in ['movie_id IS NULL','movie_id < -1','movie_id <> 1','movie_id = 2147483648','movie_id = -2147483649']:
        add(pred)
    (DEST/'cases.tsv').write_text(''.join('\t'.join(row)+'\n' for row in queries))
    write(WORK/'synthetic-answers.json',answers)
    return answers,dict(seed=SEED,rows=len(data),files=len(files),sorted_vectors=len(keychecks),occurrences=len(order),
        groups=sum(spans[i] for i in order),queries=len(queries),pages=[min(page_counts),max(page_counts)])

def run():
    answers,stats=prepare()
    print(stats,flush=True)
    if '--prepare' in sys.argv:return
    raw=subprocess.check_output([ROOT/'benchmarks/vm/guests.sh','apple','bash','/scripts/movielens/synthetic.sh'],cwd=ROOT)
    (WORK/'synthetic.out').write_bytes(raw)
    matrix,*sections=raw.decode().split('reader ')
    seen=set()
    for r in csv.DictReader(io.StringIO(matrix)):
        case=r['id'];label=case,r['engine'],r['pass']
        assert label not in seen and answers[case]==r['answer'],(label,answers[case],r['answer'])
        seen.add(label)
    assert len(seen)==4*3*len(answers)
    assert len(sections)==3
    for section in sections:
        name,*values=section.splitlines()
        assert len(values)==len(answers)
        for (case,expected),got in zip(answers.items(),values):
            assert expected==got,(name,case,expected,got)
    stats.update(four_arm=len(seen),sql_bound=len(sections)*len(answers),sha256=hashlib.sha256(raw).hexdigest())
    write(RESULTS/'synthetic.json',stats)
    print(stats)
if __name__=='__main__':run()
