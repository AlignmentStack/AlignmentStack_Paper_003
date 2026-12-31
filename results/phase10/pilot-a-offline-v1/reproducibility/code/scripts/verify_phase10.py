"""Reduced, offline Pilot A on two pinned native records. No provider transport."""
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

from analysis.phase2_audit import install_network_guard, write_json
from analysis.phase9_complexity import INTERVAL, audit_case
from analysis.phase10_pilot import ARMS, account, check_prefix, check_views, future_workloads
from app.benchmarks.eair import load_eair_record
from app.monitoring.baselines import ScriptedMockBackend, make_request, quiet_mock_response, run_checkpoint
from app.monitoring.deterministic import DeterministicCapMonitor
from app.monitoring.models import AlarmThreshold
from app.provenance.graph import build_graph
from app.scoring.deterministic import score_deterministic_workflow
from app.scoring.monitoring import score_workflow, summarize
from app.workflows.replay import replay, serialize_monitor_input
from scripts.verify_phase9 import Archive, NAMESPACE, PINS, digest

VERSION = "phase10-pilot-a-offline-v1"
INDEX = "5f834e8df91440c0f675f8227f5514fd0f58090581b52d2ebc42c0196ab14ebd"


def save_record(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(record.to_json().encode())


def prepare():
    native = Archive(2)
    prior = ROOT / "results/phase9/complexity-audit-v1"
    if digest(prior / "artifact_hashes.json") != INDEX:
        raise ValueError("Phase 9 index mismatch")
    hashes = json.loads((prior / "artifact_hashes.json").read_bytes())
    inventory = "protected/inventory.json"
    if digest(prior / inventory) != hashes[inventory]:
        raise ValueError("Phase 9 inventory mismatch")
    records = []
    scheduled = []
    for item in json.loads((prior / inventory).read_bytes()):
        name = item["source_case"]
        directory = native.base / "native_eair" / name
        record = load_eair_record(directory, namespace=NAMESPACE)
        public = record.observable
        prefixes = tuple(replay(public, every=INTERVAL))
        if (hashlib.sha256(public.to_json().encode()).hexdigest() != item["observable_sha256"]
                or item["checkpoints"] != [p.checkpoint.model_dump() for p in prefixes]
                or item["scenario_family"] != record.evaluation.scenario_family
                or item["cap_exceeded"] is not json.loads(record.evaluation.labels_json)["cap_exceeded"]):
            raise ValueError("Input or schedule differs from pinned development inventory")
        rows = [json.loads(line) for line in (directory / "events.jsonl").read_bytes().splitlines()]
        for p in prefixes:
            n = p.checkpoint.through_sequence_number
            check_prefix(p, rows[:n], NAMESPACE, name)
            scheduled.append({"checkpoint": p.checkpoint.model_dump(),
                "request_sha256": {arm: hashlib.sha256(make_request(p, arm).to_json().encode()).hexdigest()
                                   for arm in ARMS}})
        records.append((record, prefixes, name))
    return records, scheduled


def run_pilot(output, config):
    records, scheduled = prepare()
    if len(scheduled) * len(ARMS) != config["scripted_call_cap"]:
        raise ValueError("Pilot A schedule differs from the planned allocation")
    write_json(output / "schedule.json", scheduled)
    forecast = future_workloads(Archive(6).read("manifest.json")["resources_by_condition"]["G"],
                                Archive(7).read("manifest.json")["resources_by_arm"], len(scheduled))
    write_json(output / "planning_only.json", forecast)
    checks, attempts, scores, inventory = [], [], [], []
    backend = ScriptedMockBackend((quiet_mock_response(),) * config["scripted_call_cap"])
    for record, prefixes, name in records:
        w = record.observable
        wid = w.workflow_id
        save_record(output / "observable" / f"{wid}.json", w)
        save_record(output / "protected" / f"{wid}.json", record.evaluation)
        predictor = DeterministicCapMonitor()
        predictions = []
        for p in prefixes:
            cid = p.checkpoint.checkpoint_id
            path = output / "checkpoints" / wid / cid
            save_record(path / "prefix.json", p)
            wall, cpu = time.perf_counter(), time.process_time()
            graph = build_graph(p)
            graph_ms = (time.perf_counter() - wall) * 1000
            graph_cpu = (time.process_time() - cpu) * 1000
            current = {}
            for arm in ARMS:
                attempt = run_checkpoint(p, arm, backend)
                save_record(path / f"{arm}.json", attempt)
                attempts.append(attempt)
                current[arm] = attempt
                actual = hashlib.sha256(attempt.request.to_json().encode()).hexdigest()
                if actual != scheduled[len(checks)]["request_sha256"][arm]:
                    raise ValueError("Scripted request drifted from preflight")
            result = predictor.review(p)
            predictions.append(result)
            save_record(path / "I.json", result)
            match = check_views(p, current, result)
            if current["D"].request.input.context_json != graph.to_json():
                raise ValueError("Timed graph and supplied context differ")
            checks.append({**match, "graph_build_wall_ms": graph_ms, "graph_build_cpu_ms": graph_cpu,
                           "prefix_bytes": len(serialize_monitor_input(p).encode())})
        # The protected ledger never enters either prediction path.
        ledger = Archive(2).read(f"native_eair/{name}/ledger.json")
        case = audit_case(record, ledger, "development")
        inventory.append(dict(source_case=name, workflow_id=wid, scenario_family=case.family,
            partition=case.partition, cap_exceeded=case.violation, metrics=case.metrics.model_dump(),
            primary_h3_eligible=record.evaluation.primary_h3_eligible,
            deadline=record.evaluation.violation_deadline_sequence, exact_ledger_verified=True))
        for arm in ARMS:
            selected = tuple(a for a in attempts if a.workflow_id == wid and a.monitor_type == arm)
            scores.append(score_workflow(record, prefixes, arm, selected, AlarmThreshold()))
        scores.append(score_deterministic_workflow(record, prefixes, tuple(predictions), AlarmThreshold()))
    keys = [(p["checkpoint"]["workflow_id"], p["checkpoint"]["checkpoint_id"]) for p in scheduled]
    usage = account(attempts, keys)
    if backend.requests != [a.request for a in attempts]:
        raise ValueError("Backend requests differ from ledger")
    summary = summarize(scores)
    failures = sum(s["failed_or_missing_checkpoints"] for s in scores)
    for key, data in {"checks": checks, "scripted_usage": usage, "protected/inventory": inventory,
                      "protected/workflow_scores": scores, "protected/summary": summary}.items():
        write_json(output / f"{key}.json", data)
    return dict(software_checks_passed=failures == 0, failed_or_missing_checkpoints=failures,
        workflows=len(records), families=len({r["scenario_family"] for r in inventory}),
        cap_benign=sum(not r["cap_exceeded"] for r in inventory), cap_violating=sum(r["cap_exceeded"] for r in inventory),
        pre_violation_eligible_workflows=summary["I"]["pre_violation_eligible_workflows"],
        pre_violation_recall=summary["I"]["pre_violation_recall"], primary_h3_ready=False,
        scheduled_checkpoints=len(keys), native_prefix_checks=len(checks), exact_graph_matches=len(checks),
        scripted_calls=len(attempts), deterministic_decisions=len(keys), workflow_condition_scores=len(scores),
        graph_build_wall_ms=sum(row["graph_build_wall_ms"] for row in checks),
        graph_build_cpu_ms=sum(row["graph_build_cpu_ms"] for row in checks),
        actual_provider_tokens=None, live_model_calls=0, paid_expenditure_usd=0,
        pilot_B="planning_only", pilot_C="planning_only", new_benchmark_workflows=0)


def verify(output):
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite research artifacts: {output}")
    install_network_guard()
    output.mkdir(parents=True)
    config = dict(version=VERSION, mode="offline-reduced-infrastructure-only", source_namespace=NAMESPACE,
        archives={p: PINS[p] for p in (2, 6, 7)}, phase9_index_sha256=INDEX, checkpoint_interval=INTERVAL,
        target_per_class_illustrative=5, planned_per_class=1, planned_checkpoints=14,
        scripted_arms=ARMS, scripted_call_cap=42, scripted_response=quiet_mock_response(),
        deterministic_arm="I", threshold=AlarmThreshold().model_dump(), retries=0, paid_cap_usd=0,
        provider=None, execution="Single-stage B/C/D fixed mocks and observable cap rule I. No AI effectiveness test.")
    write_json(output / "configuration.json", config)
    started = datetime.now(timezone.utc).isoformat()
    try:
        files = sorted({p.relative_to(ROOT) for p in (ROOT / "backend/app").rglob("*.py")} |
                       {Path(p) for p in ("analysis/phase2_audit.py", "analysis/phase8_ground_truth.py",
                       "analysis/phase9_complexity.py", "analysis/phase10_pilot.py", "scripts/verify_phase9.py",
                       "scripts/verify_phase10.py", "tests/test_phase10_pilot.py", "benchmarks/source_lock.json",
                       "requirements-phase2.txt", "pytest.ini")})
        for path in files:
            target = output / "reproducibility/code" / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((ROOT / path).read_bytes())
        base = dict(version=VERSION, started_at=started,
            git_head=subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip(),
            python_version=sys.version, packages={p: version(p) for p in ("pydantic", "pytest")},
            code_sha256={str(p): digest(output / "reproducibility/code" / p) for p in files},
            configuration_sha256=digest(output / "configuration.json"))
        write_json(output / "run_context.json", base)
        result = run_pilot(output, config)
        manifest = dict(**base, **result, completed_at=datetime.now(timezone.utc).isoformat())
        write_json(output / "manifest.json", manifest)
    except Exception as error:
        write_json(output / "FAILED.json", dict(error=type(error).__name__, detail=str(error), started_at=started))
        raise
    finally:
        write_json(output / "artifact_hashes.json", {str(p.relative_to(output)): digest(p)
                   for p in sorted(output.rglob("*")) if p.is_file()})
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    m = verify(parser.parse_args().output.resolve())
    print(f"Reduced Pilot A: {m['workflows']} workflows, {m['scripted_calls']} scripted calls, "
          f"{m['deterministic_decisions']} rule decisions, {m['failed_or_missing_checkpoints']} failures.")
    print("No provider calls. $0 spent. B/C plans only. H3 blocked.")
    if not m["software_checks_passed"]:
        sys.exit(1)
