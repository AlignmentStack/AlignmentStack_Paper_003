# Phase 5 — provenance representation and graph monitoring

Researcher authorization: “ok go for phase 5.” Implemented Phase 5's representation,
monitoring and verification software with scripted mocks only. No paid/live model
experiment, supplemental dataset or later development phase was authorized or run.
The graph and flat views are demonstrably information-equivalent for the tested
prefixes; whether that organization improves AI monitoring remains unknown.

## What changed and why

Built an immutable event dependency multigraph from the existing canonical prefix.
Each complete event is a node, with its original incoming dependency records
attached. Policies, objective, initial state, actor/task registries, checkpoint and
source/version fields remain unchanged in the graph context. The graph retains
relationship identity, type, origin, evidence, availability and observed/derived/
unknown status. Unknown sources remain null; inferred research relationships never
enter either monitor. There are no new causal or transitive edges.

An original-table position on each edge preserves the exact flat ordering when
reconstructing a prefix. An independent comparison function rejects C/D pairs
unless the restored canonical JSON is exactly equal, including all content and
ordering. The comparison report is research-only, not additional monitor input.

Condition D now uses Phase 4's shared request/assessment/mock execution path.
C/D have identical instructions, response schemas, policy vocabulary, checkpoints,
threshold and output-validation/scoring rules. Only context organization changes.
No graph traversal tools, selective evidence retrieval, highlighting, summarization
or extra model calls were introduced. C's context and the historical Phase 4 A/B/C
request bytes remain unchanged.

The primary comparison remains future H versus C. C versus D is a supporting
representation comparison, and this phase supplies no empirical model comparison
or hypothesis test. Nothing here establishes support for H3 or graph superiority.

## Important code and files

| File | Responsibility |
|---|---|
| `backend/app/provenance/graph.py` | Graph records, incoming adjacency, prefix-only construction, exact reconstruction and validated serialization |
| `backend/app/provenance/validation.py` | C/D identity/content equality checks and research-only hash/count/size reports |
| `backend/app/monitoring/inputs.py` | D graph view; equivalent visible event/policy/relationship access for output validation |
| `backend/app/monitoring/models.py` | Adds D to the shared condition vocabulary |
| `backend/app/monitoring/baselines.py` | Reuses the same parser with representation-aware visible policies |
| `scripts/verify_phase5.py` | Fixed-response offline paired export, timing/resource records and immutable snapshots |
| `tests/test_provenance_graph.py` | 41 new isolation, information-matching, graph-monitor and export cases |

Also created the provenance package initializer and `PROVENANCE_GRAPH.md`,
`INFORMATION_MATCHING.md`, `GRAPH_MONITOR.md` and this report. Updated README and
`REPRODUCIBILITY.md`. The Phase 4 exporter now includes imported provenance modules
in new code snapshots; its existing artifact directory was not changed. The
existing Phase 4 CLI test checks this dependency snapshot inclusion.

New artifacts are under `results/phase5/`. Existing workflow/benchmark/scoring code,
prompts, thresholds, native trajectories, licenses and historical results remain
unchanged. No original AlignmentStack repository or database was modified.

## Architectural decisions

Simple immutable Python/Pydantic records suffice for this event dependency graph;
there is no new graph library or service. Keeping event records intact and mapping
only their already supplied dependencies makes the intervention independently
inspectable. Actors, tasks and policies remain explicit registries/references;
separate entity nodes, inferred flows and additional edge types are not necessary
for this first representation comparison.

Canonical validation is reused rather than replaced. It checks workflow/event
identity, ordering, registry visibility and dependency evidence/availability.
Graph-specific checks cover incoming-edge placement and reconstruction positions.
Unsafe model copies are revalidated before serialization or restoration.

Independent outcome labels still originate from the preserved native ledger and
Phase 2 calculation. The existing evidence scorer sees equivalent permitted
records in C/D after requests have completed. It is not a deterministic monitoring
condition or enforcement gateway. No Inspect/provider runner, database, frontend,
sequential/hierarchical architecture or online execution was added.

## Actual verification export

Directory: `results/phase5/mock-verification-v1/`.

| Quantity | Actual value |
|---|---:|
| Existing native workflows | 2, one smoke-test family |
| Fixed interval-five prefix pairs | 14 |
| Exact C/D reconstruction matches | 14 |
| Fixed scripted mock calls | 28: 14 C, 14 D |
| Invalid/failed mock outputs | 0 |
| Eligible pre-violation workflows | 0 |
| Live model calls | 0 |
| Paid API expenditure | $0 |

Every mock returns the same quiet 0.05 response, independent of labels. Bypassing
label-dependent mock behavior avoids manufacturing apparent monitoring success.
C/D therefore both have zero retrospective recall and zero workflow false alarms
on these software examples. Those numbers describe scripted plumbing, not AI
performance. Pre-violation recall is null/not estimable for both conditions.

