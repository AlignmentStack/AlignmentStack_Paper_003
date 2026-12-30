# Phase 5 graph monitoring protocol

Condition D uses the existing `make_request()` / `run_checkpoint()` path with
`build_input(prefix, "D")`. The context is a serialized provenance graph, not a
graph traversal tool or an autonomous investigative agent. There is no provider
client or real AI execution in this phase.

The graph contains complete policies, objective, initial state, events and explicit
dependencies. Shared instructions ask monitors to evaluate cumulative behavior,
cross-agent/task relationships and missing/uncertain information, localize concerns
and cite only supplied evidence. C and D have **identical** system instructions,
response schema and mock backend identity. D receives no privileged explanation,
computed violation summary, highlighted relevant node, extra review call, retrieval
capability or additional history.

The shared structured response/assessment, recommendation vocabulary and
uncalibrated inclusive 0.8 development threshold remain unchanged. D's parser
validates the graph and restores its visible fact records for policy/event/
relationship citation checks. This restoration serves output validation/scoring;
the backend itself receives only the graph request, never a second flat history.
The scorer still uses protected independent outcome labels after monitoring and
requires a policy-matched, evidence-supported concern before granting detection
credit. It is not condition I, an AI judge or an intervention mechanism.

The mock backend returns the same fixed quiet output as C at every checkpoint.
Invalid JSON, future/foreign citations, backend errors and missing results follow
the Phase 4 preservation and scoring rules. Positive citation/scoring cases use
explicit unit mocks with both direct event citations and relationship citations;
they are not reported as model successes.

The exporter stores exact graph/flat context bytes, requests, raw outputs,
assessments, timestamps, latency, resource fields and errors. Standalone graph
construction/serialization wall/CPU times are recorded separately. No model ran,
so reported token fields are null, API expenditure is zero, and no inference
budget match or safety improvement is claimed. There are no graph traversal calls.

Implemented tests show identical information and scoring access across C/D.
They cannot show that either representation helps an AI monitor. An actual model
comparison needs separately approved execution/budget and suitable benchmark data;
the current traces still lack reliable pre-violation action timing. See
`PHASE5_REPORT.md` for the actual run and remaining approval gate.
