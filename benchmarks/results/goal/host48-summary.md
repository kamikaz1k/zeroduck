## Paired diagnostics against v47 and DuckDB

Apple guest, host-mounted originals. Each case includes 8 measured rounds, 4 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. One-minute Mac load ranged from 14 to 18 in A and 11 to 14 in B.

The 8 included queries from the expanded panel and the 0 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| read-next | Panel cases | 0.962× | 1.97× | 1.020× | 1.74× | 0/8 |
| read-ready | Panel cases | 0.918× | 1.90× | 1.039× | 1.78× | 0/8 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### read-next

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q2 count | 0.917× | 1.113× | 0.990× | 0.917–1.113× | 1.03× | 2.65× | 0 / 0 |
| Q8 grouped count | 0.945× | 0.970× | 0.945× | 0.945–0.970× | 0.97× | 2.75× | 0 / 0 |
| Q37 URL ranking | 0.968× | 0.867× | 0.921× | 0.867–0.968× | 0.95× | 2.03× | 0 / 0 |
| Q38 Title ranking | 1.025× | 0.959× | 1.004× | 0.959–1.025× | 0.99× | 2.14× | 0 / 0 |
| Q5 distinct users | 0.922× | 0.813× | 0.852× | 0.813–0.922× | 0.91× | 1.69× | 0 / 0 |
| Q6 distinct phrases | 0.946× | 1.104× | 1.019× | 0.946–1.104× | 1.02× | 1.74× | 0 / 0 |
| Q13 phrase ranking | 1.050× | 0.753× | 0.965× | 0.753–1.050× | 0.98× | 1.34× | 1 / 0 |
| Q21 URL contains | 1.034× | 0.983× | 1.008× | 0.983–1.034× | 0.99× | 1.78× | 0 / 0 |

### read-ready

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q2 count | 0.955× | 0.908× | 0.923× | 0.908–0.955× | 0.99× | 2.51× | 0 / 0 |
| Q8 grouped count | 0.988× | 0.929× | 0.972× | 0.929–0.988× | 0.98× | 2.77× | 0 / 0 |
| Q37 URL ranking | 0.766× | 0.661× | 0.735× | 0.661–0.766× | 0.96× | 1.66× | 0 / 0 |
| Q38 Title ranking | 0.808× | 0.815× | 0.815× | 0.808–0.815× | 0.93× | 1.77× | 0 / 0 |
| Q5 distinct users | 0.985× | 0.982× | 0.985× | 0.982–0.985× | 0.99× | 1.90× | 0 / 0 |
| Q6 distinct phrases | 1.027× | 0.980× | 0.980× | 0.980–1.027× | 1.01× | 1.61× | 0 / 0 |
| Q13 phrase ranking | 1.003× | 0.909× | 0.936× | 0.909–1.003× | 0.99× | 1.44× | 1 / 0 |
| Q21 URL contains | 0.925× | 1.062× | 1.035× | 0.925–1.062× | 1.00× | 1.87× | 0 / 0 |

[host48-a](host48-a.csv) · [host48-b](host48-b.csv)
