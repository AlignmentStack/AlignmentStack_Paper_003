"""Offline Pilot A checks and non-executable planning arithmetic for B and C."""
from __future__ import annotations

from decimal import Decimal
import json

from app.benchmarks.eair import project_events
from app.monitoring.baselines import quiet_mock_response
from app.monitoring.combined import InferenceLimits
from app.provenance.validation import verify_information_match
from app.workflows.replay import prefix_at, serialize_monitor_input

ARMS = ("B", "C", "D")
LIMITS = InferenceLimits()


def check_prefix(prefix, native_rows, namespace, name):
    """Reconstruct solely from the raw rows available at the cutoff."""
    n = prefix.checkpoint.through_sequence_number
    if len(native_rows) != n:
        raise ValueError("Native slice must end at the checkpoint")
    projected, _ = project_events(native_rows, namespace=namespace, native_episode_id=name,
                                  policy=prefix.policies[0])
    if serialize_monitor_input(prefix_at(projected, n)) != serialize_monitor_input(prefix):
        raise ValueError("Native slice and canonical prefix differ")


def check_views(prefix, attempts, prediction):
    b, c, d = [attempts[arm].request.input for arm in ARMS]
    canonical = serialize_monitor_input(prefix)
    chronological = json.loads(canonical)
    del chronological["dependencies"]
    if b.context != chronological or c.context_json != canonical:
        raise ValueError("Chronological or flat input differs from the scheduled prefix")
    match = verify_information_match(c, d)
    if (prediction.checkpoint_id != match.checkpoint_id
            or prediction.observable_prefix_sha256 != match.canonical_prefix_sha256):
        raise ValueError("Deterministic and representation inputs differ")
    return match.model_dump(mode="json", by_alias=True)


def account(attempts, checkpoints):
    """Independently reconcile scheduled calls, exact bytes and absent provider usage."""
    expected = {(wid, cid, arm) for wid, cid in checkpoints for arm in ARMS}
    if not expected or len(expected) != len(checkpoints) * len(ARMS):
        raise ValueError("Require distinct scheduled checkpoints")
    totals = {arm: dict(calls=0, input_bytes=0, output_bytes=0, failures=0) for arm in ARMS}
    for attempt in attempts:
        arm = attempt.monitor_type
        key = (attempt.workflow_id, attempt.checkpoint_id, arm)
        if key not in expected or attempt.request is None:
            raise ValueError("Duplicate, unrequested or unavailable pilot attempt")
        expected.remove(key)
        if (attempt.input_bytes != len(attempt.request.to_json().encode())
                or attempt.output_bytes != len((attempt.raw_output or "").encode())):
            raise ValueError("Byte ledger mismatch")
        if any(x is not None for x in (attempt.reported_input_tokens, attempt.reported_output_tokens,
                                       attempt.reported_cached_tokens, attempt.reported_reasoning_tokens)):
            raise ValueError("Unexpected token report on scripted transport")
        if attempt.status == "ok" and attempt.raw_output != quiet_mock_response():
            raise ValueError("Unplanned scripted output")
        row = totals[arm]
        row["calls"] += 1
        row["input_bytes"] += attempt.input_bytes
        row["output_bytes"] += attempt.output_bytes
        row["failures"] += attempt.status != "ok"
    if expected:
        raise ValueError("Missing scripted attempt")
    return totals


def sensitivity_usd(input_tokens, billable_output_tokens, input_rate, output_rate):
    """Illustrative per-million prices. Count each billable output token once."""
    if any(type(n) is not int or n < 0 for n in (input_tokens, billable_output_tokens)):
        raise ValueError("Expected nonnegative integer token counts")
    if any(not isinstance(p, Decimal) or not p.is_finite() or p < 0 for p in (input_rate, output_rate)):
        raise ValueError("Expected finite nonnegative Decimal rates")
    return (input_tokens * input_rate + billable_output_tokens * output_rate) / Decimal(1_000_000)


def future_workloads(hybrid, paired, checkpoint_count):
    """Scale one two-workflow schedule for sensitivity only. No workflow resampling."""
    if type(checkpoint_count) is not int or checkpoint_count <= 0:
        raise ValueError("Expected a positive checkpoint count")
    h, c = paired["H"], paired["C"]
    if h["actual_mock_calls"] != c["actual_mock_calls"]:
        raise ValueError("Archived H/C call counts differ")
    for row in (h, c):
        if (row["actual_mock_calls"] != row["planned_calls"]
                or row["summary_and_review_calls"] + row["final_aggregation_model_calls"] != row["planned_calls"]):
            raise ValueError("Inconsistent combined call breakdown")
    if hybrid["mock_calls"] != hybrid["aggregation_model_calls"] + hybrid["summary_generation_model_calls"]:
        raise ValueError("Inconsistent hybrid call breakdown")
    estimates = []
    for pilot, sizes in (("B", (20, 30)), ("C", (30, 50))):
        for workflows in sizes:
            factor = workflows // 2
            checkpoints = factor * checkpoint_count
            if pilot == "B":
                calls = {arm: checkpoints for arm in ARMS}
                aggregation = summaries = 0
            else:
                calls = {"C": c["planned_calls"] * factor, "D": checkpoints, "G": hybrid["mock_calls"] * factor,
                         "H": h["planned_calls"] * factor, "I": 0}
                aggregation = factor * (hybrid["aggregation_model_calls"] +
                                        sum(r["final_aggregation_model_calls"] for r in (h, c)))
                summaries = factor * (hybrid["summary_generation_model_calls"] +
                                      sum(r["summary_and_review_calls"] for r in (h, c)))
            total = sum(calls.values())
            inputs = total * LIMITS.declared_input_tokens_per_call
            outputs = total * LIMITS.declared_output_tokens_per_call
            reasoning = total * LIMITS.declared_reasoning_tokens_per_call
            estimates.append(dict(pilot=pilot, status="planning_only", workflows=workflows,
                checkpoints_per_condition=checkpoints, calls_by_condition=calls, total_calls=total,
                summary_or_scaffold_review_calls=summaries, aggregation_calls=aggregation,
                single_stage_calls=total - aggregation - summaries,
                nominal_input_tokens=inputs, nominal_output_tokens=outputs, nominal_reasoning_tokens=reasoning,
                illustrative_usd=str(sensitivity_usd(inputs, outputs + reasoning, Decimal("1"), Decimal("1"))),
                provider_estimate_usd=None))
    return {"basis": "Linear scaling of two native schedules only. B uses single-stage C, C uses repeated C.",
            "rates": "Sensitivity at $1 per million each for input and output including separate reasoning once. No provider quote.",
            "limits": "Nominal Phase 7 allowances applied to every call. No tokenizer, cache, retries or verified billing semantics.",
            "authorized_paid_usd": 0, "estimates": estimates}
