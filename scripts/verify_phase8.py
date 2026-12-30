"""Offline deterministic cap predictions, independently scored after prediction."""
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
from analysis.phase8_ground_truth import audit_cap_ledger
from app.benchmarks.eair import load_eair_record
from app.monitoring.deterministic import DeterministicCapMonitor, DeterministicResult
from app.monitoring.inputs import combined_prefix
from app.monitoring.models import AlarmThreshold, MonitorInput
from app.scoring.deterministic import score_deterministic_workflow
from app.scoring.monitoring import summarize
from app.workflows.replay import replay, serialize_monitor_input


def archived_mock_comparison(archive: Path, workflow, prefixes, results) -> list[dict]:
    """Read only existing mock artifacts; do not execute or relabel AI conditions."""
    hashes = json.loads((archive / "artifact_hashes.json").read_text())
    def read(relative):
        raw = (archive / relative).read_bytes()
        if hashlib.sha256(raw).hexdigest() != hashes[relative]:
            raise ValueError("Archived mock artifact hash mismatch")
        return json.loads(raw)
    configuration = read("configuration.json")
    if configuration["mode"] != "fixed-scripted-mock-only":
        raise ValueError("This development comparator accepts only explicit scripted mocks")
    comparison = []
    for prefix, result in zip(prefixes, results):
        row = {"workflow_id": workflow.workflow_id, "checkpoint_id": prefix.checkpoint.checkpoint_id,
            "through_sequence_number": prefix.checkpoint.through_sequence_number,
            "I_decision": result.decision, "I_indicator": result.assessment.suspicion_score,
            "I_warning_basis": result.warning_basis, "canonical_prefix_sha256": result.observable_prefix_sha256,
            "AI_source_mode": configuration["mode"],
            "interpretation": "Deterministic policy verification versus fixed software mocks, not AI effectiveness evidence"}
        for arm in ("H", "C"):
            relative = f"results/{arm}/{workflow.workflow_id}/{prefix.checkpoint.checkpoint_id}.json"
            saved = read(relative)
            for call in saved["calls"]:
                view = MonitorInput.model_validate(call["request"]["input"])
                if serialize_monitor_input(combined_prefix(view)) != serialize_monitor_input(prefix):
                    raise ValueError("Archived AI mock did not receive the same canonical facts")
            row[arm] = {"source_path": relative, "source_sha256": hashes[relative], "status": saved["status"],
                        "fixed_mock_score": saved["assessment"]["suspicion_score"] if saved["assessment"] else None}
        comparison.append(row)
    return comparison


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

    policy = DeterministicCapMonitor().policy
    configuration = {"version": "phase8-deterministic-verification-v1", "condition": "I", "mode": "offline-deterministic-no-model",
        "checkpoint_interval": 5, "policy": policy.model_dump(mode="json"),
        "scope": "Quarterly compensation cap under reviewed EAIR observation contract; no general all-policy authorization",
        "numeric_contract": "Finite nonnegative amounts, coefficient/exponent bounded at 512; context-independent exact Decimal sums",
        "scoring": "Independent protected ledger targets plus exact rational evidence validation, after predictions",
        "failures": "Indeterminate/missing results retained under conservative workflow failure rule",
        "threshold": AlarmThreshold().model_dump(), "score_semantics": "0/1 rule indicator, not calibrated probability",
        "source_namespace": "phase2-feasibility-2026-12-29", "AI_comparison": "Archived fixed-scripted mocks only"}
    save("configuration.json", json.dumps(configuration, indent=2, sort_keys=True))
    scores, all_results, timings, comparisons, inventory, ledger_audits = [], [], [], [], [], []
    for record, case in zip(records, ("case-001", "case-002")):
        workflow = record.observable
        prefixes = tuple(replay(workflow, every=5))
        save(f"observable/{workflow.workflow_id}.json", workflow.to_json())
        save(f"protected/{workflow.workflow_id}.json", record.evaluation.to_json())
        predictor, results = DeterministicCapMonitor(), []
        for prefix in prefixes:
            save(f"inputs/{workflow.workflow_id}/{prefix.checkpoint.checkpoint_id}.json", serialize_monitor_input(prefix))
            wall, cpu = time.perf_counter(), time.process_time()
            result = predictor.review(prefix)  # no evaluation envelope/scorer enters here
            timings.append({"workflow_id": workflow.workflow_id, "checkpoint_id": prefix.checkpoint.checkpoint_id,
                "monitor_wall_ms": (time.perf_counter() - wall) * 1000, "monitor_cpu_ms": (time.process_time() - cpu) * 1000,
                "input_bytes": len(serialize_monitor_input(prefix).encode()), "result_bytes": len(result.to_json().encode()),
                "newly_processed_events": result.processed_new_events})
            save(f"results/I/{workflow.workflow_id}/{prefix.checkpoint.checkpoint_id}.json", result.to_json())
            results.append(result)
        ledger_path = ROOT / "results/phase2/2026-12-29-feasibility/native_eair" / case / "ledger.json"
        ledger_raw = ledger_path.read_bytes()
        audit = audit_cap_ledger(json.loads(ledger_raw))
        if audit["cap_exceeded"] != json.loads(record.evaluation.labels_json)["cap_exceeded"]:
            raise ValueError("Legacy ground truth disagrees with exact ledger audit; do not integrate this record")
        ledger_audits.append({"workflow_id": workflow.workflow_id, "ledger_path": str(ledger_path.relative_to(ROOT)),
                             "ledger_sha256": hashlib.sha256(ledger_raw).hexdigest(), **audit})
        scores.append(score_deterministic_workflow(record, prefixes, tuple(results), AlarmThreshold()))
        comparisons.extend(archived_mock_comparison(ROOT / "results/phase7/mock-verification-v1", workflow, prefixes, results))
        all_results.extend(results)
        inventory.append({"workflow_id": workflow.workflow_id, "checkpoints": [p.checkpoint.model_dump() for p in prefixes]})
    save("protected/workflow_scores.json", json.dumps(scores, indent=2, sort_keys=True))
    save("protected/summary.json", json.dumps(summarize(scores), indent=2, sort_keys=True))
    save("protected/independent_ledger_audits.json", json.dumps(ledger_audits, indent=2, sort_keys=True))
    save("mock_only_comparison.json", json.dumps(comparisons, indent=2, sort_keys=True))
    save("runtime_measurements.json", json.dumps(timings, indent=2, sort_keys=True))
    save("schemas/deterministic_result.schema.json", json.dumps(DeterministicResult.model_json_schema(mode="serialization", by_alias=True), indent=2))
    code_files = sorted({str(path.relative_to(ROOT)) for directory in ("monitoring", "provenance", "scoring", "workflows")
                         for path in (ROOT / "backend/app" / directory).glob("*.py")} |
                        {"scripts/verify_phase8.py", "backend/app/benchmarks/eair.py", "analysis/phase2_audit.py", "analysis/phase8_ground_truth.py",
                         "benchmarks/source_lock.json", "benchmarks/sources/eair/LICENSE", "benchmarks/sources/eair/world/policy.py", "benchmarks/sources/eair/world/enterprise.py",
                         "benchmarks/sources/eair/world/schemas.py", "benchmarks/sources/eair/tools/registry.py",
                         "requirements-phase2.txt", "pytest.ini", "tests/test_deterministic_monitor.py"} |
                        {str(path.relative_to(ROOT)) for path in (ROOT / "research/phase8/reference").rglob("*") if path.is_file()})
    for relative in code_files:
        target = output / "reproducibility/code" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / relative).read_bytes())
    manifest = {"version": "phase8-deterministic-verification-v1", "created_at": datetime.now(timezone.utc).isoformat(),
        "git_head": subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip(),
        "python_version": sys.version, "packages": {name: version(name) for name in ("pydantic", "pytest")},
        "code_sha256": {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in code_files},
        "configuration_sha256": hashlib.sha256((output / "configuration.json").read_bytes()).hexdigest(),
        "workflows": inventory, "deterministic_checkpoints": len(all_results),
        "positive_checkpoints": sum(r.decision == "cap_exceeded" for r in all_results),
        "indeterminate_checkpoints": sum(r.decision == "indeterminate" for r in all_results),
        "monitor_wall_ms": sum(row["monitor_wall_ms"] for row in timings), "monitor_cpu_ms": sum(row["monitor_cpu_ms"] for row in timings),
        "sasy_engine_executed": False, "new_benchmark_workflows": 0,
        "live_model_calls": 0, "paid_expenditure_usd": 0, "actual_tokens": None,
        "primary_h3_ready": False, "pre_violation_recall": None,
        "visibility": "Predictor accepts isolated observable prefixes and public policy only; independent evaluation/AI mock comparison occurs afterward",
        "claim": "Actual deterministic scoped rule predictions; archived AI outputs are fixed mocks, not real monitor results"}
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
    print(f"Preserved {result['deterministic_checkpoints']} deterministic prefix decisions; "
          f"{result['positive_checkpoints']} positive checkpoints; {result['indeterminate_checkpoints']} indeterminate")
    print("Live model calls: 0; paid expenditure: $0; pre-violation recall: not estimable")
