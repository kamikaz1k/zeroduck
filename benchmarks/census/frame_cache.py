"""Regenerate the disposable uncompressed benchmark input from retained Parquet.

The indexed read experiments do not require this file. Restore it to repeat
the older raw-input ingestion runs or the optional bulk-file verification.
"""
import argparse,hashlib,os,shutil,struct,tempfile
from common import SHARED,manifest

def stream(dest=None):
    import pyarrow.parquet as pq
    layout=manifest()
    h=hashlib.sha256()
    total=0
    for f in layout['files']:
        with pq.ParquetFile(SHARED/'data'/f['name']) as source:
            if source.num_row_groups!=f['groups']:raise ValueError('Parquet grouping changed')
            for i in range(f['groups']):
                batch=source.read_row_group(i,columns=['feature_id'],use_threads=False).column(0)
                if batch.null_count:raise ValueError('unexpected null')
                values=batch.to_numpy().astype('<i4',copy=False)
                for b in (struct.pack('<II',len(values),0),values.tobytes()):
                    h.update(b)
                    total+=len(b)
                    if dest is not None:dest.write(b)
    if h.hexdigest()!=layout['input']['frames']:raise ValueError('different source data')
    print('Reconstructed and verified',total,'bytes',h.hexdigest())
    return total

def restore():
    target=SHARED/'frames'
    if target.exists():raise FileExistsError(target)
    m=manifest()
    required=sum(4*f['rows']+8*f['groups'] for f in m['files'])
    if shutil.disk_usage(SHARED).free<required+(1<<30):raise ValueError('insufficient free space')
    with tempfile.NamedTemporaryFile(dir=SHARED) as out:
        if stream(out)!=required:raise ValueError('different frame length')
        out.flush()
        os.fsync(out.fileno())
        os.link(out.name,target)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--restore',action='store_true')
    if p.parse_args().restore:restore()
    else:stream()
