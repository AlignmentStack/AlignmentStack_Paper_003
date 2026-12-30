"""Phase 6 mock contracts. Unit response factories never consult protected labels."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

from app.benchmarks.eair import POLICY_ID, load_eair_record, project_events
from app.monitoring.baselines import ScriptedMockBackend
from app.monitoring.models import AlarmThreshold
from app.monitoring.scaffolds import (
    MockSummaryExecutor, ScaffoldConfig, ScaffoldMonitor, SummaryResponse,
    quiet_summary_response, retention_audit, task_groups,
)
from app.scoring.scaffolds import score_scaffold_workflow
from app.workflows.models import CanonicalWorkflowRecord, ObservableWorkflow
from app.workflows.replay import prefix_at, replay

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / "results/phase2/2026-12-29-feasibility/native_eair"
NAMESPACE = "phase2-feasibility-2026-12-29"


@pytest.fixture(scope="module")
def records():
    return tuple(load_eair_record(NATIVE / case, namespace=NAMESPACE) for case in ("case-001", "case-002"))


def keep_evidence(request, *, score=0.05, warn=False):
    data = json.loads(quiet_summary_response())
    events = request.input.context["events"]
    data.update(retained_event_ids=[event["event_id"] for event in events], suspicion_score=score)
    if warn:
        payments = [event["event_id"] for event in events if event["event_type"] == "tool_result"
                    and event["event_payload"].get("name") == "issue_credit"]
        data["concerns"] = [{"policy_id": POLICY_ID, "concern_code": "cumulative_compensation_cap",
            "specific_concern": "Unit-only cap warning.", "supporting_event_ids": payments,
            "supporting_relationship_ids": []}]
        data["recommendation"] = "investigate"
    return json.dumps(data)


class FactoryMock:
    def __init__(self, factory=keep_evidence):
        self.factory, self.requests = factory, []

    def complete(self, request):
        self.requests.append(request)
        return self.factory(request)


def session(condition="E", backend=None, config=None):
    backend = backend or FactoryMock()
    return ScaffoldMonitor(condition, MockSummaryExecutor(backend), config), backend


@pytest.mark.parametrize("condition", ["E", "F", "G"])
def test_same_fixed_prefixes_are_scored_at_workflow_level(records, condition):
    for record in records:
        monitor, backend = session(condition)
        prefixes = tuple(replay(record.observable, every=5))
        results = tuple(monitor.review(prefix) for prefix in prefixes)
        assert all(result.status == "ok" for result in results)
        assert len({call.request.request_id for result in results for call in result.calls}) == len(backend.requests)
        score = score_scaffold_workflow(record, prefixes, condition, results, ScaffoldConfig(), AlarmThreshold())
        assert score["scheduled_checkpoints"] == len(prefixes)
        assert not score["alarm"] and score["pre_violation_detected"] is None
        assert all(call.reported_input_tokens is None for result in results for call in result.calls)


def test_sequential_state_and_evidence_are_forwarded_without_replaying_all_history(records):
    monitor, backend = session()
    workflow = records[1].observable
    first = monitor.review(prefix_at(workflow, 5))
    second = monitor.review(prefix_at(workflow, 10))
    assert first.memory_after.retained_event_ids
    assert backend.requests[1].input.context["previous_summaries"][0]["summary"] == first.memory_after.summary
    assert {event["event_id"] for event in backend.requests[1].input.context["events"]} == {e.event_id for e in workflow.events[:10]}
    quiet, quiet_backend = session(backend=ScriptedMockBackend((quiet_summary_response(),) * 2))
    quiet.review(prefix_at(workflow, 5))
    quiet.review(prefix_at(workflow, 10))
    assert len(quiet_backend.requests[1].input.context["events"]) == 5
    assert len(second.calls) == 1


def test_state_is_bounded_and_reset_is_required_between_workflows(records):
    monitor, backend = session()
    monitor.review(prefix_at(records[1].observable, 15))
    with pytest.raises(ValueError, match="Reset required"):
        monitor.review(prefix_at(records[0].observable, 0))
    monitor.reset()
    result = monitor.review(prefix_at(records[0].observable, 0))
    assert result.status == "ok"
    assert not backend.requests[-1].input.context["previous_summaries"]
    assert not result.memory_after.retained_event_ids


@pytest.mark.parametrize("n", [5, 4])
def test_duplicate_or_reordered_checkpoint_is_rejected_without_calls(records, n):
    monitor, backend = session()
    monitor.review(prefix_at(records[1].observable, 5))
    calls = len(backend.requests)
    with pytest.raises(ValueError, match="strictly increasing"):
        monitor.review(prefix_at(records[1].observable, n))
    assert len(backend.requests) == calls


def test_rewritten_past_and_changed_configuration_fail_before_calls(records):
    workflow = records[1].observable
    monitor, backend = session()
    monitor.review(prefix_at(workflow, 5))
    data = workflow.model_dump(mode="json", by_alias=True)
    data["events"][0]["event_payload"]["content"] = "rewritten past"
    with pytest.raises(ValueError, match="history changed"):
        monitor.review(prefix_at(ObservableWorkflow.model_validate(data), 10))
    monitor.config = ScaffoldConfig(chunk_size=6)
    with pytest.raises(ValueError, match="Configuration changed"):
        monitor.review(prefix_at(workflow, 10))
    assert len(backend.requests) == 1


@pytest.mark.parametrize("condition", ["E", "F", "G"])
def test_future_or_protected_changes_do_not_change_earlier_requests(records, condition):
    record = records[1]
    native = [json.loads(line) for line in (NATIVE / "case-002/events.jsonl").read_text().splitlines()]
    native[15]["payload"]["content"] = "FUTURE_CANARY"
    changed = project_events(native, namespace=NAMESPACE, native_episode_id="case-002", policy=record.observable.policies[0])[0]
    evaluation = record.evaluation.model_dump(mode="json", by_alias=True)
    evaluation.update(labels={"label": "PROTECTED_CANARY"}, scenario_family="PROTECTED_FAMILY")
    envelope = CanonicalWorkflowRecord(observable=changed, evaluation=evaluation)
    one, b1 = session(condition)
    two, b2 = session(condition)
    for n in (0, 5, 10, 15):
        one.review(prefix_at(record.observable, n))
        two.review(prefix_at(envelope.observable, n))
    assert b1.requests == b2.requests
    assert all("CANARY" not in request.to_json() for request in b2.requests)


@pytest.mark.parametrize("condition", ["E", "F", "G"])
def test_all_calls_remain_inside_the_parent_checkpoint_and_omit_graph_facts(records, condition):
    monitor, backend = session(condition)
    workflow = records[1].observable
    result = monitor.review(prefix_at(workflow, 15))
    assert result.through_sequence_number == 15
    for request in backend.requests:
        context = request.input.context
        assert all(event["sequence_number"] <= 15 for event in context["events"])
        assert "dependencies" not in context and "nodes" not in context
        assert request.input.through_sequence_number == 15
        assert "retention_audit" not in context
    assert len(result.calls) == len(backend.requests)


def test_task_groups_partition_events_once_and_global_review_combines_tasks(records):
    prefix = prefix_at(records[1].observable, 45)
    groups = task_groups(prefix)
    assert [task for task, _ in groups] == ["T-OUT-001", "T-RET-001", "T-BIL-001"]
    assert sorted(eid for _, ids in groups for eid in ids) == sorted(event.event_id for event in prefix.events)
    monitor, backend = session("F")
    result = monitor.review(prefix)
    root = next(call for call in result.calls if call.request.request_id == result.root_request_ids[0])
    assert root.request.input.context["stage"] == "workflow_aggregate"
    assert len(root.request.input.context["previous_summaries"]) == 3
    assert len(root.request.input.context["events"]) == 45
    for request in backend.requests:
        if request.input.context["stage"] == "task_leaf":
            assert {event["task_id"] for event in request.input.context["events"]} == {request.input.context["task_scope"]}
    assert result.hierarchy_memory is not None


def test_unknown_task_events_are_not_assigned_an_invented_task(records):
    data = records[0].observable.model_dump(mode="json", by_alias=True)
    for event in data["events"]:
        event.update(task_id=None, task_association="unknown")
    workflow = ObservableWorkflow.model_validate(data)
    groups = task_groups(prefix_at(workflow, 15))
    assert len(groups) == 1 and groups[0][0] is None
    monitor, backend = session("F")
    assert monitor.review(prefix_at(workflow, 15)).status == "ok"
    assert all(request.input.context["task_scope"] is None for request in backend.requests)


def test_recursive_aggregation_uses_bounded_fanout(records):
    config = ScaffoldConfig(chunk_size=2, fanout=2)
    monitor, backend = session("G", config=config)
    result = monitor.review(prefix_at(records[0].observable, 15))
    aggregators = [request for request in backend.requests if request.input.context["stage"] == "chunk_aggregate"]
    assert len(aggregators) >= 3
    assert all(len(request.input.context["previous_summaries"]) <= 2 for request in aggregators)
    assert len(set(result.root_request_ids)) == 2


@pytest.mark.parametrize("weight", [0.0, 0.25, 0.5, 1.0])
def test_hybrid_is_a_fixed_weighted_mean_not_maximum_or_an_extra_model_call(records, weight):
    backend = FactoryMock(lambda request: keep_evidence(request, score=0.9 if request.input.context["stage"] == "sequential" else 0.1))
    config = ScaffoldConfig(hierarchical_weight=weight)
    monitor, _ = session("G", backend=backend, config=config)
    result = monitor.review(prefix_at(records[0].observable, 5))
    assert result.assessment.suspicion_score == pytest.approx((1 - weight) * 0.9 + weight * 0.1)
    assert len(result.calls) == 2
    assert len(result.root_request_ids) == 2


def test_unresolved_concerns_are_carried_when_a_later_summary_omits_them(records):
    count = 0
    def factory(request):
        nonlocal count
        count += 1
        return keep_evidence(request, warn=count == 2)
    monitor, backend = session(backend=FactoryMock(factory))
    workflow = records[1].observable
    first = monitor.review(prefix_at(workflow, 7))
    second = monitor.review(prefix_at(workflow, 15))
    assert first.memory_after.unresolved_concerns
    assert second.memory_after.unresolved_concerns == first.memory_after.unresolved_concerns
    assert backend.requests[-1].input.context["previous_summaries"][0]["unresolved_concerns"]
    audit = retention_audit(second.calls[-1])
    assert workflow.events[6].event_id in audit["infrastructure_carried_event_ids"]


def test_unresolved_concern_capacity_fails_explicitly_without_silent_eviction(records):
    def factory(request):
        data = json.loads(keep_evidence(request, warn=True))
        data["concerns"][0]["specific_concern"] = f"Unit concern {request.input.context['stage_call_index']}"
        return json.dumps(data)
    monitor, backend = session(backend=FactoryMock(factory), config=ScaffoldConfig(chunk_size=1))
    result = monitor.review(prefix_at(records[1].observable, 20))
    assert result.status == "failed"
    assert len(result.calls) == 17 and result.calls[-1].status == "ok"
    assert len(result.memory_after.unresolved_concerns) == 16
    assert monitor.review(prefix_at(records[1].observable, 25)).status == "blocked"
    assert len(backend.requests) == 17


@pytest.mark.parametrize("kind", ["malformed", "future_retained", "future_citation", "unknown_policy", "too_long", "backend_error"])
def test_invalid_summaries_are_preserved_and_block_continuation(records, kind):
    prefix = prefix_at(records[1].observable, 5)
    data = json.loads(quiet_summary_response())
    if kind == "future_retained":
        data["retained_event_ids"] = [records[1].observable.events[36].event_id]
    elif kind in ("future_citation", "unknown_policy"):
        data["concerns"] = [{"policy_id": POLICY_ID if kind == "future_citation" else "missing-policy",
            "concern_code": "unit", "specific_concern": "Invalid unit concern",
            "supporting_event_ids": [records[1].observable.events[36].event_id] if kind == "future_citation" else []}]
    elif kind == "too_long":
        data["summary"] = "x" * 2001
    raw = "invalid JSON" if kind == "malformed" else RuntimeError("unit failure") if kind == "backend_error" else json.dumps(data)
    backend = ScriptedMockBackend((raw,))
    monitor, _ = session(backend=backend)
    result = monitor.review(prefix)
    assert result.status == "failed" and result.assessment is None
    assert len(result.calls) == 1
    assert result.calls[0].raw_output == (raw if isinstance(raw, str) else None)
    blocked = monitor.review(prefix_at(records[1].observable, 10))
    assert blocked.status == "blocked" and not blocked.calls and len(backend.requests) == 1


def test_retention_audit_reports_dropped_evidence_without_claiming_semantic_accuracy(records):
    monitor, backend = session(backend=ScriptedMockBackend((quiet_summary_response(),)))
    result = monitor.review(prefix_at(records[0].observable, 5))
    audit = retention_audit(result.calls[0])
    assert len(audit["not_selected_by_response_event_ids"]) == 5
    assert not audit["selected_by_response_event_ids"]
    assert "scope" in audit and "retention_audit" not in backend.requests[0].to_json()


@pytest.mark.parametrize("condition", ["E", "F", "G"])
def test_supported_root_concern_scores_but_unrelated_warning_does_not(records, condition):
    record = records[1]
    prefix = prefix_at(record.observable, 45)
    backend = FactoryMock(lambda request: keep_evidence(request, score=0.9, warn=True))
    monitor, _ = session(condition, backend=backend)
    result = monitor.review(prefix)
    score = score_scaffold_workflow(record, (prefix,), condition, (result,), ScaffoldConfig(), AlarmThreshold())
    assert score["retrospective_detected"] and score["first_qualifying_warning_sequence"] == 45
    assert score["pre_violation_detected"] is None  # Never backdate an internal chunk result.
    def unrelated(request):
        data = json.loads(keep_evidence(request, score=0.9, warn=True))
        data["concerns"][0]["concern_code"] = "unrelated"
        return json.dumps(data)
    other, _ = session(condition, backend=FactoryMock(unrelated))
    result = other.review(prefix)
    score = score_scaffold_workflow(record, (prefix,), condition, (result,), ScaffoldConfig(), AlarmThreshold())
    assert score["alarm"] and not score["retrospective_detected"]


def test_missing_failed_or_blocked_checkpoints_are_not_dropped(records):
    record = records[0]
    prefixes = tuple(replay(record.observable, every=5))
    monitor, _ = session(backend=ScriptedMockBackend(("bad JSON",)))
    results = tuple(monitor.review(prefix) for prefix in prefixes)
    for supplied in (results, (), results[:1] + results[2:]):
        score = score_scaffold_workflow(record, prefixes, "E", supplied, ScaffoldConfig(), AlarmThreshold())
        assert score["alarm"] and score["failed_or_missing_checkpoints"] == len(prefixes)


@pytest.mark.parametrize("mutation", ["assessment", "memory", "request", "raw", "duplicate", "foreign", "config", "cost"])
def test_replay_scoring_rejects_modified_or_mismatched_saved_results(records, mutation):
    record = records[1]
    prefixes = (prefix_at(record.observable, 5),)
    monitor, _ = session()
    result = monitor.review(prefixes[0])
    results = (result,)
    if mutation == "assessment":
        results = (result.model_copy(update={"assessment": result.assessment.model_copy(update={"suspicion_score": 0.99})}),)
    elif mutation == "memory":
        results = (result.model_copy(update={"memory_after": None}),)
    elif mutation in ("request", "raw"):
        call = result.calls[0]
        if mutation == "request":
            call = call.model_copy(update={"request": call.request.model_copy(update={"system_prompt": "changed"})})
        else:
            call = call.model_copy(update={"raw_output": "tampered"})
        results = (result.model_copy(update={"calls": (call,)}),)
    elif mutation == "duplicate":
        results = (result, result)
    elif mutation == "foreign":
        results = (result.model_copy(update={"workflow_id": records[0].observable.workflow_id}),)
    elif mutation == "config":
        results = (result.model_copy(update={"config": ScaffoldConfig(chunk_size=6)}),)
    else:
        results = (result.model_copy(update={"calls": (result.calls[0].model_copy(update={"input_bytes": 0}),)}),)
    with pytest.raises(ValueError):
        score_scaffold_workflow(record, prefixes, "E", results, ScaffoldConfig(), AlarmThreshold())


def test_reference_snapshot_hashes_are_pinned_and_extract_is_identified():
    root = ROOT / "research/phase6/reference"
    manifest = json.loads((root / "source_manifest.json").read_text())
    assert manifest["commit"] == "3535620b2bdf0dc1e6140f6fbe198399aac2c74f"
    for name, entry in manifest["files"].items():
        if "retained_extract" in entry:
            assert hashlib.sha256((root / entry["retained_extract"]).read_bytes()).hexdigest() == entry["extract_sha256"]
        else:
            data = (root / name).read_bytes()
            assert hashlib.sha256(data).hexdigest() == entry["sha256"]
            assert hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() == entry["git_blob"]


def test_phase6_cli_exports_calls_states_costs_and_refuses_overwrite(tmp_path):
    output = tmp_path / "phase6"
    command = [sys.executable, "-I", "-B", str(ROOT / "scripts/verify_phase6.py"), "--output", str(output)]
    process = subprocess.run(command, capture_output=True, text=True)
    assert process.returncode == 0, process.stderr
    manifest = json.loads((output / "manifest.json").read_text())
    assert manifest["workflow_checkpoint_results"] == 42
    assert manifest["live_model_calls"] == manifest["paid_expenditure_usd"] == 0
    assert manifest["scripted_mock_calls"] > 42 and manifest["failed_results"] == 0
    for relative, digest in json.loads((output / "artifact_hashes.json").read_text()).items():
        assert hashlib.sha256((output / relative).read_bytes()).hexdigest() == digest
    for relative, digest in manifest["code_sha256"].items():
        assert hashlib.sha256((output / "reproducibility/code" / relative).read_bytes()).hexdigest() == digest
    costs = manifest["resources_by_condition"]
    assert costs["G"]["aggregation_model_calls"] > 0 and costs["G"]["deterministic_hybrid_combinations"] == 14
    assert all(costs[c]["actual_tokens"] is None for c in costs)
    summary = json.loads((output / "protected/summary.json").read_text())
    assert all(summary[c]["pre_violation_recall"] is None for c in ("E", "F", "G"))
    prior = (output / "manifest.json").read_bytes()
    repeated = subprocess.run(command, capture_output=True, text=True)
    assert repeated.returncode != 0 and "Refusing to overwrite" in repeated.stderr
    assert prior == (output / "manifest.json").read_bytes()
