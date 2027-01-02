# SQL reader conformance

Run from the project root with a trusted Linux ELF64 reader implementing the
same `--sql` interface as [worker.sh](worker.sh) and [join_worker.sh](join_worker.sh).
Use the workspace Python environment for PyArrow fixtures and DuckDB answers.

```sh
python3 -B -S tests/sql/test_conformance.py
reader=.build/zeroduck-sparse
.venv/bin/python -B tests/sql/check_queries.py --reader "$reader"
.venv/bin/python -B tests/sql/check_joins.py --reader "$reader"
.venv/bin/python -B tests/sql/check_join_codec.py --reader "$reader"
```

Set `reader` to each build in turn. Keep package versions and seeds fixed.
Compare failures, case counts and rejection counts. Each run records the
reader digest separately. A partial port can fail cases. Keep those failures
visible until the corresponding features work.

[The runner](conformance.py) reads the staged ELF machine field. Matching
Linux ARM64 and x86-64 hosts execute directly with the caller's privileges.
Other hosts use the corresponding Docker platform and require emulation
for a foreign CPU. Add `--apple` to each reader check to use the existing
ARM64 VM. The dispatch unit tests use synthetic headers and run no reader.

The published capability history still pins specific ARM64 binaries.
Instruction traces, proofs, binary hashes and layout tests remain specific
to each implementation. Passing the SQL checks alone establishes neither
binary identity nor proof coverage.
