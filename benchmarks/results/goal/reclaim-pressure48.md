# What changes when the reader keeps memory between queries?

Each comparison pairs two complete lists from the same block. Each reader has its own session. Times include shutdown after the second list. The reference appears first. A speedup above 1 means the second reader finished sooner. Resource differences are second minus first, so negative values mean less work. Each column uses the median of paired values. Guest cgroup counters cover every query call and exclude the final shutdown. These observations can include other guest activity and cannot alone establish that extra reads were caused by holding memory.

All replies and elapsed times count. Use the fault results here in place of the unfiltered fault columns in the original reports. A negative delta, more major faults than total faults or at least a billion faults in one call invalidates both fault counters for that call. Only those two columns require complete pairs of counter samples. No counter is replaced with zero.

## [14 queries](reclaimOther48.md)

Each direction has six independently started sessions per reader. The query order and seat pattern both reverse in B.

* Missing fault pair for `channel-hard`, [B block 2](reclaimOther48-b.csv), pass 2, Distinct campaigns. The time of 2.875 ms counts.

### Whole sessions

| Comparison | Wins | Speedup | Elapsed ms | CPU ms | Kernel ms | Read MiB | Faults | Major | Valid fault pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| duck → v47 · A | 6/6 | 1.919× | -1,100.83 | -7,951.8 | -201.9 | +0.0 | +637,027 | +0 | 6/6 |
| duck → v47 · B | 6/6 | 1.619× | -867.08 | -6,278.0 | +510.0 | +0.0 | +601,513 | +0 | 6/6 |
| duck → v47 · both | 12/12 | 1.707× | -981.06 | -6,974.8 | -30.3 | +0.0 | +620,186 | +0 | 12/12 |
| v47 → channel-fresh · A | 3/6 | 0.934× | +89.37 | +557.4 | +322.0 | +0.0 | -5,244 | +0 | 6/6 |
| v47 → channel-fresh · B | 4/6 | 1.104× | -129.09 | -994.0 | -417.9 | +0.0 | -4,064 | +0 | 6/6 |
| v47 → channel-fresh · both | 7/12 | 1.034× | -44.95 | -352.4 | -156.0 | +0.0 | -4,526 | +0 | 12/12 |
| channel-fresh → channel-hard · A | 5/6 | 1.147× | -195.73 | -1,337.8 | -791.9 | +0.0 | -502 | +0 | 6/6 |
| channel-fresh → channel-hard · B | 4/6 | 1.111× | -123.65 | -800.0 | -389.2 | +0.0 | -949 | +0 | 5/6 |
| channel-fresh → channel-hard · both | 9/12 | 1.132× | -158.49 | -1,073.1 | -520.3 | +0.0 | -949 | +0 | 11/12 |
| channel-hard → channel-keys · A | 3/6 | 1.049× | -61.13 | -362.9 | -108.7 | +0.0 | -358,509 | +0 | 6/6 |
| channel-hard → channel-keys · B | 3/6 | 0.983× | +22.89 | +338.3 | -55.6 | +0.0 | -358,610 | +0 | 5/6 |
| channel-hard → channel-keys · both | 6/12 | 1.006× | -4.36 | +3.0 | -85.6 | +0.0 | -358,610 | +0 | 11/12 |
| channel-hard → channel-free · A | 1/6 | 0.707× | +560.72 | +4,026.4 | +2,536.2 | +0.0 | -642 | +0 | 6/6 |
| channel-hard → channel-free · B | 1/6 | 0.838× | +228.74 | +1,766.3 | +1,104.8 | +0.0 | -592 | +0 | 5/6 |
| channel-hard → channel-free · both | 2/12 | 0.804× | +320.14 | +2,512.8 | +1,609.8 | +0.0 | -592 | +0 | 11/12 |
| channel-keys → channel-free · A | 1/6 | 0.627× | +743.52 | +5,095.3 | +2,968.4 | +0.0 | +357,782 | +0 | 6/6 |
| channel-keys → channel-free · B | 1/6 | 0.863× | +163.87 | +983.0 | +786.4 | +0.0 | +358,462 | +0 | 6/6 |
| channel-keys → channel-free · both | 2/12 | 0.806× | +274.52 | +1,685.3 | +1,243.0 | +0.0 | +358,096 | +0 | 12/12 |

