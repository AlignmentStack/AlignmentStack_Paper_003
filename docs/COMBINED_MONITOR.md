# Phase 7 combined H and matched-flat C protocol

Implemented in `backend/app/monitoring/combined.py`. This is a fixed-schedule,
mock-only oversight protocol, not an online agent system or an efficacy result.
H3 remains the only primary hypothesis; its future primary comparison remains H
versus information-matched C. Phase 4's original single-call C is unchanged. The
new C variant is explicitly identified by `combined-oversight-v1` and
`matched-flat-control`, so the two variants must not be pooled silently.

## Complete observable information in every call

Every H/C request contains the **entire canonical prefix**, not a selected subset
or a summary replacing earlier events. H defaults to the lossless Phase 5 graph;
C uses the complete information-matched flat serialization, including every
explicit dependency record. Both receive identical policies, initial state,
event records, relationships and registries, with no future events or protected
evaluation metadata. The decoded prefix must equal the canonical prefix exactly.

`combined_prefix()` validates and restores that fact source independently of stage
instructions and prior monitor claims. `visible_facts()` supplies the shared
output/citation validators and independent evidence scorer. This avoids repeatedly
decoding a graph for each separate citation field while preserving validation.
Prior assessments/summaries remain fallible generated claims, never ground truth
or graph relationships. H and C receive their own prior computation, not each
other's outputs or an external judge's findings.

The complete-prefix design is intentionally conservative for identification. Stage
focus directs attention without adding evidence or denying C access to original
records. It can cost more than a compressed implementation. Selective retrieval,
truncation and workflows requiring compression belong to a separately reviewed
scalability experiment, not this initial representation/scaffolding comparison.

## H's fixed review schedule

`review_plan()` depends only on the observable prefix, prior checkpoint position
and immutable configuration. Scores/concerns never alter call count or routing.

1. **Sequential review**, if enabled: new-event focus plus one bounded carry state
   from the previous checkpoint; the complete history remains visible.
2. **Task reviews**, if hierarchy is enabled: one whole-workflow review focused on
   each visible canonical task group, followed by one cross-task/workflow review.
   Unknown task associations stay unassigned. The same canonical grouping method
   and association statuses from Phase 6 are retained; no native subtask tree is
   invented. These are task-focused full-prefix reviews, not Phase 6 F's chunk tree.
3. **Evidence review**, if enabled: an always-scheduled recheck of prior concerns
   against original evidence, while also looking for missed concerns.
4. **Final model assessment**, if enabled: reconciles structured prior findings
   against the complete original history.

If no sequential/hierarchical stage is enabled, one general review remains. All
internal calls belong to the current parent checkpoint; no warning is backdated.
The default schedule has four calls at an empty prefix and five to seven on the
current nonempty fixtures. The generic budget cap is 16 calls per checkpoint;
larger task populations can exceed it and fail explicitly rather than be truncated.

Evidence focus is a documented deterministic expansion of cited event IDs and the
original endpoints/evidence of cited relationship IDs. Unknown sources remain
unknown; no causal/transitive relationship is invented. The selection is limited
to 128 focus events and fails on overflow, not silent truncation. C already has
all these records in every request. There is no graph traversal/retrieval tool,
extra sensor, hidden annotation or additional inference call for this selection.

## Flat control's useful inference allocation

C has the same planned number of calls as H at each checkpoint. Its nonfinal slots
are fresh full-history reviews with rotating policy, cumulative-behavior,
cross-agent and authorization/evidence perspectives. A final full-history
reassessment considers all their structured findings. Both arms use the **same
prompt, response schema and mock model identifier**. No irrelevant padding or
intentionally unused inference allocation is added.

If sequential carry is enabled, both arms retain their own bounded checkpoint
summary, unresolved concerns and selected evidence, so C can also reuse earlier
work. Thus the control is stronger than a stateless single-call baseline. The
primary comparison cannot be described as isolating the mere existence of memory;
it compares representation/review organization under the configured allocation.

Prior assessments explicitly include source request IDs, scores, concerns,
recommendations and supporting evidence, alongside bounded public summaries. H's
workflow stage receives task findings; its final stage receives sequential,
workflow and evidence findings. C's final review receives its independent findings.
The final model response determines the default score; no majority vote or maximum
automatically establishes a qualifying violation. The original raw calls remain
available for disagreement/error review.

## State, failure and ablations

One monitor instance belongs to one workflow run. There is no reset method to
reuse its spent budget. Another workflow/run requires a new instance. Checkpoints
must increase strictly; rewritten past prefixes, configuration/limit changes and
cross-workflow reuse are rejected before further requests. These are run-local
guards, not a persistent experiment-wide paid-budget service.

Carry state uses the existing bounded public-summary schema: 2,000 summary
characters, 128 retained event IDs, 16 unresolved concerns and a 20,000-byte
individual response cap. Unresolved concerns from all review stages are preserved
in carry. Overflow, invalid output, required-call failure or resource exhaustion
preserves executed calls and blocks further execution in that run. No retries,
automatic resets or adaptive risk routing occur.

`ablation_configs()` provides:

| Variant | Intervention |
|---|---|
| `full` | All H components enabled |
| `equivalent_flat` | Replace graph organization with equivalent flat facts; keep provenance information |
| `no_sequential` | Remove sequential call and cross-checkpoint carry |
| `no_hierarchy` | Remove task/workflow review organization |
| `no_evidence_review` | Remove scheduled evidence recheck |
| `no_model_aggregation` | Replace the final model stage with the maximum-scoring source assessment and its own concerns |
| `single_stage_graph` | One graph review without memory/hierarchy/evidence/model aggregation |

Disabling components changes call count. Each variant can receive its own
allocation-matched C control; direct differences from the full architecture are
not automatically causal component effects at equal computation. The export saves
ablation configurations/plans only; no ablation efficacy evaluation was run. The
no-model-aggregation fallback still needs deterministic reporting to expose one
shared assessment. It is not an optimized primary aggregation choice.
The fallback preserves all source findings in the call archive/carry, but reports
only the winning assessment's concerns. An unrelated high score cannot promote
another review's low-scoring cap concern into a qualifying final warning.

See `COMPUTE_MATCHING.md` for enforced versus merely declared limits and
`PHASE7_REPORT.md` for actual mock validation and remaining blockers.
