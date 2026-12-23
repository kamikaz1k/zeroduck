"""Count bytes spent on each short Snappy backreference in the sampled pages."""
from collections import Counter
import csv
import sys
from snappy_inventory import bodies, commands


def sample(root, column, budget):
    totals = Counter()
    for payload in bodies(root,column,budget):
        remaining = sum(n for t,n,d in commands(payload))
        for t,n,d in commands(payload):
            totals['raw'] += n
            if 0 < d < 16:
                totals['short'] += n
                if remaining >= 64:
                    totals[d] += n
                    if d < n:
                        totals['overlap'] += n
            remaining -= n
        assert remaining == 0
    return totals


if __name__ == '__main__':
    writer = csv.writer(sys.stdout,lineterminator='\n')
    keys = ['raw','short','overlap',*range(1,16)]
    writer.writerow(['root','column',*keys])
    for root,cols in [('hits','SearchPhrase MobilePhoneModel UserID RegionID SearchEngineID Title URL'),
                      ('sf10/balanced','quantity cents'),('hits_narrow','RegionID width_px'),
                      ('yellow_narrow','PULocationID cents')]:
        for name in cols.split():
            c=sample(root,name,2**20)
            assert c['overlap']<=sum(c[d] for d in range(1,16))<=c['short']<=c['raw']
            writer.writerow([root,name,*(c[k] for k in keys)])
