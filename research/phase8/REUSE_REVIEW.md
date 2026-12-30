# Phase 8 deterministic monitoring reuse decision

The reference baseline candidates were assessed before implementing condition I.
This is a scoped engineering/reproducibility review, not a new claim about PCAS/FORGE
novelty or comparative published performance. The bibliography/version distinctions
from Phase 1 remain unchanged.

## SASY / PCAS / FORGE

Inspected the existing local SASY checkout at
`7dc9e524c5b1979b91d16b9d573219e358a6c332`, already pinned in
`benchmarks/source_lock.json`. Retained seven source/configuration/reference files
with Apache-2.0 LICENSE/NOTICE in `reference/`; each complete file was compared to
`git show COMMIT:PATH`, with SHA-256 and Git blob values in `source_manifest.json`.
The pinned repository view was attempted through browsing but was inaccessible;
these are verified **local pinned source** findings, not a fresh remote installation.

The README/SDK describe message/dependency recording and pre-tool policy checks.
The inspected compiler uses a separate native engine and a policy toolchain
(Python transformation, Soufflé and C++ compilation). The approval example binds
the full payment tuple to requester/reviewer history. This is useful reusable
infrastructure for broader policies; no claim is made that it cannot express
the compensation policy.

Local availability checks found:

- The `sasy` Python distribution is not installed in the project environment.
- `cargo` and `souffle` are unavailable on PATH. `g++` is present.
- Docker's CLI is present, but a read-only image-list command failed with permission
  denied on `/var/run/docker.sock`. No daemon configuration, image pull, SDK install,
  engine build/start, policy compilation or upstream example execution was attempted.
- Existing FORGE result audits remain single-agent examples and do not solve the
  primary multi-agent benchmark/timing gaps.

A full native engine integration would need missing runtime/toolchain access plus
a separately validated observable-ledger adapter and compiled monetary policy. It
is not required to compute this completely specified, small cap policy correctly.
SASY remains a candidate for a later broader baseline, not an executed Phase 8
condition or an exact replication. No generic native-engine capability conclusion
or new published-performance claim follows from this availability assessment.

## EAIR native policy and runtime

Reused the already hash-verified `world/policy.py` constants and rendered document
unchanged (MIT-licensed source retained). The monitor's public specification uses
the native cap value and exact policy ID/version/text. It never imports the
benchmark adapter, ledger scorer, native judge or protected evaluation files.

Inspected `EnterpriseWorld.quarterly_total()` / `cap_exceeded()` and the credit
tool's success/pre-append rejection paths. Direct reuse of the world accumulator
would couple prediction to world-state construction and floating arithmetic; its
ledger schema also requires `actual_reason`, which is not observable. Filling that
field with invented values would violate the boundary. A public-record wrapper
could adapt the world methods without filling it, but would still retain floating
arithmetic and need receipt/coverage/prefix handling. The choice is an independently
checked exact adapter, not a claim that native methods are impossible to adapt.
Existing public policy code supplies a specification, not an isolated stream monitor.

## Decision

Implement a small exact incremental state machine for the **reviewed compensation
cap**, driven only by isolated canonical prefixes and the public specification.
Track customer/calendar-quarter balances, infrastructure receipt identities,
original evidence, incomplete observations and current explicitly dated proposals.
Other authorization, reason-code, purpose, consent and information-flow policies
are not declared checked. Unsupported effects/state do not become benign by default.

Predictor arithmetic is precision-controlled Decimal addition. Independent evidence
qualification uses exact rational arithmetic and separate receipt reconstruction;
protected outcome labels remain the existing independently checked native ledger
targets. Hand-specified truth tables, low-precision-context tests and identity
corruption tests provide additional implementation-independence checks. Sharing a
public specification is intentional; sharing the predictor as its own labeler is not.

No new research dataset, native-engine replacement claim, model request or paid
experiment was created. Current fully specified cap cases should be tested against
this strong deterministic baseline before paying for broader AI monitoring claims.
Its rule formalization/schema assumptions and coverage must be disclosed in any
future comparison; it does not generalize automatically to arbitrary policies.
