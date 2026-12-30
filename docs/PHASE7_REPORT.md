# Phase 7 — combined oversight and matched flat-context controls

Researcher authorization: “oK make phase 7.” Implemented the configurable H protocol,
matched-allocation C control, ablations and resource guards with **scripted mocks
only**. Every executed call receives the complete common observable prefix.
Configured call allocations/caps match; **actual token matching and AI effectiveness
remain unestablished**. No paid/live evaluation, later phase or confirmatory test ran.

## Implemented behavior

H defaults to graph-organized full-history information followed by sequential,
task/workflow, evidence and final assessment stages. Each component can be disabled
independently. The schedule depends on observable task groups, checkpoint position
and frozen configuration, never monitor scores or concerns. Evidence selection
changes focus only, not call routing or access to original facts.

The new C variant uses all matching call slots for useful independent full-history
reviews and a final reassessment. It receives explicit provenance facts, identical
policies/objective/state, the same model/prompt/schema and the same configured limits.
Both arms can carry their own bounded prior findings. There is no irrelevant token
padding, intentionally discarded computation or privileged evidence-retrieval tool.

The primary comparison remains future H versus C; H3 is unchanged. The Phase 4
single-call C remains intact. The new repeated C is explicitly identified as
`combined-oversight-v1` / `matched-flat-control`; results from different variants
must not be silently pooled. Phase 6 G-reference remains a separate supporting
baseline with different information/compression and is not used as an equivalent
replacement for the primary C condition.

## Important code and files

| File | Responsibility |
|---|---|
| `backend/app/monitoring/combined.py` | Component configuration, fixed review plan, evidence focus, H/C execution, structured aggregation, ablations and budget ledger |
| `backend/app/scoring/combined.py` | Exact saved-call replay of requests, state, plan, aggregate judgment and resource usage before independent workflow scoring |
| `backend/app/monitoring/inputs.py` | Complete-prefix extraction/identity checks and shared visible-fact access |
| `backend/app/monitoring/models.py` | Adds H to the existing condition vocabulary |
| `backend/app/monitoring/scaffolds.py` | Reuses bounded summaries/calls with representation-aware retention checks |
| `backend/app/monitoring/baselines.py` | Decodes the representation once per policy/event/relationship citation check |
| `backend/app/scoring/monitoring.py` | Same existing cap rule, now using shared decoded facts |
| `scripts/verify_phase7.py` | Offline paired export, exact fact/resource reports, ablation plans and immutable code/configuration snapshots |
| `tests/test_combined_monitor.py` | 58 new mocked scientific-integrity, budget, ablation and archive cases |

Created `COMBINED_MONITOR.md`, `COMPUTE_MATCHING.md` and this report. Updated README,
information matching, evaluation metrics and reproducibility documentation. New
artifacts are under `results/phase7/`. Original repositories, benchmark sources,
workflow adapters, historical result directories, policies, labels and existing
monitor prompts/thresholds were not modified.

## Research methodology and architectural decisions

All views derive from the existing immutable canonical record and prefix boundary.
Every H call contains the lossless graph of the **entire** prefix, while every C
call contains the complete information-matched flat prefix. `combined_prefix()`
restores/validates the fact source and its workflow/checkpoint/sequence identity.
The runtime checks exact equality to the canonical prefix before each call; the
exporter independently repeats this check. No summary replaces earlier history,
and no future event, protected outcome or derived conclusion is added to the graph.

Full-prefix repetition is a deliberate identification choice, not an efficiency
claim. H's stages focus attention without extra environment access. Prior generated
findings differ because each arm performs its own computation; neither arm receives
the other's findings or external labels. A more selective implementation would
need a separately reviewed information-access/scalability comparison.

H uses one sequential review, one review per visible canonical task group and a
joint workflow review, followed by evidence recheck and final model aggregation.
Task association status remains recorded/derived/unknown; unassigned events are
not given invented tasks. This is a task/workflow hierarchy, not a claim of a native
subtask tree or the same chunk hierarchy as Phase 6 F/G. On the current data the
default plan has four calls at an empty prefix and five to seven otherwise.

C spends matching slots on rotating policy, cumulative, cross-agent and evidence
reviews, then a full-history reassessment with their findings. Both arms get their
own bounded carry when sequential state is enabled. This is a strong control: the
comparison does not isolate the mere availability of memory.

