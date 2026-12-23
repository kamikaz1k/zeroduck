# Process overhead and short reads

Same monotonic clock and argument transport as the complete passes. Each configuration ran 24 measured rounds per direction in all six engine orders. A and B reverse the queries. Timings include launch, any request and response transfer, output and shutdown. The first round in each direction warms the programs and is excluded.

## Empty responses to 18 full-size argument lists

These diagnostic executables execute no query. CLI exits immediately. Frame parses the requests and acknowledges them without a child. Child also starts and waits for the ordinary child process, with an immediate exit and empty cleanup. All use the real argument lists. Times are median milliseconds for 18 requests. The last column is the median of paired time differences.

| Direction | CLI | Frame | Child | CLI − Child |
|---|---:|---:|---:|---:|
| A | 9.822 | 5.147 | 6.258 | +3.312 |
| B | 10.454 | 5.401 | 7.087 | +3.575 |
| BOTH | 10.139 | 5.325 | 6.458 | +3.519 |

## 18 actual queries on small Parquet files

Six scalar counts including two exact DISTINCT queries on each of three small files, using a serial ZeroLang scan and a persistent DuckDB CLI with eight threads available. All 18 results matched construction and DuckDB. These small scans help price requests. They stay outside the analytical comparisons. Ratios are medians of paired full-list times.

| Direction | CLI ms | DuckDB ms | Fresh session ms | CLI / session | DuckDB / CLI | DuckDB / session |
|---|---:|---:|---:|---:|---:|---:|
| A | 11.654 | 20.245 | 5.176 | 1.990× | 1.999× | 4.401× |
| B | 7.034 | 15.550 | 4.165 | 1.719× | 2.044× | 3.587× |
| BOTH | 8.893 | 17.553 | 4.663 | 1.816× | 2.039× | 3.735× |

[Calls](calls48.csv) · [Reader digests and reference counts](calls48.err)

The absolute costs apply to this harness and machine. These separate measurements cannot be subtracted from [the analytical experiment](freshlists47.md).
