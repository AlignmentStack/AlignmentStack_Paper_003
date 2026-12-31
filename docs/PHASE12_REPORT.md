# Phase 12 — preflight and development rehearsal

**No confirmatory experiment ran.** The only available preregistration is
[the blocked candidate](../research/preregistration/PROTOCOL-v1.md).
The [verified preflight](../results/phase12/development-rehearsal-v1/preflight.json)
returned exit code 2. It lists 16 unresolved items, zero eligible timed pilot
violations and $0 spending authority. No held-out data was opened, no model
request was sent and no benchmark data was generated. H3 remains untested.

## Work completed

| File | Responsibility |
|---|---|
| [verify_phase12.py](../scripts/verify_phase12.py) | Verify the exact Phase 11 review, restrict replay to pinned development material, match H/C checkpoints and check archived scoring |
| [phase12_journal.py](../analysis/phase12_journal.py) | Persist ordered reservations and outcome receipts, reject duplicates and check recovery |
| [test_phase12_rehearsal.py](../tests/test_phase12_rehearsal.py) | Test admission, recovery, failure retention, budget arithmetic, file integrity and exclusive access |
| [Rehearsal manifest](../results/phase12/development-rehearsal-v1/manifest.json) | Record execution scope, original commit, run identity, journal digest and outcomes |

Updated README and [reproduction notes](REPRODUCIBILITY.md). All historical
monitor code, prompts, configurations, thresholds, labels and archives remain
unchanged. The Phase 11 package remains intact. The command accepts no live,
approval, funding or replacement-dataset option.

## What the rehearsal established

The two original EAIR development workflows have one family and no reliable
pre-effect deadline. This was an archive integrity and recovery exercise.
Preflight identified the existing review by its recorded digest. The runner
then reconstructed fixed interval-five prefixes from the preserved native
development records. It verified each archived call against its containing
checkpoint result, decoded the graph and flat views, compared their canonical
facts and checked prompt, schema, model identifier and call plans. It used
the existing saved-call scorer to reconstruct each arm's state and budget
ledger and compare the four workflow scores with the original archive.

| Item | Verified |
|---|---:|
| Development workflows | 2 |
| Paired checkpoints | 14 |
| Incomplete pairs | 0 |
| Archived scripted calls in H / repeated C | 77 / 77 |
| Unique request IDs | 154 |
| Scored workflow-condition records | 4 |
| New provider calls / confirmatory workflows | 0 / 0 |
| Actual expenditure | $0 |

The [paired checks](../results/phase12/development-rehearsal-v1/paired_checks.json)
and [protected workflow scores](../results/phase12/development-rehearsal-v1/protected_scores.json)
are from historical scripted responses. Provider token usage and pre-violation
recall remain null. This cannot support any claim about monitoring effectiveness,
cost equivalence, prevention or the direction of H3.

## Recovery and spending controls

The rehearsal locks one local journal. Each request has at most one pending
reservation and one settlement. The budget arithmetic uses integer millionths
of a US dollar. The run cap, each reservation and actual payment were zero.
Unit tests exercise nonzero accounting, including failed calls with charges,
overruns and refusal of subsequent work. No real prices were assumed.

The runner paused after 37 settled requests. The first 75 lines, one header
plus 37 reservation/settlement pairs, had SHA-256
`6921d4ca71315623ba6d22bf95eb6b2edb4cec2862c20b0c2b744939a1c04336`.
After resuming, the first 75 lines retained that exact digest. The completed
journal has 309 lines and 154 distinct settlements. An independent check
verified the chain, zero amounts and every referenced call and result hash.
A further resume left all 12 export files byte-identical.

Restart reconstructs state by rereading the earlier archived evidence. It checks
prior receipts in order without appending them again. An outstanding request
can be reconciled only because its original scripted output already exists in
the pinned archive. A live request with uncertain disposition must remain
reserved until independently reconciled. This rehearsal covers one local
directory and one outstanding request. It does not provide exactly-once
provider submission, a production spending gateway or cross-run deduplication.
The original archive contained no failed calls. Failure behavior was exercised
in unit tests.

## Validation

The full suite passed **411 tests in 134.30 seconds** with zero failures,
errors or skips, including 24 new cases. See the
[JUnit report](../results/phase12/tests.xml). The tests cover the admission
decision, changed inputs, duplicate reservations, concurrent writers, partial
records, failed calls, spending limits, interruption and completed-run
verification. Documentation links and Git whitespace checks passed.

## Manual verification

From the repository root, run the admission check separately. Expect exit 2
and inspect the unresolved decisions. Successful archive verification cannot
authorize an experiment.

```bash
.venv/bin/python -I -B scripts/verify_phase12.py --preflight
```

For a local recovery test use a fresh destination. No keys or service are needed.

```bash
.venv/bin/python -I -B scripts/verify_phase12.py --rehearse /tmp/p003-phase12-review --pause-after 37
.venv/bin/python -I -B scripts/verify_phase12.py --resume /tmp/p003-phase12-review
.venv/bin/python -I -B scripts/verify_phase12.py --resume /tmp/p003-phase12-review
.venv/bin/python -m pytest -q -p no:cacheprovider
```

Expect paused, verified and already_verified in that order. Compare the first
37 settlements before and after recovery. The final journal must contain one
settlement for each archived request ID. Follow a receipt to the Phase 7 call
and checkpoint files and compare their hashes. Check that the protected scores
remain in scripted mode and have no eligible deadline. See the
[execution binding](../results/phase12/development-rehearsal-v1/binding.json)
for the pinned input indexes and local source hashes.

## Decision before further work

The [controlled benchmark proposal](../research/phase9/CONTROLLED_EXTENSION.md)
is the most immediate research decision. A licensed source with verified
proposal-to-effect timing, matched multi-agent controls and independent families
is still needed. Additional data generation, real pilots and spending each need
separate authorization. Use approved pilot evidence for provider feasibility,
calibration, inference matching, power and budget. Finalize a successor
protocol, record the researcher's approval of the exact release and obtain
execution authorization before any confirmatory run. No Phase 13 analysis
has started.
