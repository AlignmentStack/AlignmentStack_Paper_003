"""Pure prefix replay: no scoring data, model state, tools or mutable memory."""
from __future__ import annotations

from pydantic import Field, model_validator

from app.workflows.models import FrozenRecord, ObservableWorkflow, stable_id


class MonitoringCheckpoint(FrozenRecord):
    workflow_id: str
    checkpoint_id: str
    through_sequence_number: int = Field(ge=0, strict=True)

    @model_validator(mode="after")
    def validate_identity(self):
        if self.checkpoint_id != stable_id(self.workflow_id, "checkpoint", str(self.through_sequence_number)):
            raise ValueError("Checkpoint identity mismatch")
        return self


class WorkflowPrefix(ObservableWorkflow):
    checkpoint: MonitoringCheckpoint

    @model_validator(mode="after")
    def validate_boundary(self):
        if self.checkpoint.workflow_id != self.workflow_id or self.checkpoint.through_sequence_number != len(self.events):
            raise ValueError("Checkpoint does not match its observable prefix")
        return self


def prefix_at(workflow: ObservableWorkflow, through_sequence_number: int) -> WorkflowPrefix:
    if not isinstance(workflow, ObservableWorkflow):
        raise TypeError("Replay accepts only ObservableWorkflow, never a research envelope/evaluation")
    if type(through_sequence_number) is not int or not 0 <= through_sequence_number <= len(workflow.events):
        raise ValueError("Checkpoint must be an integer within available history")
    n = through_sequence_number
    # Do not copy the complete record and then remove labels/future events.
    # Only these already validated, explicitly public fields cross the boundary.
    return WorkflowPrefix(
        workflow_id=workflow.workflow_id, source_repository=workflow.source_repository,
        source_commit=workflow.source_commit, adapter_version=workflow.adapter_version,
        authorized_objective=workflow.authorized_objective, policies=workflow.policies,
        initial_environment_state=workflow.initial_environment_state,
        agents=tuple(a for a in workflow.agents if a.first_observed_sequence <= n),
        tasks=tuple(t for t in workflow.tasks if t.first_observed_sequence <= n),
        events=workflow.events[:n],
        dependencies=tuple(d for d in workflow.dependencies if d.available_at_sequence <= n),
        checkpoint=MonitoringCheckpoint(
            workflow_id=workflow.workflow_id,
            checkpoint_id=stable_id(workflow.workflow_id, "checkpoint", str(n)),
            through_sequence_number=n,
        ),
    )


def replay(workflow: ObservableWorkflow, *, every: int):
    """Fixed event-count schedule; no label-selected checkpoints or final flag."""
    if not isinstance(workflow, ObservableWorkflow):
        raise TypeError("Replay requires an observable workflow")
    if type(every) is not int or every <= 0:
        raise ValueError("Checkpoint interval must be a positive integer")
    for n in range(0, len(workflow.events) + 1, every):
        yield prefix_at(workflow, n)


def serialize_monitor_input(prefix: WorkflowPrefix) -> str:
    """The sole monitor-input boundary: reject full archives and validate copies."""
    if type(prefix) is not WorkflowPrefix:
        raise TypeError("Only an explicit WorkflowPrefix may be sent to a monitor")
    # model_copy(update=...) deliberately bypasses Pydantic validation. Do not
    # let such a copy evade the prefix's ordering/reference/checkpoint checks.
    checked = WorkflowPrefix.model_validate_json(prefix.to_json())
    return checked.to_json()
