# Direct SQL performance on Linux ARM64

All values are median milliseconds to a complete answer unless labelled otherwise. The 36 original queries use 16 rounds each. Earlier diagnostic runs stay separate. The [method and limitations](README.md) cover the controls, preflight and CPU budgets.

## Original workload

| Sum of medians | Previous | ZeroDuck | DuckDB | Iceblood |
|---|---:|---:|---:|---:|
| 18 single tables | 4,546.39 | 4,348.94 | 12,953.09 | 6,277.99 |
| 18 joins | 1,062.25 | 1,064.50 | 3,235.87 | 1,489.75 |
| All 36 | 5,608.64 | 5,413.44 | 16,188.96 | 7,767.74 |

For each timed query that the previous reader could answer, we checked whether both cycles of the balanced schedule showed over 4% higher paired median elapsed and CPU time. This is a review threshold. Smaller or less consistent changes can still matter.

Cases to review include archive / join-miss-groups.

## Follow-up on missed matches

Each of 96 balanced rounds includes two byte-identical copies per ZeroDuck build and one run of each reference. Times pool both copies. Paired changes compare their geometric means within each round, then take the median across rounds. Positive means slower. The last two columns measure the median elapsed gap between copies of the same build. These trials stay separate from the original 36.

| Query | Previous | ZeroDuck | DuckDB | Iceblood | Paired wall | Paired CPU | Previous gap | ZeroDuck gap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| join-random-groups | 9.821 | 9.774 | 80.941 | 26.860 | -0.83% | -0.51% | 5.90% | 5.62% |
| join-miss | 7.727 | 7.730 | 59.828 | 14.764 | +0.23% | -0.04% | 3.37% | 3.47% |
| join-miss-groups | 15.627 | 15.716 | 67.112 | 19.256 | +0.18% | +0.04% | 3.58% | 4.25% |

## Cold start and first answer

One CPU and 24 fresh processes per cell. Startup ends at the first Parquet open. First answer includes process exit. Linux page residency was checked before each launch.

| Probe | ZeroDuck | DuckDB | Iceblood | ZeroDuck shell |
|---|---:|---:|---:|---:|
| Resident pages startup | 0.147 | 22.524 | 1.652 | 3.874 |
| Resident pages first answer | 0.540 | 27.215 | 2.892 | 4.319 |
| Cold startup | 0.284 | 43.978 | 13.763 | 4.317 |
| Cold first answer | 0.753 | 49.400 | 19.577 | 4.849 |

## Grouped counts

Paired columns show the median within-round change relative to the previous reader. Positive means slower.
Refused means the prior reader returned status 2 and no rows. Only successful cases are timed.

| Query | Rounds | Previous | ZeroDuck | General | DuckDB | Iceblood | Paired wall | Paired CPU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| stride-1/10 | 20 | 2.180 | 1.433 | 1.499 | 31.282 | 4.485 | -30.92% | -27.41% |
| stride-4294967296/10 | 20 | 115.718 | 15.802 | 16.099 | 30.671 | 4.602 | -86.55% | -88.73% |
| rank-131071-null/10 | 20 | 51.321 | 46.157 | 44.107 | 36.204 | 9.752 | -9.73% | -6.10% |
| rank-131072/all | 20 | 88.208 | 85.022 | 84.125 | 63.587 | 15.720 | -8.28% | -3.97% |
| merge/17 | 16 | refused | 50.803 | 52.810 | 35.572 | 9.085 | — | — |
| worker/10 | 16 | refused | 37.977 | 38.056 | 38.534 | 8.845 | — | — |
| restart/all | 16 | refused | 45.538 | 45.301 | 63.827 | 19.447 | — | — |
| signed-mix/10 | 20 | 19.599 | 15.172 | 15.213 | 31.151 | 5.555 | -20.83% | -20.20% |
| locality-64-1 | 20 | 2.044 | 2.023 | 2.441 | 35.036 | 6.451 | +5.76% | -2.47% |
| locality-8192-1 | 20 | 10.088 | 7.888 | 8.718 | 44.091 | 12.196 | -23.30% | -21.55% |
| locality-65536-1 | 20 | 59.604 | 40.217 | 39.539 | 56.221 | 18.015 | -33.47% | -32.09% |
| locality-256-1 | 20 | 0.896 | 0.837 | 2.655 | 37.596 | 5.981 | -2.43% | -8.15% |
| locality-257-1 | 20 | 2.623 | 2.469 | 2.509 | 34.759 | 5.722 | +5.05% | +4.98% |
| locality-4096-2147483648 | 20 | 192.417 | 26.709 | 25.721 | 31.536 | 5.548 | -86.17% | -84.97% |
| adgroups | 20 | 4.832 | 4.798 | 29.349 | 134.812 | 14.197 | +0.09% | +0.51% |
| adcount | 20 | 5.792 | 5.710 | 35.829 | 135.483 | 13.627 | -0.14% | +0.42% |

