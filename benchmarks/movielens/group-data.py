"""Create independent group masks from Parquet and register the physical order."""
import csv
import hashlib
import struct
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from check import check
from prepare import TARGET, GROUP, N
from live import RESULTS, WORK, write, read

def audit(layout):
    pieces=[]
    chunks=[]
    sizes=[]
    files=sorted((TARGET/layout).glob('*.parquet'))
    for p in files:
        f=pq.ParquetFile(p)
        assert f.num_row_groups*len(files)==256
        for j in range(f.num_row_groups):
            part=f.read_row_group(j,columns=['movie_id'])['movie_id'].to_numpy()
            pieces.append(np.unique(part))
            sizes.append(len(part))
            chunks.append([f.metadata.row_group(j).column(c).total_compressed_size for c in range(4)])
    assert sum(sizes)==N and sizes[:-1]==[GROUP]*255 and 0<sizes[-1]<=GROUP
    keys=np.unique(np.concatenate(pieces))
    assert len(keys)==84432
    masks=np.zeros((len(keys),8),dtype='<u4')
    for i,v in enumerate(pieces):masks[np.searchsorted(keys,v),i//32]|=1<<(i%32)
    # Calculate the expected number of files and groups passed to each engine.
    counts={}
    for split in ('dev','hold'):
        data={}
        with (TARGET/f'{split}.tsv').open() as f:
            for q,_,frame,_ in csv.reader(f,delimiter='\t'):
                bits=np.zeros(8,dtype='<u4')
                if frame!='-':
                    for key in map(int,frame.split(',')):
                        j=np.searchsorted(keys,key)
                        if j<len(keys) and int(keys[j])==key:bits|=masks[j]
                selected=np.unpackbits(bits.view('u1'),bitorder='little').astype(bool)
                if not np.any(selected):selected[:]=True
                occupied=selected.reshape(len(files),-1).any(axis=1)
                data[q]=dict(files=int(occupied.sum()),groups=int(selected.sum()))
        counts[split]=data
    write(WORK/(layout+'-coverage.json'),counts)
    return keys,masks,chunks
if __name__=='__main__':
    audit_data={}
    for layout in ['u32','u128','u1','m32']:
        keys,masks,chunks=audit(layout)
        if layout=='u32':primary=keys,masks
        if layout.startswith('u'):assert all(np.array_equal(v,w) for v,w in zip(primary,(keys,masks)))
        else:continue
        path=TARGET/'audit'/'g256'
        if layout=='u32':audit_data['g256']=check(path,256,keys,masks,316)
        (path/'rows').write_text(str(GROUP)+'\n')
        nf=int(layout[1:])
        content=struct.pack('<4sIII',b'ZDG1',256,36,len(keys))+np.column_stack(
            (keys.astype('<i4').view('<u4'),masks)).astype('<u4').tobytes()+struct.pack('<H',256//nf)*nf
        digest=hashlib.sha256(content).hexdigest()
        (path/(layout+'.sha256')).write_text(digest+'  '+layout+'.zdi.zdg\n')
        audit_data[layout]=dict(catalog=digest,bytes=len(content))
    print(audit_data)
    write(WORK/'group-oracle.json',audit_data)
