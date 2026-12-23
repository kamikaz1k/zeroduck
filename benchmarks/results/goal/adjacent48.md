# Consecutive PLAIN keys on original ClickBench files

Search phrases use all 100 shards. Other fields use 92–99. Dictionary IDs and page boundaries never contribute to a pair. Physical repeats count two adjacent nonempty values that are equal. The last two comparisons skip empty values first. The percentages use all nonempty PLAIN values in that field as the denominator.

| Column | PLAIN pages | PLAIN rows | Nonempty | Physical repeats | Equal length | Equal value | Share of bytes repeated |
|---|---:|---:|---:|---:|---:|---:|---:|
| SearchPhrase | 590 | 30,730,645 | 7,329,725 | 9.27% | 16.06% | 15.01% | 14.62% |
| OriginalURL | 397 | 4,961,191 | 1,184,485 | 14.33% | 21.94% | 20.05% | 20.03% |
| Title | 611 | 6,506,553 | 5,494,242 | 18.76% | 21.84% | 21.00% | 20.00% |
| URL | 635 | 6,919,816 | 6,915,455 | 24.74% | 26.65% | 24.75% | 18.22% |
| Referer | 482 | 7,050,297 | 5,782,604 | 21.67% | 25.96% | 24.36% | 20.90% |
| BrowserCountry | 0 | 0 | 0 | — | — | — | — |
| UserAgentMinor | 0 | 0 | 0 | — | — | — | — |

A repeat can skip a hash and shared lookup only after verifying every byte. It still contributes to counts. No previous key can be retained across pages. These percentages describe opportunities, never a measured time saving. [Raw counts](adjacent48.csv)
