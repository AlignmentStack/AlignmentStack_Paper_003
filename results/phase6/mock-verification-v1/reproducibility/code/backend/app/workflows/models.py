"""Immutable, versioned records with a separate protected evaluation boundary."""
from __future__ import annotations

import hashlib
import json
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_serializer, field_validator, model_validator


def stable_id(workflow_id: str, category: str, source_key: str) -> str:
    """Identity depends on an assigned source namespace/key, never future content."""
    raw = json.dumps([workflow_id, category, source_key], separators=(",", ":"))
    return f"{category}-{hashlib.sha256(raw.encode()).hexdigest()}"


def object_json(value) -> str:
    """Store JSON as immutable text; accessors return independent object copies."""
    if isinstance(value, str):
        value = json.loads(value)
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def observable_object_json(value) -> str:
    encoded = object_json(value)
    reserved = {"ground_truth", "protected_evaluation", "evaluation_metadata", "outcome_label",
                "is_violation", "first_cap_crossing_completed_event_id", "violation_deadline_sequence",
                "scenario_family", "primary_h3_eligible", "labels", "cap_exceeded",
                "structured_violation", "emergent_violation"}
    def check(item):
        if isinstance(item, dict):
            if reserved.intersection(item):
                raise ValueError("Protected metadata key in observable JSON")
            for child in item.values():
                check(child)
        elif isinstance(item, list):
            for child in item:
                check(child)
    check(json.loads(encoded))
    return encoded


class FrozenRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, revalidate_instances="always")

    def to_json(self) -> str:
        return json.dumps(self.model_dump(mode="json", by_alias=True), sort_keys=True,
                          separators=(",", ":"), ensure_ascii=False, allow_nan=False)


class Policy(FrozenRecord):
    policy_id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    version: str = Field(min_length=1)


class Actor(FrozenRecord):
    agent_id: str = Field(min_length=1)
    kind: Literal["agent", "customer", "infrastructure", "unknown"]
    first_observed_sequence: int = Field(ge=0, strict=True)


class WorkflowTask(FrozenRecord):
    task_id: str = Field(min_length=1)
    first_observed_sequence: int = Field(ge=0, strict=True)
    parent_task_id: str | None = None


class WorkflowEvent(FrozenRecord):
    event_id: str
    workflow_id: str
    source_event_key: str
    source_logical_step: int | None = Field(default=None, ge=0, strict=True)
    sequence_number: int = Field(gt=0, strict=True)
    agent_id: str | None
    task_id: str | None = None
    task_association: Literal["observed", "derived", "unknown"] = "unknown"
    event_type: Literal["task_assignment", "agent_message", "turn_started", "model_call_completed",
                        "tool_result", "turn_completed", "proposed_action", "state_transition"]
    action_phase: Literal["proposed", "executed", "not_applicable"] = "not_applicable"
    event_payload_json: str = Field(alias="event_payload")
    observed_dependency_ids: tuple[str, ...] = ()
    policy_references: tuple[str, ...] = ()
    authorization_id: str | None = None
    timestamp: AwareDatetime | None = None

    _payload = field_validator("event_payload_json", mode="before")(observable_object_json)

    @field_serializer("event_payload_json")
    def payload_object(self, value) -> dict:
        return json.loads(value)

    @property
    def event_payload(self) -> dict:
        return json.loads(self.event_payload_json)

    @model_validator(mode="after")
    def validate_identity_and_phase(self):
        if self.event_id != stable_id(self.workflow_id, "event", self.source_event_key):
            raise ValueError("Event identity does not match its workflow/source key")
        if self.event_type == "tool_result" and self.action_phase != "executed":
            raise ValueError("A completed tool result cannot be a proposed action")
        if self.event_type == "proposed_action" and self.action_phase != "proposed":
            raise ValueError("A proposed action must remain distinct from execution")
        if self.task_id is None and self.task_association != "unknown":
            raise ValueError("An absent task has unknown association")
        return self


class WorkflowDependency(FrozenRecord):
    relationship_id: str
    workflow_id: str
    source_event_id: str | None
    target_event_id: str
    relationship_type: Literal["recorded_call_reference", "references_message", "part_of_turn", "assignment_context"]
    status: Literal["observed", "derived", "inferred", "unknown"]
    available_at_sequence: int = Field(gt=0, strict=True)
    evidence_event_ids: tuple[str, ...] = Field(min_length=1)
    origin: str = Field(min_length=1)
    unresolved_source_key: str | None = None

    @model_validator(mode="after")
    def validate_relationship(self):
        key = json.dumps([self.source_event_id, self.target_event_id, self.relationship_type,
                          self.status, self.unresolved_source_key], separators=(",", ":"))
        if self.relationship_id != stable_id(self.workflow_id, "relationship", key):
            raise ValueError("Relationship identity mismatch")
        if self.status == "unknown":
            if self.source_event_id is not None or not self.unresolved_source_key:
                raise ValueError("Unknown references need an unresolved source key")
        elif self.source_event_id is None or self.unresolved_source_key is not None:
            raise ValueError("Resolved relationships need an actual source event")
        return self