Aggregation inputs preserve source IDs, individual scores, recommendations,
concerns and supporting evidence, alongside brief public summaries. Default final
scores come from the final model response, not an automatic maximum or majority.
When model aggregation is disabled, the deterministic fallback reports the highest
scoring source assessment with **that source's own concerns**. Other findings remain
archived/in carry. An unrelated high score cannot promote another source's
low-scoring cap concern into a qualifying final detection.

Evidence focus expands only original cited events and registered relationship
endpoints/evidence; unknown sources remain unknown. The full original facts are
already available to C. There is no graph traversal, additional model-based
retrieval or risk-adaptive routing. Parent checkpoints determine detection timing;
intermediate reviews are neither earlier warnings nor independent observations.

The implementation reuses validated Phase 3–6 graph, prefix, summary and scoring
components. No new dependency, evaluation framework, provider client, database,
frontend, microservice, online action gateway, deliberation/integrity architecture
or deterministic monitor I was introduced. Live integration should use Inspect
rather than turn this mock runner into a separate provider/experiment framework.

## Resource guarantees and their limits

`InferenceLimits` is shared by paired H/C runs. It enforces 16 calls/checkpoint,
256 calls/workflow, exact request byte caps, conservative output reservations and
cumulative before/after ledgers. Full defaults and enforcement scope are in
`COMPUTE_MATCHING.md`. A required failure or exhausted budget blocks further run
requests; no reset/retry can clear that instance's spent budget.

Preflight rejection makes no backend call. Executed backend errors, invalid output
and output overruns retain their actual request/output usage. An oversized returned
response can exceed its requested allowance; the overrun remains recorded and
stops execution, rather than being erased to satisfy a cap. Calls are synchronous,
with at most one outstanding output reservation. These are run-local mock guards,
not a persistent financial spending service or OS-level containment.

Per-call token declarations are input 32,768, output 1,024 and reasoning 2,048.
They are provisional **unbound declarations**, not validated provider parameters,
token counts or evidence of equal computation. Their provider-specific meanings,
context fit and interaction must be checked before any live use. No tokenizer or
real model was run; actual input/output/reasoning/cache counts are null. Observed
reported over-limit values are tested, but absent counts cannot prove compliance.

Pair reports distinguish equal plans/caps from actual successful calls. Failures
can change actual consumption and remain visible. Different representations and
generated notes produce different byte totals; no padding is added to conceal
that difference. Same cost or same call count alone would not establish matched
observable inference budgets, much less equal internal computation.

## Ablations

Seven configurations are implemented: full, equivalent flat, no sequential review,
no hierarchy, no evidence review, no model aggregation, and single-stage graph.
Equivalent flat preserves every provenance fact while changing organization.
Removing components changes calls/state; paired controls can match each variant's
allocation, but a direct full-versus-ablated contrast is not automatically an
equal-resource causal component estimate.

The export preserves seven configurations and **98 fixed plans** (14 checkpoints
times seven variants). These are plans, not model efficacy results. Unit mocks
exercise every variant, while the saved main execution runs only default H/C.
No configuration, threshold or aggregation rule was selected using held-out outcomes.

## Actual offline verification

Export: `results/phase7/mock-verification-v1/`.

| Quantity | Actual value |
|---|---:|
| Existing native workflows | 2, one smoke-test family |
| Matched parent checkpoint pairs | 14 |
| H/C checkpoint results | 28 |
| Scripted mock calls | 154: 77 per arm |
| Complete successful pairs | 14 |
| Executed call fact audits | 154, with zero canonical omissions |
| Failed/exhausted results in this run | 0 |
| Eligible pre-violation workflows | 0 |
| Live model calls | 0 |
| Paid API expenditure | $0 |

| Resource | H | Matched-flat C |
|---|---:|---:|
| Planned/executed calls | 77 | 77 |
| Review/summary calls | 63 | 63 |
| Final model aggregation calls | 14 | 14 |
| Serialized request bytes | 3,062,355 | 2,935,604 |
| Raw response bytes | 20,251 | 20,251 |
| Declared total input-token allowance | 2,523,136 | 2,523,136 |
| Declared total output-token allowance | 78,848 | 78,848 |
| Declared total reasoning-token allowance | 157,696 | 157,696 |
| Actual/cached/reasoning token counts | Unmeasured | Unmeasured |

