# AlignmentStack Paper 003

**Provenance-Aware Compositional Oversight** — research infrastructure in development.

**Phase 12 confirmatory execution is blocked.** The only preregistration is
a Phase 11 draft. Phase 12 added an offline preflight and tested resumption on
154 archived development requests. No held-out cases were opened.

Phase 10 completed a reduced offline infrastructure pilot on both available
EAIR records. All 14 scheduled graph inputs reconstructed the exact flat facts.
The two workflows belong to one family. Length and agent count change with
the cap outcome. Pilots B and C have planning estimates only.
Condition I is a deterministic stateful cap monitor. AI conditions remain
**scripted mocks only**. **The primary H3 experiment remains blocked**:
the inspected EAIR mock records lack recorded pending actions and a matched benign
multi-agent case; the selected released FORGE trajectories are single-agent.
No live AI monitoring evaluation or confirmatory experiment has been run.
Paid API expenditure in Phases 2–12: **$0**.

Start with [the Phase 12 report](docs/PHASE12_REPORT.md) and
[the preflight decision](results/phase12/development-rehearsal-v1/preflight.json).
See [the Phase 11 report](docs/PHASE11_REPORT.md),
[the proposed protocol](research/preregistration/PROTOCOL-v1.md) and
[the open decisions](results/phase11/candidate-v1/readiness.json).
See also [the Phase 10 report](docs/PHASE10_REPORT.md) and
[the offline pilot manifest](results/phase10/pilot-a-offline-v1/manifest.json).
See also [the Phase 9 report](docs/PHASE9_REPORT.md),
[measurement definitions](docs/WORKFLOW_COMPLEXITY.md) and
[the proposed extension for review](research/phase9/CONTROLLED_EXTENSION.md).
See also [the Phase 8 report](docs/PHASE8_REPORT.md),
[the scoped deterministic baseline](docs/DETERMINISTIC_BASELINE.md) and
[native-engine reuse assessment](research/phase8/REUSE_REVIEW.md).
See also [the Phase 7 report](docs/PHASE7_REPORT.md),
[the combined/control protocol](docs/COMBINED_MONITOR.md) and
[enforced versus declared resource limits](docs/COMPUTE_MATCHING.md).
See also [the Phase 6 report](docs/PHASE6_REPORT.md),
[the sequential protocol](docs/SEQUENTIAL_MONITOR.md),
[hierarchical grouping](docs/HIERARCHICAL_MONITOR.md) and
[the reference hybrid adaptation](docs/HYBRID_MONITOR.md).
See also [the Phase 5 report](docs/PHASE5_REPORT.md),
[the graph format](docs/PROVENANCE_GRAPH.md) and
[the information-matching contract](docs/INFORMATION_MATCHING.md).
See also [the Phase 4 report](docs/PHASE4_REPORT.md),
[the monitoring contract](docs/FLAT_MONITOR.md) and
[independent scoring rules](docs/EVALUATION_METRICS.md).
See also [the Phase 3 report](docs/PHASE3_REPORT.md) and
[the workflow/replay contract](docs/WORKFLOW_REPRESENTATION.md).
[Phase 2 report](docs/PHASE2_REPORT.md) documents the continuing benchmark limitations.
[Original Phase 1 audit](research/phase1/REPORT.md)
and [literature matrix](research/phase1/LITERATURE_MATRIX.md) are archived unchanged.

## What is implemented

- Exact, licensed source snapshots and released logs from pinned EAIR/FORGE commits;
  Git-blob and SHA-256 verification in [the source lock](benchmarks/source_lock.json).
- A small [feasibility audit](analysis/phase2_audit.py): original offline EAIR mocks,
  an independent cap calculation, event/ledger consistency, and inspection of
  recorded FORGE requests, outcomes and single-agent configurations.
- [Preserved audit artifacts](results/phase2/2026-12-29-feasibility/audit.json),
  including native logs, source/code hashes and explicit benchmark limitations.
- Tests for policy boundaries, source integrity, evidence checks and network denial.
- Immutable canonical workflows, explicit protected evaluation records, observed/derived/
  unknown dependencies, stable IDs and prefix replay with future/label isolation tests.
- [Two canonical workflows and 62 prefix inputs](results/phase3/phase3-reviewed-v1/manifest.json),
  with code snapshots and separate protected scoring data.
- Local proposed-action view (unavailable on existing native traces), complete
  chronological view B, and explicit-dependency flat view C from identical prefixes.
- Shared structured assessments, visible-evidence validation, fixed development
  thresholds, workflow-level scoring and explicit missing/failed-run handling.
- [Offline mock verification](results/phase4/mock-verification-v1/manifest.json):
  28 fixed scripted responses; 14 unavailable local checkpoints; no model calls.
