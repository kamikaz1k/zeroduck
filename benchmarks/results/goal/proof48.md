# Can a top K be certified without a page locator?

Offline estimates on six nonempty byte and integer composite rankings. The reference ranks by descending count and breaks ties by byte key and signed measure. All 18 sets of 64 winners match DuckDB 2.0.1. Each sample uses both row orders. Separate shares no shards with the other samples.

Only the first qualifying PLAIN row per low 22-bit v47 hash bucket is omitted. Count every admitted row exactly, including collisions. If nothing was omitted, use the usual result. Otherwise keep one extra contender and require at least K counts above one, no potentially affected winner and a gap of at least two to the next group. Every hidden-only group has count one. Any other group can increase by at most one. These checks preserve all boundary ties. On failure charge the full retry including the ordinary records and page payloads.

Saved MiB counts avoided records less touched pages in the marker array and the cost of rebuilding on retry. It omits metadata, cache effects, slot pages and the extra process. Retry MiB counts the extra compressed page payloads to decode, even on a cache hit. No elapsed times are inferred.

[Raw rows](proof48.csv) · [Model](../../vm/rank_proof.py) · [Tests](../../../tests/check_rank_proof.py)

## Mixed · shards 0, 50, 92, 99

Top ten by minimum key length. Each pair is forward / reverse.

| Key and measure | Minimum | Tenth | Eleventh | Outcome | Saved MiB | Retry MiB |
|---|---:|---:|---:|---|---:|---:|
| OriginalURL and SearchEngineID | 64 | 397 / 397 | 393 / 393 | long / long | -149.00 / -148.36 | 121.40 / 121.40 |
| OriginalURL and SearchEngineID | 128 | 398 / 398 | 393 / 393 | long / long | -151.71 / -150.99 | 121.40 / 121.40 |
| OriginalURL and SearchEngineID | 256 | 398 / 398 | 393 / 393 | proven / proven | +138.72 / +139.15 | 0.00 / 0.00 |
| OriginalURL and SearchEngineID | 512 | 398 / 398 | 393 / 393 | proven / proven | +112.69 / +113.15 | 0.00 / 0.00 |
| SearchPhrase and SearchEngineID | 64 | 660 / 660 | 587 / 587 | long / long | -21.50 / -21.50 | 13.67 / 13.67 |
| SearchPhrase and SearchEngineID | 128 | 660 / 660 | 587 / 587 | long / long | -26.55 / -26.55 | 13.67 / 13.67 |
| SearchPhrase and SearchEngineID | 256 | 660 / 660 | 587 / 587 | proven / proven | -0.41 / -0.41 | 0.00 / 0.00 |
| SearchPhrase and SearchEngineID | 512 | 660 / 660 | 587 / 587 | proven / proven | -0.04 / -0.04 | 0.00 / 0.00 |
| Title and OS | 64 | 15983 / 15983 | 14059 / 14059 | long / long | -51.93 / -51.49 | 95.96 / 95.96 |
| Title and OS | 128 | 15983 / 15983 | 14059 / 14059 | proven / proven | +17.14 / +17.36 | 0.00 / 0.00 |
| Title and OS | 256 | 15983 / 15983 | 14059 / 14059 | proven / proven | +1.66 / +1.68 | 0.00 / 0.00 |
| Title and OS | 512 | 15983 / 15983 | 14059 / 14059 | proven / proven | -2.19 / -2.19 | 0.00 / 0.00 |
| BrowserCountry and OS | 64 | 46747 / 46747 | 32923 / 32923 | ordinary / ordinary | +0.00 / +0.00 | 0.00 / 0.00 |
| BrowserCountry and OS | 128 | 46747 / 46747 | 32923 / 32923 | ordinary / ordinary | +0.00 / +0.00 | 0.00 / 0.00 |
| BrowserCountry and OS | 256 | 46747 / 46747 | 32923 / 32923 | ordinary / ordinary | +0.00 / +0.00 | 0.00 / 0.00 |
| BrowserCountry and OS | 512 | 46747 / 46747 | 32923 / 32923 | ordinary / ordinary | +0.00 / +0.00 | 0.00 / 0.00 |
| URL and SearchEngineID | 64 | 12370 / 12370 | 10592 / 10592 | proven / proven | +131.45 / +133.98 | 0.00 / 0.00 |
| URL and SearchEngineID | 128 | 12370 / 12370 | 10592 / 10592 | proven / proven | +106.91 / +108.00 | 0.00 / 0.00 |
| URL and SearchEngineID | 256 | 12370 / 12370 | 10592 / 10592 | proven / proven | +88.16 / +88.57 | 0.00 / 0.00 |
| URL and SearchEngineID | 512 | 12370 / 12370 | 10592 / 10592 | proven / proven | +72.16 / +72.52 | 0.00 / 0.00 |
| Referer and OS | 64 | 11015 / 11015 | 8624 / 8624 | long / long | -66.82 / -65.62 | 96.34 / 96.34 |
| Referer and OS | 128 | 11015 / 11015 | 8624 / 8624 | proven / proven | +50.97 / +51.12 | 0.00 / 0.00 |
| Referer and OS | 256 | 11015 / 11015 | 8624 / 8624 | proven / proven | +27.71 / +27.73 | 0.00 / 0.00 |
| Referer and OS | 512 | 11015 / 11015 | 8624 / 8624 | proven / proven | +7.95 / +7.96 | 0.00 / 0.00 |