## Join strategies

Paired columns show the median within-round change relative to the previous reader. Positive means slower.
Refused means the prior reader returned status 2 and no rows. Only successful cases are timed.

| Query | Rounds | Previous | ZeroDuck | General | Shared lookup | DuckDB | Iceblood | Paired wall | Paired CPU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| build-cap/groups | 24 | 6.254 | 6.202 | 18.363 | 6.276 | 35.817 | 8.517 | -0.47% | +3.15% |
| build-next/groups | 20 | refused | 14.922 | 28.492 | 15.422 | 37.236 | 9.036 | — | — |
| output-next/groups-3 | 20 | refused | 93.863 | 92.557 | 93.088 | 42.470 | 5.910 | — | — |
| records-next/groups | 20 | refused | 35.370 | 35.258 | 36.216 | 34.898 | 8.169 | — | — |
| many-labels/groups | 24 | 2.801 | 2.904 | 2.921 | 2.979 | 31.223 | 5.055 | +4.63% | +2.11% |
| join-nation10 | 24 | 185.207 | 186.660 | 399.476 | 210.998 | 609.932 | 341.434 | -0.66% | -0.55% |
| join-supplier10 | 24 | 174.598 | 175.669 | 398.239 | 215.312 | 514.208 | 227.926 | +0.41% | +0.20% |
| join-random-groups | 24 | 9.566 | 9.700 | 43.160 | 11.166 | 75.306 | 24.797 | -0.11% | -0.47% |
| join-taxi-groups | 24 | 57.383 | 57.523 | 57.344 | 57.285 | 139.838 | 75.937 | +0.09% | +0.18% |
| join-miss-groups | 24 | 15.536 | 15.577 | 50.052 | 19.779 | 67.575 | 19.441 | +1.16% | +0.24% |

## Original key spacing controls

Paired columns show the median within-round change relative to the previous reader. Positive means slower.

| Query | Rounds | Previous | ZeroDuck | General | Shared lookup | DuckDB | Iceblood | Paired wall | Paired CPU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| dense-16/scalar | 24 | 5.725 | 5.768 | 26.128 | 7.095 | 42.058 | 11.668 | -0.84% | +1.33% |
| dense-16/group | 24 | 6.809 | 6.724 | 28.280 | 8.035 | 43.347 | 13.010 | -0.44% | -0.48% |
| span131072-16/scalar | 24 | 6.073 | 6.177 | 26.235 | 7.409 | 37.753 | 11.903 | +0.67% | +0.80% |
| span131072-16/group | 24 | 6.633 | 6.811 | 27.045 | 7.748 | 38.975 | 11.496 | +3.25% | +1.79% |
| span131073-16/scalar | 24 | 7.214 | 7.134 | 26.828 | 7.178 | 37.689 | 11.993 | +1.63% | +0.24% |
| span131073-16/group | 24 | 7.733 | 8.016 | 29.635 | 7.653 | 40.963 | 13.653 | +1.86% | +4.26% |
| sparse-16/scalar | 24 | 8.532 | 8.490 | 28.222 | 8.665 | 41.587 | 14.472 | +1.18% | +1.28% |
| sparse-16/group | 24 | 8.995 | 8.991 | 30.044 | 9.152 | 43.916 | 16.154 | +1.29% | +1.20% |
| stride3-16/scalar | 24 | 8.022 | 7.925 | 26.939 | 8.021 | 36.743 | 11.515 | -1.46% | +0.77% |
| stride3-16/group | 24 | 8.373 | 8.410 | 28.446 | 8.521 | 38.720 | 11.743 | +0.94% | +2.19% |
| stride257-16/scalar | 24 | 7.789 | 7.845 | 27.126 | 7.939 | 41.005 | 16.040 | +4.14% | +3.15% |
| stride257-16/group | 24 | 8.799 | 8.653 | 28.952 | 8.620 | 43.080 | 15.013 | +1.73% | -1.69% |
| stride65535-16/scalar | 24 | 8.390 | 8.604 | 28.440 | 8.309 | 41.043 | 14.261 | +0.26% | +0.02% |
| stride65535-16/group | 24 | 9.069 | 8.780 | 28.493 | 8.853 | 42.031 | 14.491 | -2.25% | -1.96% |
| sorted-16/scalar | 24 | 8.261 | 8.222 | 27.004 | 8.273 | 40.211 | 14.176 | +1.05% | +0.53% |
| sorted-16/group | 24 | 8.672 | 8.878 | 28.324 | 8.586 | 41.320 | 14.243 | +1.99% | +0.98% |
| random-16/scalar | 24 | 8.306 | 8.273 | 27.485 | 8.204 | 40.404 | 14.290 | -1.63% | -0.36% |
| random-16/group | 24 | 8.762 | 8.703 | 28.499 | 8.669 | 41.942 | 14.342 | -1.77% | -1.19% |
| negative-16/scalar | 24 | 5.614 | 5.632 | 25.747 | 7.152 | 40.389 | 11.049 | -0.24% | +0.56% |
| negative-16/group | 24 | 6.511 | 6.541 | 28.678 | 7.578 | 43.677 | 11.578 | -1.27% | -0.25% |
| positive-16/scalar | 24 | 5.858 | 5.893 | 27.237 | 7.514 | 41.253 | 11.168 | -0.10% | -1.80% |
| positive-16/group | 24 | 6.518 | 6.474 | 28.255 | 7.879 | 43.522 | 12.002 | -2.02% | -2.00% |