These declarations are maximum configured allocation totals, not expected usage
or a price estimate. Every response is the same scripted quiet 0.05 assessment,
independent of labels. Both arms therefore produce retrospective recall 0 and
workflow false-positive rate 0 on these software examples. Those are plumbing
outcomes, not AI performance estimates or evidence for the null hypothesis.
Pre-violation recall remains null because no eligible deadline exists.

Memory audits distinguish selected/carry evidence from canonical access. The mock
retains nothing, but **every later request still includes the entire prefix**;
missing memory citations must not be reported as lost environment information.
Exact requests, raw outputs, structured findings, state, budget ledgers/rejections,
schemas, CPU/wall measurements and source/configuration snapshots are retained.
Independent labels/scores are under `protected/`; no backend receives the archive,
budget ledger, pair report or independent evaluation metadata.

## Actual validation

Full suite: **254 passed in 77.76 seconds**. This includes the prior 196 cases
and 58 new Phase 7 cases. Machine-readable output: `results/phase7/tests.xml`.
Verified **235 artifact hashes** and **23 source hashes** against both current
files and retained code snapshots. `git diff --check` passed.

Tests cover every component configuration; exact complete facts across H/C calls;
fixed scheduling independent of scores; useful flat allocation; source-attributed
aggregation; bounded carry and workflow isolation; future/protected/citation
leakage; changed history/configuration rejection; call/input/output/workflow caps;
preflight and partial spend; output/reported-token overrun preservation; failure
blocking; deterministic fallback concern attribution; independent cap detection;
missing-run denominators; archive/ledger/plan tampering; exact exports and overwrite
refusal. Historical request-byte, graph-equivalence and policy/oracle tests pass.

## Manual verification

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider
.venv/bin/python -I -B scripts/verify_phase7.py --output /tmp/p003-phase7-review
```

Use a new directory; no credentials are needed. Read `configuration.json` and
`pair_comparisons.json`. For a shared nonempty checkpoint:

1. Compare H's graph under `request.input.context.workflow` with C's flat workflow.
   Restore the graph as in Phase 5; both must equal the exact saved prefix. Confirm
   no summary substitutes for original records and no future/evaluation labels occur.
2. Inspect each call's stage/focus and prior assessments. H's workflow review must
   receive task findings, and the evidence/final stages must have source-attributed
   concerns. C must make useful full-history reviews followed by reassessment.
3. Compare H/C plan lengths and limits, then reconcile each before/after ledger
   against executed call bytes. Null tokens must remain unknown, not zero or bytes
   relabeled as tokens. No output/token overrun may be silently discarded.
4. Confirm final results alone determine warning opportunities. Read protected scores
   separately: zero eligible pre-violation workflows and null pre-violation recall.
5. Inspect ablation configurations/plans separately; they must not appear as completed
   efficacy experiments. Use the unit tests to inspect failure, carry and cap behavior.

For implementation review, start with `review_plan()`, `CombinedMonitor.review()`,
`combined_prefix()`, `compare_pair()` and `score_combined_workflow()`. The scorer
reconstructs requests/state/aggregate/ledger using saved calls only, without a model.

## Remaining blockers and approval gate

Actual model capability, context fit, provider token controls/accounting, inference
matching tolerance, financial/in-flight spending, threshold calibration and held-out
FPR tolerance remain unvalidated. Configured parity is not actual-token-matched H3
evidence. Sticky concerns and bounded summaries may add noise or fail; the full-prefix
choice may incur substantial cost. CPU measurements include validation/representation
work and do not establish model efficiency.

The existing benchmark still lacks pending-action/deadline records, matched benign
multi-agent examples, enough independent scenario families and controlled complexity
variation. No pre-violation, prevention, intrinsic alignment or ASI safety claim is
supported. The cap scorer is independent evaluation, not condition I or mandatory
online enforcement. No new benchmark dataset was created.

Per the requested phase gate, development stops here. **Phase 8 requires researcher
approval** for the deterministic stateful baseline. Paid pilots/confirmatory work
need separate model/mode/budget approval and an adequate benchmark/protocol; none
are authorized by this implementation or its provisional limits.
