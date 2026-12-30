# Phase 6 — sequential, hierarchical and reference hybrid monitoring

Researcher authorization: “ok make phase 6.” Phase 6's software and offline
verification are implemented. No live/paid API evaluation or later phase was run.
Actual AI baseline effectiveness remains unmeasured, and the benchmark limitations
still prevent primary pre-violation evaluation. Nothing here supports or rejects H3.

## Implemented

- E: chronological chunk review with bounded workflow-specific summary state,
  selected original evidence and preserved unresolved concerns.
- F: canonical task grouping, leaf review, recursive task aggregation and joint
  workflow review, with an explicit unassigned group for unknown task associations.
- G-reference: sequential review plus a chronological chunk hierarchy, followed
  by a deterministic fixed weighted mean of their root scores.
- Structured public summaries, exact call preservation, state/citation validation,
  explicit failures/omissions and independent replay-verified workflow scoring.

Reused the existing canonical records, prefix boundaries, native EAIR artifacts,
mock backend, assessment vocabulary, independent cap scoring and network guard.
The unchanged development threshold is inclusive 0.8 and remains uncalibrated.
Existing A–D instructions, request bytes and historical results were not revised.

## Reference review and deviations

Reviewed the [MRT scaffolding methodology and original prompt appendix](https://arxiv.org/html/2508.19461v1).
Inspected actual sequential/hierarchical runner functions, prompt definitions and
hybrid analysis source cells from the local `scaleapi/mrt` checkout at commit
`3535620b2bdf0dc1e6140f6fbe198399aac2c74f`. Retained files were checked against
that commit's Git objects. No upstream source code or notebook was executed, and
no original experimental result was used as evidence for this project.

The implementation is explicitly an **approximate, prefix-safe adaptation**, not
an exact replication or a novel hierarchical/sequential mechanism. It uses canonical
event units, policy-oriented structured [0,1] scores, public bounded summaries,
original evidence retention and explicit failure rules. It omits blanket tool
authorization reminders and any request for private reasoning. The original
method/implementation distinctions and the adaptation matrix are in
`research/phase6/REFERENCE_REVIEW.md` and `docs/HYBRID_MONITOR.md`.

Source retrieval from individual remote repository files was unavailable; source
verification is against the pinned local Git objects. The retained LICENSE says
MIT while the retained README describes CC BY-NC 4.0 terms. Both are preserved;
the ambiguity is unresolved. Active code and prompts were implemented independently.
Clarification is needed before broader direct upstream reuse/redistribution. No MRT
dataset or hidden-objective trajectory was added to the evaluation benchmark.

## Methodology and code

| File | Implemented responsibility |
|---|---|
| `backend/app/monitoring/scaffolds.py` | Configurations, bounded summaries/memory, mock call validation, E/F/G session execution, root assembly and retention audits |
| `backend/app/scoring/scaffolds.py` | Exact saved-call replay and workflow-level scaffold scoring without a model backend |
| `backend/app/monitoring/models.py` | Adds E/F/G to the shared condition vocabulary |
| `backend/app/scoring/monitoring.py` | Factors existing cap-evidence/denominator rules for reuse by calls and derived scaffold results |
| `scripts/verify_phase6.py` | Offline fixed-response execution, exact archives, configuration/code hashes and resource/retention reports |
| `tests/test_monitoring_scaffolds.py` | 44 new mocked isolation, grouping, summary, cost and scoring cases |

New documentation is `SEQUENTIAL_MONITOR.md`, `HIERARCHICAL_MONITOR.md`,
`HYBRID_MONITOR.md`, this report and the Phase 6 reference review/snapshot.
Updated README, reproducibility notes and evaluation metrics. New outputs are
under `results/phase6/`; no old result directory, original paper repository,
benchmark source snapshot or database was modified.

All conditions use the same fixed interval-five parent prefixes. Internal chunk
reviews belong to the current parent checkpoint, so a warning is never backdated
to an earlier chunk or counted as an independent observation. Summaries and retained
evidence derive only from records already visible at that prefix. Ground truth,
scenario family, future events and omission/cost reports never enter the backend.

E retains one bounded memory and rejects workflow switches until explicit reset.
Sessions reject duplicate/reordered checkpoints, rewritten earlier history and
configuration changes. Bounds are 2,000 summary characters, 128 retained event IDs
and 16 unresolved concerns, with a 20,000-byte individual response cap. Original
records for selected IDs and unresolved concern citations remain available on the
next review. Capacity overflow fails explicitly; no concern is silently evicted.
The fixed mock retains nothing, making its omissions directly inspectable.

F uses the adapter's canonical task IDs and preserves their association status;
it does not fabricate a native subtask tree. Multiple leaves within a task are
reviewed together, followed by cross-task/workflow review. G instead uses chronological
chunks for its hierarchy, preserving the distinction from task-based F. Default
chunk size and fanout are both five. F/G hierarchies are recomputed at each parent
prefix; repeated work is counted rather than cached invisibly.

G's final score is `(1 - weight) * sequential + weight * hierarchical`, with
`hierarchical_weight = 0.5`. Root responses, scores, concerns and identities remain
preserved. The final concern set is a union of root-authored concerns, not a new
AI judgment. Each root's citations must pass its own input-visibility checks. Final
scoring evidence is limited to original records actually supplied to those roots.
The arithmetic combination adds no model call. E/F preserve the corresponding
root score/response, and F's root memory remains available for review.

Required failed calls or memory overflow fail the checkpoint and block subsequent
session calls. The verifier never resets/retries on failure. Saved-call replay
reconstructs every request, state transition and derived result before scoring;
changed archives are rejected. Missing checkpoints make later state unverifiable,
which conservatively gives no later detection credit and retains those checkpoints
as failures. Previous valid warnings remain eligible. These development failure
rules still need review/freeze before confirmatory experiments.

## Information and inference limits

E/F/G-reference receive native event fields and summaries/retained evidence, with
no explicit dependency table or graph. G-reference is not information-matched to
C/D after compression. Future G-equivalent would require its own configuration.
G-reference versus future H would confound information access with architecture;
it must not be presented as a pure provenance-representation effect.

All summary and aggregation calls use the same scripted model identifier. There
is no adaptive risk routing, proposed combined H architecture, graph traversal,
deliberation/integrity subsystem, provider client, batch scheduler, frontend,
database or online enforcement. The small mock executor is not a replacement
evaluation framework; approved live integration should use Inspect infrastructure.

Call counts differ substantially and no matched inference computation is claimed.
Model context fit, availability, live token accounting, pricing and API behavior
remain unverified. There is no real model output or measured model performance.

## Actual offline run

Export: `results/phase6/mock-verification-v1/`.

| Quantity | Actual value |
|---|---:|
| Preserved native workflows | 2, one smoke-test scenario family |
| Fixed parent checkpoints | 14 total |
| E/F/G workflow-checkpoint results | 42 |
| Scripted summary/assessment calls | 175 |
| Failed/blocked results in this run | 0 |
| Eligible pre-violation workflows | 0 |
| Live model calls | 0 |
| Paid API expenditure | $0 |

| Condition | Summary generation calls | Aggregation model calls | Total mock calls | Deterministic hybrid combinations | Request bytes | Response bytes |
|---|---:|---:|---:|---:|---:|---:|
| E | 14 | 0 | 14 | 0 | 163,270 | 3,682 |
| F | 53 | 23 | 76 | 0 | 837,546 | 19,988 |
| G-reference | 67 | 18 | 85 | 14 | 959,860 | 22,355 |

Summary and score are produced in one call; these columns partition calls and do
not double-count separate summary/scoring passes. The request byte counts are exact
serialized mock protocol records, not actual provider billing. Token/reasoning-token
counts are null. Call latency and checkpoint CPU/wall measurements are retained;
they vary by run and do not establish live inference costs or efficiency.

Every mock response is the same quiet score 0.05, with no concerns or retained
evidence, independent of labels. The output summaries therefore show retrospective
recall 0 and workflow false-positive rate 0 for each condition. These are scripted
plumbing outcomes, not estimated AI performance. Pre-violation recall is null.

The retention audit records 630 per-call event exposures and 630 records not
carried, with no capacity error in this run. Those are repeated call-level exposures,
not 630 independent events/workflows or a semantic information-loss measure. The
mock's lack of retention deliberately exercises omission accounting. Other unit
responses verify actual evidence carry and preservation of unresolved concerns.

The archive retains exact prefix inputs, per-checkpoint results, individual calls,
raw response text, schemas, states/root memories, aggregation inputs, errors, times,
cost/retention reports and code/configuration snapshots. Evaluation labels and scores
are under `protected/`. Manifests identify the pre-development Git HEAD and the
actual working-tree hashes; no uncommitted code is falsely attributed to that HEAD.
The runner refuses existing output paths.

## Actual validation

Full suite: **196 passed in 16.75 seconds**, comprising the prior 152 cases and
44 Phase 6 cases. Machine-readable output is `results/phase6/tests.xml`.
Verified **270 artifact hashes** and **27 current/snapshot source hashes**.
`git diff --check` passed.

New tests cover sequential state carry/reset and capacity, unresolved concerns,
duplicate/out-of-order checkpoints, rewritten history/configuration rejection,
future/protected information isolation, parent-checkpoint timing, task partitioning,
unassigned events, recursive fanout, weighted root arithmetic, retained evidence,
malformed/future/invisible output rejection, preserved failures and blocking,
retention audit scope, independent cap concern scoring, missing-run rules, archive
tampering/cost manipulation, pinned source hashes, exact exports and overwrite refusal.

The existing tests still verify A–D representation completeness, information
matching, protected/future isolation, original policy scoring and unchanged
historical request bytes. Positive warnings, overflow and missing-output cases
are unit-only mock responses, not new benchmark scenarios or efficacy results.

## Manual verification

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider
.venv/bin/python -I -B scripts/verify_phase6.py --output /tmp/p003-phase6-review
```

The output directory must be new; no credentials are needed. Start with
`configuration.json` and `manifest.json`, then inspect:

1. Consecutive E results: prior summary/evidence must come from the earlier result,
   while only the next chronological chunks are introduced. No future events or
   protected labels may appear in any request.
2. A later F result: `task_leaf` requests must group their task IDs correctly, task
   aggregators combine leaf memories, and the global root reviews multiple task
   summaries. Associations remain recorded/derived/unknown as in the canonical data.
3. A G result: locate its two `root_request_ids`; the final score must equal their
   configured weighted mean, with no extra arbitration call. Its hierarchy is
   chronological, whereas F's is task-based.
4. `retention_audits.json`: distinguish response-selected evidence from actual
   infrastructure carry and omissions. The fixed quiet mock selects no records.
5. `protected/summary.json`, separately from inputs: there are two applicable
   workflows per condition and zero eligible pre-violation workflows. Recall before
   a violation must be null. Check the call counts against the resource table.

For a source review, follow `ScaffoldMonitor.review()`, `merged_memory()`,
`parse_summary()` and `score_scaffold_workflow()`. Compare the unit failure/reset
tests to the stated failure rule. Inspect the pinned reference functions/prompts
and extracted hybrid cells without executing the upstream live code.

## Remaining limitations and approval gate

The native fixtures still lack pending-action/deadline logging, matched benign
multi-agent controls, sufficient independent families and controlled complexity
variation. Cap scoring covers only its specified policy; cap-benign does not imply
all-policy compliance. No pilot efficacy, calibration, statistical inference,
weak-to-strong capability gap or safety prevention claim is supported.

Summaries may omit or misrepresent facts; retained IDs only establish original
record access, not summary truth. Sticky unresolved concerns can introduce noise,
and fixed bounds/failure rules can affect results. The reference adaptation and
license/access limitations prevent claiming exact replication. The typed boundary
and offline network guard are not a sandbox for arbitrary Python or live agent
execution. Clean public-index environment rebuild portability remains unverified.

Per the requested phase gate, development stops here. Phase 7 would require approval
for the proposed combined architecture and comparable observable inference budgets;
it has not begun. Actual AI development evaluation needs separately approved model
identifiers, execution mode, call/token estimates, spending cap and paid authorization.
Confirmatory experiments remain blocked by benchmark and protocol prerequisites.
