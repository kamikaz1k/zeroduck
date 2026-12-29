"""Create reproducible, non-redistributed MovieLens 32M fixtures. Host only."""
from hashlib import md5, sha256
from time import perf_counter
from zipfile import ZipFile
import numpy as np
import pyarrow as pa
import pyarrow.csv as pcsv
import pyarrow.parquet as pq
import pyarrow.compute as pc
from live import ROOT,WORK,RESULTS,write

TARGET = ROOT/".build/vm-input/ml32"
N, GROUP = 32_000_204, 125_001
COLS = ["user_id","movie_id","rating_x2","rated_at"]
def digest(p):
    with open(p,"rb") as f:
        return sha256(f.read()).hexdigest()
def produce():
    p=WORK/"ml-32m.zip"
    assert md5(p.read_bytes()).hexdigest()=="d472be332d4daa821edc399621853b57"
    csv=WORK/"ratings.csv"
    with ZipFile(p) as z:
        with z.open("ml-32m/ratings.csv") as src, csv.open("wb") as dst:
            h=md5()
            while b:=src.read(2**20):
                h.update(b)
                dst.write(b)
    assert h.hexdigest()=="cf12b74f9ad4b94a011f079e26d4270a"
    read=pcsv.open_csv(csv, read_options=pcsv.ReadOptions(block_size=1<<23),
        convert_options=pcsv.ConvertOptions(column_types={"userId":pa.int32(),"movieId":pa.int32(),
        "rating":pa.decimal128(2,1),"timestamp":pa.int64()}))
    data={c:np.lib.format.open_memmap(WORK/(c+".npy"),mode="w+",shape=(N,),
            dtype="int64" if c=="rated_at" else "int32") for c in COLS}
    i=0
    for b in read:
        assert b.schema.names==["userId","movieId","rating","timestamp"]
        for c,col in zip(COLS,b.columns):
            assert not col.null_count
            if c=="rating_x2":
                col=pc.cast(pc.multiply(col,pa.scalar(2)),pa.int32(),safe=True)
            data[c][i:i+len(b)]=col.to_numpy()
        i+=len(b)
    assert i==N
    for v in data.values():v.flush()
    u,m,x,t=data.values()
    assert x.min()==1 and x.max()==10 and u.min()>0 and m.min()>0
    assert ((u[1:]>u[:-1])|((u[1:]==u[:-1]) & (m[1:]>m[:-1]))).all()
    users=int(np.count_nonzero(np.bincount(u)))
    movies=int(np.count_nonzero(np.bincount(m)))
    source=dict(csv_sha256=digest(csv),rows=N,users=users,movies=movies,
        occupancy=N/users/movies,group_target=GROUP,writer=pa.__version__,
        stats={c:dict(min=int(a.min()),max=int(a.max()),sum=int(a.sum())) for c,a in data.items()})
    print(source,flush=True)
    RESULTS.mkdir(exist_ok=True,parents=True)
    write(RESULTS/"source.json",source)
    TARGET.mkdir(exist_ok=True,parents=True)
    layouts={}
    for name,parts in (("u32",32),("u1",1),("u128",128),("m32",32)):
        if name=="m32":
            start=perf_counter()
            perm=np.argsort(m,kind="stable")
            data={c:a[perm] for c,a in data.items()}
            source["sort_s"]=round(perf_counter()-start,4)
            del perm
        out=TARGET/name
        out.mkdir(exist_ok=True)
        files=[]
        start=perf_counter()
        block=GROUP*(256//parts)
        for j in range(parts):
            path=out/f"{j:03}.parquet"
            chunk=pa.table({c:a[j*block:(j+1)*block] for c,a in data.items()})
            pq.write_table(chunk,path,compression="snappy",use_dictionary=True,
                write_statistics=True,data_page_version="1.0",row_group_size=GROUP)
            f=pq.ParquetFile(path)
            assert f.num_row_groups==256//parts
            for k in range(f.num_row_groups):
                piece=f.read_row_group(k)
                assert piece.equals(chunk.slice(k*GROUP,GROUP))
            mb=sum(f.metadata.row_group(k).column(1).total_compressed_size for k in range(f.num_row_groups))
            files.append(dict(path=name+"/"+path.name,sha256=digest(path),rows=len(chunk),
                bytes=path.stat().st_size,movie_bytes=mb,groups=f.num_row_groups))
        assert sum(z["rows"] for z in files)==N
        layouts[name]=dict(files=files,bytes=sum(z["bytes"] for z in files),
             movie_bytes=sum(z["movie_bytes"] for z in files),write_and_check_s=round(perf_counter()-start,4),
             encoding=f.metadata.row_group(0).column(1).encodings)
        print(name,layouts[name]["bytes"],layouts[name]["write_and_check_s"],flush=True)
        write(RESULTS/"layouts.json",layouts)
    write(RESULTS/"source.json",source)
    (TARGET/"inputs.sha256").write_text("".join(f"{f['sha256']}  {f['path']}\n" for v in layouts.values() for f in v["files"]))
if __name__=="__main__":produce()
