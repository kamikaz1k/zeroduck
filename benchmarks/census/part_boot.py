"""Initial index build when catalog entries arrive in arbitrary order."""
from pathlib import Path
from tempfile import TemporaryDirectory
import resource
from common import write,step,now
from ice_guest import guest
from ice_parts import Writer,File
from ice_spool import inventory
from ice_store import clock,connect
from ice_study import init
from ice_audit import counts
from part_build import HOME,table_at
from part_replay import Replay
from part_scale import PROFILES,OFFSETS,FILE_BYTES,filename,synthetic

def unordered():
    total,n=PROFILES['large']
    s=synthetic(total,n)
    def inputs():
        # Visit all 512 partitions before taking the second file from any.
        for pos in range(total):
            if pos%250000==0:step(f'Grouping unordered metadata · {pos:,} of {total:,} files')
            j,i=divmod(pos,n)
            yield File(filename(i,j,n),FILE_BYTES,16_000_000,OFFSETS)
    start=clock()
    with TemporaryDirectory(dir=HOME) as tmp:
        with inventory(inputs(),s,n,parent=tmp) as (parts,info):
            grouped=clock()
            seen=0
            for i,files in parts:
                if i%64==0:step(f'Checking temporary metadata · {i} of {n} partitions')
                assert len(files)==total//n+int(i<total%n)
                for j,(p,f) in enumerate(files.items()):
                    assert p==filename(i,j,n)
                    assert (f.file_path,f.file_size_in_bytes,f.record_count,f.split_offsets)==(
                        p,FILE_BYTES,16_000_000,OFFSETS)
                seen+=len(files)
            assert seen==total
        assert not list(Path(tmp).iterdir())
    return dict(info=info,group=grouped-start,confirmed=clock()-grouped,
                rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

def run():
    dest=HOME/'bootstrap32.json'
    if dest.exists():raise FileExistsError(dest)
    sample=unordered()
    print('Synthetic unordered source',sample,flush=True)
    step('Bootstrapping the real snapshot from Iceberg manifests · checking each output with HEAD')
    with connect(init()) as (w,_),guest('build') as engine,guest('post') as fold:
        replay=Replay(w)
        writer=Writer(replay,engine,fold,packed=True)
        start=clock()
        t,s=table_at(w,1)
        result=writer.bootstrap(t,s,parent=HOME)
        elapsed=clock()-start
        assert result['rebuilt']==3416 and result['added']==107
        row=dict(synthetic=sample,real=result,ns=elapsed,outputs=replay.objects,output_bytes=replay.bytes,
                 io=counts(w.stats()),stats=w.stats(),at=now())
        write(dest,row)
        print('Real snapshot',elapsed/1e9,'seconds',result['staging'],row['io'],flush=True)
    step('Verified out-of-order metadata and rebuilt the first immutable packed root')

if __name__=='__main__':run()
