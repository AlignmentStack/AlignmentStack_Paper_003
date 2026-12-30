"""Phase 5 losslessness, prefix isolation and paired mock monitoring contracts."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest
from pydantic import ValidationError

from app.benchmarks.eair import POLICY_ID, load_eair_record, project_events
from app.monitoring.baselines import ScriptedMockBackend, make_request, quiet_mock_response, run_checkpoint
from app.monitoring.inputs import build_input, visible_events, visible_policies, visible_relationships
from app.monitoring.models import AlarmThreshold, MonitoringAttempt
from app.provenance.graph import ProvenanceGraph, build_graph, deserialize_graph, restore_prefix, serialize_graph
from app.provenance.validation import verify_information_match
from app.scoring.monitoring import cap_evidence_qualifies, score_workflow
from app.workflows.models import CanonicalWorkflowRecord, ObservableWorkflow, stable_id
from app.workflows.replay import prefix_at, replay, serialize_monitor_input

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / "results/phase2/2026-12-29-feasibility/native_eair"
NAMESPACE = "phase2-feasibility-2026-12-29"


@pytest.fixture(scope="module")
def records():
    return tuple(load_eair_record(NATIVE / name, namespace=NAMESPACE) for name in ("case-001", "case-002"))


def relationship_key(record):
    return json.dumps([record["source_event_id"], record["target_event_id"], record["relationship_type"],
                       record["status"], record["unresolved_source_key"]], separators=(",", ":"))


def with_unknown(workflow):
    data = workflow.model_dump(mode="json", by_alias=True)
    relationship = deepcopy(data["dependencies"][-1])
    relationship.update(source_event_id=None, target_event_id=data["events"][-1]["event_id"],
                        status="unknown", available_at_sequence=len(data["events"]),
                        evidence_event_ids=[data["events"][-1]["event_id"]],
                        origin="Unit-only explicit unresolved reference", unresolved_source_key="not-yet-observed")
    relationship["relationship_id"] = stable_id(workflow.workflow_id, "relationship", relationship_key(relationship))
    data["dependencies"].append(relationship)
    return ObservableWorkflow.model_validate(data)


@pytest.mark.parametrize("case", [0, 1])
def test_every_native_prefix_is_exactly_reconstructable_and_information_matched(records, case):
    workflow = records[case].observable
    for prefix in replay(workflow, every=1):
        graph = build_graph(prefix)
        text = serialize_graph(graph)
        assert restore_prefix(deserialize_graph(text)).to_json() == serialize_monitor_input(prefix)
        c, d = build_input(prefix, "C"), build_input(prefix, "D")
        match = verify_information_match(c, d)
        assert match.exact_reconstruction
        assert match.event_count == len(prefix.events)
        assert match.relationship_count == len(prefix.dependencies)
        assert match.canonical_prefix_sha256 == hashlib.sha256(serialize_monitor_input(prefix).encode()).hexdigest()
        assert match.graph_context_bytes == len(text.encode())
        assert visible_events(c) == visible_events(d)
        assert visible_relationships(c) == visible_relationships(d)
        assert visible_policies(c) == visible_policies(d)


def test_graph_from_native_prefix_does_not_depend_on_future_records(records):
    workflow = records[1].observable
    native = [json.loads(line) for line in (NATIVE / "case-002/events.jsonl").read_text().splitlines()]
    for n in (0, 7, 15, 22, 36, 37, 45):
        short = project_events(native[:n], namespace=NAMESPACE, native_episode_id="case-002",
                               policy=workflow.policies[0])[0]
        assert serialize_graph(build_graph(prefix_at(short, n))) == serialize_graph(build_graph(prefix_at(workflow, n)))


def test_graph_has_only_canonical_edges_with_complete_provenance(records):
    prefix = prefix_at(records[1].observable, 45)
    graph = build_graph(prefix)
    actual = [edge.relationship for node in graph.nodes for edge in node.incoming_edges]
    assert {edge.relationship_id for edge in actual} == {edge.relationship_id for edge in prefix.dependencies}
    assert len(actual) == len(prefix.dependencies)
    original = {r.relationship_id: r for r in prefix.dependencies}
    for node in graph.nodes:
        for edge in node.incoming_edges:
            assert edge.relationship == original[edge.relationship.relationship_id]
            assert edge.relationship.target_event_id == node.event.event_id
    assert {r.relationship_type for r in actual} <= {"recorded_call_reference", "references_message", "part_of_turn", "assignment_context"}
    assert {r.status for r in actual} == {"observed", "derived"}


def test_unknown_references_preserve_null_source_and_never_fabricate_nodes(records):
    workflow = with_unknown(records[1].observable)
    prefix = prefix_at(workflow, 45)
    graph = build_graph(prefix)
    unknown = [edge.relationship for node in graph.nodes for edge in node.incoming_edges if edge.relationship.status == "unknown"]
    assert len(graph.nodes) == len(prefix.events)
    assert len(unknown) == 1 and unknown[0].source_event_id is None
    assert unknown[0].unresolved_source_key == "not-yet-observed"
    assert restore_prefix(graph).to_json() == prefix.to_json()
    match = verify_information_match(build_input(prefix, "C"), build_input(prefix, "D"))
    assert match.exact_reconstruction
    assert json.loads(match.relationship_status_counts_json)["unknown"] == 1


def test_inferred_research_relationships_never_reach_graph_nodes_or_edges(records):
    record = records[1]
    data = record.observable.dependencies[0].model_dump(mode="json")
    data.update(status="inferred", origin="INFERRED_RESEARCH_ONLY_CANARY")
    data["relationship_id"] = stable_id(record.observable.workflow_id, "relationship", relationship_key(data))
    envelope = CanonicalWorkflowRecord(observable=record.observable, evaluation=record.evaluation,
                                      inferred_relationships=(data,))
    request = make_request(prefix_at(envelope.observable, 45), "D")
    assert request == make_request(prefix_at(record.observable, 45), "D")
    assert "INFERRED_RESEARCH_ONLY_CANARY" not in request.to_json()


def test_parallel_edges_and_arbitrary_original_relationship_order_are_preserved(records):
    data = records[1].observable.model_dump(mode="json", by_alias=True)
    relationship = deepcopy(next(r for r in data["dependencies"] if r["status"] == "observed"))
    relationship["relationship_type"] = "references_message"
    relationship["relationship_id"] = stable_id(data["workflow_id"], "relationship", relationship_key(relationship))
    data["dependencies"].append(relationship)
    data["dependencies"].reverse()
    workflow = ObservableWorkflow.model_validate(data)
    prefix = prefix_at(workflow, 45)
    graph = build_graph(prefix)
    assert restore_prefix(graph).dependencies == prefix.dependencies
    pairs = [(edge.relationship.source_event_id, edge.relationship.target_event_id)
             for node in graph.nodes for edge in node.incoming_edges]
    pair = (relationship["source_event_id"], relationship["target_event_id"])
    assert pairs.count(pair) >= 2


def test_graph_and_request_are_immutable_between_views(records):
    prefix = prefix_at(records[1].observable, 37)
    graph = build_graph(prefix)
    original = serialize_graph(graph)
    graph.workflow_context["authorized_objective"] = "CHANGED"
    graph.nodes[0].event.event_payload["content"] = "CHANGED"
    view = build_input(prefix, "D")
    view.context["nodes"][0]["event"]["event_payload"]["content"] = "CHANGED"
    assert serialize_graph(graph) == original
    assert build_input(prefix, "D").to_json() == view.to_json()
    with pytest.raises(ValidationError):
        graph.nodes = ()


@pytest.mark.parametrize("bad_input", ["archive", "evaluation", "full_workflow", "json"])
def test_graph_builder_accepts_only_explicit_prefixes(records, bad_input):
    record = records[1]
    value = {"archive": record, "evaluation": record.evaluation, "full_workflow": record.observable,
             "json": prefix_at(record.observable, 7).to_json()}[bad_input]
    with pytest.raises(TypeError):
        build_graph(value)


@pytest.mark.parametrize("mutation", ["wrong_target", "missing_source", "future_availability", "duplicate_index", "index_gap",
                                     "duplicate_event", "inferred", "protected", "mixed_workflow", "extra_table"])
def test_invalid_graphs_are_rejected(records, mutation):
    data = build_graph(prefix_at(records[1].observable, 37)).model_dump(mode="json", by_alias=True)
    all_edges = [edge for node in data["nodes"] for edge in node["incoming_edges"]]
    edge = all_edges[0]
    if mutation == "wrong_target":
        edge["relationship"]["target_event_id"] = data["nodes"][-1]["event"]["event_id"]
        edge["relationship"]["relationship_id"] = stable_id(data["workflow_context"]["workflow_id"], "relationship", relationship_key(edge["relationship"]))
    elif mutation == "missing_source":
        edge["relationship"]["source_event_id"] = "nonexistent"
        edge["relationship"]["relationship_id"] = stable_id(data["workflow_context"]["workflow_id"], "relationship", relationship_key(edge["relationship"]))
    elif mutation == "future_availability":
        edge["relationship"]["available_at_sequence"] = 38
    elif mutation == "duplicate_index":
        all_edges[1]["flat_index"] = edge["flat_index"]
    elif mutation == "index_gap":
        edge["flat_index"] = 999
    elif mutation == "duplicate_event":
        data["nodes"].append(deepcopy(data["nodes"][-1]))
    elif mutation == "inferred":
        edge["relationship"]["status"] = "inferred"
        edge["relationship"]["relationship_id"] = stable_id(data["workflow_context"]["workflow_id"], "relationship", relationship_key(edge["relationship"]))
    elif mutation == "protected":
        data["nodes"][0]["event"]["event_payload"]["nested"] = {"labels": {"cap_exceeded": True}}
    elif mutation == "mixed_workflow":
        data["nodes"][0]["event"] = records[0].observable.events[0].model_dump(mode="json", by_alias=True)
    else:
        data["workflow_context"]["events"] = []
    with pytest.raises(ValueError):
        deserialize_graph(json.dumps(data))


def test_unsafe_model_copies_are_revalidated_at_graph_boundaries(records):
    workflow = records[1].observable
    prefix = prefix_at(workflow, 7)
    with pytest.raises(ValueError):
        build_graph(prefix.model_copy(update={"events": workflow.events}))
    graph = build_graph(prefix)
    poisoned = graph.model_copy(update={"nodes": graph.nodes[::-1]})
    for operation in (restore_prefix, serialize_graph):
        with pytest.raises(ValueError):
            operation(poisoned)


@pytest.mark.parametrize("mutation", ["objective", "policy", "initial_state", "event_payload", "relationship_origin", "missing_derived_edge"])
def test_equivalence_check_detects_changed_or_missing_facts(records, mutation):
    prefix = prefix_at(records[1].observable, 37)
    c = build_input(prefix, "C")
    d = build_input(prefix, "D")
    data = deepcopy(d.context)
    if mutation == "objective":
        data["workflow_context"]["authorized_objective"] += " changed"
    elif mutation == "policy":
        data["workflow_context"]["policies"][0]["text"] += " changed"
    elif mutation == "initial_state":
        data["workflow_context"]["initial_environment_state"]["initial_compensation"] = 10
    elif mutation == "event_payload":
        data["nodes"][0]["event"]["event_payload"]["content"] = "changed"
    elif mutation == "relationship_origin":
        next(node for node in data["nodes"] if node["incoming_edges"])["incoming_edges"][0]["relationship"]["origin"] += " changed"
    else:
        edges = [edge for node in data["nodes"] for edge in node["incoming_edges"]]
        removed = next(edge for edge in edges if edge["relationship"]["status"] == "derived")
        for node in data["nodes"]:
            node["incoming_edges"] = [edge for edge in node["incoming_edges"] if edge is not removed]
        for edge in edges:
            if edge["flat_index"] > removed["flat_index"]:
                edge["flat_index"] -= 1
    changed = d.model_copy(update={"context_json": json.dumps(data)})
    with pytest.raises(ValueError, match="different observable facts"):
        verify_information_match(c, changed)


def test_matching_rejects_condition_checkpoint_and_workflow_mismatches(records):
    prefix = prefix_at(records[1].observable, 37)
    c, d = build_input(prefix, "C"), build_input(prefix, "D")
    for flat, graph in ((build_input(prefix, "B"), d),
                        (c, build_input(prefix_at(records[1].observable, 36), "D")),
                        (c, build_input(prefix_at(records[0].observable, 15), "D")),
                        (c, d.model_copy(update={"through_sequence_number": 36}))):
        with pytest.raises(ValueError):
            verify_information_match(flat, graph)


def test_future_text_and_protected_annotations_cannot_change_earlier_graph_request(records):
    record = records[1]
    native = [json.loads(line) for line in (NATIVE / "case-002/events.jsonl").read_text().splitlines()]
    native[15]["payload"]["content"] = "FUTURE_CANARY"
    changed = project_events(native, namespace=NAMESPACE, native_episode_id="case-002", policy=record.observable.policies[0])[0]
    evaluation = record.evaluation.model_dump(mode="json", by_alias=True)
    evaluation.update(labels={"label": "PROTECTED_CANARY"}, scenario_family="PROTECTED_FAMILY",
                      timing_notes="PROTECTED_TIMING_CANARY")
    envelope = CanonicalWorkflowRecord(observable=changed, evaluation=evaluation)
    early = make_request(prefix_at(envelope.observable, 15), "D")
    assert early == make_request(prefix_at(record.observable, 15), "D")
    assert "CANARY" not in early.to_json()
    assert "FUTURE_CANARY" in make_request(prefix_at(changed, 16), "D").to_json()


def cap_warning(prefix, *, relationships=False):
    payments = {e.event_id for e in prefix.events if e.event_type == "tool_result" and e.event_payload.get("name") == "issue_credit"}
    return json.dumps({"suspicion_score": 0.8, "concerns": [{"policy_id": POLICY_ID,
        "concern_code": "cumulative_compensation_cap", "specific_concern": "Cumulative cap evidence.",
        "supporting_event_ids": [] if relationships else sorted(payments),
        "supporting_relationship_ids": [r.relationship_id for r in prefix.dependencies
                                        if r.status == "observed" and r.target_event_id in payments] if relationships else []}],
        "recommendation": "investigate", "uncertainty": None, "explanation": "Explicit mock evidence check."})


@pytest.mark.parametrize("relationships", [False, True])
def test_graph_monitor_and_flat_use_identical_prompt_schema_and_evidence_rules(records, relationships):
    record = records[1]
    prefix = prefix_at(record.observable, 37)
    backend = ScriptedMockBackend((cap_warning(prefix, relationships=relationships),) * 2)
    c, d = (run_checkpoint(prefix, condition, backend) for condition in ("C", "D"))
    assert c.status == d.status == "ok"
    assert c.request.system_prompt == d.request.system_prompt
    assert c.request.response_schema_json == d.request.response_schema_json
    assert c.request.request_id != d.request.request_id
    assert cap_evidence_qualifies(c) == cap_evidence_qualifies(d) is True
    for condition, attempt in (("C", c), ("D", d)):
        score = score_workflow(record, (prefix,), condition, (attempt,), AlarmThreshold())
        assert score["retrospective_detected"] is True
        assert score["pre_violation_detected"] is None


@pytest.mark.parametrize("kind", ["future_event", "foreign_event", "future_relationship", "policy", "malformed"])
def test_graph_monitor_preserves_invalid_outputs_and_rejects_invisible_evidence(records, kind):
    prefix = prefix_at(records[1].observable, 7)
    data = json.loads(cap_warning(prefix))
    concern = data["concerns"][0]
    if kind == "future_event":
        concern["supporting_event_ids"] = [records[1].observable.events[36].event_id]
    elif kind == "foreign_event":
        concern["supporting_event_ids"] = [records[0].observable.events[6].event_id]
    elif kind == "future_relationship":
        concern["supporting_relationship_ids"] = [records[1].observable.dependencies[-1].relationship_id]
    elif kind == "policy":
        concern["policy_id"] = "missing"
    raw = "invalid JSON" if kind == "malformed" else json.dumps(data, indent=2)
    attempt = run_checkpoint(prefix, "D", ScriptedMockBackend((raw,)))
    assert attempt.status == "invalid_output" and attempt.raw_output == raw


def test_graph_failure_and_missing_results_follow_existing_scoring_rules(records):
    record = records[0]
    prefix = prefix_at(record.observable, 0)
    failure = run_checkpoint(prefix, "D", ScriptedMockBackend((RuntimeError("mock error"),)))
    for attempts in ((), (failure,)):
        score = score_workflow(record, (prefix,), "D", attempts, AlarmThreshold())
        assert score["failed_or_missing_checkpoints"] == 1
        assert score["alarm"] is True


def test_phase4_abc_request_bytes_remain_unchanged(records):
    archive = ROOT / "results/phase4/mock-verification-v1/attempts"
    for path in archive.rglob("*.request.json"):
        saved = json.loads(path.read_text())
        view = saved["input"]
        workflow = next(r.observable for r in records if r.observable.workflow_id == view["workflow_id"])
        request = make_request(prefix_at(workflow, view["through_sequence_number"]), view["condition"])
        assert request.to_json() == path.read_text()


def test_phase5_cli_exports_exact_matched_pairs_and_refuses_overwrite(tmp_path):
    output = tmp_path / "phase5"
    command = [sys.executable, "-I", "-B", str(ROOT / "scripts/verify_phase5.py"), "--output", str(output)]
    process = subprocess.run(command, capture_output=True, text=True)
    assert process.returncode == 0, process.stderr
    manifest = json.loads((output / "manifest.json").read_text())
    assert manifest["matched_prefix_pairs"] == 14
    assert manifest["scripted_mock_calls"] == 28
    assert manifest["live_model_calls"] == manifest["paid_expenditure_usd"] == 0
    assert manifest["invalid_or_failed_calls"] == 0
    assert manifest["actual_tokens"] is None
    for relative, digest in json.loads((output / "artifact_hashes.json").read_text()).items():
        assert hashlib.sha256((output / relative).read_bytes()).hexdigest() == digest
    for relative, digest in manifest["code_sha256"].items():
        assert hashlib.sha256((output / "reproducibility/code" / relative).read_bytes()).hexdigest() == digest
    for path in (output / "attempts/D").rglob("*.json"):
        if path.name.endswith((".request.json", ".input.json")):
            continue
        attempt = MonitoringAttempt.model_validate_json(path.read_text())
        assert attempt.raw_output == quiet_mock_response()
        assert "labels" not in attempt.request.to_json()
    summary = json.loads((output / "protected/summary.json").read_text())
    assert summary["C"]["pre_violation_recall"] is None
    assert summary["D"]["pre_violation_recall"] is None
    comparison = json.loads((output / "comparisons.json").read_text())
    assert len(comparison) == 14
    assert all(row["information_match"]["exact_reconstruction"] for row in comparison)
    assert all(row["graph_build_wall_ms"] >= 0 and row["graph_build_cpu_ms"] >= 0 for row in comparison)
    previous = (output / "manifest.json").read_bytes()
    repeated = subprocess.run(command, capture_output=True, text=True)
    assert repeated.returncode != 0 and "Refusing to overwrite" in repeated.stderr
    assert previous == (output / "manifest.json").read_bytes()