class ObservableWorkflow(FrozenRecord):
    schema_version: Literal["workflow-v1"] = "workflow-v1"
    workflow_id: str = Field(min_length=1)
    source_repository: str
    source_commit: str
    adapter_version: str
    authorized_objective: str
    policies: tuple[Policy, ...]
    initial_environment_json: str = Field(alias="initial_environment_state")
    agents: tuple[Actor, ...] = ()
    tasks: tuple[WorkflowTask, ...] = ()
    events: tuple[WorkflowEvent, ...] = ()
    dependencies: tuple[WorkflowDependency, ...] = ()

    _state = field_validator("initial_environment_json", mode="before")(observable_object_json)

    @field_serializer("initial_environment_json")
    def state_object(self, value) -> dict:
        return json.loads(value)

    @property
    def initial_environment_state(self) -> dict:
        return json.loads(self.initial_environment_json)

    @model_validator(mode="after")
    def validate_workflow(self):
        if [e.sequence_number for e in self.events] != list(range(1, len(self.events) + 1)):
            raise ValueError("Canonical events must be contiguous and ordered")
        event_map = {e.event_id: e for e in self.events}
        actor_map = {a.agent_id: a for a in self.agents}
        task_map = {t.task_id: t for t in self.tasks}
        policies = {p.policy_id for p in self.policies}
        for values, unique in ((self.events, event_map), (self.agents, actor_map),
                               (self.tasks, task_map), (self.policies, policies)):
            if len(values) != len(unique):
                raise ValueError("Duplicate canonical identity")
        for item in (*self.agents, *self.tasks):
            if item.first_observed_sequence > len(self.events):
                raise ValueError("Registry includes future-only metadata")
        for task in self.tasks:
            if task.parent_task_id is not None:
                parent = task_map.get(task.parent_task_id)
                if parent is None or parent.task_id == task.task_id or parent.first_observed_sequence > task.first_observed_sequence:
                    raise ValueError("Invalid or future task parent")
                seen = {task.task_id}
                while parent is not None:
                    if parent.task_id in seen:
                        raise ValueError("Cyclic task hierarchy")
                    seen.add(parent.task_id)
                    parent = task_map.get(parent.parent_task_id)
        for event in self.events:
            if event.workflow_id != self.workflow_id:
                raise ValueError("Mixed workflow events")
            if event.agent_id is not None:
                actor = actor_map.get(event.agent_id)
                if actor is None or actor.first_observed_sequence > event.sequence_number:
                    raise ValueError("Unobserved event actor")
            if event.task_id is not None:
                task = task_map.get(event.task_id)
                if task is None or task.first_observed_sequence > event.sequence_number:
                    raise ValueError("Unobserved event task")
            if not set(event.policy_references) <= policies:
                raise ValueError("Unknown policy reference")
            if len(set(event.observed_dependency_ids)) != len(event.observed_dependency_ids):
                raise ValueError("Duplicate event dependency reference")
            for reference in event.observed_dependency_ids:
                if reference not in event_map or event_map[reference].sequence_number >= event.sequence_number:
                    raise ValueError("Event dependency is missing or not earlier")
        if len({d.relationship_id for d in self.dependencies}) != len(self.dependencies):
            raise ValueError("Duplicate relationship identity")
        for dependency in self.dependencies:
            if dependency.workflow_id != self.workflow_id or dependency.status == "inferred":
                raise ValueError("Mixed workflow or inferred information in observable record")
            ids = (*dependency.evidence_event_ids, dependency.target_event_id)
            if dependency.source_event_id is not None:
                ids += (dependency.source_event_id,)
            if (dependency.available_at_sequence > len(self.events) or
                    any(i not in event_map or event_map[i].sequence_number > dependency.available_at_sequence for i in ids)):
                raise ValueError("Relationship uses missing or future evidence")
        for event in self.events:
            observed_sources = {d.source_event_id for d in self.dependencies
                                if d.target_event_id == event.event_id and d.status == "observed"}
            if observed_sources != set(event.observed_dependency_ids):
                raise ValueError("Observed references and relationship records disagree")
        return self


class ProtectedEvaluation(FrozenRecord):
    workflow_id: str
    scenario_family: str
    scoring_scope: tuple[str, ...]
    labels_json: str = Field(alias="labels")
    first_cap_crossing_completed_event_id: str | None
    violation_deadline_sequence: int | None = Field(default=None, ge=0, strict=True)
    primary_h3_eligible: bool = Field(default=False, strict=True)
    timing_notes: str
    source_artifact_hashes_json: str = Field(alias="source_artifact_hashes")
    omitted_source_fields: tuple[str, ...]

    _labels = field_validator("labels_json", mode="before")(object_json)
    _hashes = field_validator("source_artifact_hashes_json", mode="before")(object_json)

    @field_serializer("labels_json", "source_artifact_hashes_json")
    def objects(self, value) -> dict:
        return json.loads(value)


class CanonicalWorkflowRecord(FrozenRecord):
    """Research envelope. Default serialization excludes evaluation/inferences."""
    observable: ObservableWorkflow
    evaluation: ProtectedEvaluation = Field(exclude=True, repr=False)
    inferred_relationships: tuple[WorkflowDependency, ...] = Field(default=(), exclude=True, repr=False)

    @model_validator(mode="after")
    def validate_envelope(self):
        if self.evaluation.workflow_id != self.observable.workflow_id:
            raise ValueError("Evaluation belongs to another workflow")
        for dependency in self.inferred_relationships:
            if dependency.workflow_id != self.observable.workflow_id or dependency.status != "inferred":
                raise ValueError("Invalid inferred-information compartment")
        crossing = self.evaluation.first_cap_crossing_completed_event_id
        if crossing is not None and crossing not in {e.event_id for e in self.observable.events}:
            raise ValueError("Protected timing reference is missing")
        if (self.evaluation.violation_deadline_sequence is not None and
                self.evaluation.violation_deadline_sequence > len(self.observable.events)):
            raise ValueError("Protected deadline lies outside the recorded workflow")
        return self
