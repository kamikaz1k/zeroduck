"""Election and retry on one immutable snapshot, within the study's trusted writers.

An ETag protects exactly the object on which it was obtained. A check on a
separate lock followed by a blind root PUT would admit a superseded writer.
Instead seal the *winning immutable candidate digest* on that same lock by
conditional replacement. Anyone can finish installing exactly those bytes.
"""
from dataclasses import dataclass
import json,secrets
from ice_parts import key_for,open_directory,root_id,validate_root
from ice_limits import DEFAULT,CapacityError
from ice_store import Conflict,digest,dump
from ice_pages import HEX


@dataclass(frozen=True)
class Ticket:
    key:str
    tag:str
    target:str
    work:str
    term:int
    owner:str
    candidate:str|None


def key(w,s,n):
    return w.prefix+f'fence/{n}/{int(s.snapshot_id)}.json'


def body(t):
    return dump([1,t.target,t.work,t.term,t.owner,t.candidate])


def read(w,t,s,n):
    path=key(w,s,n)
    obj,raw=w.read(path,'fence')
    if len(raw)>2048 or obj.sha!=digest(raw):raise ValueError('invalid fence object')
    version,target,work,term,owner,root=json.loads(raw)
    tok=Ticket(path,obj.tag,target,work,term,owner,root)
    if (version!=1 or body(tok)!=raw or not obj.tag or target!=digest(dump(root_id(t,s,n)))
            or not HEX.fullmatch(work) or not HEX.fullmatch(owner)
            or type(term)!=int or not 1<=term<=2**63-1
            or root is not None and not HEX.fullmatch(root)):
        raise ValueError('invalid publication record')
    return tok


def transition(w,t,s,n,desired,prior=None):
    if desired.key!=key(w,s,n) or (prior and (prior.key!=desired.key or not prior.tag)):
        raise ValueError('wrong publication key')
    raw=body(desired)
    try:
        obj=w.put(desired.key,raw,'fence',previous=prior.tag if prior else None)
    except Conflict:
        other=read(w,t,s,n)
        if body(other)!=raw:raise
        return other
    if obj.sha!=digest(raw) or not obj.tag:raise ValueError('unconfirmed election')
    return Ticket(desired.key,obj.tag,desired.target,desired.work,desired.term,desired.owner,desired.candidate)


def claim(w,t,s,n,work,*,replace=None):
    if not HEX.fullmatch(work):raise ValueError('invalid assignment')
    target=digest(dump(root_id(t,s,n)))
    term=1
    if replace:
        if replace.target!=target or replace.candidate is not None:raise ValueError('not an open term')
        if read(w,t,s,n)!=replace:raise Conflict('superseded takeover')
        term=replace.term+1
        if term>=2**63:raise CapacityError('publisher epoch limit')
    want=Ticket(key(w,s,n),'',target,work,term,secrets.token_hex(32),None)
    return transition(w,t,s,n,want,replace)


def seal(w,t,s,n,ticket,work,doc,budget=DEFAULT):
    if (ticket.candidate is not None or ticket.work!=work or
            ticket.target!=digest(dump(root_id(t,s,n)))):
        raise ValueError('wrong election or assignment')
    validate_root(doc,t,s,n,budget)
    raw=dump(doc)
    if not doc.get('packed') or len(raw)>budget.manifest:raise ValueError('bad candidate')
    h=digest(raw)
    w.put(w.prefix+'index/'+h+'.idx',raw,'candidate',identical=True)
    wanted=Ticket(ticket.key,'',ticket.target,work,ticket.term,ticket.owner,h)
    return transition(w,t,s,n,wanted,ticket)


def install(w,t,s,n,budget=DEFAULT):
    # Never trust a client-supplied winner. A crash after sealing requires
    # no new worker or election. A lost PUT acknowledgement is also harmless.
    winner=read(w,t,s,n)
    h=winner.candidate
    if not h:raise ValueError('unsealed election')
    obj,raw=w.read(w.prefix+'index/'+h+'.idx','candidate')
    if len(raw)>budget.manifest or obj.sha!=h or digest(raw)!=h:raise ValueError('bad winner bytes')
    doc=json.loads(raw)
    validate_root(doc,t,s,n,budget)
    if not doc.get('packed'):raise ValueError('different root layout')
    if 'lists' in doc:
        from ice_lists import read_meta
        read_meta(w,doc,doc['lists'],budget,verify_all=True)
    w.put(key_for(w,s,n,True),raw,'part_root',identical=True)
    confirmed=open_directory(w,t,s,n,budget,packed=True)
    if confirmed!=doc:raise ValueError('different installed root')
    return confirmed