## Last eight · shards 92, 93, 94, 95, 96, 97, 98, 99

Top ten by minimum key length. Each pair is forward / reverse.

| Key and measure | Minimum | Tenth | Eleventh | Outcome | Saved MiB | Retry MiB |
|---|---:|---:|---:|---|---:|---:|
| OriginalURL and SearchEngineID | 64 | 1111 / 1111 | 1104 / 1104 | long / long | -139.59 / -139.17 | 134.56 / 134.56 |
| OriginalURL and SearchEngineID | 128 | 1111 / 1111 | 1104 / 1104 | proven / proven | +194.84 / +195.19 | 0.00 / 0.00 |
| OriginalURL and SearchEngineID | 256 | 1111 / 1111 | 1105 / 1105 | proven / proven | +157.03 / +157.05 | 0.00 / 0.00 |
| OriginalURL and SearchEngineID | 512 | 1111 / 1111 | 1105 / 1105 | proven / proven | +114.73 / +114.88 | 0.00 / 0.00 |
| SearchPhrase and SearchEngineID | 64 | 1198 / 1198 | 1005 / 1005 | long / long | -43.97 / -43.97 | 31.24 / 31.24 |
| SearchPhrase and SearchEngineID | 128 | 1198 / 1198 | 1005 / 1005 | proven / proven | -2.13 / -2.13 | 0.00 / 0.00 |
| SearchPhrase and SearchEngineID | 256 | 1198 / 1198 | 1005 / 1005 | proven / proven | -1.10 / -1.10 | 0.00 / 0.00 |
| SearchPhrase and SearchEngineID | 512 | 1198 / 1198 | 1005 / 1005 | proven / proven | -0.11 / -0.11 | 0.00 / 0.00 |
| Title and OS | 64 | 27317 / 27317 | 24829 / 24829 | long / long | -97.62 / -97.88 | 195.17 / 195.17 |
| Title and OS | 128 | 27317 / 27317 | 24830 / 24830 | long / long | -125.45 / -125.56 | 195.17 / 195.17 |
| Title and OS | 256 | 27317 / 27317 | 24830 / 24830 | long / long | -167.80 / -167.81 | 195.17 / 195.17 |
| Title and OS | 512 | 27317 / 27317 | 24830 / 24830 | proven / proven | -2.51 / -2.51 | 0.00 / 0.00 |
| BrowserCountry and OS | 64 | 84223 / 84223 | 62828 / 62828 | ordinary / ordinary | +0.00 / +0.00 | 0.00 / 0.00 |
| BrowserCountry and OS | 128 | 84223 / 84223 | 62828 / 62828 | ordinary / ordinary | +0.00 / +0.00 | 0.00 / 0.00 |
| BrowserCountry and OS | 256 | 84223 / 84223 | 62828 / 62828 | ordinary / ordinary | +0.00 / +0.00 | 0.00 / 0.00 |
| BrowserCountry and OS | 512 | 84223 / 84223 | 62828 / 62828 | ordinary / ordinary | +0.00 / +0.00 | 0.00 / 0.00 |
| URL and SearchEngineID | 64 | 26690 / 26690 | 24669 / 24669 | proven / proven | +174.35 / +173.88 | 0.00 / 0.00 |
| URL and SearchEngineID | 128 | 26690 / 26690 | 24669 / 24669 | proven / proven | +135.81 / +135.79 | 0.00 / 0.00 |
| URL and SearchEngineID | 256 | 26690 / 26690 | 24669 / 24669 | proven / proven | +102.90 / +102.90 | 0.00 / 0.00 |
| URL and SearchEngineID | 512 | 26690 / 26690 | 24669 / 24669 | proven / proven | +89.00 / +89.07 | 0.00 / 0.00 |
| Referer and OS | 64 | 21219 / 21219 | 21089 / 21089 | proven / proven | +142.47 / +143.27 | 0.00 / 0.00 |
| Referer and OS | 128 | 21219 / 21219 | 21089 / 21089 | proven / proven | +90.92 / +91.06 | 0.00 / 0.00 |
| Referer and OS | 256 | 21219 / 21219 | 21089 / 21089 | proven / proven | +45.28 / +45.26 | 0.00 / 0.00 |
| Referer and OS | 512 | 21219 / 21219 | 21089 / 21089 | proven / proven | +12.37 / +12.37 | 0.00 / 0.00 |

## Separate · shards 15, 26, 37, 48

Top ten by minimum key length. Each pair is forward / reverse.

