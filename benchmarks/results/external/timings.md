# Native SQL spill measurements

All times in milliseconds. See the [methods, inputs and limits](README.md).
A dash in the previous reader column means an explicit refusal.
Forced spill bypasses the in-memory attempt. The archive and startup use automatic mode only.

## Cold startup on one CPU, 24 rounds

| Case | Previous | ZeroDuck | Forced spill | DuckDB | Iceblood |
| --- | ---: | ---: | ---: | ---: | ---: |
| To first open | 0.2789 | 0.2854 | – | 43.8409 | 13.2793 |
| To exit | 0.7403 | 0.7439 | – | 49.0821 | 18.7743 |

## Selected capacity cases, 8 or 10 rounds per engine

| Case | Previous | ZeroDuck | Forced spill | DuckDB | Iceblood |
| --- | ---: | ---: | ---: | ---: | ---: |
| probe-4096 | 6.0425 | 5.9363 | 1.2659 | 29.5601 | 4.0595 |
| probe-4097 | – | 7.0754 | 1.0905 | 28.7441 | 3.6874 |
| fit | 43.8007 | 43.6063 | 26.4776 | 41.1334 | 13.2566 |
| producer | – | 35.3972 | 26.0332 | 39.0955 | 13.6809 |
| union | – | 55.3620 | 26.3880 | 35.9740 | 13.6383 |
| label-pages | 2.3896 | 2.3744 | 77.9604 | 43.8776 | 4.8709 |
| million | – | 452.0976 | 346.9071 | 87.7823 | 68.2339 |
| million-scalar | 12.6046 | 13.3660 | 213.8753 | 55.7641 | 14.0775 |

## Large physical checks, one observation per engine

| Case | Previous | ZeroDuck | Forced spill | DuckDB | Iceblood |
| --- | ---: | ---: | ---: | ---: | ---: |
| distinct-68m | – | 10,226.0813 | 8,971.6639 | 1,535.8167 | 610.8819 |
| permuted-68m | – | 9,646.5683 | 10,270.4782 | 1,892.4574 | 462.4453 |
| wide-160k | – | 4,209.5906 | 3,236.5710 | 518.6295 | 267.8921 |

## Local Linux filesystem output

Median MiB charged by wait4, including result output. This is neither peak scratch nor a device write counter.

| Case | Previous | ZeroDuck | Forced spill | DuckDB | Iceblood |
| --- | ---: | ---: | ---: | ---: | ---: |
| probe-4096 | 0.0039 | 0.0039 | 0.0391 | 0.0039 | 0.0078 |
| probe-4097 | – | 0.0391 | 0.0391 | 0.0039 | 0.0078 |
| fit | 0.0039 | 0.0039 | 2.1367 | 0.0039 | 0.0078 |
| producer | – | 2.1367 | 2.1367 | 0.0039 | 0.0078 |
| union | – | 2.1367 | 2.1367 | 0.0039 | 0.0078 |
| label-pages | 0.0312 | 0.0312 | 51.5977 | 0.0312 | 0.0352 |
| million | – | 34.0117 | 34.0117 | 0.0039 | 0.0078 |
| million-scalar | 0.0039 | 0.0039 | 16.0078 | 0.0039 | 0.0078 |
| distinct-68m | – | 520.7578 | 520.7383 | 0.0039 | 0.0312 |
| permuted-68m | – | 520.7383 | 520.7305 | 0.0039 | 0.0312 |
| wide-160k | – | 942.9297 | 942.9297 | 0.0039 | 0.0312 |

## Archive, 8 rounds per engine and query