### Influence of individual blocks

Each block contains two lists per reader. The central speedup uses all 12 block ratios. The range shows how much the median moves when leaving out each block in turn, always removing every engine in that block. B5 is the final reverse block, shown separately for both workloads. The host readings are whole-direction samples. They cannot attribute a delay to a specific process.

* [A host load](reclaimOther48-a-load.csv) ranged from 13.7 to 16.0 and ended at 14.8.
* [B host load](reclaimOther48-b-load.csv) ranged from 14.3 to 17.0 and ended at 17.0.

| Comparison | All | Leave one out | Without B5 | B5 alone | B5 reference ms | B5 second ms |
|---|---:|---:|---:|---:|---:|---:|
| duck → v47 | 1.707× | 1.694–1.720× | 1.720× | 1.694× | 1,986.99 | 1,173.28 |
| v47 → channel-fresh | 1.034× | 1.020–1.047× | 1.047× | 0.740× | 1,173.28 | 1,584.58 |
| channel-fresh → channel-hard | 1.132× | 1.118–1.146× | 1.118× | 1.410× | 1,584.58 | 1,123.68 |
| channel-hard → channel-keys | 1.006× | 0.980–1.032× | 1.032× | 0.934× | 1,123.68 | 1,203.04 |
| channel-hard → channel-free | 0.804× | 0.797–0.810× | 0.810× | 0.717× | 1,123.68 | 1,568.23 |
| channel-keys → channel-free | 0.806× | 0.767–0.845× | 0.845× | 0.767× | 1,203.04 | 1,568.23 |

### Guest read volume over two lists

| Reader | Sessions | Median MiB | Range MiB | Median major faults | Valid sessions | Calls with reads | Calls with major faults |
|---|---:|---:|---:|---:|---:|---:|---:|
| duck | 12 | 0.00 | 0.0–32.2 | 0 | 12/12 | 5/336 | 0/336 |
| v47 | 12 | 0.00 | 0.0–0.0 | 0 | 12/12 | 0/336 | 0/336 |
| channel-fresh | 12 | 0.00 | 0.0–0.0 | 0 | 12/12 | 0/336 | 0/336 |
| channel-keys | 12 | 0.00 | 0.0–0.0 | 0 | 12/12 | 0/336 | 0/336 |
| channel-free | 12 | 0.00 | 0.0–0.0 | 0 | 12/12 | 0/336 | 0/336 |
| channel-hard | 12 | 0.00 | 0.0–0.0 | 0 | 11/12 | 0/336 | 0/335 |

### Second list only · channel-hard → channel-keys

