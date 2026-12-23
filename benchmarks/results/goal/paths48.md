# Which queries execute each operation?

These are separate runs of the trial with all three changes. An untimed diagnostic at each instruction prints a marker and exits with status 2 before any result. Reaching the normal exit requires the full DuckDB result. An identical control with no redirect must always finish successfully. Both directions also check every DuckDB digest against the original measurements.

The number is the count of query orders reaching the operation out of two, independent of the number of workers. The queue has the guard for the optional second prefetch. Entering the queue does not establish that the extra prefetch ran. The records describe the separate diagnostics. They cannot confirm the route on an individual timed call.

| Set | Query | Direct offset | Compact index | Queue | Extra prefetch |
|---|---|---:|---:|---:|---:|
| Release | NYC taxi | 0 | 0 | 0 | 0 |
| Release | Hits regions | 0 | 0 | 0 | 0 |
| Release | SF10 lineitem | 0 | 0 | 0 | 0 |
| Release | Q2 count | 0 | 0 | 0 | 0 |
| Release | Q8 grouped count | 0 | 0 | 0 | 0 |
| Release | URL nonempty | 0 | 0 | 0 | 0 |
| Release | Title nonempty | 0 | 0 | 0 | 0 |
| Release | Model nonempty | 0 | 0 | 0 | 0 |
| Release | Q37 URL ranking | 0 | 0 | 0 | 0 |
| Release | Q38 Title ranking | 0 | 0 | 0 | 0 |
| Release | Q5 distinct users | 0 | 0 | 0 | 0 |
| Release | Q6 distinct phrases | 0 | 0 | 2 | 2 |
| Release | Q13 phrase ranking | 0 | 0 | 2 | 2 |
| Release | Q21 URL contains | 0 | 0 | 0 | 0 |
| Release | Q9 distinct users by region | 0 | 2 | 0 | 0 |
| Release | Q11 distinct users by model | 0 | 2 | 2 | 0 |
| Release | Q14 distinct users by phrase | 2 | 2 | 2 | 2 |
| Release | Q15 engine and phrase ranking | 2 | 0 | 2 | 2 |
| Other | Users by OS | 0 | 2 | 0 | 0 |
| Other | Users by agent | 0 | 2 | 0 | 0 |
| Other | Users by language | 0 | 2 | 2 | 0 |
| Other | Users by campaign source | 0 | 2 | 2 | 0 |
| Other | Top titles by users | 2 | 2 | 2 | 2 |
| Other | Country and OS | 0 | 0 | 2 | 0 |
| Other | Minor version and OS | 0 | 0 | 2 | 0 |
| Other | Original URL and search engine | 2 | 0 | 2 | 2 |
| Other | Distinct original URLs | 0 | 0 | 2 | 2 |
| Other | Distinct titles | 0 | 0 | 2 | 2 |
| Other | Distinct campaigns | 0 | 0 | 2 | 0 |
| Other | Distinct client addresses | 0 | 0 | 0 | 0 |
| Other | Referer contains www. | 0 | 0 | 0 | 0 |
| Other | Original URL starts with https:// | 0 | 0 | 0 | 0 |

[Forward](paths48-a.csv) · [Reverse](paths48-b.csv) · [Drivers](paths48-drivers.sha256)
