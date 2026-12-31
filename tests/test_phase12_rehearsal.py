"""No provider or confirmatory material. Monetary quantities below are unit examples."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import pytest

from analysis.phase12_journal import open_journal
from scripts import verify_phase12 as phase

ROOT = Path(__file__).resolve().parents[1]
CMD = [sys.executable, "-I", "-B", str(ROOT / "scripts/verify_phase12.py")]


def cli(*args):
    return subprocess.run([*CMD, *map(str, args)], capture_output=True, text=True)


def test_draft_is_never_admitted():
    result = cli("--preflight")
    assert result.returncode == 2
    data = json.loads(result.stdout)
    assert data["admission"] == "blocked" and data["review_sha256"] == phase.REVIEW
    assert not data["frozen_for_confirmation"] and not data["approved_for_execution"]
    assert len(data["unresolved"]) == 16 and data["eligible_pilot_violations"] == 0
    assert data["confirmatory_requests"] == data["confirmatory_workflows_opened"] == 0
    assert data["authorized_expenditure_usd"] == 0


@pytest.mark.parametrize("flag", ["--live", "--approve", "--force", "--budget=10", "--execute", "--confirmatory"])
def test_no_cli_bypass(tmp_path, flag):
    out = tmp_path / "run"
    assert cli("--rehearse", out, flag).returncode != 0
    assert not out.exists()


def test_wrong_digest_stops_before_start(tmp_path, monkeypatch):
    monkeypatch.setattr(phase.review, "check", lambda path: "tampered")
    with pytest.raises(ValueError, match="digest"):
        phase.rehearse(tmp_path / "run")
    assert not (tmp_path / "run").exists()


def journal(path, resume=False, cap=10, binding="test"):
    return open_journal(path, resume=resume, cap=cap, binding=binding)


def test_single_writer_and_no_truncation(tmp_path):
    path = tmp_path / "log"
    with journal(path) as active:
        active.reserve("first", 10)
        with pytest.raises(BlockingIOError), journal(path, resume=True):
            pass
    before = path.read_bytes()
    with pytest.raises(FileExistsError), journal(path):
        pass
    assert path.read_bytes() == before


def test_recover_reservation_then_charge_failed_response_once(tmp_path):
    path = tmp_path / "log"
    with journal(path) as state:
        state.reserve("first", 9)
    with journal(path, True) as state:
        assert state.pending["maximum"] == 9 and state.spent == 0
        with pytest.raises(ValueError, match="outstanding"):
            state.reserve("other", 1)
        with pytest.raises(ValueError, match="matching"):
            state.settle("wrong", 1, {"status": "ok"})
        state.settle("first", 4, {"status": "failed", "error": "unit example"})
    with journal(path, True) as state:
        assert state.completed["first"]["receipt"]["status"] == "failed"
        assert state.spent == 4
        with pytest.raises(ValueError, match="Duplicate"):
            state.reserve("first", 1)
        with pytest.raises(ValueError, match="remaining"):
            state.reserve("next", 7)
        state.reserve("next", 6)
        state.settle("next", 6, {"status": "ok"})
        assert state.spent == 10
        with pytest.raises(ValueError, match="remaining"):
            state.reserve("extra", 1)


def test_cost_overrun_persists_and_stops_later_jobs(tmp_path):
    path = tmp_path / "log"
    with journal(path) as state:
        state.reserve("one", 2)
        with pytest.raises(ValueError, match="exceeded"):
            state.settle("one", 3, {"status": "ok"})
    with journal(path, True) as state:
        assert state.spent == 3 and state.overrun and state.pending is None
        with pytest.raises(ValueError, match="remaining"):
            state.reserve("two", 0)


@pytest.mark.parametrize("amount", [True, None, -1, 0.2, "3"])
def test_bad_currency_values_rejected(tmp_path, amount):
    with journal(tmp_path / "log") as state:
        with pytest.raises(ValueError):
            state.reserve("one", amount)
        state.reserve("one", 2)
        with pytest.raises(ValueError):
            state.settle("one", amount, {"status": "failed"})
        assert state.pending and state.spent == 0


@pytest.mark.parametrize("change", ["binding", "cap", "middle", "torn", "duplicate"])
def test_unsafe_resume_keeps_original_bytes(tmp_path, change):
    path = tmp_path / "log"
    with journal(path) as state:
        state.reserve("first", 5)
        state.settle("first", 3, {"status": "failed"})
    if change == "middle":
        path.write_bytes(path.read_bytes().replace(b'"maximum":5', b'"maximum":6'))
    if change == "torn":
        path.write_bytes(path.read_bytes()[:-1])
    if change == "duplicate":
        path.write_bytes(path.read_bytes() + path.read_bytes().splitlines(keepends=True)[-1])
    before = path.read_bytes()
    with pytest.raises(ValueError), journal(path, True, 12 if change == "cap" else 10,
                                           "other" if change == "binding" else "test"):
        pass
    assert path.read_bytes() == before


def test_only_pinned_outstanding_slot_can_be_reconciled(tmp_path):
    path = tmp_path / "log"
    with journal(path, cap=0) as state:
        state.reserve("one", 0)
    with journal(path, True, cap=0) as state:
        with pytest.raises(ValueError, match="outstanding"):
            phase.reconcile(state, "other", {"status": "ok"}, (), 0)
        phase.reconcile(state, "one", {"status": "failed"}, (), 0)
        with pytest.raises(ValueError, match="outcome changed"):
            phase.reconcile(state, "one", {"status": "ok"}, ("one",), 0)
        assert len(state.completed) == 1


def test_partial_rehearsal_rejects_binding_change(tmp_path):
    out = tmp_path / "run"
    assert cli("--rehearse", out, "--pause-after", 1).returncode == 0
    before = (out / "requests.jsonl").read_bytes()
    (out / "binding.json").write_text("{}")
    assert cli("--resume", out).returncode != 0
    assert (out / "requests.jsonl").read_bytes() == before


def test_interrupted_replay_resumes_without_duplicate_requests(tmp_path):
    out = tmp_path / "run"
    assert cli("--resume", out).returncode != 0
    first = cli("--rehearse", out, "--pause-after", 7)
    assert first.returncode == 0, first.stderr
    assert "paused" in first.stdout and not (out / "manifest.json").exists()
    path = out / "requests.jsonl"
    partial = path.read_bytes()
    assert len(partial.splitlines()) == 15
    assert cli("--rehearse", out).returncode != 0
    finish = cli("--resume", out)
    assert finish.returncode == 0, finish.stderr
    assert "Prior receipts 7, total 154" in finish.stdout
    assert path.read_bytes().startswith(partial)
    events = [json.loads(line)["event"] for line in path.read_bytes().splitlines()]
    paid = [e for e in events if e["kind"] == "settle"]
    assert len(paid) == len({e["request_id"] for e in paid}) == 154
    assert sum(e["actual"] for e in paid) == 0
    assert all(e["receipt"]["call_sha256"] for e in paid)
    assert all(sum(e["receipt"]["arm"] == arm for e in paid) == 77 for arm in ("H", "C"))
    manifest = json.loads((out / "manifest.json").read_bytes())
    assert manifest["paired_checkpoints"] == 14 and manifest["workflow_scores"] == 4
    assert manifest["confirmatory_workflows"] == manifest["new_model_calls"] == 0
    assert not manifest["primary_h3_tested"] and manifest["actual_provider_tokens"] is None
    scores = json.loads((out / "protected_scores.json").read_bytes())
    assert all(s["pre_violation_detected"] is None and s["mode"] == "fixed-scripted-mock-only" for s in scores)
    before = {p: p.read_bytes() for p in out.rglob("*") if p.is_file()}
    result = cli("--resume", out)
    assert result.returncode == 0 and "already_verified" in result.stdout
    assert all(p.read_bytes() == value for p, value in before.items())
    (out / "protected_scores.json").write_text("[]")
    assert cli("--resume", out).returncode != 0
