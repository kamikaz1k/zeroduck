# Grouped DISTINCT scratch between requests

All 220 valid calls across ten ZeroLang variants and two schedules matched DuckDB 2.0.1. The input set includes integer and byte groups, a naturally full partition, a forced one-block limit, separate worker address spaces, and a missing partition log. Every reader then stopped on late damage before a further valid command. Two additional readers stopped at checkout or cleanup without acknowledging the first command.

The log has 64 partitions of 8 MiB, with 8 MiB for metadata. Each successful reservation clears all 4 KiB before appending. The poison control fills the 512 MiB log with 0xff before any request. The punch control removes the whole mapping’s backing data on return. The retained version removes the metadata region only. These readers serve one trusted client. See the [memory map](../../../engine/MEMORY.md).

Each row reports the largest resident size observed between calls. The virtual column compares with the idle reader. The last two columns give [child minor faults](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html) on the full Q9 when it runs. Both calls share a process, with the shorter list repeated before each. Other queries may have warmed some pages. These are diagnostic samples, separate from elapsed-time measurements.

| Reader | Calls | Virtual Δ MiB | Peak idle MiB | Peak log MiB | Q9 first | Q9 second |
|---|---:|---:|---:|---:|---:|---:|
| channel-idle | 24 | +0.00 | 0.16 | 0.00 | 199,920 | 201,800 |
| channel-wipe | 24 | +0.00 | 0.16 | 0.00 | 199,414 | 201,794 |
| channel-punch | 24 | +520.00 | 0.15 | 0.00 | 199,853 | 201,788 |
| channel-log | 24 | +520.00 | 341.63 | 341.47 | 188,957 | 115,410 |
| channel-nolog | 20 | +0.00 | 0.14 | 0.00 | — | — |
| channel-fallbacklog | 20 | +520.00 | 0.15 | 0.00 | — | — |
| channel-tightlog | 20 | +520.00 | 0.39 | 0.25 | — | — |
| channel-forklog | 20 | +520.00 | 42.71 | 42.65 | — | — |
| channel-deniedlog | 20 | +520.00 | 0.14 | 0.00 | — | — |
| channel-poison | 24 | +520.00 | 512.15 | 512.00 | 112,363 | 115,194 |

## Minor faults by position in each list

Medians of the two schedules. Only the four timed variants are shown.

| Position | Query | Idle | Clear blocks | Discard | Retain |
|---:|---|---:|---:|---:|---:|
| 1 | hot | 4,896.0 | 5,072.5 | 5,088.0 | 4,340.0 |
| 2 | check-os | 22,290.5 | 21,836.5 | 22,284.0 | 17,911.5 |
| 3 | check-agent | 21,795.5 | 21,998.5 | 21,736.0 | 14,833.5 |
| 4 | check-source | 12,968.5 | 12,343.0 | 12,993.5 | 12,503.0 |
| 5 | check-language | 25,432.0 | 25,028.0 | 24,732.0 | 17,365.5 |
| 6 | check-campaign | 1,842.0 | 1,852.5 | 1,866.5 | 1,861.0 |
| 7 | wide | 7,470.5 | 7,520.0 | 7,200.5 | 3,395.0 |
| 8 | spike | 8,888.5 | 8,525.5 | 8,678.5 | 4,248.5 |
| 9 | check-os | 22,144.5 | 21,871.0 | 22,065.0 | 14,633.5 |
| 10 | hot | 4,982.0 | 4,983.0 | 5,100.0 | 3,639.0 |
| 11 | report-Q9-100 | 200,860.0 | 200,604.0 | 200,820.5 | 152,183.5 |
| 12 | check-os | 21,349.0 | 21,743.5 | 22,284.0 | 13,793.0 |

[Raw calls](log48-check.csv) · [Answers](log48-check.err) · [Guest checks](../../vm/log_check.sh) · [Layout tests](../../../tests/check_channel_log.py)
