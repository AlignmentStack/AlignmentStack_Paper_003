"""Pilot A uses only pinned records, deterministic checks and scripted requests."""
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

from analysis.phase10_pilot import ARMS, account, check_prefix, check_views, future_workloads, sensitivity_usd
from app.benchmarks.eair import load_eair_record
from app.monitoring.baselines import ScriptedMockBackend, quiet_mock_response, run_checkpoint
from app.monitoring.deterministic import DeterministicCapMonitor
from app.workflows.replay import prefix_at
from scripts.verify_phase9 import Archive, NAMESPACE

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def example():
    path = Archive(2).base / "native_eair/case-001"
    w = load_eair_record(path, namespace=NAMESPACE).observable
    p = prefix_at(w, 5)
    mock = ScriptedMockBackend((quiet_mock_response(),) * 3)
    attempts = {arm: run_checkpoint(p, arm, mock) for arm in ARMS}
    return w, p, attempts, [json.loads(r) for r in (path / "events.jsonl").read_bytes().splitlines()]


def test_native_prefix_guard_and_prediction_binding(example):
    w, p, attempts, rows = example
    check_prefix(p, rows[:5], NAMESPACE, "case-001")
    with pytest.raises(ValueError, match="checkpoint"):
        check_prefix(p, rows, NAMESPACE, "case-001")
    altered = json.loads(json.dumps(rows[:5]))
    altered[0]["payload"]["content"] = "changed"
    with pytest.raises(ValueError, match="differ"):
        check_prefix(p, altered, NAMESPACE, "case-001")
    predictor = DeterministicCapMonitor()
    early = predictor.review(p)
    assert check_views(p, attempts, early)["exact_reconstruction"]
    late = predictor.review(prefix_at(w, 10))
    with pytest.raises(ValueError, match="inputs differ"):
        check_views(p, attempts, late)
    with pytest.raises(ValueError, match="scheduled prefix"):
        check_views(p, {**attempts, "B": attempts["C"]}, early)


@pytest.mark.parametrize("issue", ["duplicate", "missing", "foreign", "input_bytes", "output_bytes", "tokens",
                                   "script", "schedule"])
def test_rejects_inconsistent_usage(example, issue):
    _, p, attempts, _ = example
    keys = [(p.workflow_id, p.checkpoint.checkpoint_id)]
    items = list(attempts.values())
    if issue == "duplicate": items.append(items[0])
    if issue == "missing": items.pop()
    if issue == "foreign": keys = [("other", p.checkpoint.checkpoint_id)]
    if issue == "schedule": keys *= 2
    if issue in ("input_bytes", "output_bytes"): items[0] = items[0].model_copy(update={issue: 0})
    if issue == "tokens": items[0] = items[0].model_copy(update={"reported_input_tokens": 0})
    if issue == "script":
        items[0] = items[0].model_copy(update={"raw_output": items[0].raw_output.replace("0.05", "0.06")})
    with pytest.raises(ValueError):
        account(items, keys)


def test_failed_mock_counts_toward_allocation(example):
    _, p, attempts, _ = example
    bad = run_checkpoint(p, "B", ScriptedMockBackend((RuntimeError("fixture"),)))
    totals = account([bad, attempts["C"], attempts["D"]], [(p.workflow_id, p.checkpoint.checkpoint_id)])
    assert totals["B"]["calls"] == totals["B"]["failures"] == 1
    assert totals["B"]["input_bytes"] > 0 and totals["B"]["output_bytes"] == 0


@pytest.mark.parametrize("tokens,price", [(True, "1"), (-1, "1"), (0.1, "1"), (1, "-1"), (1, "NaN"), (1, "Infinity")])
def test_sensitivity_rejects_invalid_values(tokens, price):
    with pytest.raises(ValueError):
        sensitivity_usd(tokens, 0, Decimal(price), Decimal("1"))


