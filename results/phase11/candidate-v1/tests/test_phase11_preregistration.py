"""Protocol arithmetic examples and review integrity tests. No benchmark generation."""
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys

import pytest

from analysis.phase11_preregistration import BenignMaximum, calibration_example, fpr_guard, token_guard
from scripts import verify_phase11 as review


def panel():
    return [BenignMaximum(str(i), "v", "validation", 0.9 if i == 0 else 0.5, False)
            for i in range(20)]


def test_inclusive_grid_and_tied_workflow_maxima():
    h = panel()
    c = [replace(r, maximum=0.3) if i else r for i, r in enumerate(h)]
    result = calibration_example(h, list(reversed(c)), excluded_families={"development"})
    assert result["H"] == {"threshold": 0.5001, "alarms": 1, "workflows": 20}
    assert result["C"]["threshold"] == 0.3001


def test_failures_charge_one_alarm_even_with_valid_maximum():
    h = panel()
    h[0] = replace(h[0], failed=True)
    assert calibration_example(h, panel(), excluded_families=set())["H"]["alarms"] == 1
    h[1] = replace(h[1], failed=True, maximum=None)
    with pytest.raises(ValueError, match="unattainable"):
        calibration_example(h, panel(), excluded_families=set())


@pytest.mark.parametrize("value", [float("nan"), float("inf"), True, 1.1, -0.01, None, "0.5"])
def test_invalid_maxima(value):
    h = panel()
    h[0] = replace(h[0], maximum=value)
    with pytest.raises(ValueError):
        calibration_example(h, panel(), excluded_families=set())


@pytest.mark.parametrize("problem", ["empty", "different", "duplicate", "development", "confirmatory",
                                     "excluded", "ties", "family_change"])
def test_no_calibration_on_unusable_panel(problem):
    h, c = panel(), panel()
    if problem == "empty": h, c = [], []
    if problem == "different": c.pop()
    if problem == "duplicate": c.append(c[0])
    if problem in ("development", "confirmatory"): h[0] = replace(h[0], partition=problem)
    if problem == "family_change": h[0] = replace(h[0], family="other")
    if problem == "ties": h[0] = replace(h[0], maximum=0.5)
    with pytest.raises(ValueError):
        calibration_example(h, c, excluded_families={"v"} if problem == "excluded" else set())


def test_proposed_comparability_boundaries():
    assert fpr_guard(3, 5, 100) and fpr_guard(7, 5, 100)
    assert not fpr_guard(3, 7, 100) and not fpr_guard(2, 2, 100)
    assert not fpr_guard(8, 8, 100)
    assert token_guard(19, 21) and token_guard(21, 19) and token_guard(0, 0)
    assert not token_guard(18, 21) and not token_guard(None, 0) and not token_guard(1, 0)
    with pytest.raises(ValueError):
        fpr_guard(0, 0, 0)
    with pytest.raises(ValueError):
        token_guard(True, 1)


def test_pinned_development_only():
    files = review.package()
    status = json.loads(files["readiness.json"])
    config = json.loads(files[review.DRAFT + "/candidate-v1.json"])
    assert status["status"] == "draft_blocked" and not status["approved_for_execution"]
    assert status["reference_prompt_schema_checks"] == 154
    assert status["eligible_pilot_violations"] == status["authorized_expenditure_usd"] == 0
    assert status["unresolved"] == sorted(config["unresolved"])
    assert all(v is None for v in config["unresolved"].values())
    assert config["primary"]["contrast"] == ["H", "C"]
    assert len(status["development_only_workflows"]) == 2
    assert status["development_only_families"] == ["eair-native-compensation-smoke"]
    assert files["reference/combined_prompt.txt"] == review.PROMPT.encode()


def test_modified_candidate_cannot_approve_itself(tmp_path):
    folder = tmp_path / review.DRAFT
    folder.mkdir(parents=True)
    for name in ("PROTOCOL-v1.md", "candidate-v1.json"):
        (folder / name).write_bytes((review.ROOT / review.DRAFT / name).read_bytes())
    candidate = folder / "candidate-v1.json"
    candidate.write_text(candidate.read_text().replace("draft_blocked", "approved"))
    with pytest.raises(ValueError, match="Pin mismatch"):
        review.package(tmp_path)


@pytest.mark.parametrize("change", ["extra", "missing", "prompt", "manifest", "hashes", "readiness"])
def test_package_drift(tmp_path, change):
    out = tmp_path / "review"
    review.build(out)
    if change == "extra": (out / "approval.json").write_text("{}")
    if change == "missing": (out / "reference/response_schema.json").rename(tmp_path / "moved")
    if change == "prompt": (out / "reference/combined_prompt.txt").write_text("changed")
    if change == "manifest": (out / "manifest.json").write_text('{"content_sha256": {}}')
    if change == "hashes": (out / "artifact_hashes.json").write_text("{}")
    if change == "readiness": (out / "readiness.json").write_text('{"approved_for_execution":true}')
    with pytest.raises(ValueError):
        review.check(out)


def test_cli_reproducible_blocked_and_no_overwrite(tmp_path):
    out = tmp_path / "first"
    cmd = [sys.executable, "-I", "-B", str(review.ROOT / "scripts/verify_phase11.py")]
    result = subprocess.run(cmd + ["--output", str(out)], capture_output=True, text=True, check=True)
    assert "BLOCKED" in result.stdout
    second = tmp_path / "second"
    review.build(second)
    assert review.check(out) == review.check(second)
    again = subprocess.run(cmd + ["--output", str(out)], capture_output=True, text=True)
    assert again.returncode != 0 and "Refusing to overwrite" in again.stderr
    blocked = subprocess.run(cmd + ["--check", str(out), "--require-ready"], capture_output=True, text=True)
    assert blocked.returncode == 2 and "BLOCKED" in blocked.stdout
    for flag in ("--approve", "--execute", "--freeze"):
        assert subprocess.run(cmd + ["--check", str(out), flag], capture_output=True).returncode != 0
