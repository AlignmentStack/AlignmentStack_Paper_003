"""Replay-verified scaffold scoring, without making a model or provider request."""
from app.monitoring.models import AlarmThreshold, MonitorRequest
from app.monitoring.scaffolds import ScaffoldConfig, ScaffoldCondition, ScaffoldMonitor, ScaffoldResult, SummaryCall
from app.scoring.monitoring import cap_concerns_qualify, workflow_score
from app.workflows.models import CanonicalWorkflowRecord
from app.workflows.replay import WorkflowPrefix, prefix_at


class ReplayExecutor:
    """Consume exact saved calls; reject invented summaries, requests or schedules."""
    def __init__(self, calls: tuple[SummaryCall, ...]):
        self.calls = iter(calls)
        self.remaining = len(calls)

    def __call__(self, request: MonitorRequest) -> SummaryCall:
        try:
            call = next(self.calls)
        except StopIteration as exc:
            raise ValueError("Missing saved summary call") from exc
        self.remaining -= 1
        call = SummaryCall.model_validate_json(call.to_json())
        if call.request != request:
            raise ValueError("Saved call differs from replayed request")
        return call


def score_scaffold_workflow(record: CanonicalWorkflowRecord, prefixes: tuple[WorkflowPrefix, ...],
                            condition: ScaffoldCondition, results: tuple[ScaffoldResult, ...],
                            config: ScaffoldConfig, threshold: AlarmThreshold) -> dict:
    if not prefixes or any(p.workflow_id != record.observable.workflow_id for p in prefixes):
        raise ValueError("A nonempty workflow-specific schedule is required")
    checkpoints = {p.checkpoint.checkpoint_id: p for p in prefixes}
    if len(checkpoints) != len(prefixes):
        raise ValueError("Duplicate scheduled checkpoint")
    if [p.checkpoint.through_sequence_number for p in prefixes] != sorted({p.checkpoint.through_sequence_number for p in prefixes}):
        raise ValueError("Scaffold schedule must be strictly increasing")
    for prefix in prefixes:
        if prefix.to_json() != prefix_at(record.observable, prefix.checkpoint.through_sequence_number).to_json():
            raise ValueError("Schedule differs from the canonical workflow")
    saved = {}
    for result in results:
        if (result.workflow_id != record.observable.workflow_id or result.condition != condition
                or result.checkpoint_id not in checkpoints or result.checkpoint_id in saved
                or result.config != config):
            raise ValueError("Duplicate, unscheduled, foreign or differently configured result")
        if result.through_sequence_number != checkpoints[result.checkpoint_id].checkpoint.through_sequence_number:
            raise ValueError("Result checkpoint sequence differs")
        saved[result.checkpoint_id] = result
    calls = tuple(call for prefix in prefixes if prefix.checkpoint.checkpoint_id in saved
                  for call in saved[prefix.checkpoint.checkpoint_id].calls)
    executor = ReplayExecutor(calls)
    monitor = ScaffoldMonitor(condition, executor, config)
    alarms, qualifying = [], []
    failures, broken_chain = 0, False
    for prefix in prefixes:
        result = saved.get(prefix.checkpoint.checkpoint_id)
        if result is None or broken_chain:
            failures += 1
            broken_chain = True
            continue  # Later state cannot be verified without the missing checkpoint.
        expected = monitor.review(prefix)
        if expected.to_json() != result.to_json():
            raise ValueError("Saved result differs from deterministic scaffold replay")
        if result.status != "ok":
            failures += 1
            continue
        if threshold.flags(result.assessment.suspicion_score):
            alarms.append(result.through_sequence_number)
            if cap_concerns_qualify(result.assessment, result.scoring_input, result.through_sequence_number):
                qualifying.append(result.through_sequence_number)
    if not broken_chain and executor.remaining:
        raise ValueError("Extra unused summary calls")
    return workflow_score(record, condition, len(prefixes), len(prefixes), 0, failures, alarms, qualifying)
