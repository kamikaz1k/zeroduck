"""Local verification from physical Parquet rows to a fresh packed directory.

Use the unmodified Census files and the isolated ZeroLang guest. No saved
builder output, remote reads, table registrations or production publication.
"""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np
import pyarrow.parquet as pq

from common import SHARED, manifest, write
from fetch import digest
from guard_scale import Store,T
from ice_guest import guest
from ice_index import first_page
from ice_parts import File,open_directory,reconcile
from ice_store import Object
from part_verify import Materialized,verify
from test_parts import snap


class Corpus(Store):
    def __init__(self):
        super().__init__()
        self.paths={}
        self.dictionary_bytes=0
        self.dictionaries=0

    def head(self,path):
        file=self.paths[path]
        return Object(path,file.stat().st_size,path[:-8],path[:-8])

    def span(self,obj,a,b,kind):
        if obj.key not in self.paths:return super().span(obj,a,b,kind)
        assert 0<=a<b<=obj.size and obj==self.head(obj.key)
        with self.paths[obj.key].open("rb") as f:
            f.seek(a)
            data=f.read(b-a)
        assert len(data)==b-a
        if kind=='dictionary':
            with self.lock:
                self.dictionary_bytes+=len(data)
                self.dictionaries+=1
        return data


def inventory(w):
    layout=manifest()
    files={}
    truth=np.zeros((len(layout['groups']),layout['input']['features']),dtype=bool)
    rows=groups=0
    for f in layout['files']:
        path=SHARED/'data'/f['name']
        sha=digest(path)
        assert sha==f['sha'] and path.stat().st_size==f['bytes']
        key=sha+'.parquet'
        w.paths[key]=path
        f['path']=sha
        assert f['first']==groups
        with pq.ParquetFile(path,page_checksum_verification=True) as src:
            assert src.num_row_groups==f['groups'] and src.metadata.num_rows==f['rows']
            offsets=[]
            for j in range(src.num_row_groups):
                offsets.append(first_page(src.metadata.row_group(j).column(0)))
                # Full data pages, including every repeated feature occurrence.
                col=src.read_row_group(j,columns=['feature_id'],use_threads=False).column(0)
                assert not col.null_count and len(col)==layout['groups'][groups]['rows']
                ids=col.to_numpy()
                assert ids.min()>=0 and ids.max()<truth.shape[1]
                truth[groups,ids]=True
                rows+=len(ids)
                groups+=1
        files[key]=File(key,f['bytes'],f['rows'],tuple(offsets))
        if len(files)%20==0:print('Decoded',len(files),'files and',rows,'rows',flush=True)
    assert groups==len(truth) and rows==layout['input']['entries']
    return layout,files,truth,rows


def audit():
    w=Corpus()
    start=perf_counter()
    layout,files,truth,rows=inventory(w)
    print('Full Parquet reference complete. Building with ZeroLang.',flush=True)
    s=snap(1,files)
    with guest('build') as engine,guest('post') as folder:
        before=perf_counter()
        doc,stats=reconcile(w,T,s,32,files,{},None,folder,engine=engine,packed_layout=True)
        built=perf_counter()
    assert stats['rebuilt']==w.dictionaries==len(truth)
    assert open_directory(w,T,s,32,packed=True)==doc
    result=verify(Materialized(w),T,s,doc,files,layout,truth,32)
    result.pop('histogram')
    result.update(rows=rows,positive_pairs=int(truth.sum()),dictionary_bytes=w.dictionary_bytes,
                  layout='packed',source='full local Parquet data pages',network='offline')
    print('Local seconds, reference and guest startup',round(before-start,3),
          'build',round(built-before,3),'verify and guest teardown',round(perf_counter()-built,3))
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',type=Path)
    args=p.parse_args()
    result=audit()
    print(result)
    if args.save:write(args.save,result)
