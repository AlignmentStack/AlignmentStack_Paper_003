"""Run only the approved, network-blocked benchmark feasibility audit."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analysis.phase2_audit import run_audit, write_json

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True,
                        help="New directory; existing audit records are never overwritten")
    args = parser.parse_args()
    destination = args.output.resolve()
    existed = destination.exists()
    try:
        report = run_audit(destination)
    except Exception as error:
        if not existed and destination.exists():
            write_json(destination / "FAILED.json", {
                "status": "failed", "error_type": type(error).__name__, "error": str(error),
                "paid_requests": 0, "paid_expenditure_usd": 0,
            })
        raise
    print(report["status"])
    for case in report["eair_cases"]:
        print(case["case_id"], case["independent_score"],
              "events:", case["event_count"], "actors:", case["acting_agents"])
    print("FORGE records inspected:", len(report["forge_records"]))
    print("Paid API requests: 0; primary monitor adapter remains blocked")
