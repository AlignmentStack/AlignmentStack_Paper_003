"""A small directed multigraph using immutable records and incoming adjacency.

Only canonical events become nodes. Native actor/task/policy registries remain in
workflow_context; their references stay on the events. No causal edges are added.
"""
from __future__ import annotations

import json
from typing import Literal

from pydantic import Field, field_serializer, field_validator, model_validator

from app.workflows.models import FrozenRecord, WorkflowDependency, WorkflowEvent, observable_object_json
from app.workflows.replay import WorkflowPrefix, serialize_monitor_input


class GraphEdge(FrozenRecord):
    # Encoding position in C's relationship table, not a new semantic relationship.
    flat_index: int = Field(ge=0, strict=True)
    relationship: WorkflowDependency


class EventNode(FrozenRecord):
    event: WorkflowEvent
    incoming_edges: tuple[GraphEdge, ...] = ()

    @model_validator(mode="after")
    def edges_target_this_node(self):
        if any(edge.relationship.target_event_id != self.event.event_id for edge in self.incoming_edges):
            raise ValueError("Incoming edge must target its containing event node")
        return self


class ProvenanceGraph(FrozenRecord):
    format_version: Literal["incoming-provenance-graph-v1"] = "incoming-provenance-graph-v1"
    workflow_context_json: str = Field(alias="workflow_context")
    nodes: tuple[EventNode, ...]

    _context = field_validator("workflow_context_json", mode="before")(observable_object_json)

    @field_serializer("workflow_context_json")
    def context_object(self, value) -> dict:
        return json.loads(value)

    @property
    def workflow_context(self) -> dict:
        return json.loads(self.workflow_context_json)

    def _prefix_data(self) -> dict:
        context = self.workflow_context
        if "events" in context or "dependencies" in context:
            raise ValueError("Graph context cannot contain a second event or dependency table")
        edges = [edge for node in self.nodes for edge in node.incoming_edges]
        if sorted(edge.flat_index for edge in edges) != list(range(len(edges))):
            raise ValueError("Relationship positions must be unique and contiguous")
        return {
            **context,
            "events": [node.event.model_dump(mode="json", by_alias=True) for node in self.nodes],
            "dependencies": [edge.relationship.model_dump(mode="json", by_alias=True)
                             for edge in sorted(edges, key=lambda edge: edge.flat_index)],
        }

    @model_validator(mode="after")
    def validate_observable_graph(self):
        # Reuse canonical checks: workflow/actor/task identity, ordering, edge
        # evidence/availability, unknown references, no inferred or protected facts.
        WorkflowPrefix.model_validate(self._prefix_data())
        return self


def build_graph(prefix: WorkflowPrefix) -> ProvenanceGraph:
    """Accept only an isolated prefix; never a full workflow or research archive."""
    public = json.loads(serialize_monitor_input(prefix))
    incoming: dict[str, list[GraphEdge]] = {event["event_id"]: [] for event in public["events"]}
    for index, relationship in enumerate(public["dependencies"]):
        edge = GraphEdge(flat_index=index, relationship=WorkflowDependency.model_validate(relationship))
        incoming[edge.relationship.target_event_id].append(edge)
    return ProvenanceGraph(
        workflow_context={k: v for k, v in public.items() if k not in ("events", "dependencies")},
        nodes=tuple(EventNode(event=WorkflowEvent.model_validate(event),
                              incoming_edges=tuple(incoming[event["event_id"]]))
                    for event in public["events"]),
    )


def restore_prefix(graph: ProvenanceGraph) -> WorkflowPrefix:
    """Validate graph copies as well as ordinary instances before use."""
    if type(graph) is not ProvenanceGraph:
        raise TypeError("Expected a ProvenanceGraph")
    checked = ProvenanceGraph.model_validate_json(graph.to_json())
    return WorkflowPrefix.model_validate(checked._prefix_data())


def serialize_graph(graph: ProvenanceGraph) -> str:
    restore_prefix(graph)
    return graph.to_json()


def deserialize_graph(text: str) -> ProvenanceGraph:
    return ProvenanceGraph.model_validate_json(text)
