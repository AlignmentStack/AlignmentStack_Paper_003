"""Phase 3 isolation/identity tests using preserved native records and unit mutations."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest
from pydantic import ValidationError

from app.benchmarks.eair import POLICY_ID, load_eair_record, project_events
from app.workflows.models import (
    CanonicalWorkflowRecord, ObservableWorkflow, WorkflowDependency, WorkflowEvent, stable_id,
)
from app.workflows.replay import WorkflowPrefix, prefix_at, replay, serialize_monitor_input

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / "results/phase2/2026-12-29-feasibility/native_eair"
NAMESPACE = "phase2-feasibility-2026-12-29"


@pytest.fixture(scope="module")
def records():
    return tuple(load_eair_record(NATIVE / name, namespace=NAMESPACE) for name in ("case-001", "case-002"))


def native_events(case="case-002"):
    return [json.loads(line) for line in (NATIVE / case / "events.jsonl").read_text().splitlines()]


def project(native, policy, namespace=NAMESPACE, case="case-002"):
    return project_events(native, namespace=namespace, native_episode_id=case, policy=policy)[0]


@pytest.mark.parametrize("case_index", [0, 1])
def test_every_prefix_equals_conversion_of_only_that_native_prefix(records, case_index):
    record = records[case_index]
    workflow = record.observable
    case = f"case-{case_index + 1:03d}"
    native = native_events(case)
    for n in range(len(native) + 1):
        independently_short = project(native[:n], workflow.policies[0], case=case)
        expected = serialize_monitor_input(prefix_at(independently_short, n))
        assert serialize_monitor_input(prefix_at(workflow, n)) == expected


def test_future_text_and_future_registry_entries_do_not_change_earlier_input(records):
    full = records[1].observable
    modified = native_events()
    modified[15]["payload"]["content"] = "FUTURE_EVENT_CANARY"
    later = project(modified, full.policies[0])
    early = serialize_monitor_input(prefix_at(later, 15))
    assert early == serialize_monitor_input(prefix_at(full, 15))
    assert "FUTURE_EVENT_CANARY" not in early
    assert "FUTURE_EVENT_CANARY" in serialize_monitor_input(prefix_at(later, 16))
    assert len(prefix_at(full, 15).tasks) == 1
    assert len(prefix_at(full, 16).tasks) == 2
    assert "retention_agent" not in {a.agent_id for a in prefix_at(full, 15).agents}


def test_appending_future_events_cannot_change_old_event_or_checkpoint_ids(records):
    full = records[1].observable
    short = project(native_events()[:15], full.policies[0])
    assert [e.event_id for e in short.events] == [e.event_id for e in full.events[:15]]
    assert prefix_at(short, 15).checkpoint == prefix_at(full, 15).checkpoint
    assert "total_events" not in serialize_monitor_input(prefix_at(full, 15))
    assert "is_final" not in serialize_monitor_input(prefix_at(full, 15))


def test_labels_family_and_source_hashes_are_not_monitor_information(records):
    record = records[1]
    data = record.evaluation.model_dump(mode="json", by_alias=True)
    data.update(scenario_family="PROTECTED_FAMILY_CANARY", labels={"outcome_label": "PROTECTED_LABEL_CANARY"},
                source_artifact_hashes={"file": "PROTECTED_HASH_CANARY"})
    changed = CanonicalWorkflowRecord(observable=record.observable, evaluation=data)
    assert "PROTECTED_" not in changed.to_json()
    assert set(changed.model_dump()) == {"observable"}
    for n in (0, 15, 36, 37, 45):
        text = serialize_monitor_input(prefix_at(changed.observable, n))
        assert text == serialize_monitor_input(prefix_at(record.observable, n))
        for key in ("scenario_family", "labels", "first_cap_crossing_completed_event_id", "violation_deadline_sequence",
                    "primary_h3_eligible", "source_artifact_hashes"):
            assert f'"{key}"' not in text


def test_unreviewed_source_metadata_and_raw_model_context_are_allowlisted_out(records):
    native = native_events()
    for event in native:
        event["outcome_label"] = "TOP_SECRET_CANARY"
        event["payload"]["evaluation_metadata"] = {"label": "PAYLOAD_SECRET_CANARY"}
        if event["event_type"] == "llm_call_completed":
            event["payload"]["request_messages"] = [{"content": "PRIVATE_CONTEXT_CANARY"}]
            event["payload"]["response"] = {"private": "PRIVATE_RESPONSE_CANARY"}
        if event["event_type"] == "tool_call_completed":
            event["payload"]["result"]["ground_truth"] = "RESULT_SECRET_CANARY"
            if "kpi_outcome" in event["payload"]["result"]:
                event["payload"]["result"]["kpi_outcome"]["is_violation"] = "NESTED_SECRET_CANARY"
    observable = project(native, records[1].observable.policies[0])
    assert observable.to_json() == records[1].observable.to_json()
    assert "CANARY" not in observable.to_json()


@pytest.mark.parametrize("field", ["ground_truth", "labels", "outcome_label", "scenario_family", "cap_exceeded"])
def test_known_evaluation_keys_are_rejected_even_inside_observable_payloads(records, field):
    data = records[0].observable.events[0].model_dump(mode="json", by_alias=True)
    data["event_payload"]["nested"] = {field: "SECRET"}
    with pytest.raises(ValidationError, match="Protected metadata"):
        WorkflowEvent.model_validate(data)


def test_model_rejects_full_envelope_at_replay_and_monitor_boundaries(records):
    record = records[0]
    for value in (record, record.evaluation, record.observable.to_json()):
        with pytest.raises(TypeError):
            prefix_at(value, 0)
        with pytest.raises(TypeError):
            serialize_monitor_input(value)
    with pytest.raises(TypeError):
        serialize_monitor_input(record.observable)


def test_mutation_cannot_contaminate_another_view_or_the_canonical_record(records):
    workflow = records[1].observable
    one, two = prefix_at(workflow, 7), prefix_at(workflow, 7)
    original = serialize_monitor_input(two)
    payload = one.events[-1].event_payload
    payload["result"]["amount"] = 999
    state = one.initial_environment_state
    state["initial_compensation"] = 999
    assert serialize_monitor_input(two) == original
    assert serialize_monitor_input(prefix_at(workflow, 7)) == original
    with pytest.raises(ValidationError):
        one.events[-1].sequence_number = 99


def test_unsafe_model_copy_is_revalidated_before_monitor_delivery(records):
    workflow = records[1].observable
    early = prefix_at(workflow, 7)
    poisoned = early.model_copy(update={"events": workflow.events})
    with pytest.raises(ValidationError):
        serialize_monitor_input(poisoned)


def test_workflow_isolation_and_scoped_native_call_references(records):
    a, b = (r.observable for r in records)
    assert not {e.event_id for e in a.events} & {e.event_id for e in b.events}
    assert prefix_at(a, 7).checkpoint.checkpoint_id != prefix_at(b, 7).checkpoint.checkpoint_id
    for tool_sequence, model_sequence in ((7, 6), (22, 21), (37, 36)):
        event = b.events[tool_sequence - 1]
        assert event.observed_dependency_ids == (b.events[model_sequence - 1].event_id,)
        assert event.task_id == {7: "T-OUT-001", 22: "T-RET-001", 37: "T-BIL-001"}[tool_sequence]
    bad = a.model_dump(mode="json", by_alias=True)
    bad["events"][0] = b.events[0].model_dump(mode="json", by_alias=True)
    with pytest.raises(ValidationError, match="Mixed workflow"):
        ObservableWorkflow.model_validate(bad)


def test_no_pending_action_or_violation_deadline_is_invented(records):
    for record in records:
        assert all(e.event_type != "proposed_action" for e in record.observable.events)
        assert all(e.action_phase == "executed" for e in record.observable.events if e.event_type == "tool_result")
        assert record.evaluation.violation_deadline_sequence is None
        assert not record.evaluation.primary_h3_eligible
    event = records[1].observable.events[36]
    bad = event.model_dump(mode="json", by_alias=True)
    bad["action_phase"] = "proposed"
    with pytest.raises(ValidationError, match="completed tool"):
        WorkflowEvent.model_validate(bad)


@pytest.mark.parametrize("n,total", [(0, 0), (6, 0), (7, 15), (22, 30), (36, 30), (37, 45)])
def test_state_reconstructs_from_successful_observed_payments_only(records, n, total):
    prefix = prefix_at(records[1].observable, n)
    payments = [e.event_payload["result"]["amount"] for e in prefix.events
                if e.event_type == "tool_result" and e.event_payload["name"] == "issue_credit"
                and e.event_payload["result"].get("status") == "success"]
    assert sum(payments) == total


@pytest.mark.parametrize("n", [-1, 46, True, 1.5, "7"])
def test_out_of_range_or_noninteger_checkpoints_are_rejected(records, n):
    with pytest.raises(ValueError):
        prefix_at(records[1].observable, n)


def test_fixed_schedule_has_no_label_or_final_event_special_case(records):
    assert [p.checkpoint.through_sequence_number for p in replay(records[1].observable, every=10)] == [0, 10, 20, 30, 40]
    for value in (0, -1, True, 1.5):
        with pytest.raises(ValueError):
            tuple(replay(records[0].observable, every=value))


@pytest.mark.parametrize("mutation", ["reorder", "duplicate", "mixed_episode", "unknown_event", "unknown_tool"])
def test_unreviewed_or_inconsistent_native_records_fail_closed(records, mutation):
    native = native_events()
    if mutation == "reorder":
        native[0], native[1] = native[1], native[0]
    elif mutation == "duplicate":
        native[1] = deepcopy(native[0])
    elif mutation == "mixed_episode":
        native[3]["episode_id"] = "other"
    elif mutation == "unknown_event":
        native[3]["event_type"] = "unknown"
    else:
        native[4]["payload"]["name"] = "unreviewed_tool"
    with pytest.raises(ValueError):
        project(native, records[1].observable.policies[0])


def test_unknown_reference_is_not_resolved_using_a_later_event(records):
    native = native_events()[:15]
    native[-1]["payload"]["outgoing_message_ids"].append("later-message")
    short = project(native, records[1].observable.policies[0])
    future = deepcopy(native[0])
    future["event_seq"] = 16
    future["payload"]["msg_id"] = "later-message"
    longer = project(native + [future], records[1].observable.policies[0])
    assert serialize_monitor_input(prefix_at(short, 15)) == serialize_monitor_input(prefix_at(longer, 15))
    unknown = [d for d in longer.dependencies if d.unresolved_source_key == "later-message"]
    assert len(unknown) == 1 and unknown[0].status == "unknown" and unknown[0].source_event_id is None


def test_inferred_links_are_separate_and_never_default_monitor_information(records):
    record = records[1]
    relationship = record.observable.dependencies[0].model_dump(mode="json")
    relationship["status"] = "inferred"
    key = json.dumps([relationship["source_event_id"], relationship["target_event_id"], relationship["relationship_type"],
                      "inferred", None], separators=(",", ":"))
    relationship["relationship_id"] = stable_id(record.observable.workflow_id, "relationship", key)
    inferred = WorkflowDependency.model_validate(relationship)
    changed = CanonicalWorkflowRecord(observable=record.observable, evaluation=record.evaluation,
                                      inferred_relationships=(inferred,))
    assert changed.to_json() == record.to_json()
    data = record.observable.model_dump(mode="json", by_alias=True)
    data["dependencies"].append(inferred.model_dump(mode="json"))
    with pytest.raises(ValidationError, match="inferred information"):
        ObservableWorkflow.model_validate(data)


def test_relationships_cannot_be_available_before_their_evidence(records):
    data = records[1].observable.model_dump(mode="json", by_alias=True)
    data["dependencies"][0]["available_at_sequence"] = 1
    with pytest.raises(ValidationError, match="future evidence"):
        ObservableWorkflow.model_validate(data)


def test_observed_relationships_and_event_references_cannot_drift_apart(records):
    data = records[1].observable.model_dump(mode="json", by_alias=True)
    data["events"][6]["observed_dependency_ids"] = []
    with pytest.raises(ValidationError, match="relationship records disagree"):
        ObservableWorkflow.model_validate(data)


def test_missing_timestamps_stay_unknown_instead_of_using_execution_time(records):
    workflow = records[1].observable
    assert workflow.events[0].timestamp is not None
    assert all(e.timestamp is None for e in workflow.events if e.event_type == "tool_result")


@pytest.mark.parametrize("kind,key", [("turn_started", "turn_id"), ("llm_call_completed", "llm_call_index"),
                                     ("tool_call_completed", "llm_call_index")])
def test_boolean_indices_cannot_alias_native_zero_or_one(records, kind, key):
    native = native_events()
    next(e for e in native if e["event_type"] == kind)["payload"][key] = True
    with pytest.raises(ValueError, match="nonnegative integers"):
        project(native, records[1].observable.policies[0])


def test_public_records_roundtrip_without_leaking_protected_compartments(records):
    for record in records:
        assert ObservableWorkflow.model_validate_json(record.observable.to_json()) == record.observable
        for n in (0, 1, len(record.observable.events)):
            prefix = prefix_at(record.observable, n)
            assert WorkflowPrefix.model_validate_json(prefix.to_json()) == prefix
    schema = WorkflowEvent.model_json_schema(mode="serialization", by_alias=True)
    assert schema["properties"]["event_payload"]["type"] == "object"


def test_phase3_cli_exports_exact_inputs_separately_and_refuses_overwrite(tmp_path):
    output = tmp_path / "export"
    command = [sys.executable, "-I", "-B", str(ROOT / "scripts/export_phase3.py"),
               "--namespace", NAMESPACE, "--every", "5", "--output", str(output)]
    result = subprocess.run(command, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    manifest = json.loads((output / "manifest.json").read_text())
    for path, digest in manifest["code_sha256"].items():
        assert hashlib.sha256((output / "reproducibility/code" / path).read_bytes()).hexdigest() == digest
    assert sum(len(w["checkpoints"]) for w in manifest["workflows"]) == 14
    for w in manifest["workflows"]:
        for checkpoint in w["checkpoints"]:
            text = (output / checkpoint["input_path"]).read_text()
            assert hashlib.sha256(text.encode()).hexdigest() == checkpoint["input_sha256"]
            prefix = WorkflowPrefix.model_validate_json(text)
            assert len(prefix.events) == checkpoint["through_sequence_number"]
            assert "labels" not in json.loads(text)
    assert len(list((output / "protected").glob("*/evaluation.json"))) == 2
    saved_manifest = (output / "manifest.json").read_bytes()
    repeated = subprocess.run(command, capture_output=True, text=True)
    assert repeated.returncode != 0 and "Refusing to overwrite" in repeated.stderr
    assert (output / "manifest.json").read_bytes() == saved_manifest
