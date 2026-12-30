# Phase 6 sequential monitor E

Implemented in `backend/app/monitoring/scaffolds.py` as `ScaffoldMonitor("E", ...)`.
It receives the same canonical prefixes and fixed checkpoints as other conditions,
but each request contains only new chronological event chunks, bounded prior memory
and the original records selected for retention. Policies, objective, initial state
and visible actor/task registries remain available. No explicit dependency table,
graph, external retrieval or hidden evaluation data is supplied.

## State and ordering

`ScaffoldConfig` defaults to five events per chunk. At an empty first checkpoint
one empty review is made. Subsequent checkpoints process events since the last
checkpoint in order; a large advance can generate multiple calls. Every internal
call belongs to the current parent checkpoint: its warning is never backdated to
an earlier chunk end. Metadata/registries are those observable at that parent prefix.

The monitor stores a workflow ID, last sequence, prefix hash, failure flag and one
bounded `Memory`. A workflow switch requires explicit `reset()`, and the verifier
creates a fresh monitor for each workflow/condition. Duplicate/decreasing checkpoints,
changes to earlier observable history or changes to the configured protocol are
rejected before further calls. There is no unbounded agent memory or stored transcript
inside the session. Experiment call archives are separate from monitoring state.

## Summary and evidence retention

Each `SummaryResponse` contains the existing assessment fields plus a concise public
summary and selected `retained_event_ids`. A request cannot cite or retain an event
whose original record it was not shown. Prior summaries are explicitly fallible,
untrusted monitor claims, never operational ground truth. No private reasoning is
requested or accessed.

Memory holds at most 2,000 summary characters, 128 retained event IDs and 16 unresolved
concerns; a single response is also limited to 20,000 serialized bytes. Original
evidence for selected IDs and unresolved concern citations is supplied on the next
review. Unresolved concerns persist even if a later response omits them. This
development protocol has no automatic concern-resolution rule; persistent false
concerns can therefore add noise. Overflow fails explicitly rather than silently
evicting concerns. Bounds are software defaults, not calibrated research choices.

The latest model summary replaces earlier summary prose. An event that is neither
selected nor cited by an unresolved concern is not supplied again through E.
The retention audit separately records response selection, actual infrastructure
carry and visible records not carried. Capacity errors produce an explicit audit
error. Citation coverage does not establish semantic accuracy of a summary, and
carrying IDs does not prove that every important fact was retained.

## Failures and cost

Malformed/oversized output, invisible citations, backend errors and memory overflow
preserve all completed calls, fail the checkpoint and block further calls in that
session until explicit reset. The verifier does not retry or reset on failure.
Later scheduled checkpoints remain recorded as blocked; scoring does not discard them.

Each summary and score is generated together in one counted mock call. Exact
requests/schema/context/raw output, timestamps, byte counts, latency, errors and
token fields are preserved. Bytes are checked against the stored text; tokens are
null because no model ran. Monitor CPU/wall time is measured outside the calls.
See `PHASE6_REPORT.md` for actual counts. This is mock-verified infrastructure,
not evidence of AI monitoring effectiveness or approved live execution.
