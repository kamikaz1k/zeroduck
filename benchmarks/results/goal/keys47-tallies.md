## Byte lookups by probe range

Counts per run averaged across repetitions. The diagnostic reader checks every result against DuckDB. The second range combines two blocks of four million slots each. A tag match still needs exact length and byte comparison. A lost publication causes one more probe. These counters are collected separately from latency.

| Case | Reader | Runs | Lookups | New keys | Probes per lookup | Past first four | Past eight | Wrong tag | Wrong length | Different bytes | Lost races |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| short-be3-exact | count-tags | 3 | 130,583 | 16,387 | 1.00 | 0.0% | 0.00% | 0 | 0 | 0 | 10 |
| short-collisions-exact | count-tags | 3 | 66,471 | 97 | 52.71 | 95.9% | 91.85% | 0 | 0 | 3,437,230 | 2 |
| self-hot-group | count-tags | 3 | 4,000,000 | 1,024 | 1.00 | 0.0% | 0.00% | 0 | 0 | 0 | 2 |
| self-dict-group | count-tags | 3 | 32,768 | 1,024 | 1.00 | 0.0% | 0.00% | 0 | 0 | 0 | 6 |
| self-many-group | count-tags | 3 | 4,000,000 | 499,819 | 1.24 | 4.2% | 0.01% | 576,931 | 0 | 371,205 | 11 |
| self-spread-group | count-tags | 3 | 4,000,000 | 1,024 | 1.00 | 0.0% | 0.00% | 0 | 0 | 0 | 2 |
| exact-Title-8 | count-tags | 3 | 5,322,694 | 1,357,763 | 1.11 | 0.3% | 0.00% | 585,048 | 19,351 | 86 | 3 |
| exact-URL-8 | count-tags | 3 | 7,511,710 | 2,266,416 | 1.32 | 2.2% | 0.00% | 2,334,575 | 73,688 | 601 | 3 |
| exact-Referer-8 | count-tags | 3 | 6,649,205 | 2,346,024 | 1.32 | 2.2% | 0.00% | 2,088,008 | 71,188 | 403 | 4 |
| phrases8 | count-tags | 3 | 999,596 | 725,148 | 1.10 | 0.1% | 0.00% | 92,060 | 2,981 | 57 | 2 |
| top8 | count-tags | 3 | 999,512 | 725,147 | 1.09 | 0.1% | 0.00% | 91,669 | 2,961 | 58 | 1 |
| phrases100 | count-tags | 3 | 10,690,705 | 6,019,103 | 2.49 | 24.7% | 0.31% | 15,475,922 | 496,051 | 7,479 | 5 |
| top100 | count-tags | 3 | 10,689,790 | 6,019,102 | 2.50 | 24.8% | 0.31% | 15,516,100 | 497,850 | 7,376 | 6 |
| report-Q14-100 | count-tags | 3 | 10,689,790 | 6,019,102 | 2.53 | 25.3% | 0.31% | 15,864,136 | 507,704 | 7,587 | 7 |
| report-Q15-100 | count-tags | 3 | 10,689,790 | 6,019,102 | 2.54 | 25.4% | 0.31% | 15,908,447 | 508,860 | 7,695 | 5 |
| large-8-exact | count-tags | 3 | 8,389,128 | 8,388,618 | 3.72 | 50.3% | 2.33% | 22,122,218 | 0 | 657,991 | 15 |
| large-17-exact | count-tags | 3 | 17,826,897 | 17,825,802 | 6.22 | 76.5% | 31.56% | 89,720,201 | 2 | 3,366,661 | 20 |
| large-27-exact | count-tags | 3 | 28,313,307 | 28,311,562 | 9.70 | 85.2% | 55.68% | 233,210,245 | 2 | 13,237,810 | 41 |

