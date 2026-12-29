"""Re-run the over-budget search, unchanged selectivity and budgets."""
from guard_scale import HOME,synthetic,guest,page_session,write,read,step,now

def run():
    dest=HOME/'routes.json'
    if dest.exists():raise FileExistsError(dest)
    partial=HOME/'routes.partial.json'
    rows=read(partial,[])
    with guest('post') as build,page_session() as proc:
        for i,(n,g,mixed) in enumerate([(8208,16,True),(8192,16,False),(32768,16,True)]):
            if len(rows)>i:continue
            step('Second-level routing · check the one-group answer with the original request limits')
            r=synthetic(n,g,mixed,build,proc,routing=True)
            assert (r['routes']>0)==mixed
            assert all(not x['rejected'] for x in r['checks'])
            rows.append(r)
            write(partial,rows)
    write(dest,dict(rows=rows,at=now()))
    step('Verified routing for overlapping keys without adding pages to disjoint ranges')

if __name__=='__main__':run()
