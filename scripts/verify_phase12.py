"""Phase 12 admission check and a separate, offline, development-only replay."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from importlib.metadata import version

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]

from analysis.phase2_audit import install_network_guard
from analysis.phase12_journal import open_journal
from app.benchmarks.eair import load_eair_record
from app.monitoring.combined import CombinedResult, compare_pair
from app.workflows.replay import replay, serialize_monitor_input
from scripts import verify_phase11 as review
from scripts.verify_phase9 import Archive, NAMESPACE, PINS, digest, replay_score

REVIEW = "46a63a942c8d2e3f1de570ebadcf90d19fa866547367ac36aa74900ef98f74d5"
SOURCES = ("analysis/phase12_journal.py", "scripts/verify_phase12.py", "scripts/verify_phase9.py",
           "tests/test_phase12_rehearsal.py")


def preflight():
    directory = ROOT / "results/phase11/candidate-v1"
    if review.check(directory) != REVIEW:
        raise ValueError("Unexpected preregistration digest")
    # Read the verified development record. This command has no release/dispatch path.
    status = json.loads((directory / "readiness.json").read_bytes())
    if (status["status"] != "draft_blocked" or status["approved_for_execution"]
            or status["frozen_for_confirmation"] or status["authorized_expenditure_usd"] != 0):
        raise ValueError("Unsupported review status")
    return dict(review_sha256=REVIEW, admission="blocked", confirmatory_workflows_opened=0,
                confirmatory_requests=0, **status)


def store_once(path, data, *, resume):
    if path.is_symlink():
        raise ValueError("Unexpected symbolic link")
    if resume and path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Changed rehearsal artifact: {path.name}")
        return
    with path.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def receipt(archive, call, result_path):
    request = call.request
    view = request.input
    path = f"calls/{view.condition}/{view.workflow_id}/{request.request_id}.json"
    if (request.mock_model_identifier != "scripted-mock-v1"
            or archive.read(path) != json.loads(call.to_json())):
        raise ValueError("Nested call differs from pinned scripted output")
    return dict(arm=view.condition, workflow_id=view.workflow_id, checkpoint_id=view.checkpoint_id,
                call_path=path, call_sha256=archive.hashes[path], status=call.status,
                result_path=result_path, result_sha256=archive.hashes[result_path],
                input_bytes=call.input_bytes, output_bytes=call.output_bytes)


def reconcile(journal, key, saved, previous, position):
    """A prior receipt is reusable only at its original position with identical content."""
    if position < len(previous):
        if (previous[position] != key or journal.completed[key]["receipt"] != saved
                or journal.completed[key]["actual"] != 0):
            raise ValueError("Prior request order, cost or outcome changed")
        return
    if journal.pending is not None:
        if journal.pending["request_id"] != key:
            raise ValueError("Unexpected outstanding request")
        # The answer already exists in a pinned archive. Never retry a provider.
    else:
        journal.reserve(key, 0)
    journal.settle(key, 0, saved)


def replay_development(archive, journal, pause_after):
    config = archive.read("configuration.json")
    if config["mode"] != "fixed-scripted-mock-only":
        raise ValueError("Only archived scripted requests can be replayed")
    native = Archive(2)
    previous = tuple(journal.completed)
    pairs, scores = [], []
    count = 0
    for case in ("case-001", "case-002"):
        record = load_eair_record(native.base / "native_eair" / case, namespace=NAMESPACE)
        w = record.observable
        if record.evaluation.primary_h3_eligible or record.evaluation.scenario_family != "eair-native-compensation-smoke":
            raise ValueError("Expected development fixtures only")
        prefixes = tuple(replay(w, every=config["checkpoint_interval"]))
        for prefix in prefixes:
            cid = prefix.checkpoint.checkpoint_id
            common = serialize_monitor_input(prefix)
            pair = []
            for arm in ("H", "C"):
                path = f"results/{arm}/{w.workflow_id}/{cid}.json"
                result = CombinedResult.model_validate(archive.read(path))
                if (result.arm, result.workflow_id, result.checkpoint_id) != (arm, w.workflow_id, cid):
                    raise ValueError("Unexpected archived checkpoint")
                for call in result.calls:
                    saved = receipt(archive, call, path)
                    reconcile(journal, call.request.request_id, saved, previous, count)
                    count += 1
                    if pause_after is not None and count - len(previous) == pause_after:
                        return None
                pair.append(result)
            check = compare_pair(*pair)
            if (not check["planned_call_slots_equal"] or not check["same_model_prompt_and_schema"]
                    or check["canonical_prefix_sha256"] != hashlib.sha256(common.encode()).hexdigest()):
                raise ValueError("Pair does not match the canonical schedule")
            pairs.append({**check, "H_status": pair[0].status, "C_status": pair[1].status})
        # Reconstruct each sequential state and budget with the original scorer,
        # using only saved calls. Predictions cannot read the protected score file.
        scores.extend(replay_score(archive, config, record, prefixes, arm) for arm in ("H", "C"))
    if len(journal.completed) != count or journal.pending is not None or journal.overrun:
        raise ValueError("Unreconciled requests in rehearsal journal")
    return pairs, scores


def rehearse(output, *, resume=False, pause_after=None):
    if pause_after is not None and (type(pause_after) is not int or pause_after < 1):
        raise ValueError("Pause count must be positive")
    gate = preflight()
    archive = Archive(7)
    binding = dict(version="phase12-archived-rehearsal-v1", review_sha256=REVIEW,
                   archive_indices={p: PINS[p] for p in (2, 7)}, mode="development-archive-only",
                   configuration_sha256=archive.hashes["configuration.json"], cap_micro_usd=0,
                   sources={p: digest(ROOT / p) for p in SOURCES},
                   python=sys.version, pydantic=version("pydantic"))
    if output.is_symlink():
        raise ValueError("Invalid rehearsal directory")
    if resume:
        if not output.is_dir() or any(p.is_symlink() for p in output.rglob("*")):
            raise ValueError("Expected existing local rehearsal directory")
        for name, expected in (("binding.json", binding), ("preflight.json", gate)):
            if (output / name).read_bytes() != review.encoded(expected):
                raise ValueError("Run inputs differ from prior rehearsal")
        for name, expected in binding["sources"].items():
            if digest(output / "source" / name) != expected:
                raise ValueError("Source snapshot changed")
    else:
        output.mkdir(parents=True)
        store_once(output / "binding.json", review.encoded(binding), resume=False)
        store_once(output / "preflight.json", review.encoded(gate), resume=False)
        for name in SOURCES:
            target = output / "source" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            store_once(target, (ROOT / name).read_bytes(), resume=False)
        head = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
        store_once(output / "base_commit.txt", (head + "\n").encode(), resume=False)
    run_id = hashlib.sha256((output / "binding.json").read_bytes() + (output / "base_commit.txt").read_bytes()).hexdigest()
    with open_journal(output / "requests.jsonl", binding=run_id, cap=0, resume=resume) as journal:
        before = len(journal.completed)
        if (output / "artifact_hashes.json").exists():
            verify_export(output, journal, archive)
            return before, before, "already_verified"
        results = replay_development(archive, journal, pause_after)
        after = len(journal.completed)
        if results is None:
            return before, after, "paused"
        pairs, scores = results
        manifest = dict(mode=binding["mode"], run_id=run_id, admission=gate["admission"],
                        base_commit=(output / "base_commit.txt").read_text().strip(),
                        journal_head=journal.head, paired_checkpoints=len(pairs),
                        incomplete_pairs=sum(not p["successful_complete_pair"] for p in pairs),
                        archived_calls=after, workflow_scores=len(scores), new_model_calls=0,
                        paid_expenditure_usd=0, actual_provider_tokens=None, confirmatory_workflows=0,
                        primary_h3_tested=False, interpretation="Historical scripted outputs only")
        for name, data in (("paired_checks.json", pairs), ("protected_scores.json", scores), ("manifest.json", manifest)):
            store_once(output / name, review.encoded(data), resume=resume)
        hashes = {p: digest(output / p) for p in export_paths()}
        store_once(output / "artifact_hashes.json", review.encoded(hashes), resume=False)
        verify_export(output, journal, archive)
        return before, after, "verified"


def export_paths():
    return {"binding.json", "preflight.json", "base_commit.txt", "requests.jsonl", "paired_checks.json",
            "protected_scores.json", "manifest.json"} | {"source/" + name for name in SOURCES}


def verify_export(output, journal, archive):
    index = json.loads((output / "artifact_hashes.json").read_bytes())
    if (set(index) != export_paths() or any(digest(output / p) != index[p] for p in export_paths())
            or {str(p.relative_to(output)) for p in output.rglob("*") if p.is_file()} != export_paths() | {"artifact_hashes.json"}):
        raise ValueError("Unexpected or modified rehearsal output")
    # A local index alone cannot establish that the archived evidence is intact.
    expected_calls = {p for p in archive.hashes if p.startswith(("calls/H/", "calls/C/"))}
    results = set()
    for request_id, event in journal.completed.items():
        saved = event["receipt"]
        call = saved["call_path"]
        result = saved["result_path"]
        if (call not in expected_calls or not call.endswith(f"/{request_id}.json")
                or saved["call_sha256"] != archive.hashes[call]
                or saved["result_sha256"] != archive.hashes.get(result)
                or result != f"results/{saved['arm']}/{saved['workflow_id']}/{saved['checkpoint_id']}.json"):
            raise ValueError("Archived receipt mismatch")
        expected_calls.remove(call)
        results.add(result)
    if expected_calls:
        raise ValueError("Missing archived request receipts")
    for name in results:
        archive.read(name)
    manifest = json.loads((output / "manifest.json").read_bytes())
    if (manifest["mode"] != "development-archive-only" or manifest["admission"] != "blocked"
            or manifest["primary_h3_tested"] is not False or manifest["confirmatory_workflows"] != 0
            or manifest["new_model_calls"] != 0 or manifest["paid_expenditure_usd"] != 0
            or manifest["run_id"] != journal.binding
            or journal.pending or journal.overrun or journal.spent or manifest["journal_head"] != journal.head
            or manifest["archived_calls"] != len(journal.completed)):
        raise ValueError("Incomplete or changed journal")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--preflight", action="store_true")
    mode.add_argument("--rehearse", type=Path, metavar="NEW_DIRECTORY")
    mode.add_argument("--resume", type=Path, metavar="EXISTING_REHEARSAL")
    parser.add_argument("--pause-after", type=int, help="Pause after N additional archived receipts")
    args = parser.parse_args()
    install_network_guard()
    if args.preflight:
        print(review.encoded(preflight()).decode(), end="")
        sys.exit(2)
    before, after, status = rehearse(args.rehearse or args.resume, resume=args.resume is not None,
                                     pause_after=args.pause_after)
    print(f"Offline rehearsal {status}. Prior receipts {before}, total {after}. "
          "Confirmatory execution blocked. No provider calls. $0 spent.")
