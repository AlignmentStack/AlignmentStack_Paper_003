# Phase 2 reproducibility

The research record is `results/phase2/2026-12-29-feasibility/audit.json`.
It contains exact source commits, source file hashes, runtime versions, repository
Git HEAD and hashes of the audit code/configuration actually used. The Git HEAD is
the pre-development base; uncommitted implementation is identified by file hashes.
Nothing here is a frozen confirmatory protocol.

Native records and their SHA-256 values are preserved in the same directory.
The source lock verifies exact Git blob identities as well as SHA-256 values.
Neither an unchanged seed nor an unchanged commit makes native random UUIDs and
wall-clock timestamps reproducible byte-for-byte. Scientific values and event order
can be independently recomputed from retained records.

## Environment actually used

Python 3.14.4, with versions in `requirements-phase2.txt`.
Public-index package installation attempts failed in this environment. To complete
the authorized free audit, the project `.venv` was populated **offline**, using
repacked installed distributions from the existing local `Relearning_python` venv.
No prior environment was changed. Package names, versions, repacked wheel hashes and
origin are recorded in `research/environment_bootstrap.json`. The temporary wheel
directory is `/tmp/p003-phase2/wheels`; these are local bootstrap artifacts, not claimed
to be original PyPI wheels. The pip dependency check reported no broken requirements.

A clean download/install from public package indexes has **not** been demonstrated.
This is a remaining portability limitation, not a successful clean-build claim.
When suitable packages are accessible, create an independent venv and install the
recorded requirements; do not silently substitute a version during an experiment.

## Commands

```bash
.venv/bin/python -m pip check
.venv/bin/python -m pytest -q -p no:cacheprovider
.venv/bin/python -I -B scripts/audit_phase2.py --output /tmp/p003-phase2-reproduction
```

Use a new output path. No model credentials, database, Docker or live service is
required. `-I` ignores Python environment/path overrides; `-B` avoids bytecode writes
to source snapshots. The audit verifies source hashes before import, blocks Python
network access and permits only explicit original mock backends.

FORGE trajectories are loaded from their pinned published files. FORGE's live runner
is not executed, dependencies such as Langroid/SASY are not installed, and no payload
or external email is sent. Do not execute vendored live entry points to reproduce
this audit. The source snapshots intentionally contain only the inspected subsets.

The statements above describe the historical Phase 2 audit. Phase 3 now implements
monitor-visible/protected schemas, stable identifiers and leakage tests; see below.

## Phase 3 replay exports

The reviewed export is `results/phase3/phase3-reviewed-v1/`. Its manifest records the
fixed software-verification schedule, source namespace, code hashes and checkpoint
input hashes. Exact code snapshots are retained under `reproducibility/code/`.
`artifact_hashes.json` hashes the export files; input hashes identify exactly the
serialized monitor-input bytes. No model prompt/API request has been generated.

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider
.venv/bin/python -I -B scripts/export_phase3.py \
  --namespace phase2-feasibility-2026-12-29 \
  --output /tmp/p003-phase3-reproduction