| Comparison | Wins | Speedup | Elapsed ms | CPU ms | Kernel ms | Read MiB | Faults | Major | Valid fault pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 4/12 | 0.716× | +7.63 | +3.0 | +1.8 | +0.0 | +4 | +0 | 12/12 |
| Users by agent | 6/12 | 1.009× | -0.11 | -1.1 | +9.3 | +0.0 | -2 | +0 | 12/12 |
| Users by language | 7/12 | 1.046× | -0.87 | -2.1 | +5.1 | +0.0 | +48 | +0 | 12/12 |
| Users by campaign source | 4/12 | 0.982× | +0.17 | -1.7 | +8.1 | +0.0 | -14 | +0 | 12/12 |
| Top titles by users | 5/12 | 0.892× | +17.90 | +144.7 | +16.9 | +0.0 | -23,044 | +0 | 12/12 |
| Country and OS | 7/12 | 1.186× | -3.77 | -36.0 | -4.5 | +0.0 | -1 | +0 | 12/12 |
| Minor version and OS | 6/12 | 0.993× | +0.29 | +1.2 | +0.6 | +0.0 | -20 | +0 | 12/12 |
| Original URL and search engine | 9/12 | 1.116× | -10.15 | -57.9 | -63.6 | +0.0 | -66,487 | +0 | 12/12 |
| Distinct original URLs | 9/12 | 1.141× | -9.00 | -4.1 | -38.5 | +0.0 | -66,600 | +0 | 12/12 |
| Distinct titles | 7/12 | 1.032× | -2.73 | +16.2 | -28.9 | +0.0 | -23,061 | +0 | 12/12 |
| Distinct campaigns | 9/12 | 1.166× | -0.31 | -0.4 | -2.0 | +0.0 | -7 | +0 | 11/12 |
| Distinct client addresses | 7/12 | 1.065× | -0.64 | -4.7 | +2.7 | +0.0 | +6 | +0 | 12/12 |
| Referer contains www. | 2/12 | 0.680× | +14.53 | +70.9 | +60.2 | +0.0 | +14 | +0 | 12/12 |
| Original URL starts with https:// | 0/12 | 0.238× | +22.76 | +50.7 | +46.9 | +0.0 | -148 | +0 | 12/12 |

### Second list only · channel-hard → channel-free

| Comparison | Wins | Speedup | Elapsed ms | CPU ms | Kernel ms | Read MiB | Faults | Major | Valid fault pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 3/12 | 0.805× | +4.62 | +9.0 | -2.0 | +0.0 | -4 | +0 | 12/12 |
| Users by agent | 4/12 | 0.909× | +1.78 | +4.6 | -0.8 | +0.0 | +0 | +0 | 12/12 |
| Users by language | 4/12 | 0.951× | +0.99 | +0.6 | -1.7 | +0.0 | +20 | +0 | 12/12 |
| Users by campaign source | 1/12 | 0.793× | +2.12 | +3.2 | +10.0 | +0.0 | -18 | +0 | 12/12 |
| Top titles by users | 2/12 | 0.833× | +24.20 | +175.4 | +74.6 | +0.0 | -4 | +0 | 12/12 |
| Country and OS | 4/12 | 0.920× | +2.26 | +0.2 | -0.8 | +0.0 | -6 | +0 | 12/12 |
| Minor version and OS | 4/12 | 0.871× | +3.37 | +9.7 | +4.3 | +0.0 | +14 | +0 | 12/12 |
| Original URL and search engine | 0/12 | 0.786× | +26.24 | +256.8 | +130.4 | +0.0 | -55 | +0 | 12/12 |
| Distinct original URLs | 0/12 | 0.825× | +15.18 | +212.9 | +141.6 | +0.0 | +62 | +0 | 12/12 |
| Distinct titles | 5/12 | 0.970× | +2.68 | +36.9 | +4.3 | +0.0 | -6 | +0 | 12/12 |
| Distinct campaigns | 1/12 | 0.592× | +1.48 | +1.4 | +1.1 | +0.0 | +5 | +0 | 11/12 |
| Distinct client addresses | 6/12 | 1.021× | -0.22 | +0.2 | +0.7 | +0.0 | +8 | +0 | 12/12 |
| Referer contains www. | 1/12 | 0.721× | +12.32 | +60.7 | +61.7 | +0.0 | +10 | +0 | 12/12 |
| Original URL starts with https:// | 0/12 | 0.262× | +18.91 | +53.9 | +53.9 | +0.0 | +18 | +0 | 12/12 |

## [18 queries](reclaimMain48.md)

Each direction has six independently started sessions per reader. The query order and seat pattern both reverse in B.

* Missing fault pair for `duck`, [A block 1](reclaimMain48-a.csv), pass 1, Hits regions. The time of 18.180 ms counts.

* Missing fault pair for `channel-hard`, [B block 0](reclaimMain48-b.csv), pass 1, Q37 URL ranking. The time of 34.161 ms counts.

### Whole sessions

