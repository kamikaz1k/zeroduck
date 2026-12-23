# ZeroDuck SQL demo

Open a terminal in the extracted `ZeroDuck` directory. Run these once to
install the checksum-pinned ZeroLang packer and launch the prompt. On
macOS or Linux x86-64, start Docker with Linux ARM64 support first.
Linux ARM64 can run the reader directly.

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
expressions, SQL joins and windows remain unsupported. An invalid
statement prints an error and leaves the prompt open.

## Query two Parquet shards from GitHub

Use `gh` with read access to the private repository named in
`examples/github-blobs.txt`. The first command downloads two synthetic
50,000-row files, verifies the size and SHA-256 of each and runs the
query locally. With the cache populated, the second command opens a
prompt without downloading data.

```sh
./zeroduck --sql 'SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= 49000;' github:orders-a github:orders-b
# 49756,-1285
ZERODUCK_OFFLINE=1 ./zeroduck github:orders-a github:orders-b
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
