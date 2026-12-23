"""Render the archived measure, selection and string comparisons as Markdown."""
from pathlib import Path
from measure_summary import report

folder=Path(__file__).resolve().parent/'results'/'measures'
print("""# Shared scans and exact aggregates

[Method and validation](README.md)

Times are median milliseconds across seven warm trials. Speedups are
medians of paired ratios. Above one favors the candidate. The suffix
is the worker count. All timings use resident DuckDB 2.0.1.

The ClickBench reads use nonempty SearchPhrase, URL containing google,
nonempty SearchPhrase combined with CounterID above 100, or ResolutionWidth
of at least 1280. The first three aggregate RegionID and ResolutionWidth.
The last aggregates RegionID and UserID. Taxi reads use the first eight
yellow taxi shards. TPC-H uses balanced SF1 unless labeled decimal.
""")
for name,title,control in [
    ('release','Release reader','Two complete v24 processes, one per measure.'),
    ('release100','Release reader on 100 ClickBench shards','Both engines evaluate one query with two measures.'),
    ('mask','Eight-row selection skip','Same feature set before the skip.'),
    ('ranges','SF1 DECIMAL columns','Same feature set before the skip. Range uses discount. Two also filters tax.'),
    ('reuse','Experimental byte reuse','Reader without the last-record check. PLAIN common-prefix controls.'),
    ('phrases','Experimental byte reuse on Q6','Reader without the last-record check.'),
    ('phrases100','Experimental byte reuse at scale','Reader without the last-record check.'),
    ('runs','First shared scan build','Two v24 processes. Before fractional cutoffs and mask skipping.'),
    ('large','First shared scan at scale','Two v24 processes. The final row is a separate small decimal control.')]:
    print(f'## {title}\n\n{control} [Trials]({name}.csv) · [Queries and hashes]({name}.log)\n')
    report([folder/(name+'.csv')])
