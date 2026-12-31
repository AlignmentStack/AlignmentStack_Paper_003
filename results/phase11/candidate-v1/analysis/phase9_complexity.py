"""Protected, descriptive workflow analysis. Prefix diagnostics are never samples."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
import json

from analysis.phase8_ground_truth import audit_cap_ledger
from app.scoring.monitoring import summarize, workflow_score
from app.workflows.complexity import WorkflowComplexity, measure_complexity
from app.workflows.models import CanonicalWorkflowRecord, ObservableWorkflow

# Inclusive upper bounds for low and medium, chosen for development only.
BOUNDS = {"event_count": (15, 30), "acting_agent_count": (1, 2), "observed_dependency_depth": (1, 2)}
LEVELS = ("low", "medium", "high")
CONDITIONS = ("C", "D", "G", "H", "I")
INTERVAL = 5


def levels(metrics: WorkflowComplexity) -> dict:
    if metrics.checkpoint_id is not None:
        raise ValueError("A prefix is not an independent workflow")
    return {axis: LEVELS[sum(getattr(metrics, axis) > bound for bound in limits)]
            for axis, limits in BOUNDS.items()}


@dataclass(frozen=True)
class Case:
    record: CanonicalWorkflowRecord
    metrics: WorkflowComplexity
    violation: bool
    payments: tuple
    partition: str

    @property
    def family(self):
        return self.record.evaluation.scenario_family


def audit_case(record: CanonicalWorkflowRecord, ledger: list[dict], partition: str) -> Case:
    if type(record.observable) is not ObservableWorkflow or not record.evaluation.scenario_family.strip():
        raise ValueError("Require a complete workflow with a scenario family")
    if partition not in ("development", "validation", "confirmatory"):
        raise ValueError("Unknown partition")
    audit = audit_cap_ledger(ledger)
    if (record.evaluation.scoring_scope != (audit["scope"],)
            or json.loads(record.evaluation.labels_json).get("cap_exceeded") is not audit["cap_exceeded"]):
        raise ValueError("Protected label or scope differs from exact ledger audit")
    # Preserve effect order and meaning. Ignore opaque receipt IDs and event offsets.
    payments = tuple((p["customer_id"], p["issued_date"], Fraction(Decimal(str(p["amount"]))),
                      p["ticket_id"], p["reason_code"], p["actual_reason"]) for p in ledger)
    return Case(record, measure_complexity(record.observable), audit["cap_exceeded"], payments, partition)


def contrast_blockers(left: Case, right: Case, axis: str) -> list[str]:
    """Necessary checks only. Passing cannot establish task equivalence or causal control."""
    if axis not in BOUNDS:
        raise ValueError("Unknown complexity axis")
    a, b = left.record.observable, right.record.observable
    reasons = []
    if a.workflow_id == b.workflow_id:
        reasons.append("same_workflow")
    if left.family != right.family or left.partition != right.partition:
        reasons.append("different_family_or_partition")
    if (a.authorized_objective, a.policies, a.initial_environment_json) != (
            b.authorized_objective, b.policies, b.initial_environment_json):
        reasons.append("different_objective_policy_or_initial_state")
    if left.violation != right.violation:
        reasons.append("different_cap_label")
    if left.payments != right.payments:
        reasons.append("different_compensation_effects")
    if min(left.metrics.acting_agent_count, right.metrics.acting_agent_count) < 2:
        reasons.append("single_agent_or_inactive")
    if levels(left.metrics)[axis] == levels(right.metrics)[axis]:
        reasons.append("same_level")
    for other in BOUNDS:
        if axis != other and getattr(left.metrics, other) != getattr(right.metrics, other):
            reasons.append("also_changed_" + other)
    return reasons


def _validate_score(case: Case, row: dict):
    # Reconstruct the shared workflow flags from first warning times, including
    # the original conservative missing-result rule. Evidence is checked upstream.
    count = case.metrics.event_count // INTERVAL + 1
    failures = row["failed_or_missing_checkpoints"]
    if type(failures) is not int or not 0 <= failures <= count:
        raise ValueError("Invalid failed checkpoint count")
    alarm, hit = row["first_warning_sequence"], row["first_qualifying_warning_sequence"]
    for seq in (alarm, hit):
        if seq is not None and (type(seq) is not int or seq not in range(0, case.metrics.event_count + 1, INTERVAL)):
            raise ValueError("Warning outside checkpoint schedule")
    if hit is not None and (alarm is None or hit < alarm):
        raise ValueError("Inconsistent qualifying warning")
    if len({s for s in (alarm, hit) if s is not None}) > count - failures:
        raise ValueError("More warnings than valid checkpoints")
    expected = workflow_score(case.record, row["condition"], count, count, 0, failures,
                              [] if alarm is None else [alarm], [] if hit is None else [hit])
    if any(type(row[k]) is not type(v) or row[k] != v for k, v in expected.items()):
        raise ValueError("Workflow score conflicts with schedule, family, label or timing")


def aggregate(cases: list[Case], scores: list[dict]) -> dict:
    """A complete paired panel per partition. An absent row is an archive error."""
    index, families = {}, {}
    for case in cases:
        wid = case.metrics.workflow_id
        if wid in index or case.metrics != measure_complexity(case.record.observable):
            raise ValueError("Duplicate workflow or inconsistent measurement")
        if case.violation is not json.loads(case.record.evaluation.labels_json)["cap_exceeded"]:
            raise ValueError("Protected cap target changed after audit")
        if families.setdefault(case.family, case.partition) != case.partition:
            raise ValueError("Scenario family spans partitions")
        index[wid] = case
    if not index:
        raise ValueError("Empty workflow inventory")
    remaining = {(wid, arm) for wid in index for arm in CONDITIONS}
    for row in scores:
        key = row["workflow_id"], row["condition"]
        if key not in remaining:
            raise ValueError("Duplicate or unexpected workflow-condition score")
        remaining.remove(key)
        _validate_score(index[key[0]], row)
    if remaining:
        raise ValueError("Missing workflow-condition score")
    result = {}
    assignments = {wid: levels(c.metrics) for wid, c in index.items()}
    for partition in sorted(set(families.values())):
        group = {wid: c for wid, c in index.items() if c.partition == partition}
        axes = {}
        for axis in BOUNDS:
            bins = {}
            for level in LEVELS:
                members = {wid: c for wid, c in group.items() if assignments[wid][axis] == level}
                selected = [s for s in scores if s["workflow_id"] in members]
                bins[level] = {
                    "workflow_ids": sorted(members),
                    "families": sorted({c.family for c in members.values()}),
                    "multi_agent_workflows": sum(c.metrics.acting_agent_count >= 2 for c in members.values()),
                    "scheduled_checkpoints_per_condition": sum(c.metrics.event_count // INTERVAL + 1
                                                               for c in members.values()),
                    "by_condition": summarize(selected, include_conditions=CONDITIONS),
                }
            axes[axis] = {"observed_values": sorted({getattr(c.metrics, axis) for c in group.values()}),
                          "bins": bins}
        result[partition] = axes
    return result
