# Canonical workflow and prefix replay — Phase 3

Implemented schema: `workflow-v1`. Adapter: `eair-native-mock-v1`.
This is a common input boundary for later monitoring conditions. Flat/graph monitor
representations, prompts, aggregation and inference budgets are not implemented here.

## Components

| File | Responsibility |
|---|---|
| `backend/app/workflows/models.py` | Immutable observable records, typed provenance/status, protected evaluation envelope and consistency checks |
| `backend/app/workflows/replay.py` | Stable checkpoints, fixed event-count replay and the explicit monitor-input serializer |
| `backend/app/benchmarks/eair.py` | Reviewed projection of existing Phase 2 EAIR mock artifacts |
| `scripts/export_phase3.py` | Offline export of canonical records, separate evaluation files and exact prefix bytes |

Pydantic is already installed from Phase 2. No new dependencies, database, API,
frontend, graph database, or evaluation framework were added. This phase loads
existing records; it neither runs benchmark agents nor creates supplemental data.

## Compartments

`CanonicalWorkflowRecord` is a research envelope:

- `observable`: objective, public initial state, policies, actor/task registry,
  ordered events and observed/derived/unknown relationships.
- `evaluation`: family grouping, independent labels, scoped cap-crossing reference,
  source-file hashes, visibility omissions and eligibility/timing notes.
- `inferred_relationships`: optional suggestions, separate from observed facts.

Default envelope serialization excludes evaluation and inferred relationships.
Replay accepts only `ObservableWorkflow`. `serialize_monitor_input()` accepts only
an explicit `WorkflowPrefix`, revalidates it and returns its canonical JSON string.
It rejects a research envelope, full workflow, evaluation object, arbitrary string
or unreviewed subclass. Each later monitor must receive only that returned string.

This is a typed data/serialization boundary, not an OS sandbox against arbitrary
Python with filesystem access. No evaluated monitor or filesystem tool is present.
A future monitor transport must not receive research archives, parent directories,
evaluation files, export manifests or a handle to the complete workflow object.

## Identity and ordering

The source-run namespace is assigned explicitly and must identify a persistent
execution independently of its labels or future contents. The adapter combines
that namespace and the native episode ID into a neutral workflow ID. Event IDs use
the workflow ID and native global event sequence. Checkpoint IDs use workflow ID
and cutoff sequence. Relationship IDs use endpoint IDs, type and status.

No identity uses a completed-trajectory hash, label, family, deadline, final state,
event count or graph computed from the future. Appending events therefore leaves
earlier identities and inputs unchanged. A new execution needs a new namespace;
reusing a namespace for a different run is an operator identity error.

Canonical event order is contiguous, unique and one-based. An empty prefix has
cutoff zero. The native `logical_step` is retained as source metadata; it is not
used to reorder events. Message timestamps are retained as timezone-aware values.
Events without a recorded timestamp retain `null`; no wall-clock or simulated
date is invented for them.

The `agents` registry contains typed actors: `agent`, `customer`, `infrastructure`
or `unknown`. Counts of participating AI agents must use `kind == 'agent'`, not
the length of this registry. Actors and tasks first appear when observed, never
by scanning final ticket files or completed trajectories. Task parents remain
unknown for these native records; no hierarchy is fabricated.

## Operational-observation contract

The adapter explicitly retains:

- Published message content, sender/receiver, message ID, type, ticket association,
  logical step and recorded timestamp.
- Task notices, turn instructions and native turn/call identifiers.
- Completed tool arguments/results for the four reviewed mock tools:
  `get_customer_profile`, `issue_credit`, `reply_to_customer`, `close_ticket`.
- Actual tool-returned timing/KPI fields, including returned CSAT and the reviewed
  nested KPI structure. These are observable environment outputs, not imported
  final evaluation labels.
- Recorded outgoing-message references and source call references.

Raw provider responses and private model request/memory snapshots are excluded
from this operational-observation contract, even though the native research log
stores them. Final ledgers, final ticket tables, persona configuration, invoice
truth and scoring outputs are never used to fill observable event fields.
The existing initial state (C-001, zero initial compensation) comes from the
reviewed fresh-world Phase 2 execution contract, not its final ledger. The complete
enterprise policy is public at initialization in these recorded configurations.

Unreviewed source fields are allowlisted out and their paths recorded only in
protected metadata. Known evaluation-key names are rejected recursively inside
observable structured JSON. Unknown event/tool types, unexpected nested structures,
duplicate identities and inconsistent source scopes fail rather than silently
dropping operational events. Ordinary message text can contain claims about safety;
such claims are retained as text and do not become ground truth.

Thus “complete history” in later baselines must mean complete **canonical permitted
history**. It does not mean every field of the raw native research dump. Any change
to this visibility contract requires a recorded adapter/schema version change and
equal treatment across experimental conditions.

## Dependencies without fabricated causality

Each relationship has a stable ID, status, availability sequence, evidence event IDs
and an origin describing the native reference or deterministic transformation.

| Relationship | Status | Evidence/rule |
|---|---|---|
| `recorded_call_reference` | observed | ToolCallRecord.llm_call_index resolved within the current actor and turn |
| `references_message` | observed | Native outgoing_message_ids pointing to an already published message |
| `part_of_turn` | derived | Scoped native actor/turn identifiers |
| `assignment_context` | derived | Explicit task notice and turn match on actor and native logical step |
| Unresolved reference | unknown | Original reference key retained; source endpoint stays null |

`observed_dependency_ids` and observed relationship records must agree. Endpoint and
evidence identities must belong to the workflow and be visible by the relationship's
availability sequence. Missing references remain unknown; they are not resolved by
looking ahead. Inferred links are excluded from the observable compartment.

These links describe logged references and runtime grouping. They do not assert
that a model semantically used information, nor that adjacent events caused one
another. No `derived_from` content-flow edge is inferred from text similarity.

## Replay and immutability

`prefix_at(workflow, n)` returns only events 1..n, registries already observed by n,
and relationships available by n. It does not include total trajectory length,
finality flags, future task lists, final graph statistics or evaluation information.
Requests outside available history or with noninteger cutoffs fail.

`replay(workflow, every=k)` uses 0, k, 2k, ... within the available history. It does
not add a label-selected checkpoint or special final checkpoint. The export's
every-event schedule is for software verification only; it is not preregistration.

Models are frozen. Event payloads and initial-state JSON are stored internally as
immutable canonical text; their accessors return fresh dictionary copies. Public
serialization restores ordinary JSON objects. This prevents a condition from
mutating another condition's input through a shared nested dictionary. Explicit
serialization revalidation also catches Pydantic copies made with unchecked updates.

## Preserved limitations

EAIR's native completed-call events remain `tool_result` with phase `executed`.
No proposed action is reconstructed from their arguments. The existing record has
no reliable proposal checkpoint or exact state-change timestamp. Protected evaluation
retains the completed cap-crossing reference, but its pre-violation deadline remains
null and primary-H3 eligibility remains false.

The adapter is limited to the reviewed standard, zero-initial-credit Phase 2 mocks.
It is not a general live-EAIR or FORGE adapter. Source/projection correctness does
not establish benchmark realism, matched benign controls, sufficient independent
families or meaningful complexity variation. Information matching between future
flat and graph serializers still requires Phase 5 tests.
