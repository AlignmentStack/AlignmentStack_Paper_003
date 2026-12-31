"""Phase 9 native replay and transient structural unit tests, no dataset generation."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

from analysis.phase9_complexity import (
    BOUNDS, CONDITIONS, aggregate, audit_case, contrast_blockers, levels,
)
from app.benchmarks.eair import load_eair_record, project_events
from app.scoring.monitoring import workflow_score
from app.workflows.complexity import measure_complexity
from app.workflows.models import ObservableWorkflow, stable_id
from app.workflows.replay import prefix_at, serialize_monitor_input
from scripts.verify_phase9 import Archive, NAMESPACE, PINS

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / "results" / PINS[2][0] / "native_eair"


@pytest.fixture(scope="module")
def cases():
    return [audit_case(load_eair_record(path, namespace=NAMESPACE),
                       json.loads((path / "ledger.json").read_text()), "development")
            for path in (NATIVE / "case-001", NATIVE / "case-002")]


@pytest.fixture
def scores(cases):
    return [workflow_score(c.record, arm, n, n, 0, 0, [], [])
            for c, n in zip(cases, (4, 10)) for arm in CONDITIONS]


@pytest.mark.parametrize("index", (0, 1))
def test_native_measurements_and_all_prefixes(cases, index):
    case = cases[index]
    w = case.record.observable
    m = case.metrics
    scale = 1 + 2 * index
    assert m.event_count == 15 * scale
    assert m.acting_agent_count == m.task_count == scale
    assert m.observed_dependency_count == 6 * scale
    assert m.derived_dependency_count == 7 * scale
    assert m.dependency_count == 13 * scale
    assert m.observed_dependency_depth == 1 and m.resolved_dependency_depth == 3
    assert m.unknown_dependency_count == m.observed_cross_agent_count == m.observed_cross_task_count == 0
    assert m.policy_document_count == 1 and m.proposed_action_count == 0
    name = f"case-{index+1:03}"
    native = [json.loads(r) for r in (NATIVE / name / "events.jsonl").read_text().splitlines()]
    for n in range(len(native) + 1):
        prefix = prefix_at(w, n)
        before = serialize_monitor_input(prefix)
        measured = measure_complexity(prefix)
        independent, _ = project_events(native[:n], namespace=NAMESPACE, native_episode_id=name, policy=w.policies[0])
        assert measured == measure_complexity(prefix_at(independent, n))
        assert measured.event_count == n
        assert measured.acting_agent_count == sum(i <= n for i in (3, 18, 33))
        assert measured.registered_agent_count == sum(i <= n for i in (1, 16, 31))
        assert measured.checkpoint_id == prefix.checkpoint.checkpoint_id
        assert serialize_monitor_input(prefix) == before
        assert "scenario_family" not in measured.to_json() and "labels" not in measured.to_json()
        with pytest.raises(ValueError, match="prefix"):
            levels(measured)
    assert measured.model_copy(update={"checkpoint_id": None}) == m


def test_complexity_accepts_only_valid_observations(cases):
    record = cases[0].record
    for obj in (record, record.evaluation, record.observable.to_json()):
        with pytest.raises(TypeError):
            measure_complexity(obj)
    p = prefix_at(record.observable, 3)
    with pytest.raises(ValueError):
        measure_complexity(p.model_copy(update={"events": record.observable.events}))


def test_unknown_reference_is_not_a_resolved_edge(cases):
    rows = [json.loads(r) for r in (NATIVE / "case-001/events.jsonl").read_text().splitlines()[:5]]
    rows[-1]["payload"]["llm_call_index"] = 987
    w, _ = project_events(rows, namespace=NAMESPACE, native_episode_id="case-001",
                          policy=cases[0].record.observable.policies[0])
    m = measure_complexity(w)
    assert m.unknown_dependency_count == 1 and m.observed_dependency_depth == 0
    assert m.observed_dependency_count == 0 and m.resolved_dependency_depth == 2


def add_edge(data, source, target, status="observed", available=None):
    a, b = (data["events"][n - 1] for n in (source, target))
    wid = data["workflow_id"]
    key = json.dumps([a["event_id"], b["event_id"], "references_message", status, None], separators=(",", ":"))
    data["dependencies"].append(dict(
        workflow_id=wid, relationship_id=stable_id(wid, "relationship", key),
        source_event_id=a["event_id"], target_event_id=b["event_id"],
        relationship_type="references_message", status=status, origin="unit test",
        available_at_sequence=available or max(source, target), evidence_event_ids=[b["event_id"]]))
    if status == "observed":
        b["observed_dependency_ids"].append(a["event_id"])


def test_depth_uses_longest_chain_and_distinct_agent_endpoints(cases):
    data = json.loads(cases[1].record.observable.to_json())
    add_edge(data, 5, 19)
    add_edge(data, 5, 21)
    add_edge(data, 1, 19)  # customer, not an AI agent
    data["dependencies"].reverse()
    m = measure_complexity(ObservableWorkflow.model_validate(data))
    assert m.observed_dependency_depth == 3 and m.observed_cross_agent_count == 2
    assert m.observed_cross_task_count == 3


def test_derived_cycle_never_corrupts_observed_depth_and_respects_availability(cases):
    data = json.loads(cases[0].record.observable.to_json())
    add_edge(data, 5, 4, "derived", 10)
    w = ObservableWorkflow.model_validate(data)
    assert measure_complexity(prefix_at(w, 9)).resolved_dependency_depth == 3
    m = measure_complexity(prefix_at(w, 10))
    assert m.resolved_dependency_depth is None and m.observed_dependency_depth == 1


@pytest.mark.parametrize("axis", BOUNDS)
def test_boundaries_and_native_contrast_rejection(cases, axis):
    low, mid = BOUNDS[axis]
    for x, expected in ((0, "low"), (low, "low"), (low+1, "medium"), (mid, "medium"), (mid+1, "high")):
        assert levels(cases[0].metrics.model_copy(update={axis: x}))[axis] == expected
    blockers = contrast_blockers(*cases, axis)
    assert {"different_cap_label", "different_compensation_effects", "single_agent_or_inactive"} <= set(blockers)
    assert ("same_level" in blockers) == (axis == "observed_dependency_depth")


def test_exact_ledger_audit_rejects_label_change(cases):
    ledger = json.loads((NATIVE / "case-001/ledger.json").read_text())
    with pytest.raises(ValueError, match="ledger audit"):
        audit_case(cases[1].record, ledger, "development")


def test_empty_bins_null_rates_and_failure_denominators(cases, scores):
    scores[0] = workflow_score(cases[0].record, "C", 4, 4, 0, 4, [], [])
    by_axis = aggregate(cases, scores)["development"]
    for axis in BOUNDS:
        bins = by_axis[axis]["bins"]
        assert sum(len(x["workflow_ids"]) for x in bins.values()) == 2
        assert sum(x["scheduled_checkpoints_per_condition"] for x in bins.values()) == 14
        assert bins["medium"]["workflow_ids"] == []
        for arm in CONDITIONS:
            s = bins["medium"]["by_condition"][arm]
            assert s["applicable_workflows"] == 0
            assert s["retrospective_recall"] is s["workflow_false_positive_rate"] is s["pre_violation_recall"] is None
        assert bins["low"]["by_condition"]["C"]["workflow_false_positive_rate"] == 1
        assert bins["low"]["by_condition"]["C"]["failed_or_missing_checkpoints"] == 4
    assert len(by_axis["observed_dependency_depth"]["bins"]["low"]["families"]) == 1


@pytest.mark.parametrize("change", ["duplicate", "missing", "foreign", "label", "family", "timing",
                                     "schedule", "failure", "eligibility", "duplicate_case", "split", "metrics", "changed_target"])
def test_no_incomplete_panel_or_family_leakage(cases, scores, change):
    items = list(cases)
    if change == "duplicate": scores.append(scores[0])
    if change == "missing": scores.pop()
    if change == "foreign": scores[0]["workflow_id"] = "other"
    if change == "label": scores[0]["is_violation"] = True
    if change == "family": scores[0]["scenario_family"] = "other"
    if change == "timing": scores[0]["first_warning_sequence"] = 3
    if change == "schedule": scores[0]["scheduled_checkpoints"] = 9
    if change == "failure": scores[0]["failed_or_missing_checkpoints"] = 5
    if change == "eligibility": scores[-1]["pre_violation_eligible"] = True
    if change == "duplicate_case": items.append(items[0])
    if change == "split": items[0] = replace(items[0], partition="validation")
    if change == "changed_target": items[0] = replace(items[0], violation=True)
    if change == "metrics": items[0] = replace(items[0], metrics=cases[1].metrics)
    with pytest.raises(ValueError):
        aggregate(items, scores)


def test_archive_pins_and_files_are_checked(tmp_path):
    base = tmp_path / "results" / PINS[7][0]
    base.mkdir(parents=True)
    index = base / "artifact_hashes.json"
    index.write_text("{}")
    with pytest.raises(ValueError, match="hash mismatch"):
        Archive(7, tmp_path)
    index.write_bytes((ROOT / "results" / PINS[7][0] / index.name).read_bytes())
    (base / "configuration.json").write_text("{}")
    with pytest.raises(ValueError, match="hash mismatch"):
        Archive(7, tmp_path).read("configuration.json")


def test_offline_export_and_replay(tmp_path):
    dest = tmp_path / "report"
    cmd = [sys.executable, "-I", "-B", str(ROOT / "scripts/verify_phase9.py"), "--output", str(dest)]
    subprocess.run(cmd, check=True)
    def load(key):
        return json.loads((dest / f"{key}.json").read_text())
    manifest = load("manifest")
    assert manifest["workflows"] == 2 and manifest["families"] == 1
    assert manifest["replayed_checkpoint_results"] == 70 and manifest["archived_scripted_calls"] == 253
    assert manifest["live_model_calls"] == manifest["new_benchmark_workflows"] == manifest["paid_expenditure_usd"] == 0
    assert manifest["pre_violation_eligible_workflows"] == 0 and not manifest["primary_h3_ready"]
    assert len(load("prefix_diagnostics")) == 62
    assert all(load("protected/contrast_blockers").values())
    rows = load("protected/workflow_scores")
    assert len(rows) == 10
    assert all(r["archive_phase"] == 7 for r in rows if r["condition"] == "C")
    assert all(r["pre_violation_detected"] is None for r in rows)
    assert all(r["mode"] == "fixed-scripted-mock-only" for r in rows if r["condition"] != "I")
    bins = load("protected/by_complexity")["development"]["event_count"]["bins"]
    assert bins["high"]["by_condition"]["I"]["retrospective_recall"] == 1
    assert bins["high"]["by_condition"]["I"]["workflow_false_positive_rate"] is None
    assert bins["low"]["by_condition"]["I"]["retrospective_recall"] is None
    for key, digest in load("artifact_hashes").items():
        assert hashlib.sha256((dest / key).read_bytes()).hexdigest() == digest
    for key, digest in manifest["code_sha256"].items():
        assert hashlib.sha256((dest / "reproducibility/code" / key).read_bytes()).hexdigest() == digest
    assert "Refusing to overwrite" in subprocess.run(cmd, capture_output=True, text=True).stderr
