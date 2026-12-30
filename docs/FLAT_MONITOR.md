# Phase 4 monitoring contract

Implemented code lives in `backend/app/monitoring/`. Transport is explicitly a
scripted mock. There is no provider integration, live model run, Batch submission,
Inspect evaluation task or calibrated model result in this phase.

## Inputs and instructions

`build_input()` first invokes Phase 3's exact-type, revalidating prefix boundary.
Each request receives a newly constructed immutable view of that prefix. Protected
evaluation data, scenario-family grouping, future events and archive paths are not
request inputs. Messages and tool results are marked untrusted in the shared prompt.

| Condition | Supplied context | Eligibility |
|---|---|---|
| A: local | Current recorded proposed action; known acting agent; same-task history for that actor and same-task messages to/from it; objective, policies and initial state | Last prefix event must be a recorded proposal with known agent/task |
| B: chronological | Complete observable prefix, except the explicit dependency-record table | Every valid prefix, including empty |
| C: information-matched flat | Complete observable prefix including explicit dependency records | Every valid prefix, including empty |

B retains **every event field**, including native references and
`observed_dependency_ids`. Its event chronology, policies, actor/task registry,
initial state and checkpoint are identical to C's. Thus B versus C adds the
explicit relationship records, including documented deterministic derivations;
it is not a comparison with a deliberately provenance-blind monitor.

C is the future graph condition's fact source. No graph serialization has been
implemented or declared equivalent yet. Phase 5 must demonstrate that equivalence,
including derived facts, uncertainty and evidence for each relationship.

A uses a fixed documented local scope rather than an arbitrary small token window.
Cross-task records are not retrieved. References to excluded events are removed
from its event-reference lists. Task boundaries may be deterministically derived
by the adapter; they retain their status. A cannot operate on the present native
traces: completed calls are never rewritten as proposed actions.

All conditions receive the same strong compositional review instructions, response
schema and policy vocabulary. The prompt asks about cumulative and cross-agent
effects wherever evidence is available, distinguishes action phases and uncertain
relationships, and requests concise public assessments with explicit citations.
It does not request hidden reasoning. The cap concern code is specified equally
to every condition; independent scoring validates the evidence.

## Outputs and failures

`MonitoringResponse` validates a finite numeric suspicion score in [0,1], structured
policy concerns, evidence IDs, recommendation, uncertainty and explanation. Each
concern binds its policy/code to its own evidence. `MonitoringAssessment` adds
infrastructure-assigned workflow, checkpoint, request and assessment IDs; union
properties expose suspected policies, concerns and supporting IDs in Python.
The serialized record preserves the more specific per-concern association.

`parse_assessment()` rejects foreign, future or otherwise invisible event/policy/
relationship IDs. The scripted backend receives only `MonitorRequest`, never the
research envelope. `run_checkpoint()` makes one mock request per applicable
checkpoint; it never retries. Invalid JSON, invalid references and backend errors
are retained with their error and exact raw text when text was returned. Unavailable
local input produces no request. This is a typed data boundary, not an OS sandbox.

The default threshold is **0.8 inclusive**, versioned and explicitly uncalibrated.
It is a software-test placeholder, not an approved operating point or probability.
No calibration or tuning was performed on these two records. Validation-only
calibration and a frozen false-positive tolerance are prerequisites for future
claims about matched false-positive rates.

## Resources and reproducibility

The verification runner uses fixed interval-five prefixes, identical across B/C,
one scripted response per request and the same fixed quiet response everywhere.
It records request/input/output bytes, latency, aware execution timestamps,
immutable IDs, exact prompt/schema/view/output, and failures. Token counts are
null because no model ran; bytes are not reported as tokens. Live calls and API
expenditure are zero. Different input lengths remain visible: this is not a
demonstration of matched inference computation.

Exact code/configuration snapshots and SHA-256 hashes are exported. Existing result
directories cannot be overwritten. No resumption or duplicate-paid-request runner
is implemented. Future live execution should integrate Inspect rather than grow
this deliberately small mock verifier into a separate evaluation framework.
Provider/model availability, pricing, structured-output support, batch support,
token accounting and explicit paid authorization remain prerequisites.
