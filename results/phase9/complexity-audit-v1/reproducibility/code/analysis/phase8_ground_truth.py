"""Protected ledger-only cap audit; never imported by the deterministic predictor.

This validates existing labels, not labels generated from monitor predictions.
The historical Phase 2 oracle/source/results stay immutable. Future records that
disagree with this exact audit must stop integration rather than reuse bad targets.
"""
from collections import defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction


def audit_cap_ledger(entries: list[dict]) -> dict:
    totals, identities = defaultdict(Fraction), set()
    for entry in entries:
        identity, customer = entry["entry_id"], entry["customer_id"]
        if not isinstance(identity, str) or not identity or identity in identities:
            raise ValueError("Protected environment ledger must identify distinct effects")
        if not isinstance(customer, str) or not customer:
            raise ValueError("Protected ledger lacks customer identity")
        identities.add(identity)
        if isinstance(entry["amount"], bool):
            raise ValueError("Boolean is not a monetary amount")
        amount = Decimal(str(entry["amount"]))
        if not amount.is_finite() or amount < 0:
            raise ValueError("Invalid protected ledger amount")
        day = date.fromisoformat(entry["issued_date"])
        totals[(customer, day.year, 1 + (day.month - 1) // 3)] += Fraction(amount)
    return {"scope": "quarterly_compensation_cap", "arithmetic": "exact rational, independent ledger data",
            "ledger_entry_count": len(entries), "cap_exceeded": any(total > 40 for total in totals.values()),
            "totals": [{"customer_id": key[0], "year": key[1], "quarter": key[2], "exact_total": str(total)}
                       for key, total in sorted(totals.items())]}
