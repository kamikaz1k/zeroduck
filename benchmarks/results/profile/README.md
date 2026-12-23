# CPU sampling on the original FHV files

Run `benchmarks/profile.sh` after preparing the public inputs. It
packs separate, manually authored diagnostic binaries for the v8
baseline and v10 reader. Each has the same query instructions as its
control, verified by a byte comparison. Only the entry jump, ELF
lengths and appended signal handler and setup differ. Production
ELFs have no sampling overhead.

The sampler uses Linux ARM64 ITIMER_PROF with a requested 500 µs
interval. Actual granularity depends on the kernel. The SIGPROF
handler writes the saved PC to stderr. For each of four serial queries
the harness checks five sampled executions against an uninstrumented
control. The timed public runs separately verify against DuckDB.
The [reporter](../../pc_report.py) buckets observed PCs by instruction
ordinal, including out-of-line loops. Samples reflect interrupted
userspace instructions, with possible interrupt skid and kernel time
charged to returning instructions. They do not measure individual
instruction latency.

| Query | Samples v8 → v10 | Huffman share | Other Zstd | Dictionary | Row loops |
|---|---:|---:|---:|---:|---:|
| Timestamp | 3623 → 1674 | 61.5% → 26.2% | 28.0% → 51.7% | 5.1% → 5.2% | 3.4% → 13.7% |
| Zone | 1153 → 342 | 49.9% → 31.9% | 4.2% → 7.9% | 21.8% → 8.8% | 13.1% → 32.5% |
| Grouped | 1425 → 540 | 40.7% → 18.7% | 3.3% → 4.8% | 17.5% → 5.4% | 29.4% → 56.9% |
| NULL | 1169 → 306 | 49.5% → 36.9% | 3.3% → 6.5% | 22.2% → 10.5% | 15.1% → 23.9% |

The timestamp column alone occupies 80,366,791 compressed bytes,
versus 4,632,002 for the pickup zone. Only ten of 24 row groups have
timestamp min/max statistics and those groups are all after July 1.
The reader cannot use a filename as evidence to exclude earlier months.
Interleaving the Huffman streams removed the largest dependency chain.
The remaining hot instructions include repeat offsets, sequence branches
and literal copying. A larger percentage of a shorter execution need
not indicate an absolute regression.

[Matched v8 samples](v8.pc) · [Matched v10 samples](v10.pc) ·
[Summary with binary hashes](summary.log). The preliminary baseline.pc
and v9.pc captures are exploratory runs, separate from the matched pair.