## Original queries and launch probe

Paired columns show the median within-round change relative to the previous reader. Positive means slower.

| Query | Rounds | Previous | ZeroDuck | DuckDB | Iceblood | Paired wall | Paired CPU |
|---|---:|---:|---:|---:|---:|---:|---:|
| startup | 16 | 0.478 | 0.489 | 31.606 | 4.269 | -3.92% | -2.69% |
| taxi | 16 | 19.612 | 19.516 | 88.664 | 33.504 | -0.52% | -0.36% |
| regions | 16 | 7.749 | 7.672 | 46.034 | 14.605 | +0.99% | +0.33% |
| lineitem | 16 | 91.254 | 86.823 | 271.347 | 161.728 | -1.61% | -1.57% |
| adcount | 16 | 6.758 | 6.682 | 150.826 | 18.962 | +1.80% | +0.59% |
| adgroups | 16 | 5.690 | 5.723 | 159.628 | 20.528 | +2.99% | +1.48% |
| URL | 16 | 14.339 | 13.896 | 126.268 | 89.864 | -0.52% | -0.29% |
| Title | 16 | 57.061 | 56.943 | 174.902 | 140.182 | -0.03% | -0.20% |
| MobilePhoneModel | 16 | 1.103 | 1.104 | 33.829 | 5.835 | -1.64% | +0.17% |
| original37 | 16 | 35.035 | 34.322 | 139.875 | 36.153 | +0.22% | -1.79% |
| original38 | 16 | 16.163 | 16.777 | 131.394 | 21.050 | -2.16% | +0.78% |
| users100 | 16 | 202.764 | 196.762 | 772.039 | 154.203 | +1.61% | +1.46% |
| phrases100 | 16 | 560.957 | 532.710 | 1,066.587 | 934.072 | +2.40% | +2.20% |
| top100 | 16 | 494.019 | 488.488 | 1,079.275 | 752.194 | -1.61% | -1.77% |
| google100 | 16 | 849.783 | 877.582 | 3,482.939 | 1,799.138 | -3.29% | -3.21% |
| report-Q9-100 | 16 | 451.814 | 410.639 | 951.124 | 444.136 | -5.01% | -2.30% |
| report-Q11-100 | 16 | 84.988 | 84.181 | 325.063 | 106.264 | -1.80% | -1.46% |
| report-Q14-100 | 16 | 806.456 | 756.259 | 2,275.806 | 855.470 | -1.92% | -3.32% |
| report-Q15-100 | 16 | 840.843 | 752.864 | 1,677.492 | 690.104 | -7.65% | -8.19% |
| join-taxi | 16 | 37.152 | 36.784 | 96.356 | 37.192 | -0.18% | -0.26% |
| join-taxi-multi | 16 | 59.595 | 58.765 | 119.067 | 66.468 | -0.13% | -0.83% |
| join-taxi-groups | 16 | 56.980 | 56.762 | 132.581 | 76.332 | -0.21% | +0.23% |
| join-lineitem | 16 | 119.729 | 115.185 | 276.955 | 145.343 | -0.48% | -0.57% |
| join-lineitem-groups | 16 | 207.198 | 206.962 | 350.862 | 199.710 | +0.02% | -0.10% |
| join-clickbench | 16 | 121.864 | 125.364 | 428.371 | 157.167 | +0.26% | +0.02% |
| join-supplier1 | 16 | 14.076 | 14.141 | 60.368 | 21.328 | -0.84% | -0.15% |
| join-nation1 | 16 | 14.434 | 14.716 | 69.736 | 32.645 | +1.97% | +0.28% |
| join-supplier10 | 16 | 175.250 | 176.638 | 521.405 | 232.125 | +1.08% | +1.42% |
| join-nation10 | 16 | 181.250 | 183.257 | 598.914 | 329.553 | +0.28% | +0.24% |
| join-small | 16 | 4.493 | 4.405 | 57.705 | 17.576 | -0.30% | +2.38% |
| join-small-groups | 16 | 4.742 | 4.952 | 57.261 | 22.789 | +3.12% | +0.84% |
| join-random | 16 | 8.336 | 8.464 | 72.158 | 20.018 | -1.43% | -0.11% |
| join-random-groups | 16 | 10.642 | 10.472 | 88.778 | 30.452 | +0.58% | +1.45% |
| join-ordered | 16 | 8.704 | 8.743 | 72.679 | 21.430 | -0.92% | -2.00% |
| join-ordered-groups | 16 | 12.557 | 12.624 | 84.927 | 38.689 | +3.16% | -2.01% |
| join-miss | 16 | 8.342 | 8.323 | 64.600 | 17.348 | -0.17% | +0.39% |
| join-miss-groups | 16 | 16.907 | 17.941 | 83.145 | 23.585 | +8.71% | +8.89% |

