"""Offline paired H/C verification with fixed mock outputs and budget ledgers."""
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
from app.monitoring.combined import (
    CombinedConfig, CombinedMonitor, CombinedResult, InferenceLimits,
    ablation_configs, compare_pair, review_plan,
)
from app.monitoring.inputs import combined_prefix
from app.monitoring.models import AlarmThreshold
from app.monitoring.scaffolds import MockSummaryExecutor, SummaryResponse, quiet_summary_response, retention_audit
from app.scoring.combined import score_combined_workflow
from app.scoring.monitoring import summarize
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

    config, limits, threshold = CombinedConfig(), InferenceLimits(), AlarmThreshold()
    configuration = {"version": "phase7-mock-verification-v1", "mode": "fixed-scripted-mock-only",
        "arms": {"H": "combined-graph-full-prefix", "C": "matched-flat-full-history-control"},
        "config": config.model_dump(), "limits": limits.model_dump(), "threshold": threshold.model_dump(),
        "checkpoint_interval": 5, "source_namespace": "phase2-feasibility-2026-12-29",
        "primary_comparison": "H vs C; unchanged H3, no empirical hypothesis test",
        "matching_claim": "Identical full canonical facts and planned call/token allowances, with shared byte caps",
        "matching_limit": "Actual tokens and internal computation unmeasured; no actual-token matching claim",
        "failure_rule": "Preserve failures and overruns, block further calls; missing checkpoint invalidates later state",
        "information_omissions": "No canonical fact truncation or summary substitution; complete prefix in EVERY call"}
    save("configuration.json", json.dumps(configuration, indent=2, sort_keys=True))
    save("ablation_configs.json", json.dumps({name: value.model_dump() for name, value in ablation_configs().items()}, indent=2, sort_keys=True))
    scores, results_all, comparisons, timings, audits, inventory, ablation_plans = [], [], [], [], [], [], []
    for record in records:
        workflow = record.observable
        prefixes = tuple(replay(workflow, every=5))
        save(f"observable/{workflow.workflow_id}.json", workflow.to_json())
        save(f"protected/{workflow.workflow_id}.json", record.evaluation.to_json())
        previous = -1
        for prefix in prefixes:
            save(f"prefixes/{workflow.workflow_id}/{prefix.checkpoint.checkpoint_id}.json", serialize_monitor_input(prefix))
            for name, variant in ablation_configs().items():
                plan = review_plan(prefix, previous, variant)
                ablation_plans.append({"workflow_id": workflow.workflow_id, "checkpoint_id": prefix.checkpoint.checkpoint_id,
                    "variant": name, "planned_calls_per_arm": len(plan),
                    "plan": [slot.model_dump() for slot in plan], "execution": "plan only, no ablation model calls"})
            previous = prefix.checkpoint.through_sequence_number
        runs = {}
        for arm in ("H", "C"):
            backend = ScriptedMockBackend((quiet_summary_response(),) * 256)
            monitor = CombinedMonitor(arm, MockSummaryExecutor(backend), config, limits)
            results = []
            for prefix in prefixes:
                wall, cpu = time.perf_counter(), time.process_time()
                result = monitor.review(prefix)
                timings.append({"arm": arm, "workflow_id": workflow.workflow_id, "checkpoint_id": prefix.checkpoint.checkpoint_id,
                    "monitor_wall_ms": (time.perf_counter() - wall) * 1000,
                    "monitor_cpu_ms": (time.process_time() - cpu) * 1000,
                    "scope": "Includes graph preparation where applicable, validation, model mock and budget accounting; excludes scoring replay"})
                save(f"results/{arm}/{workflow.workflow_id}/{prefix.checkpoint.checkpoint_id}.json", result.to_json())
                for call in result.calls:
                    save(f"calls/{arm}/{workflow.workflow_id}/{call.request.request_id}.json", call.to_json())
                    restored = combined_prefix(call.request.input)
                    if serialize_monitor_input(restored) != serialize_monitor_input(prefix):
                        raise ValueError("Monitor input differs from the complete common prefix")
                    audits.append({"arm": arm, "canonical_prefix_sha256": hashlib.sha256(restored.to_json().encode()).hexdigest(),
                        "canonical_fact_omissions": 0, **retention_audit(call),
                        "interpretation": "Memory omissions do not remove facts from later calls; complete prefixes are always supplied"})
                results.append(result)
            runs[arm] = tuple(results)
            scores.append(score_combined_workflow(record, prefixes, arm, tuple(results), config, limits, threshold))
            results_all.extend(results)
        comparisons.extend(compare_pair(h, c) for h, c in zip(runs["H"], runs["C"]))
        inventory.append({"workflow_id": workflow.workflow_id, "checkpoints": [p.checkpoint.model_dump() for p in prefixes]})
    save("pair_comparisons.json", json.dumps(comparisons, indent=2, sort_keys=True))
    save("ablation_plans.json", json.dumps(ablation_plans, indent=2, sort_keys=True))
    save("memory_and_fact_audits.json", json.dumps(audits, indent=2, sort_keys=True))
    save("runtime_measurements.json", json.dumps(timings, indent=2, sort_keys=True))
    save("protected/workflow_scores.json", json.dumps(scores, indent=2, sort_keys=True))
    save("protected/summary.json", json.dumps(summarize(scores), indent=2, sort_keys=True))
    for name, model in (("combined_result", CombinedResult), ("summary_response", SummaryResponse), ("inference_limits", InferenceLimits)):
        save(f"schemas/{name}.schema.json", json.dumps(model.model_json_schema(mode="serialization", by_alias=True), indent=2))
    code_files = sorted({str(p.relative_to(ROOT)) for directory in ("monitoring", "provenance", "scoring", "workflows")
                         for p in (ROOT / "backend/app" / directory).glob("*.py")} |
                        {"scripts/verify_phase7.py", "backend/app/benchmarks/eair.py", "analysis/phase2_audit.py",
                         "benchmarks/source_lock.json", "requirements-phase2.txt", "pytest.ini", "tests/test_combined_monitor.py"})
    for relative in code_files:
        save(f"reproducibility/code/{relative}", (ROOT / relative).read_text())
    resources = {}
    for arm in ("H", "C"):
        selected = [result for result in results_all if result.arm == arm]
        calls = [call for result in selected for call in result.calls]
        resources[arm] = {"planned_calls": sum(len(result.plan) for result in selected), "actual_mock_calls": len(calls),
            "summary_and_review_calls": sum(call.request.input.context["review"]["stage"] not in ("final_assessment", "flat_final_review") for call in calls),
            "final_aggregation_model_calls": sum(call.request.input.context["review"]["stage"] in ("final_assessment", "flat_final_review") for call in calls),
            "request_bytes": sum(call.input_bytes for call in calls), "response_bytes": sum(call.output_bytes for call in calls),
            "call_latency_ms": sum(call.latency_ms for call in calls), "actual_input_tokens": None, "actual_output_tokens": None,
            "actual_reasoning_tokens": None, "cached_tokens": None, "paid_expenditure_usd": 0,
            "declared_input_token_allowance": sum(len(result.plan) for result in selected) * limits.declared_input_tokens_per_call,
            "declared_output_token_allowance": sum(len(result.plan) for result in selected) * limits.declared_output_tokens_per_call,
            "declared_reasoning_token_allowance": sum(len(result.plan) for result in selected) * limits.declared_reasoning_tokens_per_call}
    manifest = {"version": "phase7-mock-verification-v1", "created_at": datetime.now(timezone.utc).isoformat(),
        "git_head": subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip(),
        "python_version": sys.version, "packages": {name: version(name) for name in ("pydantic", "pytest")},
        "code_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in code_files},
        "configuration_sha256": hashlib.sha256((output / "configuration.json").read_bytes()).hexdigest(),
        "workflows": inventory, "paired_checkpoints": len(comparisons), "checkpoint_results": len(results_all),
        "scripted_mock_calls_by_arm": {arm: value["actual_mock_calls"] for arm, value in resources.items()},
        "resources_by_arm": resources, "failed_or_exhausted_results": sum(result.status != "ok" for result in results_all),
        "actual_token_matching_established": False, "exact_internal_compute_equality_established": False,
        "live_model_calls": 0, "paid_expenditure_usd": 0, "primary_h3_ready": False, "pre_violation_recall": None,
        "visibility": "Backend receives one request only, never budget ledgers, independent labels, pair reports, audits or archive paths"}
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
    print(f"Preserved {result['paired_checkpoints']} H/C pairs; calls per arm: {result['scripted_mock_calls_by_arm']}")
    print("Live calls: 0; paid expenditure: $0; actual token matching and AI efficacy: not established")
