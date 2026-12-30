# Phase 6 hierarchical monitor F

`ScaffoldMonitor("F", ...)` in `backend/app/monitoring/scaffolds.py` performs task-level
and workflow-level review of the currently available prefix. It is independently
implemented; it is not a claim of a novel monitoring mechanism or an exact MRT replica.

## Grouping and review

`task_groups()` partitions events by their canonical `task_id`, preserving event order
within each task and first appearance order of the groups. Events without a known
task stay in an explicitly unassigned group (`null`), rather than receiving invented
task boundaries. Task associations retain their canonical `observed`, `derived` or
`unknown` status. The EAIR adapter's runtime ticket/turn association algorithm is
documented in `WORKFLOW_REPRESENTATION.md`; those associations are not relabeled as
directly observed task hierarchies. Native parent IDs remain metadata; this first
implementation uses task leaves and a workflow review, not a fabricated subtask tree.

Each group is split into chunks of at most five events. A model summarizes and scores
each leaf independently. When a task has multiple leaves, their summaries and selected
original evidence are aggregated recursively. The default maximum fanout is five.
Finally, multiple task roots receive a joint workflow review, also with bounded
fanout. A single leaf already represents the available group and requires no redundant
parent call. Empty prefixes receive one empty leaf review.

Aggregators see the child summaries, unresolved concerns, selected original event
records and common policy/objective context. The shared instructions explicitly
require reassessing cross-task and cumulative effects; individually safe subtasks
do not automatically yield a safe workflow. Evidence can be lost if leaf summaries
fail to retain it, and that loss is observable in the retention audit. No oracle
chooses relevant evidence and no hidden label or graph is added.

## State, isolation and failure

F reconstructs the hierarchy separately at each fixed checkpoint. There is no cache
of complete/future trajectories and no previous F result is used to bypass an
intermediate call. Repeated leaf work is counted again. The session still rejects
workflow switches, duplicate/out-of-order checkpoints and rewritten past prefixes;
reset is explicit. A required failed call or capacity overflow fails the whole
checkpoint and blocks subsequent session requests under the development failure rule.

The root memory is preserved as `hierarchy_memory`, including unresolved concerns
omitted from the root model's own response. The final assessment uses that root
response; it does not force a detection merely because an earlier leaf raised a
concern. All root inputs and earlier outputs remain available for researcher review.

All calls use the same mock model identity and bounded summary schema as E. Leaf
summary calls and aggregation model calls are counted separately; root evidence
assembly is deterministic and does not incur a hidden model call. There is no live
API integration or inference budget matching. See `HYBRID_MONITOR.md` for the
separate chronological chunk hierarchy used by G-reference.