| Case | Previous | ZeroDuck | Forced spill | DuckDB | Iceblood |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sum of medians · all | 6,196.1828 | 6,202.3978 | – | 18,719.7625 | 8,580.4543 |
| Sum of medians · single | 5,077.4679 | 5,041.8341 | – | 15,183.2863 | 6,919.9515 |
| Sum of medians · join | 1,118.7149 | 1,160.5636 | – | 3,536.4761 | 1,660.5029 |
| taxi | 19.2947 | 19.4915 | – | 84.3818 | 32.9487 |
| regions | 7.8385 | 7.7844 | – | 45.8240 | 14.0589 |
| lineitem | 95.3898 | 94.0252 | – | 309.2309 | 149.1386 |
| adcount | 6.6046 | 6.0428 | – | 136.0251 | 14.5317 |
| adgroups | 5.7737 | 5.4735 | – | 145.8656 | 23.5102 |
| URL | 14.6683 | 14.2600 | – | 139.2977 | 91.0066 |
| Title | 60.8501 | 60.9670 | – | 201.3370 | 155.3862 |
| MobilePhoneModel | 1.0655 | 1.1337 | – | 35.2705 | 6.2835 |
| original37 | 38.2313 | 37.2408 | – | 172.4915 | 39.0068 |
| original38 | 19.0428 | 17.7219 | – | 129.5677 | 27.4640 |
| users100 | 187.4383 | 191.4255 | – | 875.6043 | 177.3496 |
| phrases100 | 600.8303 | 544.2365 | – | 991.6045 | 961.0277 |
| top100 | 522.6315 | 511.1121 | – | 1,229.2008 | 838.8110 |
| google100 | 934.0416 | 997.6409 | – | 3,904.3485 | 1,731.4818 |
| report-Q9-100 | 431.2692 | 509.2125 | – | 1,069.6969 | 465.8445 |
| report-Q11-100 | 90.5371 | 94.8400 | – | 332.0304 | 116.9219 |
| report-Q14-100 | 1,158.0420 | 1,109.5376 | – | 3,122.7571 | 1,265.9095 |
| report-Q15-100 | 883.9187 | 819.6883 | – | 2,258.7521 | 809.2703 |
| join-taxi | 39.4068 | 38.2133 | – | 109.7499 | 42.6569 |
| join-taxi-multi | 65.1561 | 64.2603 | – | 149.9087 | 85.1198 |
| join-taxi-groups | 61.0783 | 60.9049 | – | 151.3076 | 83.2436 |
| join-lineitem | 125.1254 | 129.7968 | – | 334.5467 | 201.4281 |
| join-lineitem-groups | 209.4627 | 219.2391 | – | 370.9973 | 205.1408 |
| join-clickbench | 128.2055 | 125.6368 | – | 443.7857 | 154.2387 |
| join-supplier1 | 14.3982 | 14.5641 | – | 63.4712 | 22.0133 |
| join-nation1 | 14.5165 | 14.4249 | – | 71.2328 | 31.4893 |
| join-supplier10 | 200.7043 | 218.6428 | – | 619.0873 | 264.2574 |
| join-nation10 | 183.6441 | 199.3962 | – | 647.4295 | 380.5541 |
| join-small | 4.7256 | 4.7764 | – | 59.3898 | 17.5417 |
| join-small-groups | 4.9263 | 4.9147 | – | 57.7136 | 24.0731 |
| join-random | 9.1006 | 9.7343 | – | 85.0640 | 22.7736 |
| join-random-groups | 11.0299 | 10.3686 | – | 80.8463 | 27.8580 |
| join-ordered | 8.2902 | 8.1641 | – | 62.3312 | 18.7485 |
| join-ordered-groups | 13.6774 | 12.6870 | – | 85.0684 | 40.1744 |
| join-miss | 8.9199 | 8.3884 | – | 72.6518 | 17.2206 |
| join-miss-groups | 16.3473 | 16.4508 | – | 71.8943 | 21.9710 |

## Follow-up, 32 rounds on each case with a slowdown above 7% in either pass

| Case | Previous | ZeroDuck | Forced spill | DuckDB | Iceblood |
| --- | ---: | ---: | ---: | ---: | ---: |
| MobilePhoneModel | 1.1153 | 1.1446 | – | 37.2568 | 6.6295 |
| top100 | 505.0354 | 498.3998 | – | 995.5590 | 785.8251 |
| report-Q9-100 | 367.5713 | 367.0484 | – | 871.9885 | 388.6832 |
| join-supplier10 | 181.6041 | 186.7789 | – | 545.7717 | 244.4998 |
| join-nation10 | 190.9145 | 187.6372 | – | 625.9180 | 345.4875 |

Changes relative to the previous build. Positive values took more time.

