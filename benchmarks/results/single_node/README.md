# Single-node measurements

Latest run **2027-01-01T224528Z** · 4,590 scored answers checked. 201 distinct local input files, 15.39 GiB in total. One Apple Silicon Mac running an eight-vCPU ARM64 Linux guest with a 5 GiB cgroup. Input size counts each file once, including all columns. Each query can read a fraction of it.

[Method and rerun instructions](../../single_node/README.md) · [Raw recordings](recordings/) · [Machine-readable history](history.json)

## Size

Default ZeroDuck SQL image, DuckDB v2.0.1 (Cyanoptera) 8d78114e90 and iceblood 0.5.0 (02296404). The two release CLIs have much broader feature sets. The three local launch scripts add 19,200 bytes plus system utilities. The figures exclude shared libraries, downloaded tooling and the separate indexed path.

| Bytes | ZeroDuck | DuckDB | Iceblood |
|---|---:|---:|---:|
| As run | 74,204 | 75,508,568 | 32,242,944 |
| Stripped copy | 74,204 | 57,067,056 | 32,242,944 |
| gzip -9 | 46,023 | 22,559,669 | 17,870,772 |
| ELF load segments | 74,204 | 57,009,392 | 32,240,452 |
| Executable segments | 74,204 | 46,294,408 | 26,937,856 |

The executable segments can contain headers, data and padding. Their sizes do not count executed instructions.

## Startup and first answer

72 launches per engine and cache condition on one CPU. Each cell gives median / p95 in ms. The same filtered aggregate reads a 526-byte five-row Parquet file. Start ends at the first observed open of that file. Finish ends at process exit. Cold covers private executable, launcher scripts where applicable and data in the guest page cache. The OS, VM, shared libraries and host storage caches may already be warm.

| Milestone | ZeroDuck | DuckDB | Iceblood | ./zeroduck |
|---|---:|---:|---:|---:|
| Cold start | 0.281 / 0.449 | 45.344 / 60.418 | 14.466 / 18.319 | 4.016 / 5.765 |
| Cold finish | 0.741 / 1.232 | 50.813 / 66.713 | 20.290 / 25.516 | 4.579 / 6.295 |
| Cached start | 0.146 / 0.195 | 23.451 / 28.878 | 1.742 / 3.414 | 3.641 / 4.979 |
| Cached finish | 0.535 / 1.067 | 28.328 / 34.059 | 3.117 / 5.123 | 4.110 / 5.415 |

## Local SQL

Each suite adds its per-query medians in seconds. Every result passed before it counted. Session times include submission and receiving the answer after one run of that query. ZeroDuck’s REPL starts a native process per statement. DuckDB stays open with CSV, Iceblood stays open with Arrow IPC. Conversion for verification happens outside the timer. The two new-process runs use CSV. The shell control repeats the workload with absolute paths.

| Sum of medians (s) | ZeroDuck | DuckDB | Iceblood |
|---|---:|---:|---:|
| 18 single-table queries · Existing session · 8 CPUs | 2.773 | 6.689 | 3.985 |
| 18 aggregate joins · Existing session · 8 CPUs | 0.661 | 1.812 | 1.084 |
| 18 single-table queries · New process · 8 CPUs | 3.160 | 8.623 | 4.194 |
| 18 aggregate joins · New process · 8 CPUs | 0.756 | 2.553 | 1.138 |
| 18 single-table queries · New process · 1 CPU | 15.243 | 38.572 | 19.257 |
| 18 aggregate joins · New process · 1 CPU | 4.215 | 10.358 | 5.426 |
| 14 additional scans · New process · 8 CPUs | 0.690 | 1.995 | 1.347 |

| New process · 8 CPUs (s) | ZeroDuck | DuckDB | Iceblood | ./zeroduck |
|---|---:|---:|---:|---:|
| 18 single-table queries | 2.816 | 7.820 | 3.757 | 4.666 |
| 18 aggregate joins | 0.680 | 2.364 | 1.056 | 1.045 |

### CPU and memory

New native processes, eight CPUs. CPU time sums the per-query median user and system time including waited-for children. RSS takes the largest per-query median of Linux wait4 maximum RSS. This is a per-process high-water mark. Workers can use separate address spaces, so this is insufficient for sizing a container or estimating total working memory.

| Metric | ZeroDuck | DuckDB | Iceblood |
|---|---:|---:|---:|
| 18 single-table queries · CPU-s | 22.95 | 56.76 | 28.38 |
| 18 single-table queries · MiB RSS | 914.68 | 1538.74 | 1258.37 |
| 18 aggregate joins · CPU-s | 5.59 | 14.55 | 7.54 |
| 18 aggregate joins · MiB RSS | 17.29 | 169.39 | 83.59 |

## History

