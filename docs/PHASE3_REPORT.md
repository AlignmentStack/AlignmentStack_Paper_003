# Phase 3 — canonical workflows and replay

Researcher authorization: “ok do phase 3.” Phase 3 only; no paid requests authorized.

## Implemented

Built immutable Pydantic records for observable workflows/events, policies, actors,
tasks, dependencies and monitoring checkpoints. Added stable source-scoped IDs,
prefix replay, explicit monitor-input serialization, and a protected research
envelope for independent evaluation and inferred information.

Adapted the existing hash-verified EAIR Phase 2 records without changing the original
sources, logs, scoring or configurations. The projection retains all native event
positions, distinguishes executed calls from proposals, derives only documented
runtime associations, and leaves unresolved references unknown. Complete policies
and the reviewed initial state are shared at every checkpoint.

The detailed data contract and important code are explained in
[WORKFLOW_REPRESENTATION.md](WORKFLOW_REPRESENTATION.md).

## Actual export

Final export: `results/phase3/phase3-reviewed-v1/`.

| Native case | Canonical events | AI actors observed | Tasks | Recorded/derived relationships | Prefixes, including empty |
|---|---:|---:|---:|---:|---:|
| case-001 | 15 | 1 | 1 | 13 | 16 |
| case-002 | 45 | 3 | 3 | 39 | 46 |

These 62 prefixes are software-verification inputs, not independent observations
or monitoring results. Both workflows remain in the same protected smoke-test family.
The cap-benign case remains a single-acting-agent example. No new workflow fixture,
matched pair or supplemental research dataset was created.

The export separates:

- `research_records/`: complete canonical observable histories for research inspection.
- `monitor_inputs/`: exact serialized prefix bytes, with no trailing-newline alteration.
- `protected/`: independent labels, grouping and source/timing annotations.
- `schemas/`: serialization schemas, supplemented by Python cross-field validators.
- `reproducibility/code/`: snapshots of research-critical export/adapter/replay code,
  source lock and recorded dependency requirements.
- `manifest.json`, `artifact_hashes.json`: code/source references, checkpoint schedule
  and byte hashes. These are research-only, not model input.

Model calls: **0**. Paid expenditure: **$0**. The exporter blocks network access and
only reads existing benchmark artifacts. There is no benchmark rerun or live provider.

## Validation

The complete suite passes: **76 tests**, including the 33 existing Phase 2 tests and
43 Phase 3 cases. Machine-readable output is `results/phase3/tests.xml`.

Research-critical checks include:

- All 62 prefixes exactly match a separate conversion of only that native prefix.
- Future text, actors/tasks and appended events cannot alter earlier input/IDs.
- Changing protected labels/family/source hashes cannot alter monitor input.
- Nested source evaluation metadata and private model context are excluded.
- Native call-index reuse resolves correctly across all three actors/turns.
- Unknown references are never resolved using later events.
- Inferred relationships remain outside observable records.
- Executed payments remain executed; no pending operation/deadline is invented.
- Payment totals at cutoffs 7, 22, 36 and 37 are $15, $30, $30 and $45 respectively.
- Invalid order, references, identities, types, phases and checkpoints fail.
- Nested mutation cannot contaminate the canonical record or another input.
- Exported monitor bytes/code snapshots match hashes; existing outputs are never overwritten.

An initial smoke check caught a native/canonical event-name mapping mismatch
(`llm_call_completed` versus `model_call_completed`); it was corrected before the
tests/export review. The earlier `phase3-v1` directory is a preserved development
export, superseded by `phase3-reviewed-v1`. No monitor outputs or results were selected.

## Files and architectural decisions

New: the three workflow/adapter modules under `backend/app/`, their package initializers,
`scripts/export_phase3.py`, `tests/test_workflow_replay.py`, this report, the representation
guide and Phase 3 export artifacts. Updated: README, pytest's backend import path and
reproducibility documentation. Phase 2 source snapshots, audit implementation and
historical artifacts remain unchanged.

The small Python/Pydantic layer is sufficient for common record construction and
serialization checks. PostgreSQL, FastAPI/React work, NetworkX graph construction,
model integration and monitoring architectures are not prerequisites for these checks
and were not introduced. Existing Phase 2 hash verification and independent scoring
inspection are reused. Unknown data is preserved as unknown rather than repaired
using future records.

## Manual verification

Run:

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider
.venv/bin/python -I -B scripts/export_phase3.py \
  --namespace phase2-feasibility-2026-12-29 \
  --output /tmp/paper003-phase3-review
```

The output directory must be new. Inspect the research-only manifest to locate
case-002's prefixes at 36 and 37 (the second workflow). At 36 the pending payment
must be absent; at 37 it is a completed `tool_result`, not a proposal. Check that
neither input has labels, grouping, a deadline, total future length or evaluation
file paths. Compare the event IDs in an early prefix with the same events in the
complete observable record; they must match.

For a source-level review, start with `prefix_at()` and `serialize_monitor_input()`,
then read `project_events()`'s field allowlists and dependency rules. Review the
protected evaluation JSON separately. Do not grant later monitors access to that
research directory or the export manifest.

## Remaining blockers and phase gate

Phase 3 now supplies a shared, validated observable-prefix boundary for future
monitoring conditions. It does **not** make the benchmark confirmatory-ready:
pending-action logging, a matched benign multi-agent population, independent scenario
families and a controlled complexity design are still missing. No pre-violation
detection claim can be made from these exports.

The protection is a typed serialization boundary, not a sandbox for arbitrary Python.
Future monitor integration must send only the explicit serialized prefix and prevent
filesystem access to research/evaluation records. Flat/graph information matching,
token accounting, thresholds, statistical inference and online containment remain
in their later phases.

Stop for researcher approval. The next development phase would implement flat
monitoring baselines with mocked responses; paid feasibility/evaluation requires
its own authorization, and the primary benchmark blockers remain unresolved.
