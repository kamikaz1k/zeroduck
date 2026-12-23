"""Cross-check direct CLI comparisons with the two original sealed runs and raw CSVs."""
import csv
import sys
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from statistics import geometric_mean, median

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'benchmarks' / 'vm'))
import compare_lists as app


def rejects(*args):
    try:
        app.verify(*args)
    except AssertionError:
        return
    raise AssertionError('Accepted modified evidence')


def replay(tag=None):
    app.check_protocol()
    oracle = app.answers()
    if tag:
        a, b, n = (app.TRACES/f'{tag}-comparison.txt').read_text().splitlines()[0].split()
        n = int(n)
    else:
        a, b, n = 'v47', 'direct-lend', 12
    panels, logs, raw = {}, {}, {}
    for panel, source in zip(app.PANELS, ['main-lend48', 'alternate-lend48'], strict=True):
        keys = app.PANELS[panel]
        prefix = f'{tag}-{panel}' if tag else source
        panels[panel], logs[panel], raw[panel] = [], [], []
        for side in 'ab':
            path = app.TRACES/f'{prefix}-{side}.csv'
            order = keys if side == 'a' else keys[::-1]
            data, log = app.verify(path, a, b, n, side, order, oracle)
            panels[panel].extend(data)
            logs[panel].append(log)
            if side == 'a':
                rejects(path, b, b, n, side, order, oracle)
                rejects(path, a, b, n, side, order[::-1], oracle)
                rejects(path, a, b, n, 'b', order, oracle)
                rejects(path, a, b, n, side, order, {**oracle, keys[0]: 'wrong'})
            rows = [dict() for _ in range(n)]
            with path.open() as f:
                for row in csv.DictReader(f):
                    if row['round'] != '0':
                        k = row['engine'], row['case']
                        current = rows[int(row['round'])-1]
                        assert k not in current
                        current[k] = int(row['us'])
            assert all(len(r) == len(keys)*3 for r in rows)
            raw[panel].extend(rows)
    out = StringIO()
    with redirect_stdout(out):
        app.render(tag or 'test', a, b, panels, logs, n)
    if tag:
        assert (app.TRACES/f'{tag}.md').read_text() == out.getvalue()
    chunks = [s for s in out.getvalue().split('\n## ')[1:] if 'queries · [Forward]' in s.splitlines()[0]]
    for (panel, keys), chunk, source in zip(app.PANELS.items(), chunks, ['main-lend48','alternate-lend48'], strict=True):
        rows = raw[panel]
        cols = [[v.strip() for v in line.split('|')[1:-1]] for line in chunk.splitlines() if line.startswith('| ')]
        def totals(name):
            return [sum(p[name,k] for k in keys) for p in rows]
        def summed(name):
            return sum(median(p[name,k] for p in rows) for k in keys)/1000
        for label, name in [('A','table'), ('B',b)]:
            z = summed(name)
            d = summed('duck')
            speed = median(y/x for x, y in zip(totals(name),totals('duck'), strict=True))
            wins = sum(2*x <= y for x, y in zip(totals(name),totals('duck'), strict=True))
            g = geometric_mean(median(p['duck',k]/p[name,k] for p in rows) for k in keys)
            formatted = ['Both',label,f'{g:.3f}×',f'{d/z:.3f}×',f'{z:.2f}',f'{d:.2f}',
                         f'{z-d/2:+.2f}',f'{speed:.3f}×',f'{wins}/{2*n}']
            assert cols.count(formatted) == 1, formatted
            if not tag:
                legacy = f'| Both | All | {a if label == "A" else b} | {g:.3f}× | {z:.1f} | {d:.1f} | {d/z:.3f}× | {z-d/2:+.1f} | {speed:.3f}× | {wins}/{2*n} |'
                assert legacy in (app.TRACES/f'{source}.md').read_text(), legacy
        pairs = list(zip(totals('table'),totals(b), strict=True))
        ratios = [x/y for x,y in pairs]
        row = next(c for c in cols if c[0] == 'All')
        assert row[1:6] == [f'{median(part):.3f}×' for part in (ratios[:n],ratios[n:],ratios)] + [
            f'{sum(x>y for x,y in pairs)}/{2*n}',f'{median((x-y)/1000 for x,y in pairs):+.2f}']
    print(tag or 'legacy', 'both workloads, both directions, all totals, candidate wins and negative controls verified')


if __name__ == '__main__':
    replay()
    for arg in sys.argv[1:]:
        replay(arg)
