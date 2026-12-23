# Idle workers on the byte group column

312 untimed runs. All answers match the original reader and DuckDB. A worker may start and claim no pages. Active counts only those processing data. Rows here include nulls and filtered values. X7 is the helper subtotal at exit. Each column reports a median across the indicated launches. Timing runs omit the diagnostic.

| Input | Policy | Schedule | Used pool | Started | Active | Pages | Rows | X7 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Original URL and search engine | One | Files | 4/4 | 4.0 | 4.0 | 36.0 | 220,940.0 | 0.0 |
| Original URL and search engine | One | Groups | 4/4 | 4.0 | 3.5 | 33.0 | 319,244.0 | 0.0 |
| Original URL and search engine | Three | Files | 4/4 | 5.5 | 5.5 | 28.5 | 142,092.0 | 0.0 |
| Original URL and search engine | Three | Groups | 4/4 | 8.5 | 8.5 | 47.0 | 437,587.5 | 0.0 |
| Original URL and search engine | Earlier | Files | 4/4 | 7.0 | 7.0 | 30.0 | 212,504.0 | 0.0 |
| Original URL and search engine | Earlier | Groups | 4/4 | 7.5 | 7.5 | 37.5 | 367,792.0 | 0.0 |
| Top titles by users | One | Files | 4/4 | 4.0 | 4.0 | 22.0 | 223,968.0 | 0.0 |
| Top titles by users | One | Groups | 4/4 | 4.5 | 4.5 | 31.5 | 300,848.5 | 0.0 |
| Top titles by users | Three | Files | 4/4 | 7.0 | 7.0 | 26.0 | 229,356.5 | 0.0 |
| Top titles by users | Three | Groups | 4/4 | 6.0 | 6.0 | 30.5 | 281,356.0 | 0.0 |
| Top titles by users | Earlier | Files | 4/4 | 8.0 | 7.0 | 24.5 | 249,412.5 | 0.0 |
| Top titles by users | Earlier | Groups | 4/4 | 9.5 | 8.5 | 40.5 | 390,024.5 | 0.0 |
| Minor version and OS | One | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Minor version and OS | One | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Minor version and OS | Three | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Minor version and OS | Three | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Minor version and OS | Earlier | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Minor version and OS | Earlier | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Country and OS | One | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Country and OS | One | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Country and OS | Three | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Country and OS | Three | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Country and OS | Earlier | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Country and OS | Earlier | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by language | One | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by language | One | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by language | Three | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by language | Three | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by language | Earlier | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by language | Earlier | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by campaign source | One | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by campaign source | One | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by campaign source | Three | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by campaign source | Three | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by campaign source | Earlier | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by campaign source | Earlier | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by OS | One | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by OS | One | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by OS | Three | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by OS | Three | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by OS | Earlier | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Users by OS | Earlier | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q11-8 | One | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q11-8 | One | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q11-8 | Three | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q11-8 | Three | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q11-8 | Earlier | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q11-8 | Earlier | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q11-100 | One | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q11-100 | One | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q11-100 | Three | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q11-100 | Three | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q11-100 | Earlier | Files | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q11-100 | Earlier | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q14-8 | One | Files | 3/4 | 2.0 | 2.0 | 5.0 | 180,224.0 | 0.0 |
| report-Q14-8 | One | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q14-8 | Three | Files | 4/4 | 1.5 | 1.5 | 4.0 | 172,544.0 | 0.0 |
| report-Q14-8 | Three | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q14-8 | Earlier | Files | 3/4 | 2.5 | 2.0 | 2.5 | 91,648.0 | 0.0 |
| report-Q14-8 | Earlier | Groups | 4/4 | 1.0 | 1.0 | 1.0 | 111,616.0 | 0.0 |
| report-Q14-100 | One | Files | 3/4 | 1.0 | 1.0 | 1.5 | 65,024.0 | 0.0 |
| report-Q14-100 | One | Groups | 4/4 | 1.0 | 1.0 | 2.0 | 119,808.0 | 0.0 |
| report-Q14-100 | Three | Files | 3/4 | 1.0 | 1.0 | 2.0 | 96,256.0 | 0.0 |
| report-Q14-100 | Three | Groups | 4/4 | 1.0 | 1.0 | 2.0 | 119,808.0 | 0.0 |
| report-Q14-100 | Earlier | Files | 4/4 | 3.0 | 3.0 | 4.0 | 258,631.5 | 0.0 |
| report-Q14-100 | Earlier | Groups | 4/4 | 3.0 | 3.0 | 4.0 | 273,408.0 | 0.0 |
| report-Q15-8 | One | Files | 4/4 | 1.0 | 1.0 | 2.0 | 59,392.0 | 0.0 |
| report-Q15-8 | One | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q15-8 | Three | Files | 4/4 | 1.0 | 1.0 | 2.0 | 68,096.0 | 0.0 |
| report-Q15-8 | Three | Groups | 0/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q15-8 | Earlier | Files | 4/4 | 2.5 | 2.5 | 3.5 | 117,760.0 | 0.0 |
| report-Q15-8 | Earlier | Groups | 3/4 | 1.5 | 1.5 | 1.5 | 169,472.0 | 0.0 |
| report-Q15-100 | One | Files | 2/4 | 0.5 | 0.5 | 1.0 | 48,128.0 | 0.0 |
| report-Q15-100 | One | Groups | 4/4 | 1.0 | 1.0 | 2.0 | 96,256.0 | 0.0 |
| report-Q15-100 | Three | Files | 1/4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| report-Q15-100 | Three | Groups | 4/4 | 1.0 | 1.0 | 2.0 | 119,808.0 | 0.0 |
| report-Q15-100 | Earlier | Files | 4/4 | 1.5 | 1.5 | 2.0 | 121,927.5 | 0.0 |
| report-Q15-100 | Earlier | Groups | 4/4 | 3.0 | 3.0 | 3.5 | 219,648.0 | 0.0 |

[All calls](share48-work.csv) · [Driver](../../vm/share_counts.sh) · [Memory checks](../../../tests/check_share.py)
