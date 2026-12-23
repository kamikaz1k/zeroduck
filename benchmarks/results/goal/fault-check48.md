# Consistency of recorded page fault counts

The archive spans several counter formats, including derived logs and warmup calls. Records can overlap across files. Counts are checks of telemetry, not a number of distinct query executions. A negative delta, more major faults than all faults or a billion faults in a call flags the observation. The last check catches spikes on the scale of the cumulative guest counter. Rows with major faults alone cannot check the total. Plausible readings can still include unrelated cgroup work.

| Format | Files | Records checked |
|---|---:|---:|
| Child process | 50 | 8,121 |
| Combined log | 2 | 208 |
| Major only | 440 | 341,994 |
| Paired snapshots | 8 | 792 |
| Per-call totals | 14 | 12,240 |
| All | 514 | 363,355 |

## Flagged observations

Elapsed-time measurements and result checks remain unchanged. The [paired memory analysis](reclaim-pressure48.md) excludes affected counts only from the two fault metrics, with sample sizes for each comparison.

| File | CSV line | Engine | Case | All faults | Major | Reason |
|---|---:|---|---|---:|---:|---|
| [front46-stats.csv](front46-stats.csv) | 880 | duck | report-Q14-8 | — | -5,102,650 | negative |
| [reclaimMain48-a.csv](reclaimMain48-a.csv) | 291 | duck | regions | -24,919,792,334 | 0 | negative |
| [reclaimMain48-b.csv](reclaimMain48-b.csv) | 119 | channel-hard | original37 | 25,001,380,326 | 0 | billion or more |
| [reclaimOther48-b.csv](reclaimOther48-b.csv) | 355 | channel-hard | check-campaign | -24,875,720,519 | 0 | negative |