```

Use a new output directory. Export metadata timestamps vary, but replay of the same
source namespace and preserved records produces identical prefix bytes and IDs.
A genuinely new native execution requires a new namespace. Every-event replay is
a software verification schedule, not a frozen experimental protocol.

Labels/grouping/source-artifact hashes remain research-only. Only strings returned
by `serialize_monitor_input()` may enter later monitors. This is not an OS-level
filesystem isolation guarantee. The primary benchmark limitations from Phase 2
remain, including absent pending actions and unmatched multi-agent benign controls.

## Phase 4 mocked monitoring verification

The export is `results/phase4/mock-verification-v1/`. It consumes the preserved
Phase 2 records and Phase 3 replay implementation, without rerunning a benchmark.
Each B/C checkpoint uses the same fixed quiet mock response, independent of labels.
A has no eligible native proposed action and makes no request. The script installs
the existing process-level Python network guard before loading records.

```bash
.venv/bin/python -I -B scripts/verify_phase4.py --output /tmp/p003-phase4-reproduction
.venv/bin/python -m pytest -q -p no:cacheprovider
```

Use a new output path. The export retains complete observable records and prefix
bytes, exact requests/inputs/raw outputs, assessments, errors, UTC start times and
latencies, response schema, immutable configuration, code/dependency snapshots and
SHA-256 manifests. Outcome labels and workflow scores are under `protected/`.
The backend receives only its request, not the directory. This does not sandbox
arbitrary Python backends; no live backend or tool-using monitor is provided.

The pre-development Git HEAD is accompanied by hashes and copies of the actual
working-tree implementation and tests. Runtime Python/package versions are recorded.
Reruns preserve request identities and bytes, while wall-clock times and latency vary.
The fixed threshold is an uncalibrated development placeholder. Tokens are null,
not inferred from bytes; real model calls and expenditure are zero. Null
pre-violation recall is the expected outcome because the native records have no
eligible deadlines. See `FLAT_MONITOR.md` and `EVALUATION_METRICS.md` for the exact
visibility, failure handling and qualifying-evidence rules.

## Phase 5 paired flat/graph verification

The export is `results/phase5/mock-verification-v1/`. It uses the same preserved
native records and interval-five schedule without rerunning a benchmark. The
graph builder accepts only the validated prefix boundary described above; D's
graph and C's flat view then supply alternative serialized organizations of those
same facts. The backend receives only its one request. No archive, protected
metadata, match report, transformation timing or extra flat context is sent to D.

```bash
.venv/bin/python -I -B scripts/verify_phase5.py --output /tmp/p003-phase5-reproduction
.venv/bin/python -m pytest -q -p no:cacheprovider
```

Use a new directory. `comparisons.json` records exact reconstruction matches,
canonical-prefix hashes, representation paths/hashes/sizes and standalone
construction/serialization wall/CPU timings. Exact contexts are saved under
`representations/` and inside the saved C/D requests. Requests, raw fixed outputs,
assessments, timestamps, latency and errors are under `attempts/`; labels and scores
are under `protected/`. Both conditions use the same scripted backend identity,
prompt, schema and one mock request per checkpoint. Tokens are null and paid cost
is zero. The threshold remains the unchanged uncalibrated development placeholder.

The manifest records runtime versions, original source commits through canonical
records, pre-development Git HEAD, working-tree code/configuration hashes and
snapshots. `artifact_hashes.json` covers the immutable export files except itself.
Wall/CPU timings and execution timestamps vary between reruns; exact request,
representation and response bytes remain stable with the same code/configuration.

The existing Phase 4 exporter now also snapshots the provenance modules imported
by its shared input builder, so new Phase 4 reruns retain their full current
dependency set. Its A/B/C request bytes are regression-tested against the historical
Phase 4 archive. Historical Phase 2–4 artifacts, prompts, thresholds and labels
were not modified. This small snapshot-list change is recorded in the Phase 5
code archive; it does not revise a prior experimental result.

See `PROVENANCE_GRAPH.md`, `INFORMATION_MATCHING.md` and `GRAPH_MONITOR.md` for the
implemented graph and comparison rules. No model availability, token accounting,
budget equivalence or clean online environment rebuild was verified in this phase.

## Phase 6 sequential/hierarchical/hybrid verification

The export is `results/phase6/mock-verification-v1/`. It uses the same preserved
native EAIR records and fixed interval-five prefixes. The script blocks Python
network requests and only uses a scripted backend. It makes no paid/live requests,
imports no upstream MRT runtime, reruns no benchmark and creates no new workflow dataset.

```bash
.venv/bin/python -I -B scripts/verify_phase6.py --output /tmp/p003-phase6-reproduction
.venv/bin/python -m pytest -q -p no:cacheprovider
```

Use a new directory. `configuration.json` records E/F/G-reference variants, chunk
size, fanout, hybrid weight, state bounds, unchanged threshold and failure rules.
`results/` contains every checkpoint result, exact call request/schema/context/raw
output, derived assessment, root IDs and bounded memory. Individual `calls/` records
make summary and aggregation costs auditable. `retention_audits.json` separates model
selection from infrastructure concern/evidence carry; runtime measurements remain
research-only. Token fields are null; byte counters are verified against stored text.

The scorer reconstructs requests, state and root combinations using exact saved
calls, with no model backend. Tampered requests/responses/assessments/state/costs and
unexpected records are rejected. Failed/blocked results retain their denominators;
a missing checkpoint breaks later state verification and prevents further detection
credit. This is not a paid-run retry/resume mechanism. No automatic resets occur.

The reference review pins local MRT source and extracts to their original Git
objects. Current remote source retrieval was unavailable. The retained original
license/README disagree; their statements and reimplementation deviations are
documented in `research/phase6/REFERENCE_REVIEW.md`. The reference is an inspected
methodological source, not a new empirical dataset or an exact replication claim.

Manifest hashes identify actual working-tree code, configuration, runtime and
source snapshots alongside the pre-development Git HEAD. Prior Phase 2–5 results
remain unchanged. Shared scoring was factored into the same cap-evidence and
workflow-denominator functions for old calls and new derived scaffold results;
existing tests and historical request-byte checks still pass. No threshold, policy
label or prompt from an earlier condition was revised.

## Phase 7 combined/control verification

The export is `results/phase7/mock-verification-v1/`. It uses the same preserved
workflows and interval-five prefixes; no benchmark rerun or supplemental dataset
was created. Active execution is explicitly a scripted mock behind the Python
network guard. No live/paid requests, database, frontend or external services are used.

```bash
.venv/bin/python -I -B scripts/verify_phase7.py --output /tmp/p003-phase7-reproduction
.venv/bin/python -m pytest -q -p no:cacheprovider
```

Use a new directory. `configuration.json` preserves the H/C protocol variant,
component settings, identical call/byte caps, provisional token allowances and
unchanged uncalibrated threshold. `results/` and `calls/` preserve exact full-prefix
inputs, prompts/schemas, generated findings, raw outputs, memory, rejected requests,
errors and before/after budget ledgers. `pair_comparisons.json` records exact fact
matching, planned/actual calls and the explicit absence of actual-token/internal
compute matching. Resource totals and per-checkpoint CPU/wall times are retained.

`memory_and_fact_audits.json` separates memory-selection omissions from canonical
fact access: the entire prefix remains visible in every call. H and C receive
only their own prior public findings; independent labels, ledgers, audits and pair
reports are not backend inputs. Scoring reconstructs the exact execution and budget
ledger from saved calls without using a model or provider.

Seven ablation configurations and their fixed plans are saved. These are plans,
not ablation efficacy results; only the default H/C pair is executed in the export.
Unit mocks exercise the variants. Component removal changes call allocation and
must not be interpreted as an equal-resource causal effect without appropriate
controls. The historical single-call C remains unchanged; the new C is explicitly
`combined-oversight-v1` / `matched-flat-control`.

Source/configuration hashes and snapshots identify actual working-tree code beside
the pre-development Git HEAD. Prior result directories and benchmark/scoring labels
remain unchanged. Shared citation parsing now decodes a fact representation once
per check rather than separately for policy/event/relationship fields. Historical
request-byte and isolation tests continue to verify compatibility. Tokens remain
null, paid expenditure is zero, and the configured budget does not authorize live
execution or establish actual inference matching. See `COMPUTE_MATCHING.md` for
the provider/tokenizer/spending prerequisites still required.

## Phase 8 deterministic verification

The export is `results/phase8/deterministic-verification-v1/`. Unlike the earlier
scripted AI outputs, its condition I decisions are computed by the actual scoped
stateful policy implementation. No model or engine service is involved.

```bash
.venv/bin/python -I -B scripts/verify_phase8.py --output /tmp/p003-phase8-reproduction
.venv/bin/python -m pytest -q -p no:cacheprovider
```

Use a new directory. Inputs are the same isolated canonical interval-five prefixes.
`results/I/` retains policy/input hashes, receipt journal, exact balances, data
issues, warning basis and deterministic assessments. CPU/wall/byte measurements
are separate from pure prediction outputs. The public policy source is checked
against its locked SHA-256 and Git blob before using its constants/document.

Protected evaluation labels enter only the controller/scorer. Independent ledger
audits use exact rational arithmetic and are saved under `protected/`. They verify
existing targets rather than deriving them from I. The saved comparison with H/C
checks original artifact hashes and complete fact equality before reading their
archived **fixed mock** scores; it sends no new AI requests and changes no old result.

SASY reference files are retained at the existing pinned commit with LICENSE/NOTICE
and per-file hashes; they are never executed. SDK/toolchain/Docker access blockers
are recorded in `research/phase8/REUSE_REVIEW.md`. No new dependency was installed,
no engine/image was started and no permissions were escalated.

The shared qualifying-evidence implementation now uses exact rational sums and
receipt-identity checks, validated by boundary/duplicate/conflict regressions.
Historical outcomes are unchanged for the native fixtures. The historical Phase 2
oracle/source/results remain preserved; its documented tiny-increment precision
limitation is checked by the new independent exact ledger audit before current
verification accepts a target. Future benchmark integration must review labels
rather than silently inheriting that limitation.

Manifest hashes and code snapshots identify the actual working tree beside its
pre-development Git HEAD, including both independent scoring implementations and
the original public policy/license. Execution timestamps/CPU times vary across
reruns; deterministic prediction bytes remain stable for the same prefix/policy.
No new benchmark workflow was generated, no paid API request ran and pre-violation
recall remains null on the original traces.

## Phase 9 archive replay

Run the following from the repository root with a fresh destination.

```bash
.venv/bin/python -I -B scripts/verify_phase9.py --output /tmp/p003-phase9-review
```

The source pins in the script and exported configuration identify the SHA-256
of each input archive's hash list. Keep the original Phase 2, 5, 6, 7 and 8
directories and pinned benchmark sources in place. Newly rerun mocks can have
different IDs and timings. They cannot be substituted for the frozen inputs.
Scores are checked by replaying saved requests and outputs or recomputing I.
No backend call, benchmark episode, threshold fitting or network access is needed.

The manifest records the base Git revision plus source hashes for the actual
working files. Exact source copies, runtime versions and a configuration hash
accompany the export. The previous archives remain external inputs. Compare
measurements, diagnostics, protected inventory, scores, bins and contrast
blockers across runs. Timestamps, Git head and their dependent hashes may vary.
The entire directory is research-only, including profiles computed without
labels. Never expose full-record measurements or archive paths to monitors.

## Phase 10 reduced Pilot A

Run from the repository root with a fresh destination.

```bash
.venv/bin/python -I -B scripts/verify_phase10.py --output /tmp/p003-phase10-review
```

The runner requires the pinned Phase 2 archive, Phase 9 inventory and hash
list, benchmark source lock and snapshots. Planning also reads pinned Phase 6
and 7 usage summaries. The command accepts only an output path. It installs
the existing Python network guard, uses fixed scripted responses and performs
no benchmark-agent execution. There is no provider or Batch submission path.

Review configuration, source hashes in run_context.json and the saved schedule
before examining results. Each checkpoint directory contains the canonical prefix
and exact B/C/D attempts including their requests and raw outputs, plus the
deterministic prediction I. All result directories are research-only. Protected
metadata, audited labels and scores stay outside the prediction inputs.
Compare the request hashes against canonical serialization of the nested request,
using sorted keys, compact separators, UTF-8 and literal non-ASCII characters.

Replays must agree on checkpoint identities, request hashes, non-timing fields
of the checks, byte counts and scores. Creation times, CPU and wall times,
attempt timing and dependent hashes may vary. The manifest records the base
commit and source copies capture uncommitted code. The output hash list covers
all files except itself. Keep a failed directory and its FAILED.json if the
runner raises. Use a fresh path for another verification. No automated retry
or resume of paid work exists. See the [Pilot A report](PHASE10_REPORT.md).

## Phase 11 review package

The [candidate protocol](../research/preregistration/PROTOCOL-v1.md) and
[decision record](../research/preregistration/candidate-v1.json) are pinned
together. The verifier reads pinned Phase 7, 9 and 10 artifacts, verifies the
development prompt and serialized schema against the archived H/C requests
and checks shared code against Pilot A source hashes. Use the matching
working tree and retained archives. The package includes index hashes and
selected evidence. The original request archives remain necessary for replay.

```bash
.venv/bin/python -I -B scripts/verify_phase11.py --check results/phase11/candidate-v1
.venv/bin/python -I -B scripts/verify_phase11.py --output /tmp/p003-phase11-review
.venv/bin/python -I -B scripts/verify_phase11.py --check /tmp/p003-phase11-review --require-ready
```

The first two commands should report a verified digest and a blocked candidate.
Use a fresh output directory. The last command deliberately exits 2 because no
confirmatory release exists. The verifier has no approval or execution option.

The review digest hashes a sorted, indented JSON path-to-SHA-256 mapping,
including the final newline. Timestamps, Git HEAD and environment metadata
are in the separately hashed manifest. A reproducible digest identifies content.
It provides neither an authenticated signature nor an external time stamp.
Review against an independently retained digest and commit. Preserve this
candidate and record amendments as a successor with rationale, source hashes
and a new review. Never change status by editing a saved report.

## Phase 12 admission and offline recovery

Use the [Phase 12 instructions](PHASE12_REPORT.md) from the repository root.
The preflight exits 2 with a verified, blocked draft. It only reads the existing
review and development materials. An integrity error raises an exception.
The separate rehearsal reads the pinned Phase 2 and 7 archives and requires
the full Phase 11 verification inputs. None of these commands dispatch a model.

Each rehearsal binds to the original base commit and the exact local source
hashes listed in binding.json. Keep the original archive files, Python and
Pydantic versions. Rehearsal input identity is deterministic. Independent
rehearsals can have the same binding. Timestamps and journal chain hashes
normally differ. Compare request IDs, evidence hashes, checkpoint pairs and
workflow scores across reproductions. A completed directory can be checked with
the resume command without modifying it. Starting a new directory deliberately
starts another local replay.

The journal uses local POSIX file locking, append writes and fsync. Each row
references the SHA-256 of the previous serialized line including its newline.
The final manifest contains the last line's digest. Receipt paths resolve
relative to results/phase7/mock-verification-v1. The original archived call
contains the exact input, raw output, timing, usage fields and errors. The
checkpoint result contains its plan, state, aggregation and budget deltas.
Preserve both. These files and the protected scores are research-only.

A truncated line, missing journal, mismatched source, unexpected slot or
changed final artifact stops recovery. Preserve the directory for diagnosis.
Do not delete the last row, edit a receipt or assume a pending request failed.
Hashes and advisory locks help detect accidental edits and competing local
writers. They do not authenticate records against a writer who can replace
the files, protect against filesystem rollback or coordinate distributed jobs.
Any real provider would require durable submission IDs, provider-side status
reconciliation, verified billing and independent authorization before use.
