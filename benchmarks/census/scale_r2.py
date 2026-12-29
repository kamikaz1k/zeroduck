"""Apply two identical-sized changes to an existing synthetic directory.

The only possible writes are immutable index blobs. No Iceberg metadata is
published. Private R2 measurements include request retries and readback.
"""
import argparse
from pathlib import Path
from secrets import token_hex
from struct import unpack_from

from common import now,progress_message,read,write
from ice_guest import guest,page_session
from ice_inflight import ReadWire
from ice_parts import open_directory,reconcile
from ice_store import connect,clock,digest,dump
from ice_study import init
from live_roles import stats,total
from part_scale import HOME,T,Blobs,batches,inventory,synthetic
from scale_change import SIZES,changes,measure


def rotated(paths,n,reverse):
    """Use the original four dictionary frames in the opposite order."""
    for p in paths:
        original=reverse[p]
        _,start,rows,block=next(batches([original],n))
        pieces=[]
        offset=0
        for _ in rows:
            length=4+unpack_from('<I',block,offset)[0]
            pieces.append(block[offset:offset+length])
            offset+=length
        if offset!=len(block) or len(pieces)!=4:raise ValueError('bad original vector')
        yield p,start,rows[::-1],b''.join(reversed(pieces))


def take(w):
    charges=stats(w)
    w.data.clear()
    if not set(charges)<={'part_root','directory','repack','list_root','list_region','lists','page','postings'}:
        raise ValueError('unexpected access beyond the synthetic index')
    return dict(total(charges),detail=charges)


class Reader(Blobs):
    def __init__(self,w,s,n,h):
        super().__init__(ReadWire(w.ep,w.run,w.base.split('/')[2]),s,n,h)
    def bill(self):return take(self.w)


def split(w,s,n,h,fold):
    """Rewrite only the list metadata. Leave the original pin untouched."""
    from ice_lists import build,read_meta
    from ice_parts import validate_root
    start=clock()
    prior=open_directory(Blobs(w,s,n,h),T,s,n,packed=True)
    target=Blobs(w,s,n)
    base={k:v for k,v in prior.items() if k!='lists'}
    ref,report=build(target,T,s,n,base,fold,previous=prior,regional=True)
    if (report['rebuilt'],report['reused'],report['sealed'])!=(0,n//4,n//4):
        raise ValueError('split read more than the existing metadata')
    doc=dict(base,lists=list(ref))
    validate_root(doc,T,s,n)
    read_meta(target,doc,ref)
    target.put(target.name,dump(doc),'part_root',identical=True)
    if not target.root or target.root==h:raise ValueError('missing split directory')
    traffic=take(w)
    if set(traffic['detail'])!={'part_root','list_root','list_region'}:
        raise ValueError('converted more than list metadata')
    return target.root,dict(io=traffic,lists=report,ns=clock()-start)


def study(save,receipt=None,progress=False,*,regional=False):
    remote=receipt is not None
    count,n=SIZES['large' if remote else 'smoke']
    s=synthetic(count,n)
    def say(msg):
        print(now(),msg,flush=True)
        if progress:progress_message(msg)
    with connect(init() if remote else token_hex(8),local=not remote) as (w,_), \
            guest('post') as fold,page_session() as proc:
        doc=dict(at=now(),files=count,partitions=n,storage=w.ep.mode,updates=[],
                 scope='Synthetic file groups. Immutable index object writes only. No Parquet data or catalog update.')
        if remote:
            data=read(receipt,{})
            original=read(HOME/'scale-large.private.json',{})
            if (data.get('source')!='large' or data['root']!=original['root']
                    or (original['n'],original['total'])!=(n,count)):
                raise ValueError('expected the retained large study')
            table=open_directory(Blobs(w,s,n,data['root']),T,s,n,packed=True)
            # The original embedded study already wrote this exact object.
            h=digest(dump(dict(table,lists=list(data['ref']))))
        else:
            local=Blobs(w,s,n)
            reconcile(local,T,s,n,{}, {},None,fold,initial=inventory(count,n),
                      source=lambda paths:batches(paths,n),packed_layout=True,with_lists=True)
            h=local.root
        doc['setup']=take(w)
        if regional:
            say('Converting the existing file list directory into separate regions')
            h,doc['conversion']=split(w,s,n,h,fold)
            doc['layout']='regional'
            write(save,doc)
        def check(pin,root,key,moved,*,pending=None):
            start=clock()
            r=measure(Reader(w,pin,n,root),proc,pin,n,key,moved,pending=pending)
            if 'refused' in r and key!=-1:raise ValueError('unexpected refused lookup')
            return dict(r,ns=clock()-start)

        for i,spread in enumerate([False,True]):
            moved,plus,minus=changes(n,8,spread)
            reverse={new:old for old,new in moved.items()}
            target=synthetic(count,n)
            target.snapshot_id=count+2+i
            target.sequence_number=i+3
            target.manifest_list+='-delta-'+str(i)
            say('Replacing eight file descriptions in '+('eight regions' if spread else 'one region'))
            lag=check(s,h,-4,{},pending=(target,plus,minus))
            if lag['groups']!=32:raise ValueError('lag hid an unverified file')
            start=clock()
            parent=open_directory(Blobs(w,s,n,h),T,s,n,packed=True)
            prev=clock()
            child=Blobs(w,target,n)
            after,result=reconcile(child,T,target,n,plus,minus,parent,fold,packed_layout=True,
                                  source=lambda paths:rotated(paths,n,reverse))
            end=clock()
            if (not child.root or child.root==h or child.root!=digest(dump(after))
                    or result['lists']['rebuilt']!=(8 if spread else 1)):
                raise ValueError('invalid incremental root')
            traffic=take(w)
            say(f"New root ready in {(end-start)/1e9:.2f} s · {traffic['rx']/1e6:.2f} MB read · {traffic['tx']/1e6:.2f} MB sent")
            probes=[check(target,child.root,key,moved) for key in (1,-4,-3,-2,-1)]
            old=check(s,h,1,{})
            if old['proof']==probes[0]['proof']:raise ValueError('stale slot used')
            doc['updates'].append(dict(wide=spread,ns=end-start,open_ns=prev-start,io=traffic,
                                       build=result,lag=lag,old=old,probes=probes))
            write(save,doc)
        doc['finished']=now()
        write(save,doc)
        return doc


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--r2',action='store_true')
    p.add_argument('--regional',action='store_true',help='split the original immutable directory before testing')
    p.add_argument('--progress',action='store_true')
    p.add_argument('--receipt',type=Path)
    p.add_argument('--save',type=Path,required=True)
    a=p.parse_args()
    if a.r2!=bool(a.receipt):p.error('use --receipt and --r2 together')
    if a.save.exists():raise FileExistsError(a.save)
    study(a.save,a.receipt,a.progress,regional=a.regional)
