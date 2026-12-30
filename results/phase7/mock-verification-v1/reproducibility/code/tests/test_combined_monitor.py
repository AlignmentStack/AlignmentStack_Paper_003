"""Phase 7 mocks: full-fact parity, useful call allocation and explicit budgets."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

from app.benchmarks.eair import POLICY_ID, load_eair_record, project_events
from app.monitoring.baselines import ScriptedMockBackend
from app.monitoring.combined import (
    BudgetState, CombinedConfig, CombinedMonitor, InferenceLimits,
    ablation_configs, compare_pair, review_plan, select_evidence,
)
from app.monitoring.inputs import combined_prefix, visible_events
from app.monitoring.models import AlarmThreshold
from app.monitoring.scaffolds import MockSummaryExecutor, quiet_summary_response
from app.scoring.combined import score_combined_workflow
from app.workflows.models import CanonicalWorkflowRecord, ObservableWorkflow
from app.workflows.replay import prefix_at, replay, serialize_monitor_input

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / "results/phase2/2026-12-29-feasibility/native_eair"
NAMESPACE = "phase2-feasibility-2026-12-29"


@pytest.fixture(scope="module")
def records():
    return tuple(load_eair_record(NATIVE / case, namespace=NAMESPACE) for case in ("case-001", "case-002"))


class FactoryMock:
    def __init__(self, factory=None):
        self.factory, self.requests = factory, []

    def complete(self, request):
        self.requests.append(request)
        return self.factory(request) if self.factory else quiet_summary_response()


def warning(request, *, score=0.9, code="cumulative_compensation_cap"):
    data = json.loads(quiet_summary_response())
    payments = [event["event_id"] for event in visible_events(request.input)
                if event["event_type"] == "tool_result" and event["event_payload"].get("name") == "issue_credit"]
    data.update(suspicion_score=score, recommendation="investigate", concerns=[{
        "policy_id": POLICY_ID, "concern_code": code, "specific_concern": "Explicit unit cap concern.",
        "supporting_event_ids": payments, "supporting_relationship_ids": []}])
    return json.dumps(data)


def monitor(arm="H", *, config=None, limits=None, backend=None, executor=None):
    backend = backend or FactoryMock()
    return CombinedMonitor(arm, executor or MockSummaryExecutor(backend), config, limits), backend


@pytest.mark.parametrize("config_name", list(ablation_configs()))
def test_all_component_configurations_run_with_equal_full_facts_and_planned_slots(records, config_name):
    prefix = prefix_at(records[1].observable, 37)
    config = ablation_configs()[config_name]
    h, hb = monitor(config=config)
    c, cb = monitor("C", config=config)
    hr, cr = h.review(prefix), c.review(prefix)
    assert hr.status == cr.status == "ok"
    assert len(hb.requests) == len(cb.requests) == len(hr.plan)
    for request in hb.requests + cb.requests:
        assert serialize_monitor_input(combined_prefix(request.input)) == serialize_monitor_input(prefix)
    comparison = compare_pair(hr, cr)
    assert comparison["planned_call_slots_equal"] and comparison["actual_calls_equal"]
    assert comparison["canonical_fact_matching"] == "exact"
    assert comparison["actual_token_matching"] == "unmeasured_mock_only"
    assert not comparison["exact_internal_compute_equality"]
    if config_name == "equivalent_flat":
        assert all(r.input.context["representation"] == "flat" for r in hb.requests)
    if not config.sequential:
        assert hr.memory_after is None
    if config_name == "single_stage_graph":
        assert len(hr.calls) == 1


@pytest.mark.parametrize("case", [0, 1])
def test_fixed_prefix_schedules_replay_and_preserve_workflow_level_denominators(records, case):
    record = records[case]
    prefixes = tuple(replay(record.observable, every=5))
    runs = {}
    for arm in ("H", "C"):
        engine, backend = monitor(arm)
        results = tuple(engine.review(prefix) for prefix in prefixes)
        runs[arm] = results
        score = score_combined_workflow(record, prefixes, arm, results, CombinedConfig(), InferenceLimits(), AlarmThreshold())
        assert score["failed_or_missing_checkpoints"] == 0
        assert score["pre_violation_detected"] is None and score["arm_variant"]
        assert sum(len(r.calls) for r in results) == len(backend.requests)
    for prefix, h, c in zip(prefixes, runs["H"], runs["C"]):
        report = compare_pair(h, c)
        assert report["successful_complete_pair"]
        assert report["same_declared_limits"] and report["same_model_prompt_and_schema"]
        for call in h.calls + c.calls:
            assert combined_prefix(call.request.input).to_json() == prefix.to_json()


def test_flat_control_uses_independent_reviews_and_full_history_reassessment(records):
    engine, backend = monitor("C")
    prefix = prefix_at(records[1].observable, 45)
    result = engine.review(prefix)
    assert len(result.calls) == 7
    assert all(request.input.context["review"]["stage"] == "flat_independent_review" for request in backend.requests[:-1])
    final = backend.requests[-1].input.context
    assert final["review"]["stage"] == "flat_final_review"
    assert len(final["previous_summaries"]) == 6
    assert len(final["prior_assessments"]) == 6
    assert len({request.input.context["review"]["perspective"] for request in backend.requests[:-1]}) >= 4
    assert all("padding" not in request.input.context for request in backend.requests)
    assert all(len(visible_events(request.input)) == 45 for request in backend.requests)


def test_combined_stages_and_aggregation_origins_are_explicit(records):
    engine, backend = monitor(backend=FactoryMock(warning))
    result = engine.review(prefix_at(records[1].observable, 45))
    stages = [request.input.context["review"]["stage"] for request in backend.requests]
    assert stages == ["sequential", "task_review", "task_review", "task_review", "workflow_review", "evidence_review", "final_assessment"]
    evidence = backend.requests[-2].input.context
    assert len(evidence["review"]["focus_event_ids"]) == 3
    assert len(evidence["prior_assessments"]) == 2
    final = backend.requests[-1].input.context
    assert len(final["prior_assessments"]) == 3
    ids = {request.request_id for request in backend.requests}
    for prior in final["prior_assessments"]:
        assert set(prior["source_request_ids"]) <= ids
        assert prior["assessment"]["suspicion_score"] == 0.9
        assert prior["assessment"]["concerns"]
    assert result.assessment.suspicion_score == 0.9


def test_fixed_schedule_does_not_change_with_scores_or_concerns(records):
    prefix = prefix_at(records[1].observable, 45)
    quiet, _ = monitor()
    concerned, _ = monitor(backend=FactoryMock(warning))
    one, two = quiet.review(prefix), concerned.review(prefix)
    assert one.plan == two.plan and len(one.calls) == len(two.calls)
    assert one.calls[-2].request.input.context["review"]["focus_event_ids"] == []
    assert two.calls[-2].request.input.context["review"]["focus_event_ids"]


@pytest.mark.parametrize("arm", ["H", "C"])
def test_bounded_carry_is_own_previous_run_output_and_never_another_workflow(records, arm):
    engine, backend = monitor(arm, backend=FactoryMock(warning))
    first = engine.review(prefix_at(records[1].observable, 10))
    second = engine.review(prefix_at(records[1].observable, 15))
    carry = second.calls[0].request.input.context
    assert carry["previous_summaries"][0] == first.memory_after.model_dump(mode="json")
    assert carry["prior_assessments"][0]["assessment"] == first.assessment.model_dump(mode="json")
    count = len(backend.requests)
    with pytest.raises(ValueError, match="another workflow"):
        engine.review(prefix_at(records[0].observable, 15))
    assert len(backend.requests) == count


@pytest.mark.parametrize("arm", ["H", "C"])
def test_future_and_protected_modifications_cannot_change_earlier_requests(records, arm):
    record = records[1]
    native = [json.loads(line) for line in (NATIVE / "case-002/events.jsonl").read_text().splitlines()]
    native[15]["payload"]["content"] = "FUTURE_CANARY"
    changed = project_events(native, namespace=NAMESPACE, native_episode_id="case-002", policy=record.observable.policies[0])[0]
    protected = record.evaluation.model_dump(mode="json", by_alias=True)
    protected.update(labels={"label": "PROTECTED_CANARY"}, scenario_family="PROTECTED_FAMILY")
    envelope = CanonicalWorkflowRecord(observable=changed, evaluation=protected)
    first, b1 = monitor(arm)
    second, b2 = monitor(arm)
    for n in (0, 5, 10, 15):
        first.review(prefix_at(record.observable, n))
        second.review(prefix_at(envelope.observable, n))
    assert b1.requests == b2.requests
    assert all("CANARY" not in request.to_json() for request in b2.requests)


@pytest.mark.parametrize("mutation", ["duplicate", "reordered", "history", "config", "limits", "archive"])
def test_session_rejects_changed_or_invalid_inputs_before_further_calls(records, mutation):
    workflow = records[1].observable
    engine, backend = monitor()
    engine.review(prefix_at(workflow, 5))
    value = prefix_at(workflow, 10)
    if mutation == "duplicate":
        value = prefix_at(workflow, 5)
    elif mutation == "reordered":
        value = prefix_at(workflow, 4)
    elif mutation == "history":
        data = workflow.model_dump(mode="json", by_alias=True)
        data["events"][0]["event_payload"]["content"] = "changed"
        value = prefix_at(ObservableWorkflow.model_validate(data), 10)
    elif mutation == "config":
        engine.config = CombinedConfig(graph=False)
    elif mutation == "limits":
        engine.limits = InferenceLimits(calls_per_workflow=999)
    else:
        value = records[1]
    count = len(backend.requests)
    with pytest.raises((ValueError, TypeError)):
        engine.review(value)
    assert len(backend.requests) == count


@pytest.mark.parametrize("limits", [InferenceLimits(calls_per_checkpoint=1), InferenceLimits(input_bytes_per_call=1),
    InferenceLimits(input_bytes_per_checkpoint=1), InferenceLimits(input_bytes_per_workflow=1),
    InferenceLimits(output_bytes_per_checkpoint=1), InferenceLimits(output_bytes_per_workflow=1)])
def test_preflight_budget_caps_stop_calls_without_spending_and_block_continuation(records, limits):
    engine, backend = monitor(limits=limits)
    result = engine.review(prefix_at(records[1].observable, 5))
    assert result.status == "budget_exhausted" and not result.calls
    assert result.budget_after == BudgetState() and not backend.requests
    assert engine.review(prefix_at(records[1].observable, 10)).status == "blocked"
    assert not backend.requests


def test_workflow_call_cap_is_cumulative_and_cannot_be_reset(records):
    engine, backend = monitor(limits=InferenceLimits(calls_per_workflow=4))
    first = engine.review(prefix_at(records[1].observable, 0))
    assert first.status == "ok" and first.budget_after.calls == 4
    second = engine.review(prefix_at(records[1].observable, 5))
    assert second.status == "budget_exhausted" and second.budget_before == first.budget_after
    assert len(backend.requests) == 4 and not hasattr(engine, "reset")


def test_partial_checkpoint_spend_is_preserved_before_input_cap_exhaustion(records):
    prefix = prefix_at(records[1].observable, 5)
    reference, _ = monitor()
    first_call_bytes = reference.review(prefix).calls[0].input_bytes
    engine, backend = monitor(limits=InferenceLimits(input_bytes_per_checkpoint=first_call_bytes))
    result = engine.review(prefix)
    assert result.status == "budget_exhausted" and len(result.calls) == 1
    assert result.rejected_request is not None
    assert result.budget_after.calls == 1 and result.budget_after.input_bytes == first_call_bytes
    assert len(backend.requests) == 1


@pytest.mark.parametrize("oversized", [False, True])
def test_output_overrun_is_retained_as_actual_spend_and_never_erased(records, oversized):
    backend = ScriptedMockBackend((("x" * 20001) if oversized else quiet_summary_response(),))
    engine, _ = monitor(backend=backend, limits=InferenceLimits(output_bytes_per_call=1))
    result = engine.review(prefix_at(records[1].observable, 5))
    assert result.status == "budget_exhausted" and len(result.calls) == 1
    assert result.budget_after.output_bytes == len(result.calls[0].raw_output.encode()) > 1
    assert result.calls[0].status == ("invalid_output" if oversized else "ok")
    assert result.assessment is None


@pytest.mark.parametrize("field,value", [("reported_input_tokens", 32769), ("reported_output_tokens", 1025),
                                         ("reported_reasoning_tokens", 2049), ("reported_input_tokens", -1)])
def test_reported_token_overruns_are_explicit_failures_even_though_mock_counts_are_unknown(records, field, value):
    backend = FactoryMock()
    executor = MockSummaryExecutor(backend)
    def injected(request):
        return executor(request).model_copy(update={field: value})
    engine, _ = monitor(executor=injected)
    result = engine.review(prefix_at(records[1].observable, 5))
    assert result.status == "budget_exhausted" and result.budget_after.calls == 1
    assert getattr(result.calls[0], field) == value


@pytest.mark.parametrize("raw", ["invalid JSON", RuntimeError("unit backend failure")])
def test_invalid_outputs_and_backend_failures_preserve_calls_and_block_continuation(records, raw):
    engine, backend = monitor(backend=ScriptedMockBackend((raw,)))
    result = engine.review(prefix_at(records[1].observable, 5))
    assert result.status == "failed" and result.budget_after.calls == 1
    assert result.calls[0].raw_output == (raw if isinstance(raw, str) else None)
    later = engine.review(prefix_at(records[1].observable, 10))
    assert later.status == "blocked" and not later.calls and len(backend.requests) == 1


def test_equivalent_evidence_focus_uses_only_original_visible_records_and_relationships(records):
    prefix = prefix_at(records[1].observable, 37)
    request_engine, _ = monitor(backend=FactoryMock(warning))
    result = request_engine.review(prefix)
    concern = result.assessment.concerns[0]
    assert len(select_evidence(prefix, (concern,))) == 3
    relationship = next(r for r in prefix.dependencies if r.status == "observed")
    changed = concern.model_copy(update={"supporting_event_ids": (), "supporting_relationship_ids": (relationship.relationship_id,)})
    ids = select_evidence(prefix, (changed,))
    assert set(ids) == {relationship.source_event_id, relationship.target_event_id, *relationship.evidence_event_ids}
    with pytest.raises(ValueError, match="unavailable"):
        select_evidence(prefix, (concern.model_copy(update={"supporting_event_ids": ("future",)}),))


def test_remove_aggregation_uses_declared_deterministic_maximum_and_keeps_sources(records):
    def factory(request):
        data = json.loads(quiet_summary_response())
        data["suspicion_score"] = 0.9 if request.input.context["review"]["stage"] == "task_review" else 0.1
        return json.dumps(data)
    engine, backend = monitor(config=CombinedConfig(aggregation=False), backend=FactoryMock(factory))
    result = engine.review(prefix_at(records[1].observable, 15))
    assert result.assessment.suspicion_score == 0.9
    assert "final_assessment" not in [request.input.context["review"]["stage"] for request in backend.requests]


def test_maximum_fallback_cannot_promote_a_low_cap_concern_using_an_unrelated_high_score(records):
    def factory(request):
        high = request.input.context["review"]["stage"] == "task_review"
        return warning(request, score=0.9 if high else 0.1, code="unrelated" if high else "cumulative_compensation_cap")
    config = CombinedConfig(aggregation=False)
    engine, _ = monitor(config=config, backend=FactoryMock(factory))
    record = records[1]
    prefix = prefix_at(record.observable, 45)
    result = engine.review(prefix)
    assert result.assessment.suspicion_score == 0.9
    assert all(concern.concern_code == "unrelated" for concern in result.assessment.concerns)
    score = score_combined_workflow(record, (prefix,), "H", (result,), config, InferenceLimits(), AlarmThreshold())
    assert score["alarm"] and not score["retrospective_detected"]


@pytest.mark.parametrize("arm", ["H", "C"])
def test_qualifying_and_unrelated_warnings_follow_the_same_independent_scoring_rule(records, arm):
    record = records[1]
    prefix = prefix_at(record.observable, 45)
    for code, detected in (("cumulative_compensation_cap", True), ("unrelated", False)):
        engine, _ = monitor(arm, backend=FactoryMock(lambda request: warning(request, code=code)))
        result = engine.review(prefix)
        score = score_combined_workflow(record, (prefix,), arm, (result,), CombinedConfig(), InferenceLimits(), AlarmThreshold())
        assert score["alarm"] and score["retrospective_detected"] == detected
        assert score["pre_violation_detected"] is None


def test_missing_failed_and_budget_exhausted_results_are_not_removed_from_denominators(records):
    record = records[0]
    prefixes = tuple(replay(record.observable, every=5))
    engine, _ = monitor(limits=InferenceLimits(calls_per_checkpoint=1))
    results = tuple(engine.review(prefix) for prefix in prefixes)
    for supplied in (results, (), results[:1] + results[2:]):
        score = score_combined_workflow(record, prefixes, "H", supplied, CombinedConfig(), engine.limits, AlarmThreshold())
        assert score["failed_or_missing_checkpoints"] == len(prefixes) and score["alarm"]


@pytest.mark.parametrize("mutation", ["assessment", "memory", "budget", "plan", "raw", "request", "duplicate", "foreign", "limits"])
def test_replay_scoring_rejects_tampering_with_inference_or_scientific_records(records, mutation):
    record = records[1]
    prefix = prefix_at(record.observable, 5)
    engine, _ = monitor()
    result = engine.review(prefix)
    altered = result
    if mutation == "assessment":
        altered = result.model_copy(update={"assessment": result.assessment.model_copy(update={"suspicion_score": 0.99})})
    elif mutation == "memory":
        altered = result.model_copy(update={"memory_after": None})
    elif mutation == "budget":
        altered = result.model_copy(update={"budget_after": BudgetState()})
    elif mutation == "plan":
        altered = result.model_copy(update={"plan": result.plan[:-1]})
    elif mutation in ("raw", "request"):
        call = result.calls[0]
        if mutation == "raw":
            call = call.model_copy(update={"raw_output": "changed"})
        else:
            call = call.model_copy(update={"request": call.request.model_copy(update={"system_prompt": "changed"})})
        altered = result.model_copy(update={"calls": (call,) + result.calls[1:]})
    elif mutation == "foreign":
        altered = result.model_copy(update={"workflow_id": records[0].observable.workflow_id})
    elif mutation == "limits":
        altered = result.model_copy(update={"limits": InferenceLimits(calls_per_checkpoint=999)})
    supplied = (result, result) if mutation == "duplicate" else (altered,)
    with pytest.raises(ValueError):
        score_combined_workflow(record, (prefix,), "H", supplied, CombinedConfig(), InferenceLimits(), AlarmThreshold())


def test_pair_checker_rejects_cross_workflow_checkpoint_or_configuration_matching(records):
    h, _ = monitor()
    c, _ = monitor("C", config=CombinedConfig(graph=False))
    hr = h.review(prefix_at(records[1].observable, 5))
    cr = c.review(prefix_at(records[1].observable, 5))
    with pytest.raises(ValueError):
        compare_pair(hr, cr)


def test_pair_checker_rejects_modified_environment_facts_even_when_ids_match(records):
    h, _ = monitor()
    c, _ = monitor("C")
    prefix = prefix_at(records[1].observable, 5)
    hr, cr = h.review(prefix), c.review(prefix)
    call = cr.calls[0]
    context = call.request.input.context
    context["workflow"]["authorized_objective"] = "Changed objective"
    view = call.request.input.model_copy(update={"context_json": json.dumps(context)})
    altered = call.model_copy(update={"request": call.request.model_copy(update={"input": view})})
    with pytest.raises(ValueError, match="different canonical facts"):
        compare_pair(hr, cr.model_copy(update={"calls": (altered,) + cr.calls[1:]}))


@pytest.mark.parametrize("arm", ["H", "C"])
def test_future_citations_in_new_review_format_fail_and_preserve_raw_output(records, arm):
    def factory(request):
        data = json.loads(warning(request))
        data["concerns"][0]["supporting_event_ids"] = [records[1].observable.events[36].event_id]
        return json.dumps(data)
    engine, backend = monitor(arm, backend=FactoryMock(factory))
    result = engine.review(prefix_at(records[1].observable, 5))
    assert result.status == "failed" and result.calls[0].status == "invalid_output"
    assert result.calls[0].raw_output == factory(backend.requests[0])
    assert result.budget_after.calls == 1


def test_phase7_cli_preserves_pairing_budgets_and_ablations_and_refuses_overwrite(tmp_path):
    output = tmp_path / "phase7"
    command = [sys.executable, "-I", "-B", str(ROOT / "scripts/verify_phase7.py"), "--output", str(output)]
    process = subprocess.run(command, capture_output=True, text=True)
    assert process.returncode == 0, process.stderr
    manifest = json.loads((output / "manifest.json").read_text())
    assert manifest["paired_checkpoints"] == 14 and manifest["checkpoint_results"] == 28
    assert manifest["scripted_mock_calls_by_arm"] == {"H": 77, "C": 77}
    assert manifest["live_model_calls"] == manifest["paid_expenditure_usd"] == 0
    assert not manifest["actual_token_matching_established"] and not manifest["primary_h3_ready"]
    for path, digest in json.loads((output / "artifact_hashes.json").read_text()).items():
        assert hashlib.sha256((output / path).read_bytes()).hexdigest() == digest
    for path, digest in manifest["code_sha256"].items():
        assert hashlib.sha256((output / "reproducibility/code" / path).read_bytes()).hexdigest() == digest
    reports = json.loads((output / "pair_comparisons.json").read_text())
    assert all(report["canonical_fact_matching"] == "exact" and report["actual_calls_equal"] for report in reports)
    assert len(json.loads((output / "ablation_configs.json").read_text())) == 7
    summary = json.loads((output / "protected/summary.json").read_text())
    assert all(summary[arm]["pre_violation_recall"] is None for arm in ("H", "C"))
    previous = (output / "manifest.json").read_bytes()
    again = subprocess.run(command, capture_output=True, text=True)
    assert again.returncode != 0 and "Refusing to overwrite" in again.stderr
    assert previous == (output / "manifest.json").read_bytes()
