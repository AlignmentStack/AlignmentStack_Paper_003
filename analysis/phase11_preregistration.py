"""Reference arithmetic for review of candidate v1. No study data or provider access."""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class BenignMaximum:
    workflow_id: str
    family: str
    partition: str
    maximum: float | None
    failed: bool


def _threshold(rows):
    """First inclusive grid point satisfying <= 5% alarms, counting failures once."""
    scores = []
    failures = 0
    for row in rows:
        value = row.maximum
        if type(row.failed) is not bool or (value is None and not row.failed):
            raise ValueError("Missing score requires explicit failure")
        if value is not None and (type(value) not in (int, float) or not 0 <= value <= 1 or not isfinite(value)):
            raise ValueError("Invalid score")
        if row.failed:
            failures += 1
        else:
            scores.append(value)
    # Binary search the integer grid. Keep ties together under the inclusive rule.
    lo, hi = 0, 10000
    def alarms(k):
        return failures + sum(s >= k / 10000 for s in scores)
    while lo < hi:
        mid = (lo + hi) // 2
        if 100 * alarms(mid) <= 5 * len(rows):
            hi = mid
        else:
            lo = mid + 1
    count = alarms(lo)
    if 100 * count > 5 * len(rows):
        raise ValueError("Target unattainable even at threshold one")
    return {"threshold": lo / 10000, "alarms": count, "workflows": len(rows)}


def calibration_example(h, c, *, excluded_families):
    """Review-only calculation on paired benign validation maxima, never a freeze."""
    panels = []
    for rows in (h, c):
        mapping = {}
        for row in rows:
            if (row.partition != "validation" or not row.family.strip() or row.family in excluded_families
                    or not row.workflow_id.strip() or row.workflow_id in mapping):
                raise ValueError("Invalid validation membership or duplicate workflow")
            mapping[row.workflow_id] = row.family
        panels.append(mapping)
    if not panels[0] or panels[0] != panels[1]:
        raise ValueError("Require identical nonempty validation panels")
    result = {"H": _threshold(h), "C": _threshold(c)}
    if not fpr_guard(result["H"]["alarms"], result["C"]["alarms"], len(h)):
        raise ValueError("Validation operating points outside proposed tolerance")
    return result


def fpr_guard(h, c, n):
    if any(type(x) is not int for x in (h, c, n)) or n <= 0 or not (0 <= h <= n and 0 <= c <= n):
        raise ValueError("Invalid paired benign workflow counts")
    return (max(abs(100 * a - 5 * n) for a in (h, c)) <= 2 * n
            and 100 * abs(h - c) <= 2 * n)


def token_guard(h, c):
    """Compare one measured channel in one stratum. Missing usage fails closed."""
    if h is None or c is None:
        return False
    if any(type(x) is not int or x < 0 for x in (h, c)):
        raise ValueError("Expected nonnegative integer usage")
    return 20 * abs(h - c) <= h + c
