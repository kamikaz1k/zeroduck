# Keeping records across changing queries

The CLI runs each query in its own process. Reuse keeps record pages between queries and excludes them from unrelated child processes. Grouping adds direct offsets, compact reducer slots and prefetch. Each reader uses the same inputs as DuckDB in its own study. The CLI is v47 in every study. Other trial readers vary and may affect guest memory. All studies, including the original high-load run and its repeat, contribute equally within each comparison.

Every session includes two passes, with launch and stop charged to the reader. DuckDB stays open across sessions. Median pass pairs individual list totals. Session pairs two consecutive lists. Wins count sessions faster than the CLI. Summed uses independent query medians from all included passes. Peak is maximum resident MiB after a reply. Omitting one study at a time shows sensitivity, with no omissions from the totals. Two-process steady-state runs are separate.

## 18 queries

### Same studies with both session readers

| Study | Reader | Geometric | Summed | Reader ms | DuckDB ms | Median pass | Passes at 2× | Session | Sessions at 2× | vs CLI | Wins | Peak MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All | v47 CLI | 2.970× | 2.434× | 5467.23 | 13304.73 | 2.215× | 31/48 | 2.247× | 19/24 | — | — | Exited |
| All | Reuse | 2.873× | 2.398× | 5547.47 | 13304.73 | 2.512× | 32/48 | 2.445× | 18/24 | 0.923× | 10/24 | 510.6 |
| All | Reuse + grouping | 2.888× | 2.465× | 5398.53 | 13304.73 | 2.367× | 28/48 | 2.453× | 13/24 | 0.934× | 11/24 | 510.6 |
| Forward | v47 CLI | 2.640× | 2.260× | 6484.64 | 14658.18 | 2.172× | 16/24 | 2.216× | 9/12 | — | — | Exited |
| Forward | Reuse | 2.869× | 2.395× | 6120.74 | 14658.18 | 2.604× | 17/24 | 2.471× | 9/12 | 1.052× | 6/12 | 510.6 |
| Forward | Reuse + grouping | 2.880× | 2.176× | 6737.34 | 14658.18 | 1.878× | 10/24 | 1.812× | 5/12 | 0.934× | 5/12 | 510.5 |
| Reverse | v47 CLI | 3.458× | 2.747× | 4595.41 | 12623.00 | 2.405× | 15/24 | 2.295× | 10/12 | — | — | Exited |
| Reverse | Reuse | 2.954× | 2.389× | 5283.93 | 12623.00 | 2.336× | 15/24 | 2.269× | 9/12 | 0.832× | 4/12 | 510.6 |
| Reverse | Reuse + grouping | 2.957× | 2.769× | 4558.19 | 12623.00 | 2.762× | 18/24 | 2.825× | 8/12 | 0.987× | 6/12 | 510.6 |
| [borrowMain48](borrowMain48.md) | v47 CLI | 2.931× | 2.219× | 6123.40 | 13589.06 | 2.172× | 16/24 | 2.247× | 10/12 | — | — | Exited |
| [borrowMain48](borrowMain48.md) | Reuse | 3.024× | 2.500× | 5435.95 | 13589.06 | 2.650× | 19/24 | 2.605× | 10/12 | 1.026× | 6/12 | 510.6 |
| [borrowMain48](borrowMain48.md) | Reuse + grouping | 3.118× | 2.685× | 5061.04 | 13589.06 | 2.762× | 16/24 | 2.968× | 8/12 | 1.141× | 6/12 | 510.5 |
| [residentMain48](residentMain48.md) | v47 CLI | 2.957× | 2.480× | 5337.21 | 13235.68 | 2.267× | 15/24 | 2.247× | 9/12 | — | — | Exited |
| [residentMain48](residentMain48.md) | Reuse | 2.683× | 2.283× | 5798.31 | 13235.68 | 2.152× | 13/24 | 2.083× | 8/12 | 0.917× | 4/12 | 510.6 |
| [residentMain48](residentMain48.md) | Reuse + grouping | 2.669× | 2.209× | 5992.13 | 13235.68 | 2.060× | 12/24 | 1.743× | 5/12 | 0.788× | 5/12 | 510.6 |

| Readers | Summed without one study | Median pass without one study |
|---|---:|---:|
| v47 CLI | 2.219–2.480× | 2.172–2.267× |
| Reuse | 2.283–2.500× | 2.152–2.650× |
| Reuse + grouping | 2.209–2.685× | 2.060–2.762× |

### Every study with reuse alone, including the common studies