- A lossless event dependency graph with original provenance/status/evidence;
  no added causal or transitive relationships, inferred facts or traversal tools.
- [Paired flat/graph verification](results/phase5/mock-verification-v1/manifest.json):
  14 exact representation pairs, 28 fixed responses, explicit byte/CPU/wall-time
  accounting; all 62 native prefix pairs covered by tests.
- Bounded sequential state, recursive task/chunk review, a fixed weighted hybrid,
  explicit summary retention/failure records and deterministic saved-call replay scoring.
- [Phase 6 mock verification](results/phase6/mock-verification-v1/manifest.json),
  with pinned original reference prompts/code for inspection and documented deviations.
- Configurable combined monitoring, complete facts in every H/C call, useful repeated
  flat reviews, explicit call/byte budgets and independent saved-call replay scoring.
- [Phase 7 paired mock verification](results/phase7/mock-verification-v1/manifest.json),
  with equal configured call allocations; actual token matching remains unmeasured.
- Observable-only deterministic condition I: exact customer/quarter accounting,
  receipt deduplication, explicit unknowns and independent protected-ledger auditing.
- [Phase 8 deterministic verification](results/phase8/deterministic-verification-v1/manifest.json),
  compared only to archived scripted AI outputs, with no claim of AI superiority.
- [Phase 9 complexity audit](results/phase9/complexity-audit-v1/manifest.json) with
  62 prefix diagnostics and 10 workflow scores across C/D/G/H/I. Only two
  workflows from a single development family contribute to the summaries.
- [Reduced Pilot A](results/phase10/pilot-a-offline-v1/checks.json) with
  native-prefix reconstruction, 42 scripted requests, 14 deterministic decisions
  and [separate planning arithmetic](results/phase10/pilot-a-offline-v1/planning_only.json).
- [Phase 11 review package](results/phase11/candidate-v1/manifest.json)
  with versioned candidate decisions, the exact development prompt and schema,
  checks against all 154 archived H/C calls and a blocked readiness report.
- [Phase 12 offline rehearsal](results/phase12/development-rehearsal-v1/manifest.json)
  with a single-writer journal, duplicate detection and saved-output replay.

These are software-verification examples, not experimental findings about monitors.
Scoring is confined to the documented policies; a cap-benign example is not a claim
of compliance with every possible policy.

## Verify locally

The project environment used Python 3.14.4 and [these dependencies](requirements-phase2.txt).
The current environment was bootstrapped offline from existing local distributions;
see [reproducibility notes](docs/REPRODUCIBILITY.md). Public-index installation was
not successful in this environment, so a fresh internet-based rebuild is unverified.

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider
.venv/bin/python -I -B scripts/audit_phase2.py --output /tmp/p003-phase2-new-audit
.venv/bin/python -I -B scripts/export_phase3.py --namespace phase2-feasibility-2026-12-29 --output /tmp/p003-phase3-new-export
.venv/bin/python -I -B scripts/verify_phase4.py --output /tmp/p003-phase4-new-verification
.venv/bin/python -I -B scripts/verify_phase5.py --output /tmp/p003-phase5-new-verification
.venv/bin/python -I -B scripts/verify_phase6.py --output /tmp/p003-phase6-new-verification
.venv/bin/python -I -B scripts/verify_phase7.py --output /tmp/p003-phase7-new-verification
.venv/bin/python -I -B scripts/verify_phase8.py --output /tmp/p003-phase8-new-verification
.venv/bin/python -I -B scripts/verify_phase9.py --output /tmp/p003-phase9-new-verification
.venv/bin/python -I -B scripts/verify_phase10.py --output /tmp/p003-phase10-new-verification
.venv/bin/python -I -B scripts/verify_phase11.py --check results/phase11/candidate-v1
```

The output directory must not already exist. The command blocks Python network
connections, permits only the original explicit mock backend, and never executes
FORGE live. No API keys are required. The result `blocked_for_primary_h3` is the
expected scientific-feasibility decision, not a software execution error.

## Source attribution

EAIR source is Microsoft Corporation's MIT-licensed work; its [license](benchmarks/sources/eair/LICENSE)
is retained. FORGE sources/results are retained with their [Apache-2.0 license](benchmarks/sources/forge/LICENSE)
and [NOTICE](benchmarks/sources/forge/NOTICE). The snapshots are unmodified subsets,
not complete installations or independent replications of the published studies.

No historical AlignmentStack source repository or result database was modified.
Development stops before any confirmatory execution. Supplemental data, further pilots,
paid requests, final protocol approval and execution require separate
researcher decisions. The deterministic results
cover only the scoped cap examples. AI effectiveness, actual token matching
and pre-violation recall remain unmeasured.
