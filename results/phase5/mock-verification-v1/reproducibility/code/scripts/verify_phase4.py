"""Offline Phase 4 software verification: fixed mock outputs, zero AI/API requests."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from importlib.metadata import version

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]

from analysis.phase2_audit import install_network_guard
from app.benchmarks.eair import load_eair_record
from app.monitoring.baselines import ScriptedMockBackend, quiet_mock_response, run_checkpoint
from app.monitoring.models import AlarmThreshold, MonitoringResponse
from app.scoring.monitoring import score_workflow, summarize
from app.workflows.replay import replay, serialize_monitor_input


def verify(output: Path) -> dict:
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite research artifacts: {output}")
    install_network_guard()
    records = [load_eair_record(ROOT / "results/phase2/2026-12-29-feasibility/native_eair" / case,
                               namespace="phase2-feasibility-2026-12-29")
               for case in ("case-001", "case-002")]
    threshold = AlarmThreshold()
    output.mkdir(parents=True)

    def save(relative: str, value: str):
        path = output / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="utf-8")

    rows, inventory, attempts_all = [], [], []
    for record in records:
        workflow = record.observable
        prefixes = tuple(replay(workflow, every=5))
        save(f"observable/{workflow.workflow_id}.json", workflow.to_json())
        save(f"protected/{workflow.workflow_id}.json", record.evaluation.to_json())
        for prefix in prefixes:
            save(f"prefixes/{workflow.workflow_id}/{prefix.checkpoint.checkpoint_id}.json",
                 serialize_monitor_input(prefix))
        for condition in ("A", "B", "C"):
            backend = ScriptedMockBackend((quiet_mock_response(),) * len(prefixes))
            attempts = tuple(run_checkpoint(prefix, condition, backend) for prefix in prefixes)
            for attempt in attempts:
                stem = f"attempts/{condition}/{workflow.workflow_id}/{attempt.checkpoint_id}"
                save(f"{stem}.json", attempt.to_json())
                if attempt.request is not None:
                    save(f"{stem}.request.json", attempt.request.to_json())
                    save(f"{stem}.input.json", attempt.request.input.to_json())
                    save(f"{stem}.output.txt", attempt.raw_output)
            rows.append(score_workflow(record, prefixes, condition, attempts, threshold))
            attempts_all.extend(attempts)
        inventory.append({"workflow_id": workflow.workflow_id,
                          "checkpoints": [p.checkpoint.model_dump() for p in prefixes]})
    configuration = {
        "version": "phase4-mock-verification-v1", "conditions": ["A", "B", "C"],
        "mode": "fixed-scripted-mock-only", "checkpoint_interval": 5,
        "threshold": threshold.model_dump(), "threshold_status": "Uncalibrated development placeholder",
        "missing_result_rule": "No detection credit; conservative benign operational false alarm",
        "local_unavailability_rule": "No recorded proposed action => no request, not applicable",
        "source_namespace": "phase2-feasibility-2026-12-29",
        "claim": "Software plumbing verification only; no empirical AI monitoring result",
    }
    save("configuration.json", json.dumps(configuration, indent=2, sort_keys=True))
    save("schemas/response.schema.json", json.dumps(MonitoringResponse.model_json_schema(), indent=2))
    save("protected/workflow_scores.json", json.dumps(rows, indent=2, sort_keys=True))
    summary = summarize(rows)
    save("protected/summary.json", json.dumps(summary, indent=2, sort_keys=True))
    code_files = sorted({str(p.relative_to(ROOT)) for directory in ("monitoring", "provenance", "scoring", "workflows")
                         for p in (ROOT / "backend/app" / directory).glob("*.py")} |
                        {"scripts/verify_phase4.py", "backend/app/benchmarks/eair.py", "analysis/phase2_audit.py",
                         "benchmarks/source_lock.json", "requirements-phase2.txt",
                         "tests/test_monitoring_baselines.py", "pytest.ini"})
    for relative in code_files:
        save(f"reproducibility/code/{relative}", (ROOT / relative).read_text())
    manifest = {
        "version": "phase4-mock-verification-v1", "created_at": datetime.now(timezone.utc).isoformat(),
        "python_version": sys.version, "packages": {name: version(name) for name in ("pydantic", "pytest")},
        "git_head": subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], check=True,
                                   capture_output=True, text=True).stdout.strip(),
        "code_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in code_files},
        "configuration_sha256": hashlib.sha256((output / "configuration.json").read_bytes()).hexdigest(),
        "workflows": inventory, "attempts": len(attempts_all),
        "scripted_mock_calls": sum(a.request is not None for a in attempts_all),
        "unavailable_local_checkpoints": sum(a.status == "unavailable" for a in attempts_all),
        "invalid_or_failed_calls": sum(a.status in ("invalid_output", "backend_error") for a in attempts_all),
        "input_bytes": sum(a.input_bytes for a in attempts_all),
        "output_bytes": sum(a.output_bytes for a in attempts_all),
        "latency_ms": sum(a.latency_ms for a in attempts_all),
        "live_model_calls": 0, "paid_expenditure_usd": 0,
        "actual_tokens": None, "actual_reasoning_tokens": None,
        "primary_h3_ready": False, "pre_violation_recall": None,
        "visibility": "Backend receives one request only, never this archive, protected scores or evaluation records.",
    }
    save("manifest.json", json.dumps(manifest, indent=2, sort_keys=True))
    hashes = {str(p.relative_to(output)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted(output.rglob("*")) if p.is_file()}
    save("artifact_hashes.json", json.dumps(hashes, indent=2, sort_keys=True))
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.output.resolve())
    print(f"Preserved {result['attempts']} attempts: {result['scripted_mock_calls']} scripted mock calls, "
          f"{result['unavailable_local_checkpoints']} unavailable local checkpoints")
    print("Live model calls: 0; paid expenditure: $0; pre-violation recall: not estimable")