| Study | Reader | Geometric | Summed | Reader ms | DuckDB ms | Median pass | Passes at 2× | Session | Sessions at 2× | vs CLI | Wins | Peak MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All | v47 CLI | 2.899× | 2.382× | 4656.81 | 11090.40 | 2.280× | 76/120 | 2.278× | 42/60 | — | — | Exited |
| All | Reuse | 2.869× | 2.382× | 4656.18 | 11090.40 | 2.525× | 85/120 | 2.444× | 44/60 | 0.977× | 29/60 | 510.6 |
| Forward | v47 CLI | 2.652× | 2.239× | 5359.55 | 12001.95 | 2.202× | 38/60 | 2.244× | 19/30 | — | — | Exited |
| Forward | Reuse | 2.847× | 2.500× | 4800.36 | 12001.95 | 2.621× | 45/60 | 2.477× | 24/30 | 1.071× | 16/30 | 510.6 |
| Reverse | v47 CLI | 3.178× | 2.696× | 4152.64 | 11196.33 | 2.437× | 38/60 | 2.309× | 23/30 | — | — | Exited |
| Reverse | Reuse | 2.862× | 2.452× | 4566.38 | 11196.33 | 2.354× | 40/60 | 2.287× | 20/30 | 0.832× | 13/30 | 510.6 |
| [borrowMain48](borrowMain48.md) | v47 CLI | 2.931× | 2.219× | 6123.40 | 13589.06 | 2.172× | 16/24 | 2.247× | 10/12 | — | — | Exited |
| [borrowMain48](borrowMain48.md) | Reuse | 3.024× | 2.500× | 5435.95 | 13589.06 | 2.650× | 19/24 | 2.605× | 10/12 | 1.026× | 6/12 | 510.6 |
| [idleMain48](idleMain48.md) | v47 CLI | 3.124× | 2.461× | 4438.93 | 10922.87 | 2.825× | 15/24 | 2.705× | 9/12 | — | — | Exited |
| [idleMain48](idleMain48.md) | Reuse | 3.063× | 2.547× | 4287.92 | 10922.87 | 2.661× | 19/24 | 2.629× | 9/12 | 0.945× | 5/12 | 510.6 |
| [idleRepeat48](idleRepeat48.md) | v47 CLI | 2.653× | 2.292× | 5184.96 | 11885.91 | 2.116× | 14/24 | 2.197× | 7/12 | — | — | Exited |
| [idleRepeat48](idleRepeat48.md) | Reuse | 2.869× | 2.589× | 4590.59 | 11885.91 | 2.485× | 20/24 | 2.634× | 9/12 | 1.050× | 7/12 | 510.5 |
| [logMain48](logMain48.md) | v47 CLI | 2.680× | 2.129× | 3553.68 | 7566.79 | 2.294× | 16/24 | 2.375× | 7/12 | — | — | Exited |
| [logMain48](logMain48.md) | Reuse | 2.553× | 2.166× | 3492.81 | 7566.79 | 2.225× | 14/24 | 2.155× | 8/12 | 1.106× | 7/12 | 510.6 |
| [residentMain48](residentMain48.md) | v47 CLI | 2.957× | 2.480× | 5337.21 | 13235.68 | 2.267× | 15/24 | 2.247× | 9/12 | — | — | Exited |
| [residentMain48](residentMain48.md) | Reuse | 2.683× | 2.283× | 5798.31 | 13235.68 | 2.152× | 13/24 | 2.083× | 8/12 | 0.917× | 4/12 | 510.6 |

| Readers | Summed without one study | Median pass without one study |
|---|---:|---:|
| v47 CLI | 2.341–2.420× | 2.213–2.306× |
| Reuse | 2.343–2.486× | 2.431–2.566× |

## 14 queries

### Same studies with both session readers

| Study | Reader | Geometric | Summed | Reader ms | DuckDB ms | Median pass | Passes at 2× | Session | Sessions at 2× | vs CLI | Wins | Peak MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All | v47 CLI | 2.014× | 1.843× | 653.99 | 1205.12 | 1.878× | 19/48 | 1.913× | 11/24 | — | — | Exited |
| All | Reuse | 2.047× | 2.077× | 580.33 | 1205.12 | 2.067× | 28/48 | 2.036× | 14/24 | 1.119× | 17/24 | 341.4 |
| All | Reuse + grouping | 2.110× | 2.076× | 580.47 | 1205.12 | 2.071× | 29/48 | 2.104× | 13/24 | 1.144× | 16/24 | 341.3 |
| Forward | v47 CLI | 1.908× | 1.716× | 681.28 | 1168.95 | 1.741× | 7/24 | 1.702× | 4/12 | — | — | Exited |
| Forward | Reuse | 1.926× | 1.989× | 587.68 | 1168.95 | 2.051× | 14/24 | 2.044× | 7/12 | 1.142× | 9/12 | 341.3 |
| Forward | Reuse + grouping | 1.983× | 1.979× | 590.71 | 1168.95 | 2.028× | 14/24 | 1.913× | 5/12 | 1.190× | 9/12 | 341.3 |
| Reverse | v47 CLI | 2.176× | 1.910× | 643.06 | 1228.44 | 2.011× | 12/24 | 2.040× | 7/12 | — | — | Exited |
| Reverse | Reuse | 2.155× | 2.079× | 590.94 | 1228.44 | 2.077× | 14/24 | 2.036× | 7/12 | 1.095× | 8/12 | 341.4 |
| Reverse | Reuse + grouping | 2.171× | 2.132× | 576.07 | 1228.44 | 2.188× | 15/24 | 2.191× | 8/12 | 1.076× | 7/12 | 341.3 |
| [borrowOther48](borrowOther48.md) | v47 CLI | 1.989× | 1.926× | 675.51 | 1300.99 | 1.887× | 10/24 | 2.021× | 6/12 | — | — | Exited |
| [borrowOther48](borrowOther48.md) | Reuse | 2.049× | 2.199× | 591.60 | 1300.99 | 2.186× | 14/24 | 2.020× | 6/12 | 1.142× | 9/12 | 341.3 |
| [borrowOther48](borrowOther48.md) | Reuse + grouping | 2.100× | 2.184× | 595.82 | 1300.99 | 2.130× | 17/24 | 2.104× | 7/12 | 1.123× | 8/12 | 341.3 |
| [residentOther48](residentOther48.md) | v47 CLI | 2.022× | 1.813× | 635.92 | 1152.73 | 1.795× | 9/24 | 1.913× | 5/12 | — | — | Exited |
| [residentOther48](residentOther48.md) | Reuse | 2.059× | 2.021× | 570.45 | 1152.73 | 2.054× | 14/24 | 2.049× | 8/12 | 1.108× | 8/12 | 341.4 |
| [residentOther48](residentOther48.md) | Reuse + grouping | 2.102× | 2.048× | 562.83 | 1152.73 | 2.021× | 12/24 | 2.043× | 6/12 | 1.155× | 8/12 | 341.3 |

