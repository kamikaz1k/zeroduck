"""Measure local Parquet file close through delivery of compressed pages.

Time the read and source identity check. The two eligible transports use
the same body bytes. They differ in how ZeroLang receives each group.
"""
from hashlib import sha256
from struct import pack
from time import perf_counter_ns as clock
from common import SHARED
import dictionary
from remote_data import Part

def frames(chunks):
    data=bytearray()
    for chunk in chunks:
        n,body=dictionary.page(chunk)
        if not (1<=len(body)<=1048576):
            raise ValueError('dictionary frame length outside the transport limit')
        data.extend(pack('<II',n,len(body)))
        data.extend(body)
    return data

def projection(src,parts,stream):
    end=len(src)
    assert src[:4]==src[-4:]==b'PAR1'
    n=int.from_bytes(src[-8:-4],'little')+8
    assert 8<n<=end-4
    ranges=dictionary.spans(src[-n:],parts,end)
    if not ranges:
        # Use the unchanged original file for mixed or unknown encodings.
        # A failed integrity or page check stops the run instead.
        return src,0,0
    chunks=[src[lo:hi] for lo,hi in ranges]
    data=frames(chunks) if stream else dictionary.as_column(chunks)
    return data,len(chunks),sum(map(len,chunks))

def stage(layout,i,target,origin,stream):
    f=layout['files'][i]
    groups=layout['groups'][f['first']:f['first']+f['groups']]
    parts=[Part(i,g['lo'],g['lo']+g['feature_bytes'],b'') for g in groups]
    start=clock()-origin
    src=(SHARED/'data'/f['name']).read_bytes()
    if len(src)!=f['bytes'] or sha256(src).hexdigest()!=f['sha']:
        raise ValueError('changed local input')
    verified=clock()-origin
    out,eligible,size=projection(src,parts,stream)
    with target.open('xb') as t:
        assert t.write(out)==len(out)
    return dict(start=start,hashed=verified,end=clock()-origin,source=len(src),passed=len(out),
                dict_pages=eligible,dict_bytes=size,stream=stream and bool(eligible))

def check(f,t,stream):
    assert 0<t['start']<t['hashed']<t['end'] and t['source']==f['bytes']
    assert t['stream']==(stream and bool(t['dict_pages']))
    if t['dict_pages']:
        assert t['dict_pages']==f['groups']
        assert 0<t['dict_bytes']<f['bytes'] and 0<t['passed']<f['bytes']
    else:
        assert t['dict_bytes']==0 and t['passed']==t['source']

def stats(rows):
    return dict(local_bytes=sum(t['source'] for t in rows),dict_pages=sum(t['dict_pages'] for t in rows),
                dict_bytes=sum(t['dict_bytes'] for t in rows),handed=sum(t['passed'] for t in rows),
                hash_read_s=round(sum(t['hashed']-t['start'] for t in rows)/1e9,4),
                handoff_s=round(sum(t['end']-t['hashed'] for t in rows)/1e9,4))
