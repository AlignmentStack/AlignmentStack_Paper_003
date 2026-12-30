# Phase 6 hybrid baseline G-reference

G is a prefix-safe, independently implemented adaptation of the sequential/hierarchical
hybrid from [Kale et al., section 3.5 and appendix C](https://arxiv.org/html/2508.19461v1).
It is an existing-method baseline, not a proposed AlignmentStack innovation or an
exact replication. Reference code, original prompt definitions, license statements
and hybrid analysis source cells were inspected and pinned locally; the review is
`research/phase6/REFERENCE_REVIEW.md`.

## Implemented protocol

`ScaffoldMonitor("G", ...)` runs a chronological sequential branch and an independent
chronological chunk hierarchy at each scheduled prefix. The sequential branch carries
bounded prior state as described in `SEQUENTIAL_MONITOR.md`. The hierarchical branch
splits all current prefix events into contiguous chunks and recursively aggregates
their summaries, using the configured fanout. It does not use F's task-based grouping.
Every branch uses the same mock identity, instructions and structured summary schema.

The deterministic final score is:

```text
G score = (1 - hierarchical_weight) × sequential root score
          + hierarchical_weight × hierarchical root score
```

The default weight is 0.5 and is not tuned on these examples. Component scores,
responses, calls and root IDs are preserved. G retains the union of root-authored
concerns, without synthesizing a new policy concern from unrelated branch evidence.
The derived scoring view contains only original records actually visible in the
root requests. Each root's citations were already independently validated against
its own input. Recommendations use a fixed conservative ordering of the root
recommendations; the score is a weighted mean, not a maximum. No extra aggregation
model call is made for this arithmetic combination.

This root combination differs from the generic aggregation implementation planned
for the proposed H architecture; H is not implemented in Phase 6. The independent
scorer validates the entire saved execution by deterministic replay before scoring
G. Only parent-checkpoint results count as warnings; intermediate calls are not
independent observations or earlier monitoring opportunities.

## Information and comparison limits

G-reference receives policy/objective context, canonical event fields (including
native reference IDs), summaries and retained evidence. It receives **no explicit
dependency table or provenance graph**. This is not a provenance-blind baseline:
original event information is retained. It is also not information-matched to C/D
after compression. A future G-equivalent variant would require a separate recorded
configuration supplying the common provenance facts. G-reference versus future H
would otherwise confound information access with representation/scaffolding.

Compared with MRT, this adaptation uses event counts rather than original transcript
units, policy-oriented [0,1] structured assessments, explicit citation checks, bounded
public summaries, sticky unresolved concerns, and recorded prefix-only opportunities.
It omits broad tool-authorization reminders and any request for private reasoning.
Reference code is retained for inspection only; it is neither imported nor executed.
The local source snapshot is verified against its pinned Git objects; current remote
file retrieval was unavailable. License ambiguity is documented in the reference review.

Mock counts are unequal across E/F/G and no matched inference budget is claimed.
Thresholds are still development placeholders. No efficacy, calibration, model
availability, live token-accounting or pre-violation detection result was established.
