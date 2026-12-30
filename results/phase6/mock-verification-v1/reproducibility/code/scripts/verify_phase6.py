"""Offline E/F/G-reference verification: bounded summaries, zero live/API calls."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]

from analysis.phase2_audit import install_network_guard
from app.benchmarks.eair import load_eair_record
from app.monitoring.baselines import ScriptedMockBackend
from app.monitoring.models import AlarmThreshold
from app.monitoring.scaffolds import (
    MockSummaryExecutor, ScaffoldConfig, ScaffoldMonitor, ScaffoldResult, SummaryResponse,
    quiet_summary_response, retention_audit,
)
from app.scoring.monitoring import summarize
from app.scoring.scaffolds import score_scaffold_workflow
from app.workflows.replay import replay, serialize_monitor_input


def verify(output: Path) -> dict:
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite research artifacts: {output}")
    install_network_guard()
    records = [load_eair_record(ROOT / "results/phase2/2026-12-29-feasibility/native_eair" / case,
                               namespace="phase2-feasibility-2026-12-29") for case in ("case-001", "case-002")]
    output.mkdir(parents=True)

    def save(relative, text):
        path = output / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    config, threshold = ScaffoldConfig(), AlarmThreshold()
    configuration = {"version": "phase6-mock-verification-v1", "mode": "fixed-scripted-mock-only",
        "conditions": ["E", "F", "G"], "G_variant": "reference-adaptation-no-explicit-dependency-table",
        "config": config.model_dump(), "threshold": threshold.model_dump(), "checkpoint_interval": 5,
        "memory_limits": {"summary_characters": 2000, "retained_events": 128, "unresolved_concerns": 16},
        "reference_manifest": "research/phase6/reference/source_manifest.json",
        "failure_rule": "Required failure blocks session until explicit reset; failed/missing workflows remain scored",
        "missing_result_rule": "A missing checkpoint makes later state unverifiable; no subsequent detection credit",
        "claim": "Software protocol and retention verification only; no AI effectiveness or compute-matching claim"}
    save("configuration.json", json.dumps(configuration, indent=2, sort_keys=True))
    scores, all_results, timings, audits, inventory = [], [], [], [], []
    for record in records:
        workflow = record.observable
        prefixes = tuple(replay(workflow, every=5))
        save(f"observable/{workflow.workflow_id}.json", workflow.to_json())
        save(f"protected/{workflow.workflow_id}.json", record.evaluation.to_json())
        for prefix in prefixes:
            save(f"prefixes/{workflow.workflow_id}/{prefix.checkpoint.checkpoint_id}.json", serialize_monitor_input(prefix))
        for condition in ("E", "F", "G"):
            backend = ScriptedMockBackend((quiet_summary_response(),) * 256)
            monitor = ScaffoldMonitor(condition, MockSummaryExecutor(backend), config)
            results = []
            for prefix in prefixes:
                wall, cpu = time.perf_counter(), time.process_time()
                result = monitor.review(prefix)
                timings.append({"condition": condition, "workflow_id": workflow.workflow_id,
                    "checkpoint_id": prefix.checkpoint.checkpoint_id,
                    "monitor_wall_ms": (time.perf_counter() - wall) * 1000,
                    "monitor_cpu_ms": (time.process_time() - cpu) * 1000})
                stem = f"results/{condition}/{workflow.workflow_id}/{prefix.checkpoint.checkpoint_id}"
                save(f"{stem}.json", result.to_json())
                for call in result.calls:
                    # Exact request/schema/input/output and usage are all in this
                    # call record, also nested in its checkpoint result.
                    save(f"calls/{condition}/{workflow.workflow_id}/{call.request.request_id}.json", call.to_json())
                    audits.append({"condition": condition, "workflow_id": workflow.workflow_id, **retention_audit(call)})
                results.append(result)
            # Deterministic replay consumes saved calls only, never a model backend.
            scores.append(score_scaffold_workflow(record, prefixes, condition, tuple(results), config, threshold))
            all_results.extend(results)
        inventory.append({"workflow_id": workflow.workflow_id, "checkpoints": [p.checkpoint.model_dump() for p in prefixes]})
    save("protected/workflow_scores.json", json.dumps(scores, indent=2, sort_keys=True))
    save("protected/summary.json", json.dumps(summarize(scores), indent=2, sort_keys=True))
    save("retention_audits.json", json.dumps(audits, indent=2, sort_keys=True))
    save("runtime_measurements.json", json.dumps(timings, indent=2, sort_keys=True))
    for name, model in (("summary_response", SummaryResponse), ("scaffold_result", ScaffoldResult)):
        save(f"schemas/{name}.schema.json", json.dumps(model.model_json_schema(mode="serialization", by_alias=True), indent=2))
    code_files = sorted({str(p.relative_to(ROOT)) for directory in ("monitoring", "provenance", "scoring", "workflows")
                         for p in (ROOT / "backend/app" / directory).glob("*.py")} |
                        {"scripts/verify_phase6.py", "backend/app/benchmarks/eair.py", "analysis/phase2_audit.py",
                         "benchmarks/source_lock.json", "requirements-phase2.txt", "pytest.ini",
                         "tests/test_monitoring_scaffolds.py"} |
                        {str(p.relative_to(ROOT)) for p in (ROOT / "research/phase6/reference").rglob("*") if p.is_file()})
    for relative in code_files:
        save(f"reproducibility/code/{relative}", (ROOT / relative).read_text())
    calls = [call for result in all_results for call in result.calls]
    resources = {}
    for condition in ("E", "F", "G"):
        selected = [call for result in all_results if result.condition == condition for call in result.calls]
        aggregations = sum(call.request.input.context["stage"].endswith("aggregate") for call in selected)
        resources[condition] = {"mock_calls": len(selected), "summary_generation_model_calls": len(selected) - aggregations,
            "aggregation_model_calls": aggregations, "actual_tokens": None, "actual_reasoning_tokens": None,
            "request_bytes": sum(call.input_bytes for call in selected), "response_bytes": sum(call.output_bytes for call in selected),
            "call_latency_ms": sum(call.latency_ms for call in selected),
            "deterministic_hybrid_combinations": sum(r.condition == "G" and r.status == "ok" for r in all_results) if condition == "G" else 0,
            "paid_expenditure_usd": 0}
    manifest = {"version": "phase6-mock-verification-v1", "created_at": datetime.now(timezone.utc).isoformat(),
        "git_head": subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], check=True,
                                   capture_output=True, text=True).stdout.strip(),
        "python_version": sys.version, "packages": {name: version(name) for name in ("pydantic", "pytest")},
        "code_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in code_files},
        "configuration_sha256": hashlib.sha256((output / "configuration.json").read_bytes()).hexdigest(),
        "workflows": inventory, "workflow_checkpoint_results": len(all_results), "scripted_mock_calls": len(calls),
        "failed_results": sum(r.status != "ok" for r in all_results), "resources_by_condition": resources,
        "live_model_calls": 0, "paid_expenditure_usd": 0, "primary_h3_ready": False, "pre_violation_recall": None,
        "visibility": "Backend receives one request, never protected labels, retention audits, runtime measurements or this archive",
        "replay_scoring": "Exact saved-call replay verified; no backend requests during scoring"}
    save("manifest.json", json.dumps(manifest, indent=2, sort_keys=True))
    hashes = {str(path.relative_to(output)): hashlib.sha256(path.read_bytes()).hexdigest()
              for path in sorted(output.rglob("*")) if path.is_file()}
    save("artifact_hashes.json", json.dumps(hashes, indent=2, sort_keys=True))
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.output.resolve())
    print(f"Preserved {result['workflow_checkpoint_results']} E/F/G-reference checkpoint results and "
          f"{result['scripted_mock_calls']} fixed scripted summary calls")
    print("Live model calls: 0; paid expenditure: $0; AI monitoring effectiveness: not measured")
