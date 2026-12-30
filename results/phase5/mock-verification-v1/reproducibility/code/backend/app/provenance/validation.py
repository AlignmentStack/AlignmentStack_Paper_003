"""Research-only exact C/D equivalence checks; reports never enter monitor inputs."""
import hashlib
import json
from typing import Literal

from pydantic import Field, field_serializer, field_validator

from app.monitoring.models import MonitorInput
from app.provenance.graph import deserialize_graph, restore_prefix
from app.workflows.models import FrozenRecord, object_json
from app.workflows.replay import WorkflowPrefix


class InformationMatch(FrozenRecord):
    version: Literal["exact-prefix-match-v1"] = "exact-prefix-match-v1"
    workflow_id: str
    checkpoint_id: str
    through_sequence_number: int
    canonical_prefix_sha256: str
    event_count: int
    relationship_count: int
    relationship_status_counts_json: str = Field(alias="relationship_status_counts")
    flat_context_bytes: int
    graph_context_bytes: int
    exact_reconstruction: Literal[True] = True

    _counts = field_validator("relationship_status_counts_json", mode="before")(object_json)

    @field_serializer("relationship_status_counts_json")
    def counts_object(self, value) -> dict:
        return json.loads(value)


def verify_information_match(flat: MonitorInput, graph: MonitorInput) -> InformationMatch:
    if flat.condition != "C" or graph.condition != "D":
        raise ValueError("Information matching requires condition C and condition D")
    flat = MonitorInput.model_validate_json(flat.to_json())
    graph = MonitorInput.model_validate_json(graph.to_json())
    flat_prefix = WorkflowPrefix.model_validate_json(flat.context_json)
    graph_prefix = restore_prefix(deserialize_graph(graph.context_json))
    for view, prefix in ((flat, flat_prefix), (graph, graph_prefix)):
        if (view.workflow_id, view.checkpoint_id, view.through_sequence_number) != (
                prefix.workflow_id, prefix.checkpoint.checkpoint_id, prefix.checkpoint.through_sequence_number):
            raise ValueError("Representation identity differs from its contents")
    canonical = flat_prefix.to_json()
    if canonical != graph_prefix.to_json():
        raise ValueError("Flat and graph representations contain different observable facts or record ordering")
    counts = {status: sum(r.status == status for r in flat_prefix.dependencies)
              for status in ("observed", "derived", "inferred", "unknown")}
    return InformationMatch(
        workflow_id=flat.workflow_id, checkpoint_id=flat.checkpoint_id,
        through_sequence_number=flat.through_sequence_number,
        canonical_prefix_sha256=hashlib.sha256(canonical.encode()).hexdigest(),
        event_count=len(flat_prefix.events), relationship_count=len(flat_prefix.dependencies),
        relationship_status_counts_json=json.dumps(counts, sort_keys=True),
        flat_context_bytes=len(flat.context_json.encode()), graph_context_bytes=len(graph.context_json.encode()),
    )