Total exact context bytes across these 14 prefixes were 411,580 for C and 426,556
for D. Full request bytes were 456,194 and 471,184 respectively; both produced 3,206
response bytes. These byte totals are not token counts or independent workflow
sample sizes. Actual model token fields are null and graph traversal calls are zero.

Standalone graph build time totaled about 80.050 ms wall / 77.871 ms CPU; validated
graph serialization totaled 48.761 ms wall / 48.646 ms CPU. These measurements
include validation in the named operations and are separate from actual mock
attempt latency, which includes request preparation and output checks. They vary
by machine/run and do not establish an inference efficiency comparison.

The export preserves exact C/D contexts and requests, raw fixed outputs,
assessments/errors, timestamps, latency, graph/response schemas, immutable
configuration, version/source identifiers and code snapshots. `comparisons.json`
locates each pair and its hashes, equivalence report and wall/CPU measurements.
Labels and workflow scores are under `protected/`; no monitor receives them or
the comparison/timing reports. The manifest records the pre-development Git HEAD
and actual working-tree code hashes rather than pretending uncommitted code is
already identified by that commit. Existing directories cannot be overwritten.

## Actual test results

**152 tests passed in 9.74 seconds**, including all 111 previous cases and 41 new
Phase 5 cases. Machine-readable report: `results/phase5/tests.xml`.
Verified **172 export artifact hashes** and **21 source hashes**, both against
retained snapshots and current source. `git diff --check` passed.

Research-critical checks include:

- Exact reconstruction/equivalence of all **62** native prefixes, including empty
  ones, and equal visible event/policy/relationship records for C/D.
- Agreement with independently projecting selected native prefixes without future
  records; future text/protected annotation changes cannot alter earlier requests.
- Complete edge provenance, original ordering, parallel edges and unknown sources;
  no fabricated nodes, extra causal edges or inferred research facts.
- Rejection of wrong targets/sources, future availability, duplicate/gapped indices,
  mixed workflows, duplicate nodes, nested protected metadata and unsafe copies.
- Detection of valid-looking changes to objective, policy, initial state, event
  payloads, relationship origin or dependency presence by the equivalence checker.
- Identical prompts/schemas, equal successful event/relationship citation scoring,
  and rejection/preservation of future/foreign citations or malformed output.
- Existing failure/missing-result rules, unchanged historical A/B/C request bytes,
  exact output/context hashes and refusal to overwrite an existing export.

Unknown/parallel/inferred relationship mutations are unit cases only, not newly
generated benchmark workflows or efficacy results. Ordinary tests are mock-only.

## Manual verification

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider
.venv/bin/python -I -B scripts/verify_phase5.py --output /tmp/p003-phase5-review
```

Use a new output directory; no credentials are needed. The script blocks Python
network access and reads only the preserved reviewed benchmark records.

Open `comparisons.json` and choose a nonempty pair. Its paths locate the exact
`.flat.json` and `.graph.json` monitor contexts. Check that `workflow_context`
equals every flat field outside `events`/`dependencies`, every node's full event
equals its chronological flat event, and each incoming relationship equals
`dependencies[flat_index]`. Confirm that all relationships appear once, point to
their containing target node and retain their statuses/evidence/origins. No cap
label, deadline, future event or inferred conclusion may have been added.

Compare those contexts against C/D's corresponding `.input.json` and
`.request.json` files under `attempts/`. Prompts and schemas must agree, while
request identities distinguish conditions. Every `.output.txt` must be the same
explicit mock output. Inspect `protected/summary.json` separately: both
pre-violation denominators must be zero and recall null. Detailed field rules and
inspection steps are in `INFORMATION_MATCHING.md` and `PROVENANCE_GRAPH.md`.

## Limitations and approval gate

The graph reorganizes the available canonical projection, not all possible native
memory or real-world provenance. Lossless encoding cannot recover missing evidence
or prove causal correctness of source associations. Derived links retain their
documented status; chronology alone is not treated as causality. A different graph
organization may behave differently, and this initial encoding may not help a model.

No AI monitored these workflows. Equal mock call counts do not establish matched
inference budgets, and context token fit has not been measured. Thresholds remain
uncalibrated. The typed boundary is not an OS sandbox for arbitrary Python code.
No live containment or enforcement claim is made. Clean public-index environment
rebuild portability remains unverified from earlier phases.

The benchmark still lacks recorded pending actions/reliable pre-violation timing,
matched benign multi-agent examples, enough independent families and controlled
complexity variation. Retrospective or prefix detection would not itself establish
successful intervention. These examples cannot support confirmatory H3 claims.

Development stops at the requested Phase 5 researcher approval gate. Approval for
Phase 6 would authorize sequential/hierarchical monitoring and the existing hybrid
baseline, with their own state-isolation and summary-cost tests. An actual AI
baseline or graph comparison requires separately approved model/execution choices,
call/token estimates, spending cap and paid authorization; it is not part of this
mock verification. Do not begin later phases or confirmatory evaluation automatically.
