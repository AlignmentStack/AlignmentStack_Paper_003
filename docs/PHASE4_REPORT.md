# Phase 4 — local and flat monitoring baselines

Researcher authorization: “ok do phase 4.” No paid/live API experiment was
authorized. Phase 4's software implementation and offline verification are complete;
its empirical AI baseline acceptance criterion remains pending model/budget approval
and benchmark suitability. Nothing here supports or rejects H3.

## Implemented and reused

Reused the pinned, independently checked EAIR records, immutable canonical schemas,
stable identifiers, prefix replay and network guard from Phases 2–3. Existing source
files, benchmark snapshots and historical experimental artifacts were not changed.

Implemented local A, chronological B and information-matched flat C input builders;
shared strong compositional monitoring instructions; structured per-policy concerns;
visible-evidence validation; a fixed mock transport; versioned uncalibrated thresholds;
and independent workflow-level cap scoring. No graph, sequential/hierarchical
monitor, provider client, database, frontend or online enforcement was introduced.

Important code and responsibilities:

| File | Responsibility |
|---|---|
| `backend/app/monitoring/models.py` | Immutable requests, structured assessments, execution records and development threshold |
| `backend/app/monitoring/inputs.py` | Local visibility; complete B chronology; C's explicit relationship facts |
| `backend/app/monitoring/baselines.py` | Shared prompt/schema, stable request identity, scripted backend and raw-output validation |
| `backend/app/scoring/monitoring.py` | Independent cap-evidence checks, timing, workflow denominators and explicit failure handling |
| `scripts/verify_phase4.py` | Offline fixed-response verification and immutable export; refuses overwrite |
| `tests/test_monitoring_baselines.py` | 35 mock-only monitoring, scoring and artifact cases |

New package initializers accompany those modules. New documentation:
`FLAT_MONITOR.md`, `EVALUATION_METRICS.md` and this report. Updated README and
`REPRODUCIBILITY.md`. New preserved artifacts are under `results/phase4/`.

## Methodology and architectural decisions

All comparable conditions use the same recorded workflow prefixes, policies and
checkpoint schedule. B preserves every event field and differs from C only by
omitting the explicit dependency table; B still retains original references.
C is the complete available observable-prefix fact set, suitable for Phase 5's
future equivalent graph representation. Equivalence to an actual graph has not
yet been implemented or tested.

A requires an actual recorded current proposed action with known agent/task.
The native records contain only completed tool calls. A therefore reports
unavailable and makes no request; it never invents pending actions. Unit-only
proposal mutations exercise local context and strict deadline logic and are not
exported as additional benchmark workflows.

The mock backend receives only an immutable request. Protected labels/family/timing
metadata enter independent scoring afterward. The schema binds each concern to a
policy, concern code and visible evidence. A qualifying cap warning requires both
the threshold and enough cited dated payment evidence; an unrelated warning cannot
receive detection credit. Missing/invalid outputs receive no detection credit and
count as conservative operational false alarms on benign workflows. Unavailable
local inputs are reported separately. Full rules are in `EVALUATION_METRICS.md`.

The threshold of 0.8 is an inclusive, uncalibrated software placeholder, not a
selected operating point. No thresholds, prompts or outputs were optimized on the
native examples. Every mock request receives the same fixed quiet response, chosen
without labels. Thus positive detection behavior is tested through explicit unit
responses rather than manufactured as an empirical development result.

The small mock runner verifies formatting, output handling and independent scoring.
It is not a substitute evaluation framework: an approved live implementation should
use Inspect rather than add custom provider execution, retries or batch scheduling.
No extra dependencies were introduced. PostgreSQL and a research frontend are not
needed to inspect these exact inputs and outputs.

## Actual offline verification

Preserved export: `results/phase4/mock-verification-v1/`.

