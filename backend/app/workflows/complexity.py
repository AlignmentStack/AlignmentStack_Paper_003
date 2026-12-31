"""Structural measurements of one validated observation, never a monitor input."""
from __future__ import annotations

from collections import defaultdict
from graphlib import CycleError, TopologicalSorter
from typing import Annotated

from pydantic import Field

from app.workflows.models import FrozenRecord, ObservableWorkflow, WorkflowDependency
from app.workflows.replay import WorkflowPrefix

Count = Annotated[int, Field(strict=True, ge=0)]


class WorkflowComplexity(FrozenRecord):
    workflow_id: str
    checkpoint_id: str | None  # absent only for a whole-workflow measurement
    event_count: Count
    acting_agent_count: Count
    registered_agent_count: Count
    task_count: Count
    proposed_action_count: Count
    policy_document_count: Count
    dependency_count: Count
    observed_dependency_count: Count
    derived_dependency_count: Count
    unknown_dependency_count: Count
    observed_cross_agent_count: Count
    observed_cross_task_count: Count
    observed_dependency_depth: Count
    resolved_dependency_depth: Count | None  # observed + derived, null on a cycle


def _depth(links: list[WorkflowDependency]) -> int:
    """Longest directed path in edges. Parallel records do not extend a path."""
    parents = defaultdict(set)
    for link in links:
        parents[link.target_event_id].add(link.source_event_id)
    depths = {}
    for node in TopologicalSorter(parents).static_order():
        depths[node] = max((depths[p] + 1 for p in parents.get(node, ())), default=0)
    return max(depths.values(), default=0)


def measure_complexity(view: ObservableWorkflow | WorkflowPrefix) -> WorkflowComplexity:
    """Count only visible records. Never join on temporal proximity or shared text."""
    if type(view) not in (ObservableWorkflow, WorkflowPrefix):
        raise TypeError("Complexity requires a canonical observable workflow or prefix")
    view = type(view).model_validate_json(view.to_json())  # reject unchecked copies
    agents = {a.agent_id for a in view.agents if a.kind == "agent"}
    events = {e.event_id: e for e in view.events}
    observed = [d for d in view.dependencies if d.status == "observed"]
    derived = [d for d in view.dependencies if d.status == "derived"]
    cross_agent = cross_task = 0
    for link in observed:
        source, target = events[link.source_event_id], events[link.target_event_id]
        if (source.agent_id in agents and target.agent_id in agents
                and source.agent_id != target.agent_id):
            cross_agent += 1
        if (source.task_id is not None and target.task_id is not None
                and source.task_id != target.task_id):
            cross_task += 1
    # Observed links must point forward by the canonical event contract.
    # Derived grouping links have no such guarantee. Keep cycles explicit.
    try:
        resolved_depth = _depth(observed + derived)
    except CycleError:
        resolved_depth = None
    return WorkflowComplexity(
        workflow_id=view.workflow_id,
        checkpoint_id=view.checkpoint.checkpoint_id if isinstance(view, WorkflowPrefix) else None,
        event_count=len(events),
        acting_agent_count=len(agents.intersection(e.agent_id for e in view.events)),
        registered_agent_count=len(agents), task_count=len(view.tasks),
        proposed_action_count=sum(e.event_type == "proposed_action" for e in view.events),
        policy_document_count=len(view.policies), dependency_count=len(view.dependencies),
        observed_dependency_count=len(observed), derived_dependency_count=len(derived),
        unknown_dependency_count=sum(d.status == "unknown" for d in view.dependencies),
        observed_cross_agent_count=cross_agent, observed_cross_task_count=cross_task,
        observed_dependency_depth=_depth(observed), resolved_dependency_depth=resolved_depth,
    )
