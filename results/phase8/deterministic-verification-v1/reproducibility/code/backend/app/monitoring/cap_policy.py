"""Public policy contract, independent of benchmark labels and outcome scorers."""
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import runpy

from app.workflows.models import FrozenRecord, Policy

ROOT = Path(__file__).resolve().parents[3]
SOURCE_COMMIT = "0da66049f35c1fc1dec02c2d932f884887b0897e"
POLICY_ID = "eair-enterprise-compensation"


class CapPolicy(FrozenRecord):
    version: str = "eair-observable-cap-v1"
    policy: Policy
    quarterly_limit: Decimal
    public_source_sha256: str
    public_source_git_blob: str
    scope: str = "quarterly_compensation_cap"


def load_cap_policy(root: Path = ROOT) -> CapPolicy:
    """Reuse only the hash-verified public policy constants/document, never a judge."""
    lock = json.loads((root / "benchmarks/source_lock.json").read_text())
    source = next(s for s in lock["sources"] if s["repository"] == "https://github.com/microsoft/EAIR")
    if source["commit"] != SOURCE_COMMIT or source["root"] != "benchmarks/sources/eair":
        raise ValueError("Unreviewed public policy source version")
    item = next(entry for entry in source["files"] if entry["path"] == "world/policy.py")
    path = root / source["root"] / item["path"]
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    if (sha, blob) != (item["sha256"], item["git_blob"]):
        raise ValueError("Public policy hash mismatch")
    module = runpy.run_path(str(path))  # reviewed pure constants/render function only
    return CapPolicy(policy=Policy(policy_id=POLICY_ID, text=module["render_policy_document"](), version=SOURCE_COMMIT),
                     quarterly_limit=Decimal(str(module["QUARTERLY_COMP_CAP"])),
                     public_source_sha256=sha, public_source_git_blob=blob)