| Comparison | Wins | Speedup | Elapsed ms | CPU ms | Kernel ms | Read MiB | Faults | Major | Valid fault pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| duck → v47 · A | 6/6 | 1.956× | -11,131.78 | -96,704.9 | -35,132.2 | -2,399.4 | +182,085 | +4,678 | 5/6 |
| duck → v47 · B | 6/6 | 2.284× | -12,272.07 | -96,912.3 | -35,686.0 | -4,313.8 | +354,402 | +1,150 | 6/6 |
| duck → v47 · both | 12/12 | 2.218× | -12,209.06 | -96,912.3 | -35,132.2 | -3,142.8 | +241,341 | +1,586 | 11/12 |
| v47 → channel-fresh · A | 2/6 | 0.978× | +243.78 | +4,098.9 | +2,381.7 | -25.4 | -9,470 | +1,754 | 6/6 |
| v47 → channel-fresh · B | 4/6 | 1.198× | -1,769.18 | -14,237.0 | -1,960.2 | -130.6 | -8,894 | -730 | 6/6 |
| v47 → channel-fresh · both | 6/12 | 1.009× | -163.48 | -3,838.6 | +152.5 | -122.7 | -9,470 | +1,172 | 12/12 |
| channel-fresh → channel-hard · A | 5/6 | 1.108× | -1,384.13 | -8,251.4 | -3,138.7 | -186.1 | -3,506 | -1,988 | 6/6 |
| channel-fresh → channel-hard · B | 1/6 | 0.761× | +2,931.59 | +27,060.3 | +7,283.3 | +116.6 | -1,657 | -96 | 5/6 |
| channel-fresh → channel-hard · both | 6/12 | 0.923× | +994.63 | +7,059.0 | +1,782.7 | +52.7 | -1,855 | -360 | 11/12 |
| channel-hard → channel-keys · A | 2/6 | 0.948× | +618.56 | -3,981.7 | -3,282.4 | +397.1 | -513,986 | +6,868 | 6/6 |
| channel-hard → channel-keys · B | 3/6 | 1.133× | -646.00 | -7,599.1 | -4,265.3 | +756.3 | -519,412 | +3,277 | 5/6 |
| channel-hard → channel-keys · both | 5/12 | 0.948× | +618.56 | -3,981.7 | -3,282.4 | +674.9 | -517,584 | +4,445 | 11/12 |
| channel-hard → channel-free · A | 2/6 | 0.770× | +3,429.92 | +13,354.7 | +5,825.0 | +170.8 | +7,782 | +7,738 | 6/6 |
| channel-hard → channel-free · B | 4/6 | 1.278× | -3,012.60 | -27,365.1 | -3,233.5 | +631.1 | +20,295 | +203 | 5/6 |
| channel-hard → channel-free · both | 6/12 | 1.079× | -591.40 | -10,405.1 | -2,726.2 | +552.1 | +11,433 | +5,087 | 11/12 |
| channel-keys → channel-free · A | 4/6 | 1.028× | -361.35 | -3,325.1 | +6,459.5 | -36.4 | +523,293 | +1,198 | 6/6 |
| channel-keys → channel-free · B | 3/6 | 1.007× | -177.07 | -6,549.3 | +2,687.4 | -76.7 | +534,266 | -2,094 | 6/6 |
| channel-keys → channel-free · both | 7/12 | 1.028× | -361.35 | -3,325.1 | +3,976.9 | -76.7 | +529,971 | -156 | 12/12 |

### Influence of individual blocks

Each block contains two lists per reader. The central speedup uses all 12 block ratios. The range shows how much the median moves when leaving out each block in turn, always removing every engine in that block. B5 is the final reverse block, shown separately for both workloads. The host readings are whole-direction samples. They cannot attribute a delay to a specific process.

* [A host load](reclaimMain48-a-load.csv) ranged from 15.8 to 51.0 and ended at 24.8.
* [B host load](reclaimMain48-b-load.csv) ranged from 13.7 to 354.3 and ended at 354.3.

