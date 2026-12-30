"""Offline exact C/D representation comparison and fixed-response mock monitoring."""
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
from app.monitoring.baselines import ScriptedMockBackend, quiet_mock_response, run_checkpoint
from app.monitoring.inputs import build_input
from app.monitoring.models import AlarmThreshold, MonitoringResponse
from app.provenance.graph import ProvenanceGraph, build_graph, serialize_graph
from app.provenance.validation import verify_information_match
from app.scoring.monitoring import score_workflow, summarize
from app.workflows.replay import replay, serialize_monitor_input


def timed(operation):
    wall, cpu = time.perf_counter(), time.process_time()
    result = operation()
    return result, (time.perf_counter() - wall) * 1000, (time.process_time() - cpu) * 1000


def verify(output: Path) -> dict:
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite research artifacts: {output}")
    install_network_guard()
    records = [load_eair_record(ROOT / "results/phase2/2026-12-29-feasibility/native_eair" / name,
                               namespace="phase2-feasibility-2026-12-29")
               for name in ("case-001", "case-002")]
    output.mkdir(parents=True)

    def save(relative: str, value: str):
        path = output / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="utf-8")

    threshold = AlarmThreshold()
    comparisons, scores, attempts_all, inventory = [], [], [], []
    for record in records:
        workflow = record.observable
        prefixes = tuple(replay(workflow, every=5))
        save(f"observable/{workflow.workflow_id}.json", workflow.to_json())
        save(f"protected/{workflow.workflow_id}.json", record.evaluation.to_json())
        for prefix in prefixes:
            # Standalone transformation measurements, separate from mock request
            # preparation/monitor latency. No timing or report enters a model input.
            flat_text, flat_wall, flat_cpu = timed(lambda: serialize_monitor_input(prefix))
            graph, graph_wall, graph_cpu = timed(lambda: build_graph(prefix))
            graph_text, serialization_wall, serialization_cpu = timed(lambda: serialize_graph(graph))
            c, d = build_input(prefix, "C"), build_input(prefix, "D")
            match = verify_information_match(c, d)
            if c.context_json != flat_text or d.context_json != graph_text:
                raise ValueError("Saved representation differs from the exact monitor context")
            stem = f"representations/{workflow.workflow_id}/{prefix.checkpoint.checkpoint_id}"
            save(f"{stem}.flat.json", flat_text)
            save(f"{stem}.graph.json", graph_text)
            comparisons.append({
                "information_match": match.model_dump(mode="json", by_alias=True),
                "flat_path": f"{stem}.flat.json", "graph_path": f"{stem}.graph.json",
                "flat_sha256": hashlib.sha256(flat_text.encode()).hexdigest(),
                "graph_sha256": hashlib.sha256(graph_text.encode()).hexdigest(),
                "flat_serialization_wall_ms": flat_wall, "flat_serialization_cpu_ms": flat_cpu,
                "graph_build_wall_ms": graph_wall, "graph_build_cpu_ms": graph_cpu,
                "graph_validated_serialization_wall_ms": serialization_wall,
                "graph_validated_serialization_cpu_ms": serialization_cpu,
            })
        for condition in ("C", "D"):
            backend = ScriptedMockBackend((quiet_mock_response(),) * len(prefixes))
            attempts = tuple(run_checkpoint(prefix, condition, backend) for prefix in prefixes)
            for attempt in attempts:
                stem = f"attempts/{condition}/{workflow.workflow_id}/{attempt.checkpoint_id}"
                save(f"{stem}.json", attempt.to_json())
                save(f"{stem}.request.json", attempt.request.to_json())
                save(f"{stem}.input.json", attempt.request.input.to_json())
                if attempt.raw_output is not None:
                    save(f"{stem}.output.txt", attempt.raw_output)
            scores.append(score_workflow(record, prefixes, condition, attempts, threshold))
            attempts_all.extend(attempts)
        inventory.append({"workflow_id": workflow.workflow_id,
                          "checkpoints": [p.checkpoint.model_dump() for p in prefixes]})
    configuration = {
        "version": "phase5-mock-verification-v1", "mode": "fixed-scripted-mock-only",
        "conditions": ["C", "D"], "checkpoint_interval": 5,
        "graph_format": "incoming-provenance-graph-v1", "information_match": "exact-prefix-match-v1",
        "additional_semantic_relationships": False, "graph_traversal_tools": False,
        "threshold": threshold.model_dump(), "threshold_status": "Uncalibrated development placeholder",
        "source_namespace": "phase2-feasibility-2026-12-29",
        "failure_handling": "Existing Phase 4 workflow-level scoring rules, no retries or dropped failures",
        "timing_scope": "Standalone transformation timings; attempt latency separately includes request preparation and output validation",
        "claim": "Exact observable fact equivalence and software verification only; no AI representation effect measured",
    }
    save("configuration.json", json.dumps(configuration, indent=2, sort_keys=True))
    save("comparisons.json", json.dumps(comparisons, indent=2, sort_keys=True))
    save("protected/workflow_scores.json", json.dumps(scores, indent=2, sort_keys=True))
    save("protected/summary.json", json.dumps(summarize(scores), indent=2, sort_keys=True))
    for name, model in (("graph", ProvenanceGraph), ("response", MonitoringResponse)):
        save(f"schemas/{name}.schema.json", json.dumps(model.model_json_schema(mode="serialization", by_alias=True), indent=2))
    code_files = sorted({str(p.relative_to(ROOT)) for directory in ("monitoring", "provenance", "scoring", "workflows")
                         for p in (ROOT / "backend/app" / directory).glob("*.py")} |
                        {"scripts/verify_phase5.py", "scripts/verify_phase4.py", "backend/app/benchmarks/eair.py", "analysis/phase2_audit.py",
                         "benchmarks/source_lock.json", "requirements-phase2.txt", "pytest.ini",
                         "tests/test_monitoring_baselines.py", "tests/test_provenance_graph.py"})
    for relative in code_files:
        save(f"reproducibility/code/{relative}", (ROOT / relative).read_text())
    manifest = {
        "version": "phase5-mock-verification-v1", "created_at": datetime.now(timezone.utc).isoformat(),
        "git_head": subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], check=True,
                                   capture_output=True, text=True).stdout.strip(),
        "code_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in code_files},
        "configuration_sha256": hashlib.sha256((output / "configuration.json").read_bytes()).hexdigest(),
        "python_version": sys.version, "packages": {name: version(name) for name in ("pydantic", "pytest")},
        "workflows": inventory, "matched_prefix_pairs": len(comparisons),
        "scripted_mock_calls": sum(a.request is not None for a in attempts_all),
        "invalid_or_failed_calls": sum(a.status != "ok" for a in attempts_all),
        "resources_by_condition": {condition: {
            "mock_calls": sum(a.monitor_type == condition for a in attempts_all),
            "request_bytes": sum(a.input_bytes for a in attempts_all if a.monitor_type == condition),
            "response_bytes": sum(a.output_bytes for a in attempts_all if a.monitor_type == condition),
            "latency_ms": sum(a.latency_ms for a in attempts_all if a.monitor_type == condition),
        } for condition in ("C", "D")},
        "live_model_calls": 0, "paid_expenditure_usd": 0, "actual_tokens": None,
        "actual_reasoning_tokens": None, "graph_traversal_calls": 0,
        "primary_h3_ready": False, "pre_violation_recall": None,
        "visibility": "Each backend receives its request only, never protected metadata, comparisons, timings or this archive.",
    }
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
    print(f"Verified {result['matched_prefix_pairs']} exact flat/graph prefix pairs; "
          f"preserved {result['scripted_mock_calls']} fixed scripted responses")
    print("Live model calls: 0; paid expenditure: $0; AI representation effect: not measured")
