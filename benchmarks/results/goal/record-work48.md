# Where the byte record samples land

These are instruction samples across the reader and all workers, collected separately from the timing trials. The three builds use identical instructions here. Each output digest agrees with the archived DuckDB comparison. The denominator is the entire query, including unrelated execution. The integer cases have no samples in these two regions.

The store at 5671 writes the length of the unused tail following an allocation. It can be the first write to a page and incur kernel work. The vector copy at 10133–10142 moves each new payload of at least 16 bytes into the record, with the short-key branch included. The final column is the part of that loop spent at the load and store. A sample location does not identify the latency of the instruction or predict the effect of eliminating it. See [the earlier test](gap47-profile.md) where moving the first write shifted the samples to the vector store.

| Query | Reader | Samples | Tail store | Copy loop | Load and store |
|---|---|---:|---:|---:|---:|
| Q14 distinct users by phrase | [v47](combined48-v47-profile.csv) | 6,428 | 8.2% | 0.9% | 0.3% |
| Q14 distinct users by phrase | [direct-index](combined48-direct-index-profile.csv) | 4,979 | 6.9% | 1.6% | 0.7% |
| Q14 distinct users by phrase | [direct-index-next](combined48-direct-index-next-profile.csv) | 4,480 | 7.4% | 1.4% | 0.6% |
| Q15 engine and phrase ranking | [v47](combined48-v47-profile.csv) | 5,457 | 6.2% | 1.1% | 0.6% |
| Q15 engine and phrase ranking | [direct-index](combined48-direct-index-profile.csv) | 5,006 | 7.1% | 1.4% | 0.6% |
| Q15 engine and phrase ranking | [direct-index-next](combined48-direct-index-next-profile.csv) | 6,574 | 10.6% | 1.4% | 0.7% |
| Q6 distinct phrases | [v47](combined48-v47-profile.csv) | 3,568 | 9.2% | 1.9% | 1.1% |
| Q6 distinct phrases | [direct-index](combined48-direct-index-profile.csv) | 3,015 | 9.5% | 1.9% | 1.0% |
| Q6 distinct phrases | [direct-index-next](combined48-direct-index-next-profile.csv) | 3,146 | 10.4% | 2.2% | 0.8% |
| Q13 phrase ranking | [v47](combined48-v47-profile.csv) | 3,616 | 9.4% | 1.7% | 1.0% |
| Q13 phrase ranking | [direct-index](combined48-direct-index-profile.csv) | 3,296 | 7.7% | 2.2% | 1.0% |
| Q13 phrase ranking | [direct-index-next](combined48-direct-index-next-profile.csv) | 3,170 | 9.9% | 2.0% | 0.9% |
| Original URL and search engine | [v47](combined48-v47-profile.csv) | 864 | 17.4% | 4.5% | 3.9% |
| Original URL and search engine | [direct-index](combined48-direct-index-profile.csv) | 864 | 18.6% | 4.6% | 3.9% |
| Original URL and search engine | [direct-index-next](combined48-direct-index-next-profile.csv) | 1,081 | 23.6% | 3.1% | 2.7% |
| Distinct titles | [v47](combined48-v47-profile.csv) | 1,008 | 11.5% | 2.2% | 1.4% |
| Distinct titles | [direct-index](combined48-direct-index-profile.csv) | 919 | 8.5% | 1.1% | 0.9% |
| Distinct titles | [direct-index-next](combined48-direct-index-next-profile.csv) | 1,161 | 10.9% | 2.0% | 1.3% |
| Distinct original URLs | [v47](combined48-v47-profile.csv) | 681 | 26.9% | 2.8% | 2.3% |
| Distinct original URLs | [direct-index](combined48-direct-index-profile.csv) | 708 | 22.7% | 4.8% | 4.0% |
| Distinct original URLs | [direct-index-next](combined48-direct-index-next-profile.csv) | 678 | 24.2% | 3.1% | 2.9% |
| Top titles by users | [v47](combined48-v47-profile.csv) | 1,589 | 6.2% | 0.7% | 0.4% |
| Top titles by users | [direct-index](combined48-direct-index-profile.csv) | 1,339 | 7.5% | 1.6% | 1.2% |
| Top titles by users | [direct-index-next](combined48-direct-index-next-profile.csv) | 1,239 | 6.6% | 2.3% | 1.9% |