| Comparison | All | Leave one out | Without B5 | B5 alone | B5 reference ms | B5 second ms |
|---|---:|---:|---:|---:|---:|---:|
| duck → v47 | 2.218× | 2.170–2.265× | 2.170× | 2.592× | 52,089.21 | 20,097.39 |
| v47 → channel-fresh | 1.009× | 0.979–1.039× | 0.979× | 1.591× | 20,097.39 | 12,630.48 |
| channel-fresh → channel-hard | 0.923× | 0.812–1.033× | 1.033× | 0.176× | 12,630.48 | 71,895.22 |
| channel-hard → channel-keys | 0.948× | 0.920–0.976× | 0.920× | 4.894× | 71,895.22 | 14,691.23 |
| channel-hard → channel-free | 1.079× | 0.883–1.276× | 0.883× | 4.074× | 71,895.22 | 17,645.43 |
| channel-keys → channel-free | 1.028× | 1.022–1.035× | 1.035× | 0.833× | 14,691.23 | 17,645.43 |

### Guest read volume over two lists

| Reader | Sessions | Median MiB | Range MiB | Median major faults | Valid sessions | Calls with reads | Calls with major faults |
|---|---:|---:|---:|---:|---:|---:|---:|
| duck | 12 | 6,364.41 | 4,996.8–8,395.9 | 23 | 11/12 | 334/432 | 51/431 |
| v47 | 12 | 2,746.34 | 1,265.9–5,317.1 | 1,614 | 12/12 | 359/432 | 232/432 |
| channel-fresh | 12 | 3,113.07 | 1,174.0–4,495.4 | 3,988 | 12/12 | 352/432 | 242/432 |
| channel-keys | 12 | 3,427.64 | 2,219.2–5,302.7 | 6,324 | 12/12 | 354/432 | 257/432 |
| channel-free | 12 | 3,540.76 | 1,779.9–5,136.0 | 5,936 | 12/12 | 368/432 | 265/432 |
| channel-hard | 12 | 2,523.20 | 1,370.6–5,150.3 | 3,155 | 11/12 | 335/432 | 214/431 |

### Second list only · channel-hard → channel-keys

| Comparison | Wins | Speedup | Elapsed ms | CPU ms | Kernel ms | Read MiB | Faults | Major | Valid fault pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 2/12 | 0.647× | +38.73 | +78.7 | +95.3 | -1.9 | +248 | +0 | 12/12 |
| Hits regions | 0/12 | 0.366× | +24.32 | +63.8 | +72.6 | -0.0 | +40 | +2 | 12/12 |
| SF10 lineitem | 4/12 | 0.759× | +36.77 | +95.9 | +99.2 | -28.5 | +172 | -0 | 12/12 |
| Q2 count | 1/12 | 0.226× | +26.97 | +73.7 | +74.5 | -0.1 | -176 | -6 | 12/12 |
| Q8 grouped count | 1/12 | 0.285× | +24.02 | +76.9 | +78.2 | +0.0 | -16 | +3 | 12/12 |
| URL nonempty | 3/12 | 0.625× | +14.22 | +38.8 | +73.5 | +23.3 | -95 | +0 | 12/12 |
| Title nonempty | 5/12 | 0.910× | +7.23 | -13.7 | +29.8 | -4.2 | +8 | +0 | 12/12 |
| Model nonempty | 0/12 | 0.218× | +24.11 | +54.4 | +58.1 | +0.1 | -8 | +1 | 12/12 |
| Q37 URL ranking | 4/12 | 0.923× | +3.56 | +15.3 | +7.1 | +2.4 | +152 | +0 | 12/12 |
| Q38 Title ranking | 7/12 | 1.022× | -0.56 | +4.9 | +10.3 | +5.9 | -3 | +0 | 12/12 |
| Q5 distinct users | 4/12 | 0.597× | +123.03 | +441.4 | +531.0 | +2.5 | +85 | +0 | 12/12 |
| Q6 distinct phrases | 8/12 | 1.377× | -113.90 | -771.5 | -328.4 | +0.0 | -64,913 | +0 | 12/12 |
| Q13 phrase ranking | 7/12 | 1.152× | -44.14 | -218.7 | -187.2 | +1.5 | -65,247 | +0 | 12/12 |
| Q21 URL contains | 6/12 | 0.972× | +64.89 | -785.0 | +207.6 | +197.5 | +532 | +434 | 12/12 |
| Q9 distinct users by region | 7/12 | 1.078× | -21.02 | -29.7 | +21.0 | -2.9 | +47 | -1 | 12/12 |
| Q11 distinct users by model | 7/12 | 1.126× | -11.88 | -89.7 | -35.5 | -1.4 | -300 | -5 | 12/12 |
| Q14 distinct users by phrase | 6/12 | 0.960× | +26.22 | +315.2 | -432.1 | +10.0 | -65,180 | +0 | 12/12 |
| Q15 engine and phrase ranking | 4/12 | 0.798× | +201.46 | +468.6 | -144.4 | +6.0 | -64,816 | -2 | 12/12 |

