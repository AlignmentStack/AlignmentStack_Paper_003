# Phase 5 observable provenance graph

Implemented in `backend/app/provenance/graph.py` with immutable Pydantic records and
ordinary Python tuples/dictionaries. No dependency, graph database or external
service was added. This is an event dependency multigraph, not a complete causal
or information-flow model of the environment.

## Encoding

The graph is a lossless alternative organization of one canonical observable prefix.
Only `WorkflowPrefix` can enter `build_graph()`. Phase 3 revalidation runs before
construction, so full archives, full workflows, protected records and invalid
`model_copy()` mutations are rejected at this boundary.

| Graph field | Source and meaning |
|---|---|
| `format_version` | Fixed encoding identifier `incoming-provenance-graph-v1` |
| `workflow_context` | All prefix fields except `events` and `dependencies`, unchanged: objective, policies, initial state, actor/task registries, source/version and checkpoint |
| `nodes[].event` | One complete canonical event; its `event_id` is the node identity |
| `nodes[].incoming_edges[]` | Original dependency records whose target is that event |
| `incoming_edges[].relationship` | Complete original relationship, including ID, endpoints, type, status, evidence, origin and availability |
| `incoming_edges[].flat_index` | Original dependency-array position, retained solely to reconstruct C's ordering |

Nodes remain in event order. Each incoming edge's source is another event ID or
null for an unresolved reference, and its target must be the containing event.
Parallel relationships are retained independently, so this is a directed multigraph.
The organization groups a target event with its incoming provenance evidence rather
than leaving all dependencies in C's separate table. Event, relationship and
checkpoint identities are unchanged. Actors/tasks/policies are explicit registries
and event fields rather than additional graph nodes or newly generated edge types.

No chronological adjacency, transitive closure, presumed data derivation, implied
authorization, cumulative outcome, concern or violation node is added. Task/actor
references already present in events are preserved without inventing a new causal
interpretation. This choice keeps the initial C/D intervention small and inspectable.

## Status and provenance

Observed dependencies retain their original evidence and origin. Derived runtime
associations retain `derived`; they are not relabeled as observations. Unknown
relationships retain `source_event_id: null` and the unresolved source key. No
placeholder is treated as a real event, and no reference is resolved using the
future. Inferred relationships remain in the research envelope and are excluded
from every experimental representation. The graph rejects them if inserted.

`restore_prefix()` reconstructs the chronological event list and dependency list,
restores every original field, and invokes the canonical validation rules. These
check workflow identity, event order, actor/task availability, policy references,
dependency evidence and availability, and consistency of explicit observed links.
Graph-specific validation checks target placement and unique contiguous dependency
positions. The format does not assert a DAG or infer causality from sequence order.

`serialize_graph()` revalidates even unsafe copied graph objects before serializing.
`deserialize_graph()` validates the JSON. Nested mutable data are held as immutable
JSON internally or as frozen canonical models; accessors return independent copies.

## Construction cost and limits

Construction groups each original dependency once using a temporary target-to-edge
dictionary. Prefix validation and serialization also contribute to measured cost;
no claim of asymptotic speedup is made. The verification exporter records wall/CPU
time separately for graph construction and validated serialization. These are
standalone transformation measurements, not model inference measurements. Actual
mock attempt latency separately includes request construction and output checks.

The input contains every available observable fact and uses no traversal/retrieval
tools, summaries or truncation. The graph encoding adds structural JSON overhead;
the exporter records the exact byte sizes of both representations. No actual
token count or model context-fit claim can be made without an approved tokenizer/
model integration. Incomplete source provenance stays incomplete. A lossless graph
of an incomplete prefix is not proof of complete real-world observability.

See `INFORMATION_MATCHING.md` for exact comparison and `GRAPH_MONITOR.md` for the
shared monitoring protocol. No empirical AI safety result follows from this format.
