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
zeroduck> .quit
```

Keep the uppercase template and spaces. Change the integer columns,
one comparison (`=`, `<>`, `<`, `<=`, `>`, `>=`) and the signed decimal
integer. The count includes all matching rows. The sum skips NULLs,
returns NULL when no amounts are defined and must fit signed 64 bits.
Use one statement per line. Only this template is supported.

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
For a string prefix and additional aggregates, use the positional reader.

```sh
./table region starts_with :C amount @ examples/orders.parquet
# 3,200,2,80,120,200/2
```

This package contains the default v47 reader and the small local demo.
Use trusted, immutable Parquet files only. Verification covers selected
instruction ranges. The reader has no whole-program safety guarantee.