### Second list only · channel-hard → channel-free

| Comparison | Wins | Speedup | Elapsed ms | CPU ms | Kernel ms | Read MiB | Faults | Major | Valid fault pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 5/12 | 0.590× | +35.18 | +84.4 | +98.5 | -2.1 | -76 | +0 | 12/12 |
| Hits regions | 0/12 | 0.344× | +24.88 | +67.2 | +70.9 | +0.0 | +32 | +0 | 12/12 |
| SF10 lineitem | 5/12 | 0.649× | +95.40 | +269.0 | +113.3 | -23.6 | +168 | -3 | 12/12 |
| Q2 count | 1/12 | 0.232× | +28.68 | +75.4 | +73.5 | -0.0 | -176 | -0 | 12/12 |
| Q8 grouped count | 0/12 | 0.228× | +30.06 | +75.1 | +76.2 | +0.1 | -4 | +10 | 12/12 |
| URL nonempty | 1/12 | 0.541× | +37.52 | +104.4 | +104.1 | +3.8 | -212 | +0 | 12/12 |
| Title nonempty | 5/12 | 0.798× | +46.65 | +120.4 | +102.9 | -0.4 | -6 | +0 | 12/12 |
| Model nonempty | 0/12 | 0.142× | +29.69 | +64.3 | +68.2 | +0.0 | -6 | +2 | 12/12 |
| Q37 URL ranking | 4/12 | 0.848× | +10.38 | +67.9 | +19.5 | +1.4 | -26 | +0 | 12/12 |
| Q38 Title ranking | 5/12 | 0.815× | +4.76 | +13.3 | +15.2 | +4.0 | +7 | +0 | 12/12 |
| Q5 distinct users | 4/12 | 0.598× | +114.66 | +433.3 | +323.4 | +3.0 | +19 | +0 | 12/12 |
| Q6 distinct phrases | 9/12 | 1.136× | -41.76 | -342.3 | -135.7 | +22.8 | +128 | +2 | 12/12 |
| Q13 phrase ranking | 6/12 | 1.308× | -99.56 | -753.1 | -247.2 | +0.3 | +110 | +0 | 12/12 |
| Q21 URL contains | 6/12 | 0.955× | +72.63 | -517.1 | +603.5 | +160.4 | +542 | +346 | 12/12 |
| Q9 distinct users by region | 8/12 | 1.114× | -43.66 | -302.0 | -67.2 | +15.6 | -180 | +2 | 12/12 |
| Q11 distinct users by model | 8/12 | 1.199× | -11.96 | -143.0 | -61.8 | +1.3 | +194 | +6 | 12/12 |
| Q14 distinct users by phrase | 4/12 | 0.917× | +44.60 | +333.3 | -0.2 | +0.0 | +220 | +0 | 12/12 |
| Q15 engine and phrase ranking | 6/12 | 1.063× | -25.25 | -79.9 | -88.2 | +20.1 | +173 | +2 | 12/12 |

