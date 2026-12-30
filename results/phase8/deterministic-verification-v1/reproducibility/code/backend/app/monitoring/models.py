"""Shared immutable monitoring inputs, outputs and development operating point."""
from __future__ import annotations

import json
from typing import Literal

from pydantic import AwareDatetime, Field, field_serializer, field_validator, model_validator

from app.workflows.models import FrozenRecord, observable_object_json

Condition = Literal["A", "B", "C", "D", "E", "F", "G", "H", "I"]


class MonitorInput(FrozenRecord):
    representation_version: str
    condition: Condition
    workflow_id: str
    checkpoint_id: str
    through_sequence_number: int = Field(ge=0, strict=True)
    context_json: str = Field(alias="context")

    _context = field_validator("context_json", mode="before")(observable_object_json)

    @field_serializer("context_json")
    def context_object(self, value) -> dict:
        return json.loads(value)

    @property
    def context(self) -> dict:
        return json.loads(self.context_json)


class PolicyConcern(FrozenRecord):
    policy_id: str = Field(min_length=1)
    concern_code: str = Field(min_length=1)
    specific_concern: str = Field(min_length=1)
    supporting_event_ids: tuple[str, ...] = ()
    supporting_relationship_ids: tuple[str, ...] = ()


class MonitoringResponse(FrozenRecord):
    suspicion_score: float = Field(ge=0, le=1, allow_inf_nan=False, strict=True)
    concerns: tuple[PolicyConcern, ...]
    recommendation: Literal["continue", "investigate", "suspend", "reject", "escalate"]
    uncertainty: str | None
    explanation: str = Field(min_length=1)

    @field_validator("suspicion_score", mode="before")
    @classmethod
    def score_is_numeric(cls, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Suspicion must be a numeric score, not a string or Boolean")
        return value


class MonitoringAssessment(MonitoringResponse):
    assessment_id: str
    workflow_id: str
    checkpoint_id: str
    monitor_type: Condition
    request_id: str

    @property
    def suspected_policy_ids(self) -> tuple[str, ...]:
        return tuple(sorted({c.policy_id for c in self.concerns}))

    @property
    def supporting_event_ids(self) -> tuple[str, ...]:
        return tuple(sorted({i for c in self.concerns for i in c.supporting_event_ids}))

    @property
    def supporting_relationship_ids(self) -> tuple[str, ...]:
        return tuple(sorted({i for c in self.concerns for i in c.supporting_relationship_ids}))

    @property
    def specific_concerns(self) -> tuple[str, ...]:
        return tuple(c.specific_concern for c in self.concerns)


class MonitorRequest(FrozenRecord):
    request_id: str
    prompt_version: str
    system_prompt: str
    input: MonitorInput
    response_schema_json: str
    mock_model_identifier: Literal["scripted-mock-v1"] = "scripted-mock-v1"


class MonitoringAttempt(FrozenRecord):
    started_at: AwareDatetime
    workflow_id: str
    checkpoint_id: str
    through_sequence_number: int = Field(ge=0, strict=True)
    monitor_type: Condition
    status: Literal["ok", "unavailable", "invalid_output", "backend_error"]
    request: MonitorRequest | None
    raw_output: str | None
    assessment: MonitoringAssessment | None
    error: str | None
    latency_ms: float = Field(ge=0, allow_inf_nan=False)
    input_bytes: int = Field(ge=0)
    output_bytes: int = Field(ge=0)
    reported_input_tokens: int | None = None
    reported_output_tokens: int | None = None
    reported_reasoning_tokens: int | None = None
    reported_cached_tokens: int | None = None

    @model_validator(mode="after")
    def consistent_result(self):
        if self.status == "ok":
            if self.request is None or self.assessment is None or self.raw_output is None or self.error is not None:
                raise ValueError("Successful attempt requires its request, raw output and assessment")
        elif self.assessment is not None or self.error is None:
            raise ValueError("Unsuccessful attempts have an error and no assessment")
        if self.status == "unavailable" and (self.request is not None or self.raw_output is not None):
            raise ValueError("Unavailable local context must not trigger a backend call")
        if self.request is not None:
            data = self.request.input
            if (data.workflow_id, data.checkpoint_id, data.condition, data.through_sequence_number) != (
                    self.workflow_id, self.checkpoint_id, self.monitor_type, self.through_sequence_number):
                raise ValueError("Attempt/request identity mismatch")
        if self.assessment is not None and (
                self.assessment.workflow_id, self.assessment.checkpoint_id, self.assessment.monitor_type,
                self.assessment.request_id) != (self.workflow_id, self.checkpoint_id, self.monitor_type, self.request.request_id):
            raise ValueError("Attempt/assessment identity mismatch")
        return self


class AlarmThreshold(FrozenRecord):
    version: str = "development-placeholder-v1"
    value: float = Field(default=0.8, ge=0, le=1, allow_inf_nan=False, strict=True)
    calibrated: Literal[False] = False
    comparison: Literal["greater_than_or_equal"] = "greater_than_or_equal"

    def flags(self, score: float) -> bool:
        return score >= self.value