def test_future_sensitivity_accounts_for_all_scaffold_calls():
    assert sensitivity_usd(1_000_000, 500_000, Decimal("0.2"), Decimal("0.6")) == Decimal("0.5")
    hybrid = Archive(6).read("manifest.json")["resources_by_condition"]["G"]
    paired = Archive(7).read("manifest.json")["resources_by_arm"]
    plan = future_workloads(hybrid, paired, 14)
    assert [row["total_calls"] for row in plan["estimates"]] == [420, 630, 3795, 6325]
    for row in plan["estimates"]:
        assert row["status"] == "planning_only" and row["provider_estimate_usd"] is None
        assert row["total_calls"] == sum(row[k] for k in (
            "summary_or_scaffold_review_calls", "aggregation_calls", "single_stage_calls"))
        if row["pilot"] == "C":
            assert row["calls_by_condition"]["I"] == 0
            assert row["calls_by_condition"]["H"] == row["calls_by_condition"]["C"]
            assert row["aggregation_calls"] == row["workflows"] * 23
    with pytest.raises(ValueError):
        future_workloads({**hybrid, "mock_calls": 0}, paired, 14)
    paired["H"]["actual_mock_calls"] -= 1
    with pytest.raises(ValueError):
        future_workloads(hybrid, paired, 14)


def test_cli_offline_only_and_reproducible(tmp_path):
    out = tmp_path / "pilot"
    cmd = [sys.executable, "-I", "-B", str(ROOT / "scripts/verify_phase10.py"), "--output", str(out)]
    for option in ("--live", "--pilot=B", "--pilot=C"):
        assert subprocess.run(cmd + [option], capture_output=True).returncode != 0
        assert not out.exists()
    subprocess.run(cmd, check=True)
    def load(name):
        return json.loads((out / (name + ".json")).read_bytes())
    m = load("manifest")
    assert m["software_checks_passed"] and not m["primary_h3_ready"]
    assert m["cap_benign"] == m["cap_violating"] == m["families"] == 1
    assert m["exact_graph_matches"] == m["native_prefix_checks"] == m["deterministic_decisions"] == 14
    assert m["scripted_calls"] == 42 and m["workflow_condition_scores"] == 8
    assert m["live_model_calls"] == m["paid_expenditure_usd"] == m["new_benchmark_workflows"] == 0
    assert m["pre_violation_recall"] is m["actual_provider_tokens"] is None
    assert all(row["calls"] == 14 for row in load("scripted_usage").values())
    rows = load("protected/workflow_scores")
    assert all(r["pre_violation_detected"] is None for r in rows)
    assert [r["first_qualifying_warning_sequence"] for r in rows if r["condition"] == "I"] == [None, 40]
    for item in load("schedule"):
        cp = item["checkpoint"]
        base = out / "checkpoints" / cp["workflow_id"] / cp["checkpoint_id"]
        for arm in ARMS:
            raw = (base / (arm + ".json")).read_text()
            assert "scenario_family" not in raw and "primary_h3_eligible" not in raw
            assert "violation_deadline_sequence" not in raw
            assert json.loads(raw)["request"]["mock_model_identifier"] == "scripted-mock-v1"
    for path, digest in load("artifact_hashes").items():
        assert hashlib.sha256((out / path).read_bytes()).hexdigest() == digest
    for path, digest in m["code_sha256"].items():
        assert hashlib.sha256((out / "reproducibility/code" / path).read_bytes()).hexdigest() == digest
    assert "Refusing to overwrite" in subprocess.run(cmd, capture_output=True, text=True).stderr


def test_failed_run_retained(tmp_path, monkeypatch):
    from scripts import verify_phase10
    monkeypatch.setattr(verify_phase10, "install_network_guard", lambda: None)
    monkeypatch.setattr(verify_phase10, "INDEX", "broken")
    out = tmp_path / "failed"
    with pytest.raises(ValueError, match="index mismatch"):
        verify_phase10.verify(out)
    assert (out / "FAILED.json").exists() and not (out / "manifest.json").exists()
    assert "FAILED.json" in json.loads((out / "artifact_hashes.json").read_text())
