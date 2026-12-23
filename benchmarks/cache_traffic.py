"""Logical intermediate writes from row counts. Does not estimate DRAM traffic."""
from pathlib import Path
from itertools import accumulate
import duckdb
root = Path(__file__).resolve().parents[1]/'.build/real'
db = duckdb.connect(config={'threads': 1})
print('dataset,rows,groups,empty_groups,selected,valid_key,valid_measure_scanned,mask_bytes,old_tag_bytes,new_tag_bytes,expanded_bytes_if_dictionary')
for name,glob,key,val,pred in [
    ('taxi','yellow/*','PULocationID','passenger_count','<100'),
    ('sparse','yellow/*','PULocationID','passenger_count','=132'),
    ('fhv','fhv/*','PUlocationID','DOlocationID','<100'),
    ('dense','fhv/*','PUlocationID','DOlocationID','>=10'),
    ('hits','hits/*','RegionID','ResolutionWidth','<100')]:
    # file_row_number aligns row identities to actual footer group boundaries.
    # The reader omits measure pages for groups with no matches.
    totals=[0]*6
    files=sorted(root.glob(glob+'.parquet'))
    assert files
    for path in files:
        sizes=db.execute("""SELECT num_values FROM parquet_metadata(?)
            WHERE path_in_schema=? ORDER BY row_group_id""",[str(path),key]).fetchall()
        assert sizes
        # Per-file boundaries avoid sorting all 100M records in the harness.
        ends=list(accumulate(n for n, in sizes))
        group='CASE '+ ' '.join(f'WHEN file_row_number<{end} THEN {i}'
                                 for i,end in enumerate(ends))+' END'
        q=f"""WITH stats AS (
            SELECT {group} AS rg, count(*) n, count({key}) nk, count({val}) nv,
              count(*) FILTER (WHERE {key}{pred}) matched
            FROM read_parquet(?,file_row_number=true) GROUP BY ALL)
          SELECT sum(n),count(*),countif(matched=0),sum(matched),sum(nk),
            sum(if(matched>0,nv,0)) FROM stats"""
        values=db.execute(q,[str(path)]).fetchone()
        assert values[:2]==(ends[-1],len(sizes))
        totals=[a+b for a,b in zip(totals,values)]
    n,g,empty,matched,nk,nv=totals
    print(name,n,g,empty,matched,nk,nv,n,8*n,4*n,8*(nk+nv),sep=',',flush=True)