| Readers | Summed without one study | Median pass without one study |
|---|---:|---:|
| v47 CLI | 1.813–1.926× | 1.795–1.887× |
| Reuse | 2.021–2.199× | 2.054–2.186× |
| Reuse + grouping | 2.048–2.184× | 2.021–2.130× |

### Every study with reuse alone, including the common studies

| Study | Reader | Geometric | Summed | Reader ms | DuckDB ms | Median pass | Passes at 2× | Session | Sessions at 2× | vs CLI | Wins | Peak MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All | v47 CLI | 2.031× | 1.817× | 611.83 | 1111.66 | 1.854× | 37/96 | 1.888× | 21/48 | — | — | Exited |
| All | Reuse | 2.117× | 2.059× | 539.94 | 1111.66 | 2.054× | 55/96 | 2.018× | 28/48 | 1.119× | 34/48 | 341.4 |
| Forward | v47 CLI | 2.003× | 1.789× | 629.76 | 1126.86 | 1.762× | 17/48 | 1.827× | 9/24 | — | — | Exited |
| Forward | Reuse | 2.022× | 2.026× | 556.13 | 1126.86 | 2.101× | 28/48 | 2.018× | 15/24 | 1.127× | 17/24 | 341.3 |
| Reverse | v47 CLI | 2.102× | 1.888× | 599.11 | 1131.19 | 1.897× | 20/48 | 1.979× | 12/24 | — | — | Exited |
| Reverse | Reuse | 2.178× | 2.100× | 538.70 | 1131.19 | 2.026× | 27/48 | 2.017× | 13/24 | 1.113× | 17/24 | 341.4 |
| [borrowOther48](borrowOther48.md) | v47 CLI | 1.989× | 1.926× | 675.51 | 1300.99 | 1.887× | 10/24 | 2.021× | 6/12 | — | — | Exited |
| [borrowOther48](borrowOther48.md) | Reuse | 2.049× | 2.199× | 591.60 | 1300.99 | 2.186× | 14/24 | 2.020× | 6/12 | 1.142× | 9/12 | 341.3 |
| [idleOther48](idleOther48.md) | v47 CLI | 1.909× | 1.704× | 556.92 | 949.12 | 1.665× | 3/24 | 1.659× | 2/12 | — | — | Exited |
| [idleOther48](idleOther48.md) | Reuse | 2.076× | 1.941× | 488.98 | 949.12 | 1.874× | 9/24 | 1.853× | 5/12 | 1.128× | 10/12 | 341.3 |
| [logOther48](logOther48.md) | v47 CLI | 2.306× | 2.181× | 568.88 | 1240.86 | 2.245× | 15/24 | 2.114× | 8/12 | — | — | Exited |
| [logOther48](logOther48.md) | Reuse | 2.339× | 2.469× | 502.64 | 1240.86 | 2.373× | 18/24 | 2.461× | 9/12 | 1.088× | 7/12 | 341.4 |
| [residentOther48](residentOther48.md) | v47 CLI | 2.022× | 1.813× | 635.92 | 1152.73 | 1.795× | 9/24 | 1.913× | 5/12 | — | — | Exited |
| [residentOther48](residentOther48.md) | Reuse | 2.059× | 2.021× | 570.45 | 1152.73 | 2.054× | 14/24 | 2.049× | 8/12 | 1.108× | 8/12 | 341.4 |

| Readers | Summed without one study | Median pass without one study |
|---|---:|---:|
| v47 CLI | 1.740–1.928× | 1.758–1.922× |
| Reuse | 1.975–2.157× | 2.009–2.136× |

[Calculations](../../vm/session_pool.py) · [Checks](../../../tests/check_session_pool.py)