| Case | Reader | Range | Probes | Rejected by tag | Tags equal | Lengths equal | Existing hits | New keys | Lost races |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| short-be3-exact | count-tags | 1 | 130,593 | 0 | 114,196 | 114,196 | 114,196 | 16,387 | 10 |
| short-be3-exact | count-tags | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| short-be3-exact | count-tags | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| short-collisions-exact | count-tags | 1 | 261,824 | 0 | 261,820 | 261,820 | 2,704 | 4 | 0 |
| short-collisions-exact | count-tags | 2 | 250,990 | 0 | 250,986 | 250,986 | 2,706 | 4 | 0 |
| short-collisions-exact | count-tags | 3 | 2,990,890 | 0 | 2,990,799 | 2,990,799 | 60,964 | 89 | 2 |
| self-hot-group | count-tags | 1 | 4,000,002 | 0 | 3,998,976 | 3,998,976 | 3,998,976 | 1,024 | 2 |
| self-hot-group | count-tags | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| self-hot-group | count-tags | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| self-dict-group | count-tags | 1 | 32,774 | 0 | 31,744 | 31,744 | 31,744 | 1,024 | 6 |
| self-dict-group | count-tags | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| self-dict-group | count-tags | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| self-many-group | count-tags | 1 | 4,755,765 | 551,884 | 3,727,418 | 3,727,418 | 3,357,521 | 476,455 | 8 |
| self-many-group | count-tags | 2 | 191,758 | 25,008 | 143,472 | 143,472 | 142,166 | 23,275 | 3 |
| self-many-group | count-tags | 3 | 624 | 39 | 496 | 496 | 493 | 89 | 0 |
| self-spread-group | count-tags | 1 | 4,000,002 | 0 | 3,998,976 | 3,998,976 | 3,998,976 | 1,024 | 2 |
| self-spread-group | count-tags | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| self-spread-group | count-tags | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| exact-Title-8 | count-tags | 1 | 5,911,819 | 584,278 | 3,978,821 | 3,959,504 | 3,959,418 | 1,348,718 | 3 |
| exact-Title-8 | count-tags | 2 | 15,363 | 771 | 5,547 | 5,513 | 5,513 | 9,045 | 0 |
| exact-Title-8 | count-tags | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| exact-URL-8 | count-tags | 1 | 9,739,782 | 2,318,239 | 5,233,347 | 5,160,228 | 5,159,631 | 2,188,193 | 3 |
| exact-URL-8 | count-tags | 2 | 180,774 | 16,335 | 86,228 | 85,659 | 85,656 | 78,210 | 0 |
| exact-URL-8 | count-tags | 3 | 21 | 1 | 7 | 7 | 7 | 13 | 0 |
| exact-Referer-8 | count-tags | 1 | 8,644,870 | 2,071,542 | 4,317,306 | 4,246,619 | 4,246,218 | 2,256,018 | 4 |
| exact-Referer-8 | count-tags | 2 | 163,921 | 16,464 | 57,464 | 56,963 | 56,961 | 89,994 | 0 |
| exact-Referer-8 | count-tags | 3 | 17 | 2 | 2 | 2 | 2 | 12 | 0 |
| phrases8 | count-tags | 1 | 1,094,104 | 92,044 | 277,403 | 274,422 | 274,365 | 724,656 | 2 |
| phrases8 | count-tags | 2 | 591 | 16 | 83 | 83 | 83 | 492 | 0 |
| phrases8 | count-tags | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| top8 | count-tags | 1 | 1,093,624 | 91,653 | 277,308 | 274,347 | 274,289 | 724,662 | 1 |
| top8 | count-tags | 2 | 576 | 16 | 76 | 76 | 76 | 485 | 0 |
| top8 | count-tags | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| phrases100 | count-tags | 1 | 22,992,000 | 14,474,083 | 4,538,102 | 4,074,589 | 4,067,472 | 3,979,812 | 4 |
| phrases100 | count-tags | 2 | 3,639,545 | 996,263 | 632,395 | 600,045 | 599,687 | 2,010,886 | 1 |
| phrases100 | count-tags | 3 | 38,617 | 5,575 | 4,636 | 4,447 | 4,443 | 28,405 | 0 |
| top100 | count-tags | 1 | 23,026,257 | 14,513,662 | 4,532,793 | 4,067,451 | 4,060,439 | 3,979,797 | 5 |
| top100 | count-tags | 2 | 3,646,154 | 996,832 | 638,423 | 606,100 | 605,740 | 2,010,898 | 1 |
| top100 | count-tags | 3 | 38,712 | 5,607 | 4,698 | 4,513 | 4,509 | 28,407 | 0 |
| report-Q14-100 | count-tags | 1 | 23,319,519 | 14,852,654 | 4,487,103 | 4,012,106 | 4,004,870 | 3,979,757 | 6 |
| report-Q14-100 | count-tags | 2 | 3,710,739 | 1,005,857 | 694,060 | 661,558 | 661,212 | 2,010,821 | 1 |
| report-Q14-100 | count-tags | 3 | 38,966 | 5,625 | 4,816 | 4,611 | 4,606 | 28,524 | 0 |
| report-Q15-100 | count-tags | 1 | 23,353,607 | 14,895,357 | 4,478,488 | 4,002,410 | 3,995,072 | 3,979,758 | 5 |
| report-Q15-100 | count-tags | 2 | 3,722,355 | 1,007,510 | 703,975 | 671,400 | 671,047 | 2,010,870 | 0 |
| report-Q15-100 | count-tags | 3 | 38,834 | 5,581 | 4,780 | 4,574 | 4,570 | 28,474 | 0 |
| large-8-exact | count-tags | 1 | 23,939,229 | 19,203,631 | 569,988 | 569,988 | 0 | 4,165,598 | 12 |
| large-8-exact | count-tags | 2 | 6,982,571 | 2,868,204 | 87,128 | 87,128 | 486 | 4,027,236 | 2 |
| large-8-exact | count-tags | 3 | 247,552 | 50,383 | 1,385 | 1,385 | 24 | 195,784 | 0 |
| large-17-exact | count-tags | 1 | 61,644,387 | 55,446,122 | 2,004,022 | 2,004,022 | 39 | 4,194,233 | 10 |
| large-17-exact | count-tags | 2 | 37,781,555 | 28,605,992 | 1,170,931 | 1,170,929 | 1,005 | 8,004,625 | 7 |
| large-17-exact | count-tags | 3 | 11,487,839 | 5,668,087 | 192,805 | 192,805 | 51 | 5,626,944 | 3 |
| large-27-exact | count-tags | 1 | 103,596,467 | 93,822,119 | 5,580,044 | 5,580,044 | 0 | 4,194,292 | 11 |
| large-27-exact | count-tags | 2 | 79,273,580 | 66,078,434 | 4,841,434 | 4,841,432 | 1,404 | 8,353,703 | 9 |
| large-27-exact | count-tags | 3 | 91,891,357 | 73,309,692 | 2,818,078 | 2,818,078 | 341 | 15,763,567 | 20 |

[Per-worker data](keys47-tallies.csv) · [Query and program checksums](keys47-tallies.err)
