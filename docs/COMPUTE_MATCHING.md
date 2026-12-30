# Phase 7 configured inference envelopes

The implementation pairs H with a credible repeated full-history C control. It
establishes equal **configured call allocations and caps**, not exact internal
computation or measured token matching. No live provider ran in this phase.

## Recorded and enforced limits

Both arms use the same immutable `InferenceLimits` object, response schema,
prompt/model identifier and fixed parent checkpoints. Every planned slot is useful
review or reassessment; summary generation, task/workflow review, evidence recheck
and final model aggregation all count as calls. There are no unrecorded corrective
reviews or retries.

| Limit | Development default | Current treatment |
|---|---:|---|
| Calls/checkpoint | 16 | Entire plan checked before starting |
| Calls/workflow run | 256 | Cumulative, no in-run reset |
| Request bytes/call | 200,000 | Exact serialized mock request checked before execution |
| Request bytes/checkpoint | 3,200,000 | Cumulative preflight |
| Request bytes/workflow | 32,000,000 | Cumulative preflight |
| Output bytes/call | 20,000 | Reserved before a call, actual output checked afterward |
| Output bytes/checkpoint | 320,000 | Conservative output reservation |
| Output bytes/workflow | 4,000,000 | Conservative output reservation |
| Declared input tokens/call | 32,768 | Equal provisional allocation; unmeasured, not provider-bound |
| Declared output tokens/call | 1,024 | Equal provisional allocation; unmeasured, not provider-bound |
| Declared reasoning tokens/call | 2,048 | Equal provisional allocation; unmeasured, not provider-bound |

Bytes are mock protocol JSON, not token estimates. The token fields are declarations
for a future approved provider adapter, not validated API parameters or guarantees.
Their meaning, context fit and interaction (including whether output counts include
reasoning) must be verified for the approved model/provider before use. Reported
token values, if supplied, are checked for invalid/over-limit use. In the actual
mock run all input/output/reasoning/cache token counts are null. No provider is
silently substituted to make the protocol run.

## Reservations, failures and actual accounting

Calls are synchronous, with at most one outstanding request. Before each call the
monitor checks the exact request size and reserves room for the configured maximum
output against checkpoint/workflow byte caps. The ledger advances for executed
calls, including backend errors and invalid/oversized output. A backend can return
more than its requested allowance; actual overrun bytes are retained, the run is
marked exhausted and further calls stop. Usage is never rolled back to make the
run appear within budget. A preflight rejection makes no backend call and retains
the rejected request when one was constructed.

`BudgetState` and each checkpoint result record cumulative calls/input/output bytes
before and after execution. Validators reconcile those deltas against preserved
calls. Individual call records validate byte counts against the exact request/raw
text. Unknown token use is never converted to zero. These are mock execution guards,
not a financial spending gateway or arbitrary-code containment boundary.

## Matching report and interpretation

`compare_pair()` requires the same workflow/checkpoint, configuration and limits.
It checks exact canonical fact hashes for every executed call, planned/actual call
counts, prompt/schema/model equality and complete successful status. It reports
actual input byte differences and explicitly marks token matching unmeasured and
internal-compute equality unestablished. Failure can cause actual calls to differ
despite equal plans; failed pairs are preserved, not silently replaced or dropped.

H/C generated summaries and judgments can differ because their computation differs;
neither condition receives extra environment facts or the other's findings. C uses
all its allocation for full-history reviews and reassessment, with its own bounded
carry when enabled. Different formatting and generated summaries yield different
actual input sizes. Matching cost or request count alone does not prove equivalent
inference computation.

The verifier records planned calls, review/final-aggregation calls, declared token
allowance totals, exact bytes, actual reported usage fields, call latency and whole
monitor CPU/wall times. Whole-monitor measurements include graph preparation,
validation and budget accounting; they exclude independent scoring replay. No graph
traversal or external evidence-retrieval model call exists. API expenditure is $0.

## Before any real experiment

The current setup does **not** satisfy a claim of actual-token-matched H3 evidence.
An approved live integration must validate model availability and structured output,
bind real request/output/reasoning limits, count actual/cached/reasoning tokens,
check every primary context fits, estimate price and reserve in-flight spending.
The researcher must approve model identifiers, execution mode, cost cap and the
resource-matching tolerance before paid work. Thresholds/FPR tolerance and the
actual comparison budget still require pilot selection and preregistration.
No confirmatory budget, pricing assumption or paid execution was authorized here.