## Earlier prototype diagnostics

The following tables compare the previous reader with the first adaptive prototype, before moving the plan load out of the probe loop. The final build is measured above. Two additional 24-round runs covered initial slowdowns and two controls. The last two columns show the median within-round change in ZeroDuck elapsed and CPU time relative to the previous reader. Positive means slower.

| Query | Rounds | Previous | Prototype | DuckDB | Iceblood | Paired wall | Paired CPU |
|---|---:|---:|---:|---:|---:|---:|---:|
| regions | 48 | 7.983 | 7.971 | 48.894 | 16.136 | -3.20% | -0.57% |
| adgroups | 48 | 4.929 | 4.869 | 132.576 | 15.672 | -1.90% | -1.12% |
| adcount | 48 | 5.798 | 5.788 | 127.726 | 14.536 | -0.57% | -0.11% |
| MobilePhoneModel | 48 | 1.066 | 1.078 | 35.272 | 5.890 | -1.30% | +0.12% |
| google100 | 48 | 781.104 | 867.422 | 2,786.877 | 1,247.152 | +13.23% | +14.57% |
| report-Q14-100 | 48 | 719.570 | 764.139 | 2,160.255 | 747.335 | +3.03% | +3.46% |
| report-Q15-100 | 48 | 749.150 | 715.658 | 1,389.969 | 635.428 | +1.93% | +1.76% |
| join-taxi-multi | 48 | 57.784 | 57.897 | 119.031 | 63.575 | -0.13% | -0.31% |
| join-lineitem | 48 | 118.305 | 118.269 | 290.058 | 150.012 | +0.08% | +0.14% |
| join-small | 48 | 4.640 | 4.759 | 57.098 | 18.110 | +2.38% | +1.35% |
| join-ordered-groups | 48 | 12.277 | 12.288 | 80.026 | 38.572 | +1.80% | +1.37% |

## How much do identical binaries vary?

Each of 24 rounds includes two independent copies of each ZeroDuck build plus one run of each reference. Times pool both copies. Change compares the two builds using the geometric mean within each round and reports the median change. Positive means slower. Each gap is the median excess of the slower copy over the faster byte-identical copy. It describes variability, not a confidence bound.

| Query | Previous | Prototype | DuckDB | Iceblood | Change | Previous gap | Prototype gap |
|---|---:|---:|---:|---:|---:|---:|---:|
| adgroups | 5.529 | 5.677 | 154.613 | 21.651 | +2.39% | 12.56% | 20.81% |
| google100 | 843.804 | 826.689 | 3,059.548 | 1,177.391 | -4.89% | 31.81% | 23.16% |
| report-Q14-100 | 728.760 | 715.048 | 2,190.650 | 790.772 | +0.37% | 10.41% | 14.02% |
| join-supplier10 | 181.892 | 180.115 | 533.918 | 254.143 | -0.56% | 3.13% | 1.58% |

## Moving the plan load out of the fact loop

Forty rounds for all 22 key-spacing cases. Sum of per-query medians in milliseconds. Change is the geometric mean of median within-round final/prototype ratios, minus one.

| Time | Previous | Prototype | Final | DuckDB | Iceblood | Change | Final lower |
|---|---:|---:|---:|---:|---:|---:|---:|
| Wall | 169.067 | 170.238 | 168.279 | 927.060 | 286.826 | -1.21% | 17 / 22 |
| Cpu | 424.248 | 431.177 | 423.853 | 1,539.111 | 655.285 | -1.60% | 19 / 22 |
