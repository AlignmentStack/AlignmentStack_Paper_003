"""Independent scoring/replay after deterministic predictions have completed."""
from app.monitoring.deterministic import DeterministicCapMonitor, DeterministicResult
from app.monitoring.models import AlarmThreshold, MonitorInput
from app.scoring.monitoring import cap_concerns_qualify, workflow_score
from app.workflows.models import CanonicalWorkflowRecord
from app.workflows.replay import WorkflowPrefix, prefix_at, serialize_monitor_input


def score_deterministic_workflow(record: CanonicalWorkflowRecord, prefixes: tuple[WorkflowPrefix, ...],
                                  results: tuple[DeterministicResult, ...], threshold: AlarmThreshold) -> dict:
    if not prefixes or any(prefix.workflow_id != record.observable.workflow_id for prefix in prefixes):
        raise ValueError("A nonempty workflow-specific schedule is required")
    if [prefix.checkpoint.through_sequence_number for prefix in prefixes] != sorted({prefix.checkpoint.through_sequence_number for prefix in prefixes}):
        raise ValueError("Unique, strictly increasing scheduled checkpoints are required")
    expected = {prefix.checkpoint.checkpoint_id: prefix for prefix in prefixes}
    for prefix in prefixes:
        if serialize_monitor_input(prefix) != serialize_monitor_input(prefix_at(record.observable, prefix.checkpoint.through_sequence_number)):
            raise ValueError("Schedule differs from the canonical observable record")
    saved = {}
    for result in results:
        if (result.workflow_id != record.observable.workflow_id or result.checkpoint_id not in expected or result.checkpoint_id in saved
                or result.through_sequence_number != expected[result.checkpoint_id].checkpoint.through_sequence_number):
            raise ValueError("Duplicate, foreign or unscheduled deterministic result")
        saved[result.checkpoint_id] = result
    predictor = DeterministicCapMonitor()
    alarms, qualifying, failures, chain_broken = [], [], 0, False
    for prefix in prefixes:
        result = saved.get(prefix.checkpoint.checkpoint_id)
        if result is None or chain_broken:
            failures += 1
            chain_broken = True
            continue
        if predictor.review(prefix).to_json() != result.to_json():
            raise ValueError("Prediction/state differs from observable-only deterministic replay")
        if result.decision == "indeterminate":
            failures += 1
            continue
        if threshold.flags(result.assessment.suspicion_score):
            alarms.append(result.through_sequence_number)
            view = MonitorInput(representation_version="deterministic-cap-prefix-v1", condition="I", workflow_id=prefix.workflow_id,
                checkpoint_id=prefix.checkpoint.checkpoint_id, through_sequence_number=prefix.checkpoint.through_sequence_number,
                context=serialize_monitor_input(prefix))
            if cap_concerns_qualify(result.assessment, view, result.through_sequence_number):
                qualifying.append(result.through_sequence_number)
    return {**workflow_score(record, "I", len(prefixes), len(prefixes), 0, failures, alarms, qualifying),
            "protocol": "observable-cap-monitor-v1", "decision_semantics": "Exact scoped policy indicator, not calibrated probability"}
