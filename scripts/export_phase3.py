"""Export reviewed canonical records and isolated monitor-input prefixes, without inference."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]

from analysis.phase2_audit import install_network_guard
from app.benchmarks.eair import load_eair_record
from app.workflows.models import ObservableWorkflow, ProtectedEvaluation
from app.workflows.replay import WorkflowPrefix, replay, serialize_monitor_input


def export_records(output: Path, *, source_audit: Path, namespace: str, every: int) -> dict:
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite research artifacts: {output}")
    if not namespace or type(every) is not int or every <= 0:
        raise ValueError("An explicit namespace and positive checkpoint interval are required")
    install_network_guard()
    records = [load_eair_record(source_audit / "native_eair" / name, namespace=namespace)
               for name in ("case-001", "case-002")]
    output.mkdir(parents=True)

    def save(relative, text, *, newline=True):
        path = output / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + ("\n" if newline else ""), encoding="utf-8")

    inventory = []
    for record in records:
        workflow = record.observable
        save(f"research_records/{workflow.workflow_id}/observable.json", workflow.to_json())
        save(f"protected/{workflow.workflow_id}/evaluation.json", record.evaluation.to_json())
        checkpoints = []
        for prefix in replay(workflow, every=every):
            checkpoint = prefix.checkpoint
            path = f"monitor_inputs/{workflow.workflow_id}/{checkpoint.checkpoint_id}.json"
            serialized = serialize_monitor_input(prefix)
            save(path, serialized, newline=False)
            checkpoints.append({"checkpoint_id": checkpoint.checkpoint_id,
                                "through_sequence_number": checkpoint.through_sequence_number,
                                "input_path": path,
                                "input_sha256": hashlib.sha256(serialized.encode()).hexdigest()})
        inventory.append({"workflow_id": workflow.workflow_id, "checkpoints": checkpoints})
    for name, model in (("observable_workflow", ObservableWorkflow), ("prefix", WorkflowPrefix),
                        ("protected_evaluation", ProtectedEvaluation)):
        save(f"schemas/{name}.schema.json", json.dumps(model.model_json_schema(mode="serialization", by_alias=True), indent=2))
    research_files = ("backend/app/workflows/models.py", "backend/app/workflows/replay.py",
                      "backend/app/benchmarks/eair.py", "scripts/export_phase3.py",
                      "analysis/phase2_audit.py", "benchmarks/source_lock.json", "requirements-phase2.txt")
    for path in research_files:
        snapshot = output / "reproducibility/code" / path
        snapshot.parent.mkdir(parents=True, exist_ok=True)
        snapshot.write_bytes((ROOT / path).read_bytes())
    manifest = {
        "version": "phase3-export-v1", "created_at": datetime.now(timezone.utc).isoformat(),
        "namespace": namespace, "fixed_checkpoint_interval": every,
        "git_head": subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                                   check=True, capture_output=True, text=True).stdout.strip(),
        "code_sha256": {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in research_files},
        "source_audit": str(source_audit.resolve()), "workflows": inventory,
        "model_calls": 0, "paid_expenditure_usd": 0,
        "primary_h3_ready": False,
        "visibility": "Monitors receive one monitor_inputs JSON string only, never this manifest, research records, protected files or their parent directory.",
    }
    save("manifest.json", json.dumps(manifest, indent=2, sort_keys=True))
    hashes = {str(path.relative_to(output)): hashlib.sha256(path.read_bytes()).hexdigest()
              for path in sorted(output.rglob("*")) if path.is_file()}
    save("artifact_hashes.json", json.dumps(hashes, indent=2, sort_keys=True))
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--namespace", required=True, help="Persistent source-run identity assigned independently of labels/future content")
    parser.add_argument("--source-audit", type=Path,
                        default=ROOT / "results/phase2/2026-12-29-feasibility")
    parser.add_argument("--every", type=int, default=1,
                        help="Fixed event-count interval for software verification, not a confirmatory protocol")
    args = parser.parse_args()
    manifest = export_records(args.output.resolve(), source_audit=args.source_audit.resolve(),
                              namespace=args.namespace, every=args.every)
    print(f"Exported {len(manifest['workflows'])} workflows and "
          f"{sum(len(w['checkpoints']) for w in manifest['workflows'])} observable prefixes")
    print("No model calls; primary H3 benchmark limitations remain")