| Case | Diagnostic elapsed | Archive elapsed | Follow-up elapsed | Follow-up CPU |
| --- | ---: | ---: | ---: | ---: |
| MobilePhoneModel | +7.18% | +6.40% | +2.62% | -1.52% |
| top100 | +8.70% | -2.20% | -1.31% | -1.55% |
| report-Q9-100 | -2.50% | +18.07% | -0.14% | -0.39% |
| join-supplier10 | -2.81% | +8.94% | +2.85% | +3.07% |
| join-nation10 | +5.25% | +8.58% | -1.72% | -1.47% |

## Diagnostic recording

The guest emitted every result before the host reported a shell warning.
The archive above is a separate clean run. These diagnostic values never enter its totals.

## First run only

| Case | Previous | ZeroDuck | Forced spill | DuckDB | Iceblood |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sum of medians | 5,929.5904 | 5,606.5574 | – | 16,436.1619 | 7,369.1523 |
| taxi | 20.5081 | 19.3768 | – | 86.2711 | 34.5611 |
| regions | 7.3751 | 7.6061 | – | 44.5427 | 13.0302 |
| lineitem | 85.9160 | 82.3089 | – | 260.5541 | 129.0284 |
| adcount | 6.7353 | 6.5554 | – | 144.9488 | 17.7966 |
| adgroups | 4.9752 | 4.9946 | – | 133.2032 | 16.3465 |
| URL | 13.6747 | 12.9166 | – | 155.3109 | 98.3141 |
| Title | 58.6937 | 59.7063 | – | 182.3723 | 146.3297 |
| MobilePhoneModel | 1.0788 | 1.1562 | – | 36.1542 | 6.7828 |
| original37 | 37.1148 | 35.4136 | – | 145.9343 | 36.5567 |
| original38 | 17.6220 | 17.3408 | – | 114.5166 | 23.7660 |
| users100 | 172.0428 | 182.8013 | – | 735.2657 | 138.6147 |
| phrases100 | 583.8395 | 505.4452 | – | 1,193.6071 | 921.4899 |
| top100 | 481.7636 | 523.6871 | – | 1,015.5980 | 842.0049 |
| google100 | 1,104.6245 | 976.5639 | – | 3,296.2413 | 1,223.2235 |
| report-Q9-100 | 403.5045 | 393.4006 | – | 932.1051 | 455.4086 |
| report-Q11-100 | 84.5029 | 88.7969 | – | 316.5122 | 109.3528 |
| report-Q14-100 | 966.8345 | 916.3276 | – | 2,663.4746 | 911.7428 |
| report-Q15-100 | 783.1176 | 676.8359 | – | 1,619.8781 | 705.2898 |
| join-taxi | 36.8048 | 36.5963 | – | 98.9522 | 37.9425 |
| join-taxi-multi | 61.3708 | 59.2031 | – | 115.2547 | 66.8184 |
| join-taxi-groups | 59.4688 | 58.6621 | – | 140.8255 | 84.9529 |
| join-lineitem | 115.8524 | 119.3134 | – | 292.3221 | 149.7028 |
| join-lineitem-groups | 207.7783 | 204.2797 | – | 349.0995 | 195.9940 |
| join-clickbench | 127.8941 | 125.4276 | – | 468.5081 | 161.7059 |
| join-supplier1 | 14.5101 | 14.7793 | – | 64.8465 | 21.6989 |
| join-nation1 | 14.6356 | 14.7155 | – | 72.8055 | 32.0548 |
| join-supplier10 | 196.1110 | 190.6092 | – | 536.5617 | 252.1721 |
| join-nation10 | 188.6121 | 198.5165 | – | 673.7747 | 354.6953 |
| join-small | 5.1686 | 5.2764 | – | 59.0562 | 18.8934 |
| join-small-groups | 4.9812 | 5.3135 | – | 57.7489 | 23.2282 |
| join-random | 8.0379 | 7.9424 | – | 69.2355 | 18.7624 |
| join-random-groups | 10.3534 | 9.8106 | – | 77.7925 | 26.8822 |
| join-ordered | 8.1887 | 8.3180 | – | 69.4866 | 20.1856 |
| join-ordered-groups | 12.0851 | 12.1665 | – | 81.0240 | 37.5842 |
| join-miss | 8.1058 | 8.2531 | – | 63.3119 | 16.8016 |
| join-miss-groups | 15.7081 | 16.1403 | – | 69.0652 | 19.4379 |