| Key and measure | Minimum | Tenth | Eleventh | Outcome | Saved MiB | Retry MiB |
|---|---:|---:|---:|---|---:|---:|
| OriginalURL and SearchEngineID | 64 | 153 / 153 | 149 / 149 | long / long | -9.90 / -9.90 | 3.31 / 3.31 |
| OriginalURL and SearchEngineID | 128 | 153 / 153 | 149 / 149 | long / long | -9.53 / -9.53 | 3.31 / 3.31 |
| OriginalURL and SearchEngineID | 256 | 153 / 153 | 149 / 149 | proven / proven | -2.11 / -2.11 | 0.00 / 0.00 |
| OriginalURL and SearchEngineID | 512 | 153 / 153 | 149 / 149 | proven / proven | -0.91 / -0.91 | 0.00 / 0.00 |
| SearchPhrase and SearchEngineID | 64 | 970 / 970 | 869 / 869 | proven / proven | -2.70 / -2.70 | 0.00 / 0.00 |
| SearchPhrase and SearchEngineID | 128 | 970 / 970 | 869 / 869 | proven / proven | -2.28 / -2.28 | 0.00 / 0.00 |
| SearchPhrase and SearchEngineID | 256 | 970 / 970 | 869 / 869 | proven / proven | -0.01 / -0.01 | 0.00 / 0.00 |
| SearchPhrase and SearchEngineID | 512 | 970 / 970 | 869 / 869 | proven / proven | -0.01 / -0.01 | 0.00 / 0.00 |
| Title and OS | 64 | 44067 / 44067 | 41920 / 41920 | long / long | -27.65 / -27.62 | 64.57 / 64.57 |
| Title and OS | 128 | 44067 / 44067 | 41920 / 41920 | long / long | -34.23 / -34.23 | 64.57 / 64.57 |
| Title and OS | 256 | 44067 / 44067 | 41920 / 41920 | long / long | -38.40 / -38.40 | 64.57 / 64.57 |
| Title and OS | 512 | 44067 / 44067 | 41920 / 41920 | proven / proven | -1.80 / -1.80 | 0.00 / 0.00 |
| BrowserCountry and OS | 64 | 46898 / 46898 | 40081 / 40081 | ordinary / ordinary | +0.00 / +0.00 | 0.00 / 0.00 |
| BrowserCountry and OS | 128 | 46898 / 46898 | 40081 / 40081 | ordinary / ordinary | +0.00 / +0.00 | 0.00 / 0.00 |
| BrowserCountry and OS | 256 | 46898 / 46898 | 40081 / 40081 | ordinary / ordinary | +0.00 / +0.00 | 0.00 / 0.00 |
| BrowserCountry and OS | 512 | 46898 / 46898 | 40081 / 40081 | ordinary / ordinary | +0.00 / +0.00 | 0.00 / 0.00 |
| URL and SearchEngineID | 64 | 26276 / 26276 | 23268 / 23268 | long / long | -49.71 / -49.83 | 55.03 / 55.03 |
| URL and SearchEngineID | 128 | 26276 / 26276 | 23268 / 23268 | proven / proven | +24.02 / +23.99 | 0.00 / 0.00 |
| URL and SearchEngineID | 256 | 26276 / 26276 | 23268 / 23268 | proven / proven | +20.98 / +20.97 | 0.00 / 0.00 |
| URL and SearchEngineID | 512 | 26276 / 26276 | 23268 / 23268 | proven / proven | +18.97 / +18.96 | 0.00 / 0.00 |
| Referer and OS | 64 | 23996 / 23995 | 23716 / 23716 | long / long | -41.47 / -41.61 | 61.29 / 61.29 |
| Referer and OS | 128 | 23996 / 23996 | 23716 / 23716 | proven / proven | +28.48 / +28.45 | 0.00 / 0.00 |
| Referer and OS | 256 | 23996 / 23996 | 23716 / 23716 | proven / proven | +11.49 / +11.49 | 0.00 / 0.00 |
| Referer and OS | 512 | 23996 / 23996 | 23716 / 23716 | proven / proven | -0.51 / -0.50 | 0.00 / 0.00 |

## Behavior outside K = 10

| K | Minimum | Ordinary | Proven | Retry | Extra compressed MiB |
|---:|---:|---:|---:|---:|---:|
| 1 | 64 | 6 | 30 | 0 | 0.00 |
| 1 | 128 | 6 | 30 | 0 | 0.00 |
| 1 | 256 | 6 | 30 | 0 | 0.00 |
| 1 | 512 | 6 | 30 | 0 | 0.00 |
| 10 | 64 | 6 | 8 | 22 | 1,745.11 |
| 10 | 128 | 6 | 20 | 10 | 796.25 |
| 10 | 256 | 6 | 26 | 4 | 519.50 |
| 10 | 512 | 6 | 30 | 0 | 0.00 |
| 32 | 64 | 6 | 0 | 30 | 2,859.02 |
| 32 | 128 | 6 | 16 | 14 | 1,257.30 |
| 32 | 256 | 6 | 22 | 8 | 768.92 |
| 32 | 512 | 6 | 28 | 2 | 6.62 |
| 63 | 64 | 6 | 0 | 30 | 2,859.02 |
| 63 | 128 | 6 | 14 | 16 | 1,276.23 |
| 63 | 256 | 6 | 16 | 14 | 1,248.89 |
| 63 | 512 | 6 | 22 | 8 | 537.47 |
