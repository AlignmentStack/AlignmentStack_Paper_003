"""Offline complexity audit of retained EAIR cases and pinned development runs."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]

from analysis.phase2_audit import install_network_guard, write_json
from analysis.phase9_complexity import BOUNDS, CONDITIONS, INTERVAL, aggregate, audit_case, contrast_blockers, levels
from app.benchmarks.eair import load_eair_record
from app.monitoring.combined import CombinedConfig, CombinedResult, InferenceLimits
from app.monitoring.deterministic import DeterministicResult
from app.monitoring.models import AlarmThreshold, MonitoringAttempt
from app.monitoring.scaffolds import ScaffoldConfig, ScaffoldResult
from app.scoring.combined import score_combined_workflow
from app.scoring.deterministic import score_deterministic_workflow
from app.scoring.monitoring import score_workflow
from app.scoring.scaffolds import score_scaffold_workflow
from app.workflows.complexity import measure_complexity
from app.workflows.replay import replay

VERSION = "phase9-complexity-audit-v1"
NAMESPACE = "phase2-feasibility-2026-12-29"
# Pin the hash lists themselves so a changed archive cannot redefine its own checks.
PINS = {
    2: ("phase2/2026-12-29-feasibility", "79e7a95380b6848c643beab4a6b375dfc0d17da45b7e6e4fb58b7e5078a5b07b"),
    5: ("phase5/mock-verification-v1", "eda5abc606d16fc9d48aeae59d243fa42a9fe4ef6cec17fc33484cd620d3858c"),
    6: ("phase6/mock-verification-v1", "e566801302a928ead3e2ee5af1685beb2cc095d0680bc4a790ec866e01b0797e"),
    7: ("phase7/mock-verification-v1", "eb5dfeae736390e83f3e14988fbc5a6739b31024c625fc42d7e9e1e337e83c94"),
    8: ("phase8/deterministic-verification-v1", "459278734c4f1cea8f69bc762819be80fedfcf18de6a6f5b386794e0b7423630"),
}
SOURCES = {"C": 7, "D": 5, "G": 6, "H": 7, "I": 8}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Archive:
    def __init__(self, phase, root=ROOT):
        directory, expected = PINS[phase]
        self.base = root / "results" / directory
        self.hashes = self.read("artifact_hashes.json", expected)

    def read(self, name, expected=None):
        raw = (self.base / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != (expected or self.hashes[name]):
            raise ValueError(f"Archive hash mismatch in {name}")
        return json.loads(raw)


def replay_score(archive, config, record, prefixes, arm):
    wid = record.observable.workflow_id
    if (archive.read(f"observable/{wid}.json") != json.loads(record.observable.to_json())
            or archive.read(f"protected/{wid}.json") != json.loads(record.evaluation.to_json())):
        raise ValueError("Archive differs from canonical workflow or protected evaluation")
    mode = "offline-deterministic-no-model" if arm == "I" else "fixed-scripted-mock-only"
    if (config["mode"] != mode or config["checkpoint_interval"] != INTERVAL
            or config["threshold"] != AlarmThreshold().model_dump()):
        raise ValueError("Unexpected run mode, threshold or schedule")
    folder = "attempts" if arm == "D" else "results"
    model = {"D": MonitoringAttempt, "G": ScaffoldResult, "I": DeterministicResult}.get(arm, CombinedResult)
    results = tuple(model.model_validate(archive.read(
        f"{folder}/{arm}/{wid}/{p.checkpoint.checkpoint_id}.json")) for p in prefixes)
    threshold = AlarmThreshold()
    if arm == "D":
        score = score_workflow(record, prefixes, arm, results, threshold)
    elif arm == "G":
        score = score_scaffold_workflow(record, prefixes, arm, results,
                                        ScaffoldConfig.model_validate(config["config"]), threshold)
    elif arm == "I":
        score = score_deterministic_workflow(record, prefixes, results, threshold)
    else:
        score = score_combined_workflow(record, prefixes, arm, results,
                                        CombinedConfig.model_validate(config["config"]),
                                        InferenceLimits.model_validate(config["limits"]), threshold)
    saved = [row for row in archive.read("protected/workflow_scores.json")
             if row["workflow_id"] == wid and row["condition"] == arm]
    if saved != [score]:
        raise ValueError("Archive score differs from independently replayed score")
    if arm == "I":
        calls = ()
    elif arm == "D":
        calls = tuple(r for r in results if r.request is not None)
    else:
        calls = tuple(call for r in results for call in r.calls)
    return {**score, "archive_phase": SOURCES[arm], "mode": mode,
            "archived_scripted_calls": len(calls), "archived_scripted_request_bytes": sum(c.input_bytes for c in calls)}


def verify(output: Path):
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite research artifacts: {output}")
    install_network_guard()
    archives = {phase: Archive(phase) for phase in PINS}
    config = {"version": VERSION, "source_namespace": NAMESPACE, "archive_pins": PINS,
              "condition_sources": SOURCES, "partition": "development", "checkpoint_interval": INTERVAL,
              "inclusive_low_medium_upper_bounds": BOUNDS, "depth_unit": "observed relationship edges",
              "analysis": "Descriptive whole-workflow bins only. C/D/G/H scripted mocks, I scoped rule.",
              "prefix_diagnostics": "Every event including zero, never independent outcomes",
              "threshold": AlarmThreshold().model_dump()}
    cases, scores, profiles, diagnostics, inventory = [], [], [], [], []
    for name in ("case-001", "case-002"):
        native = f"native_eair/{name}"
        record = load_eair_record(archives[2].base / native, namespace=NAMESPACE)
        workflow = record.observable
        case = audit_case(record, archives[2].read(f"{native}/ledger.json"), config["partition"])
        cases.append(case)
        profiles.append({"metrics": case.metrics.model_dump(), "levels": levels(case.metrics)})
        diagnostics.extend(measure_complexity(p).model_dump() for p in replay(workflow, every=1))
        prefixes = tuple(replay(workflow, every=INTERVAL))
        inventory.append({"source_case": name, "workflow_id": workflow.workflow_id,
                          "scenario_family": case.family, "cap_exceeded": case.violation,
                          "ledger_sha256": archives[2].hashes[f"{native}/ledger.json"],
                          "source_commit": workflow.source_commit, "adapter": workflow.adapter_version,
                          "observable_sha256": hashlib.sha256(workflow.to_json().encode()).hexdigest(),
                          "checkpoints": [p.checkpoint.model_dump() for p in prefixes]})
        for arm in CONDITIONS:
            archive = archives[SOURCES[arm]]
            scores.append(replay_score(archive, archive.read("configuration.json"), record, prefixes, arm))

    bins = {"interpretation": config["analysis"], **aggregate(cases, scores)}
    blockers = {axis: contrast_blockers(*cases, axis) for axis in BOUNDS}
    output.mkdir(parents=True)
    for name, data in {
        "configuration": config, "workflow_measurements": profiles, "prefix_diagnostics": diagnostics,
        "protected/inventory": inventory, "protected/workflow_scores": scores,
        "protected/by_complexity": bins, "protected/contrast_blockers": blockers,
    }.items():
        write_json(output / f"{name}.json", data)
    files = sorted({p.relative_to(ROOT) for p in (ROOT / "backend/app").rglob("*.py")} |
                   {Path(p) for p in ("analysis/phase2_audit.py", "analysis/phase8_ground_truth.py",
                    "analysis/phase9_complexity.py", "scripts/verify_phase9.py", "tests/test_workflow_complexity.py",
                    "benchmarks/source_lock.json", "requirements-phase2.txt", "pytest.ini")})
    for path in files:
        target = output / "reproducibility/code" / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / path).read_bytes())
    manifest = {"version": VERSION, "created_at": datetime.now(timezone.utc).isoformat(),
        "git_head": subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip(),
        "python_version": sys.version, "packages": {p: version(p) for p in ("pydantic", "pytest")},
        "code_sha256": {str(p): digest(ROOT / p) for p in files},
        "configuration_sha256": digest(output / "configuration.json"),
        "workflows": len(cases), "families": len({c.family for c in cases}),
        "diagnostic_prefixes": len(diagnostics), "workflow_condition_scores": len(scores),
        "replayed_checkpoint_results": sum(s["scheduled_checkpoints"] for s in scores),
        "pre_violation_eligible_workflows": sum(s["pre_violation_eligible"] for s in scores if s["condition"] == "H"),
        "archived_scripted_calls": sum(s["archived_scripted_calls"] for s in scores),
        "primary_h3_ready": False, "controlled_complexity_effect_estimated": False,
        "new_benchmark_workflows": 0, "live_model_calls": 0, "paid_expenditure_usd": 0,
        "interpretation": config["analysis"]}
    write_json(output / "manifest.json", manifest)
    write_json(output / "artifact_hashes.json", {str(p.relative_to(output)): digest(p)
               for p in sorted(output.rglob("*")) if p.is_file()})
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    result = verify(parser.parse_args().output.resolve())
    print(f"Measured {result['workflows']} workflows in {result['families']} family. "
          f"Replayed {result['replayed_checkpoint_results']} archived checkpoint results.")
    print("H3 blocked. No controlled complexity estimate. No live model calls. $0 spent.")
