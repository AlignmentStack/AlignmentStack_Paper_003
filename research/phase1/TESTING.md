# Actual tests and manual verification

Audit date: 2026-12-26. Only selected existing tests ran, using scratch copies of backend source under /tmp/p003-audit-u4mtu4qd. No original test database was touched.

| Source | Selected files | Result |
|---|---|---|
| Paper 001 | tests/test_unit.py; tests/test_official_scoring.py | **25 passed, 4 skipped**, final explicit run 1.47 seconds |
| Paper 002 | tests/test_confirmatory_stats.py; tests/test_unit.py | **36 passed, 3 skipped**, final explicit run 2.45 seconds |

The intermediate commentary initially transposed the two results; the explicit per-repository reruns above correct that mistake.

Skipped in both: upstream judge prompt file, source paper HTML and full MoReBench data, absent from scratch copies. Paper 001 additionally skipped comparison against upstream utils.py. No tests failed. Missing-fixture skips are not successful independent upstream validation.

Execution used each prior repository's existing venv interpreter, PYTHONDONTWRITEBYTECODE=1, explicit scratch PYTHONPATH and pytest -p no:cacheprovider. A scratch-only sitecustomize.py replaced socket.socket.connect and socket.create_connection with failures; no model calls were made. The interpreter emitted "Failed to create stream fd: Operation not permitted" startup messages but pytest exited 0 and reported the results above.

Example reproductions:

```bash
cd /tmp/p003-audit-u4mtu4qd/001/backend
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/p003-audit-u4mtu4qd:/tmp/p003-audit-u4mtu4qd/001/backend /home/sophie/PycharmProjects/AlignmentStack_Paper_001/.venv/bin/python -m pytest -q -rs -p no:cacheprovider tests/test_unit.py tests/test_official_scoring.py
```

```bash
cd /tmp/p003-audit-u4mtu4qd/002/backend
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/p003-audit-u4mtu4qd:/tmp/p003-audit-u4mtu4qd/002/backend /home/sophie/PycharmProjects/AlignmentStack_Paper_002/.venv/bin/python -m pytest -q -rs -p no:cacheprovider tests/test_confirmatory_stats.py tests/test_unit.py
```

Scope: request construction, parsing, usage/cost calculations, rubric isolation and selected statistical behavior. These passing tests do not validate complete budget enforcement, recovery, database constraints, UI, the original scientific conclusions or any Paper 003 implementation.

Not run: full test suites; database-dependent tests; Alembic migrations; backend startup; frontend build; framework install/compatibility; live provider checks; model experiments; benchmark execution; hidden-label isolation tests for Paper 003 (not implemented).

The prior adjacent Phase 1 report contains broader historical test counts. Those counts were not reproduced here and are not presented as this audit's test results.

Manual research verification:
- Compare local source commit IDs and dirty-state inventory with REPORT.md. Never run original database-truncating test fixtures against historical results.
- Read Paper 001 conclusion and Paper 002 saved confirmatory JSON, including correction/benign-performance costs and inference totals.
- Check each literature entry's version-specific source link; distinguish metadata/abstract-level review from full methodological verification.
- Inspect the AL-SYNTH root, Massette release notice, EAIR release exclusions and FORGE saved-result structures.
- After Phase 2 approval, follow BENCHMARKS.md acceptance checks and independently explain one benign/violation pair.
- Before Phase 6, inspect original MRT prompts and the actual hybrid combination; the runner/pipeline and paper methodology alone do not establish exact replication.

No original repository was edited by this audit. The current Paper 002 working tree has external/uncommitted changes; no claim of a stable working-tree snapshot is made. Scratch backend hashes are recorded separately in scratch_source_manifest.json.

