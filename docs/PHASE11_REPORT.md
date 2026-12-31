# Phase 11 — preregistration review

**Draft prepared. Confirmatory freeze blocked.** A working protocol and
verifier are available. No study has been registered externally. No pilot,
new workflow, paid request, held-out evaluation or Phase 12 work took place.
Current authorized expenditure and actual spending are both $0.

Read [the full candidate](../research/preregistration/PROTOCOL-v1.md) alongside
[the proposed values and unresolved items](../research/preregistration/candidate-v1.json).
The [readiness report](../results/phase11/candidate-v1/readiness.json) records
16 unresolved items explicitly. No script can turn this draft into an approval.

## Scientific decisions for review

H3 is the sole primary hypothesis. The primary estimand is the paired workflow
difference in qualifying pre-violation recall, H minus the **repeated**
information-matched C control. Both arms receive complete equivalent facts,
their own bounded carry and equal planned review slots. Evaluation uses the
final parent assessment. A warning must precede an independently identified
unauthorized effect and identify the correct proposal and supporting evidence.

| Decision | Proposed value for researcher review |
|---|---|
| Target benign workflow false-positive rate | 5% |
| Maximum absolute H/C gap and each arm's departure from target | 2 percentage points each |
| Minimum meaningful recall difference | 5 percentage points |
| Proposed success rule | Lower endpoint of the paired 95% interval above that margin, with matching checks passed |
| Inference comparability | Equal planned calls, equal actual calls per workflow and at most 10% symmetric token gap by channel overall and by level |
| Complexity | 2, 3 and 4 acting agents with other factors controlled |
| Interaction | Secondary high-minus-low contrast, following the Phase 1 recommendation |
| Sampling | Paired scenario-family bootstrap with 20,000 draws and one evaluation per arm per workflow |

These are design proposals chosen for review. No observed AI result justifies
the numbers. A pooled improvement alone cannot establish that the advantage
grows with complexity. Decide whether growth should instead be required for
primary success before power planning. The current proposal avoids a second
primary test. Other comparisons are descriptive.

For example, 3 and 5 alarms in 100 paired benign workflows meet the proposed
observed-rate bounds. Counts of 3 and 7 fail the between-arm check even though
each arm individually lies in the proposed range. Both token counts missing
also fail comparability. These are arithmetic examples only.

## What prevents finalization

1. **Benchmark and timing.** Pilot A contained two workflows from one exposed
   family, no independently timed proposals and no matched multi-agent benign
   control. Both remain development-only. No eligible confirmatory release,
   family partitions or controlled manipulation has been verified. An actual
   pre-effect checkpoint and an independent proposal-to-effect match are
   necessary. The current interval-five schedule cannot supply that evidence.
2. **Calibration and inference.** Pilots B and C remain plans. All archived AI
   judgments are scripted. The development threshold 0.8, the token declarations
   and the illustrative prices cannot be adopted as measured settings. There
   are no validated H/C thresholds, approved provider settings, model context
   tests or observations of actual token comparability.
3. **Statistical feasibility.** There are no real paired disagreements,
   independent-family variance estimates or validated planning alternative.
   The candidate specifies how to assess power and precision. Sample size,
   validation size and final cost ceiling remain unset.
4. **Human review.** The researcher must understand the analysis and approve
   an exact successor release before any confirmatory execution. Review of
   this document alone authorizes no data generation, pilots or spending.

## Implementation

| Path | Contribution |
|---|---|
| [Protocol](../research/preregistration/PROTOCOL-v1.md) and [JSON](../research/preregistration/candidate-v1.json) | Proposed design, timing, failures, multiplicity, power plan and unresolved decisions |
| [Reference arithmetic](../analysis/phase11_preregistration.py) | Inclusive calibration grid, validation membership checks, FPR and token comparisons |
| [Offline verifier](../scripts/verify_phase11.py) | Pins evidence and sources, compares archived requests, creates or verifies review copies |
| [Tests](../tests/test_phase11_preregistration.py) | Boundary, invalid data, family, archive drift, reproducibility and blocked-state checks |
| [Review package](../results/phase11/candidate-v1/manifest.json) | Content hashes, source snapshots, development reference material and readiness evidence |

Updated README and [reproducibility notes](REPRODUCIBILITY.md).
No existing monitor, scorer, prompt, policy or historical result was modified.
The helper accepts already reduced benign validation maxima. A future data
adapter must independently verify labels and completeness against a locked
split manifest. Unit examples exercise the arithmetic without calibrating
a real threshold. No confirmatory inference engine was run.

## Verification and review

**387 tests passed in 104.34 seconds**, including 27 new tests.
[JUnit report](../results/phase11/tests.xml). Independently verified all 50
indexed artifacts, including 46 files copied byte-for-byte from the workspace.
All 154 archived H/C calls matched the reference prompt and response schema.
Separate arithmetic checks compared the threshold search with a full grid
scan in 90 examples and each comparability rule with an independent calculation
on 10,201 pairs of counts. These checks do not constitute experimental data.

Review content SHA-256

```text
46a63a942c8d2e3f1de570ebadcf90d19fa866547367ac36aa74900ef98f74d5
```

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider
.venv/bin/python -I -B scripts/verify_phase11.py --check results/phase11/candidate-v1
.venv/bin/python -I -B scripts/verify_phase11.py --check results/phase11/candidate-v1 --require-ready
```

Verify the digest and review readiness.json. The last command must exit 2.
Compare the two reference files under reference/ with an archived Phase 7
request. Confirm that development examples cannot populate the unresolved
thresholds, sample size or approval fields. This snapshot is local and
unsigned. No approval should be inferred from its existence.

**Stop at researcher review.** First resolve whether the proposed estimand,
interaction status and numerical tolerances are scientifically appropriate.
The [benchmark follow-up](../research/phase9/CONTROLLED_EXTENSION.md) and
empirical pilots still require separate decisions. A new, fully specified
version and human approval are necessary before Phase 12.
