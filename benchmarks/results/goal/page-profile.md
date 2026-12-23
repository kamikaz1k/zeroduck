### Direct page measurements on v32

All times are milliseconds. Worker columns describe the process with the most key lookups. Times after the first three columns use CPU time. System time is included in CPU and in the phases. Each column is a separate median. The first run of each query is excluded.

| Query | wall | rank | worker | cpu | sys | predicate | empty | dict | ids | snappy | intern | count | other |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Q37 | 132.18 | 3.83 | 125.91 | 125.91 | 40.24 | 9.84 | 4.70 | 26.37 | 0.00 | 18.14 | 55.90 | 3.75 | 0.87 |
| Q38 | 53.82 | 0.60 | 52.12 | 52.09 | 17.24 | 9.31 | 3.24 | 8.32 | 0.00 | 6.24 | 22.39 | 1.91 | 0.31 |

Empty covers data pages whose incoming mask selected no rows. Dictionary covers all dictionary pages of the grouping column. The remaining data pages split into ID pages and PLAIN pages. The latter show decompression, key lookup or insertion, and frequency updates separately. Other includes file handling and time outside these page intervals.

- Q37 had 60 empty data pages across workers, 65.192 MB after expansion. Selected nonempty rows used 24,583 of 36,665 dictionary entries.
- Q38 had 39 empty data pages across workers, 41.858 MB after expansion. Selected nonempty rows used 22,148 of 33,843 dictionary entries.