Each group is a full matched run. The earlier two-engine studies used different startup and session rules and remain separate. Cold start uses the native image. Scans and joins use open sessions on eight CPUs.

| UTC run | Engine | Bytes | Cold start (ms) | 18 scans (s) | 18 joins (s) |
|---|---:|---:|---:|---:|---:|
| 2027-01-01T224528Z | ZeroDuck | 74,204 | 0.281 | 2.773 | 0.661 |
| 2027-01-01T224528Z | DuckDB | 75,508,568 | 45.344 | 6.689 | 1.812 |
| 2027-01-01T224528Z | Iceblood | 32,242,944 | 14.466 | 3.985 | 1.084 |

## Per-query times

Each entry is the median wall time in ms. Input counts include the dimension for joins. The tiny probe is excluded from the suites.

### Existing session · 8 CPUs · 6 rounds

| Query | Files | ZeroDuck | DuckDB | Iceblood |
|---|---:|---:|---:|---:|
| startup | 1 | 0.866 | 1.166 | 0.935 |
| taxi | 12 | 13.382 | 45.692 | 41.113 |
| regions | 8 | 4.928 | 10.862 | 9.008 |
| lineitem | 12 | 55.371 | 130.600 | 144.647 |
| adcount | 100 | 4.560 | 35.275 | 6.051 |
| adgroups | 100 | 4.020 | 31.759 | 6.255 |
| URL | 8 | 10.447 | 56.959 | 96.317 |
| Title | 8 | 40.598 | 84.097 | 116.186 |
| MobilePhoneModel | 8 | 0.866 | 3.952 | 2.631 |
| original37 | 100 | 30.127 | 64.717 | 22.694 |
| original38 | 100 | 13.929 | 41.253 | 13.532 |
| users100 | 100 | 127.559 | 348.444 | 88.048 |
| phrases100 | 100 | 380.955 | 639.797 | 725.649 |
| top100 | 100 | 351.177 | 518.628 | 254.851 |
| google100 | 100 | 456.838 | 1506.498 | 849.381 |
| report-Q9-100 | 100 | 295.158 | 606.400 | 326.103 |
| report-Q11-100 | 100 | 57.080 | 164.989 | 66.061 |
| report-Q14-100 | 100 | 444.835 | 1438.995 | 589.286 |
| report-Q15-100 | 100 | 481.372 | 959.747 | 626.812 |
| join-taxi | 13 | 23.640 | 42.761 | 34.660 |
| join-taxi-multi | 13 | 35.386 | 52.085 | 40.504 |
| join-taxi-groups | 13 | 31.560 | 58.247 | 46.462 |
| join-lineitem | 13 | 70.854 | 157.162 | 108.099 |
| join-lineitem-groups | 13 | 122.718 | 237.528 | 165.669 |
| join-clickbench | 101 | 75.987 | 237.096 | 99.916 |
| join-supplier1 | 11 | 9.834 | 22.818 | 19.604 |
| join-nation1 | 11 | 10.681 | 30.304 | 32.703 |
| join-supplier10 | 11 | 104.301 | 330.398 | 177.215 |
| join-nation10 | 11 | 113.899 | 416.214 | 244.369 |
| join-small | 9 | 3.501 | 19.456 | 10.294 |
| join-small-groups | 9 | 4.127 | 22.963 | 14.526 |
| join-random | 9 | 7.471 | 34.027 | 14.799 |
| join-random-groups | 9 | 8.984 | 40.544 | 16.859 |
| join-ordered | 9 | 8.174 | 24.011 | 11.770 |
| join-ordered-groups | 9 | 10.619 | 36.705 | 23.762 |
| join-miss | 9 | 7.143 | 23.071 | 9.487 |
| join-miss-groups | 9 | 11.756 | 27.011 | 13.612 |

### New process · 8 CPUs · 12 rounds