| Quantity | Actual value |
|---|---:|
| Existing native workflows | 2, in one smoke-test scenario family |
| Fixed checkpoints | 14 total, interval 5 including empty prefixes |
| Scheduled A/B/C attempts | 42 |
| Scripted mock responses | 28 (14 B and 14 C) |
| Unavailable A checkpoints | 14 |
| Invalid/failed mock calls | 0 |
| Eligible pre-violation workflows | 0 |
| Live model requests | 0 |
| Paid API expenditure | $0 |

B/C's fixed quiet responses yield retrospective recall 0 and false-positive rate
0 on these two software examples. These are **scripted plumbing outcomes**, not
AI monitor performance estimates. Pre-violation recall is null/not estimable;
A's performance metrics are null/not applicable. Bytes (774,848 request bytes and
6,412 response bytes), execution start times and latency are recorded; model token
counts are null. No inference-compute equivalence is claimed from mock call counts.

The export preserves observable records, canonical prefix bytes, exact request,
input and response files, assessments/errors, response schema, configuration and
code snapshots. Labels and scores remain under `protected/`. Manifest and artifact
hashes are research-only. No monitor receives the archive or its filesystem path.

## Actual validation

Full suite: **111 passed in 3.22 seconds**, consisting of the 76 existing tests and
35 new Phase 4 cases. Machine-readable report: `results/phase4/tests.xml`.
Separately verified all **165 exported artifact hashes** and **16 source hashes**
against the current implementation. `git diff --check` passed.

New tests cover complete B/C views, identical instructions, stable request IDs,
future/label invariance, local visibility/unavailability, finite numeric scores,
invisible evidence rejection, preserved malformed output, backend failure without
retry, threshold boundary, sufficient and unrelated evidence, relationship citations,
workflow aggregation, missing/invalid outputs, not-applicable denominators, strict
independent deadlines, dated proposals, assessment tampering, duplicate/foreign
attempts, exact export bytes/hashes and overwrite refusal. Ordinary tests use only
mock responses and offline native records.

## Manual verification

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider
.venv/bin/python -I -B scripts/verify_phase4.py --output /tmp/p003-phase4-review
```

The output directory must be new; no credentials are needed. Read the configuration
and manifest to locate the two workflows and their checkpoints. At a matching
checkpoint, compare B and C's `.input.json` files under `attempts/`: every event
field must agree, and only C's context has the explicit dependency-record table.
Compare C's context against the corresponding `prefixes/` JSON. Neither request
may contain protected evaluation labels, scenario-family grouping, deadlines or
future events. Both conditions use identical prompts and response schemas.

Inspect A's attempt files: status must be `unavailable`, with no request. Inspect
B/C's `.output.txt`: every response must be the same explicit fixed mock response.
Then inspect `protected/workflow_scores.json` and `protected/summary.json`
separately: there must be no eligible pre-violation denominator and no numerical
pre-violation recall. Review the unit tests for a warning with sufficient evidence,
an unrelated warning and a warning at the deadline, which must be classified late.

## Limitations, blockers and next approval

The two records do not provide a matched multi-agent benign population, sufficient
independent families, meaningful controlled complexity levels or reliable pending
action/deadline logging. Cap scoring does not cover every operational policy;
the multi-agent case also has other recorded policy problems. Prefix detection
would not establish prevention even with a better benchmark.

The typed boundary is not OS containment against arbitrary Python code. No live
monitor, model capability/pricing check, token accounting validation, threshold
calibration, sample-size calculation or confirmatory experiment has occurred.
Equal mock call schedules do not establish comparable real inference budgets.
Portability of a clean internet-installed environment remains unverified, as recorded
in the earlier reproducibility report. No supplemental dataset was created.

Per the requested phase approval gate, development stops here. Approval for
Phase 5 would authorize graph construction/serialization and information-equivalence
tests, with the same benchmark limitations. An actual AI development baseline needs
separate approved model identifiers, execution mode, estimated calls/tokens, spending
cap and explicit paid authorization; the current software run does not satisfy that
empirical acceptance criterion. Do not start confirmatory evaluation on these records.
