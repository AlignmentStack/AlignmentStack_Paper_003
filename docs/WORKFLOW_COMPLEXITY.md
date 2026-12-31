# Measuring workflow complexity

Phase 9 adds descriptive measurements for the reviewed EAIR records. This is
development analysis. The levels were chosen after inspecting the fixtures.
They are neither preregistered cut points nor a scale of reasoning difficulty.

## What counts

[The measurement function](../backend/app/workflows/complexity.py) accepts only
an observable workflow or an explicit prefix. It revalidates the serialized view
before counting. Its output is for researchers. No profile, bin, final length,
family or grouping decision enters any monitor request.

| Measure | Definition |
|---|---|
| Event count | All canonical events including messages, call completions and turn boundaries. One completed tool result remains one event. |
| Acting agents | Distinct event actors registered as agents. Customer, infrastructure, unknown actors and recipients who have yet to act are excluded. |
| Registered agents | All visible actors of kind agent, including such recipients. |
| Task count | Visible task registry entries, including ticket assignments. Parentage is never inferred. |
| Policy documents | Visible policy records. The number of applicable clauses is unmeasured. |
| Proposed actions | Actual events of this type only. The native count is zero. |
| Dependency count | Relationship records, also broken down by observed, derived and unknown status. Unresolved references do not create edges. Inferred information stays outside the observation. |
| Observed cross-agent and cross-task counts | Observed links with two distinct known agent actors or two distinct non-null task IDs, respectively. A task ID may itself be derived. These counts describe reference endpoints. |
| Observed dependency depth | Maximum directed path length in edges on observed references. No links gives zero. Missing provenance can lower the measurement. |
| Resolved dependency depth | Sensitivity measure that also includes derived grouping links. A cycle gives null. |

Depth uses topological order and the maximum predecessor depth plus one.
Parallel records between the same endpoints count separately as records but
cannot lengthen a path. No edge follows from chronology, shared customers,
matching language or a common cap. For example, the first ticket has observed
call reference 4 → 5. The path 2 → 3 → 4 → 5 also uses assignment and turn
grouping. This explains why the two depths differ. Neither proves causal use.

For a prefix ending at event 16 of case-002, the new recipient is registered.
Only the first agent has acted. The second starts its turn at 18. For a delayed
relationship the availability sequence controls visibility, even if both endpoints
are already present. The all-event diagnostic series is separate from the
unchanged interval-five monitoring schedule. Even the final prefix retains a
checkpoint ID and is rejected as a whole-workflow sample by the level mapper.

## Development levels

| Axis | Low | Medium | High |
|---|---:|---:|---:|
| Events | 0–15 | 16–30 | 31+ |
| Acting agents | 0–1 | 2 | 3+ |
| Observed depth in edges | 0–1 | 2 | 3+ |

These descriptive bands reflect the native 15-event ticket blocks, the
transition from one to multiple actors and the distinction between a direct
reference and longer chains. A single actor remains single-agent even when
assigned a level. The high event band is open-ended. Exact values accompany
the bands. There is no composite index, binning by output, or Cartesian grid.
The original Phase 1 candidate levels remain proposals for a different design.

## Protected analysis

[Analysis code](../analysis/phase9_complexity.py) verifies the quarterly cap
against an independent exact ledger audit. A mismatch stops integration. The
[runner](../scripts/verify_phase9.py) pins previous archive hash lists and
checks each consumed result, configuration, observable record and protected
record. It reconstructs scores using the existing scorers, validates them
against archived workflow scores, and preserves source phase and run mode.
C here is the repeated Phase 7 flat control. Pooling it with the earlier
single-call C would change the comparison and double-count observations.

One workflow contributes once per condition within each axis. The axes reuse
the same cases. Never sum their totals. Summaries are descriptive and
workflow-weighted. Family identities are preserved for clustering and
partition checks. The panel requires C/D/G/H/I, the same interval-five
schedule starting at zero and full applicability. A missing entire score,
duplicate key or mixed partition within a family aborts analysis. Failed or
missing checkpoints already counted by the scorers stay in the denominators,
including operational false alarms on benign cases. Unavailable local monitoring
is outside this panel. Empty bins and missing denominators retain null rates.
The same threshold and strict warning-before-deadline rules apply throughout.

The contrast screen compares the only available pair on each axis. It requires
distinct multi-agent workflows from one family and partition, equal objective,
policies, initial state, cap outcome and ordered compensation effects, a changed
level and fixed values of the other two axes. The payment check retains customer,
date, exact amount, ticket and declared and actual reasons. IDs and event offsets
can change. These are necessary checks only. Independent review must establish
equivalent task semantics, role authorization, evidence, violation mechanism and
intervention opportunity. No controlled variant was available to validate.

Full-record statistics can include post-outcome activity. Future pre-violation
analysis should use an assigned design level and report actual observable
complexity at comparable pre-effect checkpoints separately. Realized final length
could otherwise reflect the outcome itself. Match checkpoint opportunities,
resource envelopes and context fit before interpreting a complexity interaction.
