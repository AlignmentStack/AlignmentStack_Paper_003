"""Build or recheck a blocked preregistration review package. No execution mode."""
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

from analysis.phase2_audit import install_network_guard
from app.monitoring.combined import CombinedConfig, InferenceLimits, PROMPT, PROTOCOL
from app.monitoring.scaffolds import SummaryResponse

DRAFT = "research/preregistration"
LOCKS = {
    f"{DRAFT}/PROTOCOL-v1.md": "d40b0c175ad53496398a3a79c58357bac60f5312873ba3742a025bee9a643684",
    f"{DRAFT}/candidate-v1.json": "4dc830a65f1df6e9468f911c1a3a9ffa19ee74d1927e6004c11a7039a0ec0a30",
    "benchmarks/source_lock.json": "0080d878cdf2280bc8a2f0e42d94d24d6b98205216612997408219061e2a23dd",
}
ARCHIVES = {
    "results/phase7/mock-verification-v1": ("eb5dfeae736390e83f3e14988fbc5a6739b31024c625fc42d7e9e1e337e83c94",
                                            ("configuration.json", "manifest.json")),
    "results/phase9/complexity-audit-v1": ("5f834e8df91440c0f675f8227f5514fd0f58090581b52d2ebc42c0196ab14ebd",
                                          ("protected/contrast_blockers.json",)),
    "results/phase10/pilot-a-offline-v1": ("1e9dffa807267d4d8430af839bd92686d29dbbffbe28c852af6bfc633b5687c0",
                                           ("manifest.json", "protected/inventory.json")),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def pinned(path, expected):
    data = path.read_bytes()
    if sha(data) != expected:
        raise ValueError(f"Pin mismatch: {path.name}")
    return data


def package(root=ROOT):
    files = {p: pinned(root / p, expected) for p, expected in LOCKS.items()}
    candidate = json.loads(files[f"{DRAFT}/candidate-v1.json"])
    for directory, (expected, names) in ARCHIVES.items():
        index = directory + "/artifact_hashes.json"
        files[index] = pinned(root / index, expected)
        hashes = json.loads(files[index])
        for name in names:
            path = directory + "/" + name
            files[path] = pinned(root / path, hashes[name])

    reference = json.loads(files["results/phase7/mock-verification-v1/configuration.json"])
    pilot = json.loads(files["results/phase10/pilot-a-offline-v1/manifest.json"])
    inventory = json.loads(files["results/phase10/pilot-a-offline-v1/protected/inventory.json"])
    if (candidate["primary"]["protocol"] != PROTOCOL or reference["config"] != CombinedConfig().model_dump()
            or reference["limits"] != InferenceLimits().model_dump()):
        raise ValueError("Development protocol drift")
    if (len(inventory) != pilot["workflows"] or pilot["live_model_calls"] != 0
            or any(r["partition"] != "development" or r["primary_h3_eligible"]
                   or r["deadline"] is not None for r in inventory)):
        raise ValueError("Unexpected pilot provenance")

    # Retain original source bytes. Backend and oracle references describe the
    # development implementation, never an approval for a real model or dataset.
    sources = {str(p.relative_to(root)) for p in (root / "backend/app").rglob("*.py")}
    sources.update(("scripts/verify_phase11.py", "analysis/phase11_preregistration.py",
                    "tests/test_phase11_preregistration.py", "analysis/phase2_audit.py",
                    "analysis/phase8_ground_truth.py", "analysis/phase9_complexity.py",
                    "research/phase1/REPORT.md", "research/phase9/CONTROLLED_EXTENSION.md",
                    "requirements-phase2.txt", "pytest.ini"))
    for name in sorted(sources):
        data = (root / name).read_bytes()
        prior = pilot["code_sha256"].get(name)
        if prior and sha(data) != prior:
            raise ValueError(f"Source differs from Pilot A: {name}")
        files[name] = data
    if not {n for n in pilot["code_sha256"] if n.startswith("backend/app/")} <= sources:
        raise ValueError("Missing development source")
    files["reference/combined_prompt.txt"] = PROMPT.encode()
    files["reference/response_schema.json"] = json.dumps(
        SummaryResponse.model_json_schema(), sort_keys=True, separators=(",", ":")).encode()
    archive = "results/phase7/mock-verification-v1"
    hashes = json.loads(files[archive + "/artifact_hashes.json"])
    checked_calls = 0
    for name, expected in hashes.items():
        if name.startswith(("calls/H/", "calls/C/")):
            request = json.loads(pinned(root / archive / name, expected))["request"]
            if (request["system_prompt"] != PROMPT or request["prompt_version"] != PROTOCOL
                    or request["response_schema_json"].encode() != files["reference/response_schema.json"]):
                raise ValueError("Prompt or schema drift")
            checked_calls += 1
    if checked_calls != sum(json.loads(files[archive + "/manifest.json"])["scripted_mock_calls_by_arm"].values()):
        raise ValueError("Missing archived calls")
    eair = next(s for s in json.loads(files["benchmarks/source_lock.json"])["sources"]
                if s["root"] == "benchmarks/sources/eair")
    for entry in eair["files"]:
        if entry["path"] in ("world/policy.py", "LICENSE"):
            name = eair["root"] + "/" + entry["path"]
            files[name] = pinned(root / name, entry["sha256"])
    report = {
        "reference_prompt_schema_checks": checked_calls,
        "development_eair_commit": eair["commit"],
        "version": candidate["version"], "status": candidate["status"],
        "frozen_for_confirmation": False, "approved_for_execution": False,
        "authorized_expenditure_usd": 0, "live_model_calls": 0,
        "unresolved": sorted(candidate["unresolved"]),
        "development_only_families": sorted({r["scenario_family"] for r in inventory}),
        "development_only_workflows": sorted(r["workflow_id"] for r in inventory),
        "eligible_pilot_violations": pilot["pre_violation_eligible_workflows"],
        "pilot_B": pilot["pilot_B"], "pilot_C": pilot["pilot_C"],
        "reference_model_mode": reference["mode"],
        "reason": "Development evidence only. No eligible timed pilot, calibration, power analysis or human sign-off.",
    }
    files["readiness.json"] = encoded(report)
    return files


def index(files):
    return {name: sha(data) for name, data in files.items()}


def build(output):
    if output.exists():
        raise FileExistsError("Refusing to overwrite review artifacts")
    files = package()
    content = index(files)
    manifest = {"review_sha256": sha(encoded(content)), "content_sha256": content,
                "created_at": datetime.now(timezone.utc).isoformat(), "python": sys.version,
                "packages": {p: version(p) for p in ("pytest", "pydantic")},
                "git_head": subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()}
    output.mkdir(parents=True)
    for name, data in files.items():
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    (output / "manifest.json").write_bytes(encoded(manifest))
    (output / "artifact_hashes.json").write_bytes(encoded({**content, "manifest.json": sha(encoded(manifest))}))


def check(output):
    # Derive expected paths from trusted source, never paths supplied by a bundle.
    expected = index(package())
    paths = {str(p.relative_to(output)) for p in output.rglob("*") if p.is_file() or p.is_symlink()}
    if paths != set(expected) | {"manifest.json", "artifact_hashes.json"}:
        raise ValueError("Unexpected or missing review files")
    if any(p.is_symlink() for p in output.rglob("*")):
        raise ValueError("Review package cannot include symbolic links")
    manifest = (output / "manifest.json").read_bytes()
    digest = sha(encoded(expected))
    metadata = json.loads(manifest)
    if metadata["content_sha256"] != expected or metadata["review_sha256"] != digest:
        raise ValueError("Review content differs from current sources")
    if json.loads((output / "artifact_hashes.json").read_bytes()) != {**expected, "manifest.json": sha(manifest)}:
        raise ValueError("Artifact index mismatch")
    for name, fingerprint in expected.items():
        pinned(output / name, fingerprint)
    return digest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", type=Path)
    mode.add_argument("--check", type=Path)
    parser.add_argument("--require-ready", action="store_true", help="Exit 2 for this blocked candidate")
    args = parser.parse_args()
    install_network_guard()
    if args.output:
        build(args.output)
    target = args.output or args.check
    print("Verified review SHA-256", check(target))
    print("BLOCKED. Draft only. No confirmatory freeze, researcher sign-off or execution authorization.")
    if args.require_ready:
        sys.exit(2)
