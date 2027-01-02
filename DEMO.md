# ZeroDuck SQL demo

Open a terminal in the extracted `ZeroDuck` directory. For local queries
on Linux ARM64, build the standalone executable once and pass it the files.

```sh
bash examples/setup.sh --native
bin/zeroduck -q 'SELECT count(*) FROM t' examples/orders.parquet
# 5
```

For the interactive demo use the repository adapter. On
macOS or Linux x86-64, start Docker with Linux ARM64 support first.
The prompt starts the same native reader for each statement.

```sh
bash examples/setup.sh
./zeroduck
```

The prompt binds `t` to the five rows in `examples/orders.parquet`.

```text
zeroduck> SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= 1000;
3,100
zeroduck> SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id = 1050;
1,NULL
zeroduck> select count(distinct region) from t;
2
zeroduck> SELECT region, count(*) n FROM t GROUP BY region ORDER BY n DESC;
"CA",3
"US",2
zeroduck> SELECT sum(amount), min(amount), max(amount) FROM t WHERE starts_with(region, 'C');
200,80,120
zeroduck> .quit
```

`COUNT(*)` includes all matching rows. `SUM` skips NULLs and returns
NULL when no amounts are defined. Try multiple filters in one statement.

```sh
./zeroduck -q "select count(*), sum(amount) from t where customer_id >= 1000 and region = 'CA'"
# 2,120
```

Use one analytical `SELECT` per prompt line. Keywords and column names
accept mixed ASCII case. The subset includes integer aggregates over
one measure, byte comparisons, `IN`, `starts_with`, `contains`, ordered
counts and exact distinct counts. General row projection, arbitrary
expressions, outer joins and windows remain unsupported. An invalid
statement prints an error and leaves the prompt open.

To see a count cross several runs, start on disk with room for two
records per run. Repeated regions must still count once. Temporary
files stay private on the local Linux filesystem. Omit `--spill-rows`
to use the in-memory path first.

```sh
./zeroduck --spill-rows 2 --scratch-mib 64 --max-replays 0 -q 'SELECT count(DISTINCT region) FROM t'
# 2
```

The default SQL reader and the previous baseline accept the same SQL.
To compare them, run the same command with `ZERODUCK_SQL_READER=baseline`
in front. For example, `ZERODUCK_SQL_READER=baseline ./zeroduck` starts
the earlier prompt. Both readers build locally from this archive.

## Join orders to customer segments

```sh
./zeroduck --dimension examples/customer_segments.parquet
```

```text
zeroduck> SELECT d.segment_id, count(*), sum(f.amount) FROM t f JOIN d USING(customer_id) GROUP BY 1 ORDER BY 1;
10,2,100
20,2,219
30,1,NULL
zeroduck> SELECT count(*) FROM t f INNER JOIN d ON f.customer_id=d.customer_id WHERE d.customer_id >= 1000;
4
zeroduck> SELECT count(*), sum(a.amount) FROM t a JOIN t b ON a.customer_id=b.customer_id;
4,199
zeroduck> .quit
```

The first query counts the order from customer 1000 in both segments.
The second filters the join key. The last self-joins the orders alone.
Use one signed integer key, one dimension file and one or more fact
files. Only a single fact file can be self-joined. Results are aggregates
with optional grouping by one signed integer dimension attribute.

## Query two Parquet shards from GitHub

The public fixtures in `examples/github-blobs.txt` work with curl without
a GitHub login. The first command downloads two synthetic
50,000-row files, verifies the size and SHA-256 of each and runs the
query locally. With the cache populated, the second command opens a
prompt without downloading data.

```sh
./zeroduck --sql 'SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= 49000;' github:orders-a github:orders-b
# 49756,-1285
ZERODUCK_OFFLINE=1 ./zeroduck github:orders-a github:orders-b
```

The same aliases can supply both sides of a join. This example uses
the five original orders as the dimension and both larger shards as
the fact table. The first run downloads one additional small blob.

```sh
./zeroduck --dimension github:orders -q \
  'SELECT count(*), sum(t.amount) FROM t JOIN d USING (customer_id)' \
  github:orders-a github:orders-b
# 4,231
```

For your own compatible local shards run `./zeroduck /path/to/orders/*.parquet`.
The older positional reader is also included.

```sh
./table region starts_with :C amount @ examples/orders.parquet
# 3,200,2,80,120,200/2
```

The native SQL engine and positional v47 reader have separate executables.
Use trusted, immutable Parquet files only. Verification covers selected
instruction ranges. The reader has no whole-program safety guarantee.