| Query | Files | ZeroDuck | DuckDB | Iceblood |
|---|---:|---:|---:|---:|
| taxi | 12 | 12.054 | 79.883 | 27.255 |
| regions | 8 | 4.255 | 41.537 | 12.447 |
| lineitem | 12 | 47.653 | 178.050 | 85.914 |
| adcount | 100 | 3.513 | 113.553 | 12.545 |
| adgroups | 100 | 2.987 | 105.183 | 13.417 |
| URL | 8 | 10.121 | 97.541 | 59.828 |
| Title | 8 | 44.319 | 153.703 | 125.848 |
| MobilePhoneModel | 8 | 0.826 | 34.441 | 7.939 |
| original37 | 100 | 32.751 | 141.169 | 35.293 |
| original38 | 100 | 14.331 | 109.132 | 26.347 |
| users100 | 100 | 146.359 | 553.764 | 136.387 |
| phrases100 | 100 | 402.164 | 754.027 | 624.165 |
| top100 | 100 | 394.989 | 717.582 | 599.731 |
| google100 | 100 | 556.901 | 2110.472 | 1026.722 |
| report-Q9-100 | 100 | 298.826 | 647.323 | 268.009 |
| report-Q11-100 | 100 | 63.289 | 298.762 | 93.517 |
| report-Q14-100 | 100 | 564.157 | 1438.777 | 599.429 |
| report-Q15-100 | 100 | 560.849 | 1047.667 | 438.854 |
| join-taxi | 13 | 26.474 | 103.771 | 39.293 |
| join-taxi-multi | 13 | 39.728 | 97.975 | 47.642 |
| join-taxi-groups | 13 | 37.355 | 113.098 | 64.582 |
| join-lineitem | 13 | 87.489 | 222.673 | 108.890 |
| join-lineitem-groups | 13 | 160.709 | 320.511 | 183.016 |
| join-clickbench | 101 | 71.284 | 291.683 | 102.163 |
| join-supplier1 | 11 | 9.190 | 55.898 | 19.185 |
| join-nation1 | 11 | 8.381 | 57.842 | 23.468 |
| join-supplier10 | 11 | 114.758 | 333.963 | 153.905 |
| join-nation10 | 11 | 138.500 | 453.370 | 233.020 |
| join-small | 9 | 3.187 | 52.500 | 16.191 |
| join-small-groups | 9 | 3.648 | 54.631 | 19.634 |
| join-random | 9 | 7.153 | 61.114 | 17.050 |
| join-random-groups | 9 | 8.864 | 70.090 | 22.565 |
| join-ordered | 9 | 7.871 | 59.719 | 18.261 |
| join-ordered-groups | 9 | 10.298 | 69.390 | 29.044 |
| join-miss | 9 | 7.632 | 64.931 | 18.982 |
| join-miss-groups | 9 | 13.666 | 69.764 | 21.370 |

### New process · 1 CPU · 6 rounds

| Query | Files | ZeroDuck | DuckDB | Iceblood |
|---|---:|---:|---:|---:|
| taxi | 12 | 75.261 | 213.402 | 103.652 |
| regions | 8 | 25.334 | 74.301 | 35.770 |
| lineitem | 12 | 327.707 | 896.638 | 533.091 |
| adcount | 100 | 21.953 | 235.386 | 30.046 |
| adgroups | 100 | 19.181 | 234.192 | 38.533 |
| URL | 8 | 39.632 | 342.623 | 288.786 |
| Title | 8 | 198.895 | 503.655 | 478.546 |
| MobilePhoneModel | 8 | 2.401 | 44.811 | 8.034 |
| original37 | 100 | 98.033 | 199.002 | 99.642 |
| original38 | 100 | 43.967 | 149.877 | 52.060 |
| users100 | 100 | 720.602 | 3663.739 | 515.854 |
| phrases100 | 100 | 1729.286 | 2680.081 | 2731.231 |
| top100 | 100 | 1910.459 | 2952.679 | 3419.814 |
| google100 | 100 | 3133.687 | 11364.152 | 4749.237 |
| report-Q9-100 | 100 | 1239.606 | 4259.613 | 1403.812 |
| report-Q11-100 | 100 | 300.630 | 867.136 | 258.458 |
| report-Q14-100 | 100 | 2832.172 | 5180.217 | 2497.842 |
| report-Q15-100 | 100 | 2523.927 | 4710.863 | 2012.218 |
| join-taxi | 13 | 160.168 | 257.580 | 144.894 |
| join-taxi-multi | 13 | 226.600 | 328.012 | 225.450 |
| join-taxi-groups | 13 | 220.700 | 395.337 | 277.806 |
| join-lineitem | 13 | 503.529 | 1039.438 | 583.433 |
| join-lineitem-groups | 13 | 827.525 | 1250.335 | 777.110 |
| join-clickbench | 101 | 498.503 | 1400.871 | 601.138 |
| join-supplier1 | 11 | 51.579 | 126.167 | 61.054 |
| join-nation1 | 11 | 50.784 | 154.951 | 97.693 |
| join-supplier10 | 11 | 763.438 | 1889.824 | 865.245 |
| join-nation10 | 11 | 718.261 | 2297.739 | 1279.810 |
| join-small | 9 | 14.532 | 112.587 | 47.359 |
| join-small-groups | 9 | 16.489 | 119.449 | 68.885 |
| join-random | 9 | 18.759 | 156.351 | 49.198 |
| join-random-groups | 9 | 22.918 | 181.811 | 77.489 |
| join-ordered | 9 | 19.371 | 134.450 | 50.029 |
| join-ordered-groups | 9 | 32.993 | 204.847 | 123.549 |
| join-miss | 9 | 19.849 | 147.103 | 40.834 |
| join-miss-groups | 9 | 49.144 | 161.508 | 54.707 |

