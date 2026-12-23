# The 18-query warmup that stopped at URL

The [incomplete run](open-expanded48-a.csv) contains only round zero.
All 18 ZeroLang warmup answers match the reference checksums in the
expected sequence. The [log](open-expanded48-a.log) then reports a
mismatch when DuckDB reaches the nonempty URL count.

The harness used `key` for both a case identifier and a column name.
The [setup function](../../runtime_cases.sh) changed it to URL for Q37
and Title for Q38. Saving the Q37 response replaced the URL count and
saving Q38 replaced the Title count. There are two records each for URL
and Title in the log. The second checksum in each pair belongs to the
corresponding ranked result. There is no evidence of a DuckDB result bug.

The [corrected driver](../../vm/connected.sh) keeps the column name
local to query setup. The [regression](../../vm/connected_names.sh)
reproduces both collisions and checks [all 32 labels](connected-names48.log)
including the two extra file lists. The [independent check](../../../tests/check_connected_names.py)
verifies every original answer in sequence, the unchanged clock boundaries,
and the synthetic controls before and after the fix.

The five-query pilot and the [other 14](open-other48.md) use
`alternate_setup`, which already had a local column name. Their
[original host driver](connected-initial/benchmarks/vm/connected.py)
and [guest driver](connected-initial/benchmarks/vm/connected.sh) are
archived. Replaying either audit reads these two originals and checks
every other input as usual. The aborted warmup contributes no timings.
The complete 18-query run uses a fresh name, `open-full48`.
