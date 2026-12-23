"""Check the executable and all four replies from examples/session.sh."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

import duckdb

root = Path(__file__).resolve().parents[1]
original = root/'benchmarks/results/goal/idle48-fixtures.log'
(root/'.build').mkdir(exist_ok=True)
with TemporaryDirectory(dir=root/'.build') as tmp:
    binary = Path(tmp)/'reader'
    run(['.tools/zero','pack','--file','experiments/channel-idle.hex','--out',binary,'--executable'],
        cwd=root, check=True, capture_output=True)
    digest = sha256(binary.read_bytes()).hexdigest()
    assert digest == original.read_text().split()[0]
    print('Reader',digest)
    data = check_output(['bash',root/'examples/session.sh'],cwd=tmp,timeout=90)
    groups, current = [], []
    assert data.endswith(b'.\n')
    for line in data.decode('ascii').splitlines():
        if line == '.':
            groups.append(current)
            current = []
        else:
            current.append(line)
    assert len(groups)==4 and not current
    with duckdb.connect(config={'threads':1}) as db:
        db.read_parquet(str(root/'examples/orders.parquet')).create_view('orders')
        def scalar(predicate):
            n,total,c,lo,hi = db.execute(
                f'SELECT count(*),sum(amount),count(amount),min(amount),max(amount) FROM orders WHERE {predicate}'
            ).fetchone()
            return [f'{n},{total},{c},{lo},{hi},{total}/{c}']
        assert groups[0] == groups[3] == scalar('customer_id >= 1000')
        assert groups[1] == scalar("starts_with(region,'C')")
        expected = db.execute("SELECT '0x'||hex(region), count(DISTINCT customer_id) "
                              "FROM orders WHERE starts_with(region,'') GROUP BY region").fetchall()
        assert sorted(groups[2]) == sorted(f'{key},{n}' for key,n in expected)
        print(f'Four complete responses matched DuckDB {duckdb.__version__}, including tied counts')
        print(data.decode('ascii'),end='')