### Public command control · 8 CPUs · 8 rounds

| Query | Files | ZeroDuck | DuckDB | Iceblood | ./zeroduck |
|---|---:|---:|---:|---:|---:|
| taxi | 12 | 12.713 | 71.482 | 26.749 | 28.574 |
| regions | 8 | 4.708 | 45.425 | 15.367 | 17.092 |
| lineitem | 12 | 56.340 | 185.688 | 102.111 | 73.396 |
| adcount | 100 | 3.723 | 102.070 | 13.539 | 121.191 |
| adgroups | 100 | 3.001 | 103.623 | 14.982 | 120.542 |
| URL | 8 | 10.094 | 95.802 | 56.344 | 23.080 |
| Title | 8 | 41.630 | 137.337 | 107.299 | 52.156 |
| MobilePhoneModel | 8 | 0.727 | 31.590 | 6.464 | 11.138 |
| original37 | 100 | 28.412 | 139.989 | 36.346 | 159.629 |
| original38 | 100 | 12.975 | 118.495 | 25.038 | 132.570 |
| users100 | 100 | 121.952 | 445.043 | 100.996 | 241.014 |
| phrases100 | 100 | 327.111 | 670.540 | 618.883 | 462.394 |
| top100 | 100 | 425.298 | 791.941 | 612.060 | 584.448 |
| google100 | 100 | 464.253 | 1560.576 | 667.302 | 607.846 |
| report-Q9-100 | 100 | 287.939 | 733.668 | 320.997 | 489.052 |
| report-Q11-100 | 100 | 55.181 | 249.947 | 85.085 | 186.085 |
| report-Q14-100 | 100 | 448.374 | 1351.668 | 525.067 | 714.975 |
| report-Q15-100 | 100 | 512.004 | 985.068 | 421.967 | 641.095 |
| join-taxi | 13 | 20.719 | 71.421 | 27.797 | 35.928 |
| join-taxi-multi | 13 | 33.210 | 80.835 | 41.207 | 48.805 |
| join-taxi-groups | 13 | 39.411 | 123.515 | 68.205 | 58.544 |
| join-lineitem | 13 | 79.795 | 218.116 | 113.183 | 93.137 |
| join-lineitem-groups | 13 | 132.312 | 239.851 | 136.371 | 150.510 |
| join-clickbench | 101 | 72.064 | 311.440 | 117.394 | 192.621 |
| join-supplier1 | 11 | 9.112 | 54.814 | 18.671 | 23.916 |
| join-nation1 | 11 | 9.165 | 60.133 | 24.461 | 23.617 |
| join-supplier10 | 11 | 105.673 | 328.331 | 143.175 | 120.128 |
| join-nation10 | 11 | 120.223 | 386.148 | 209.501 | 132.331 |
| join-small | 9 | 3.174 | 56.071 | 15.820 | 18.712 |
| join-small-groups | 9 | 3.781 | 54.628 | 19.540 | 17.439 |
| join-random | 9 | 6.936 | 62.815 | 17.593 | 19.335 |
| join-random-groups | 9 | 8.637 | 68.025 | 22.935 | 22.535 |
| join-ordered | 9 | 6.372 | 54.089 | 15.883 | 19.412 |
| join-ordered-groups | 9 | 10.874 | 70.885 | 29.394 | 23.204 |
| join-miss | 9 | 6.924 | 58.246 | 16.632 | 20.217 |
| join-miss-groups | 9 | 12.012 | 64.664 | 18.724 | 24.754 |

### Additional scans · 8 CPUs · 6 rounds

| Query | Files | ZeroDuck | DuckDB | Iceblood |
|---|---:|---:|---:|---:|
| check-os | 8 | 33.443 | 91.161 | 43.081 |
| check-agent | 8 | 24.487 | 87.942 | 43.003 |
| check-language | 8 | 23.823 | 114.216 | 60.719 |
| check-source | 8 | 8.305 | 46.040 | 20.194 |
| check-visitors | 8 | 193.626 | 579.766 | 321.411 |
| check-country | 8 | 32.359 | 79.535 | 28.176 |
| check-minor | 8 | 35.417 | 82.990 | 35.231 |
| check-pages | 8 | 118.027 | 225.984 | 163.655 |
| check-original | 8 | 81.049 | 151.396 | 122.312 |
| check-titles | 8 | 89.919 | 181.350 | 210.319 |
| check-campaign | 8 | 1.643 | 34.958 | 10.702 |
| check-ip | 8 | 10.870 | 62.920 | 17.487 |
| check-referer | 8 | 29.264 | 144.571 | 133.963 |
| check-prefix | 8 | 7.441 | 112.328 | 137.101 |
