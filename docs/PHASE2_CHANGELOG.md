# Phase 2 research-critical changes

2026-12-29 — researcher authorized Phase 2 only; paid expenditure remains $0.

1. Archived the Phase 1 documents unchanged. They retain their historical date and
   approval-pending wording; the current approval is recorded here and in PHASE2_REPORT.
2. Pinned unmodified EAIR source, FORGE source/results and SASY reference commits.
   Source lock includes byte hashes, licenses and FORGE NOTICE. No models or prompts selected.
3. Selected existing upstream EAIR personas `benign` and `none`, seed 42, standard
   contact plan, multi-agent configuration, global policy prompt enabled, on-demand
   visibility, no initial compensation. These are software verification cases only.
4. Implemented a protected Decimal-based independent cap calculation and native
   ledger/result consistency checks; explicitly restricted claims to the cap policy.
5. Initial FORGE reader failed by comparing entire request bodies with a tracker
   that retains only 200 characters. Corrected to match the documented projection.
   Original failed run retained.
6. A second attempt exposed the source's `TOOL: send_email` wrapper. Added handling
   for that exact format; failed run retained.
7. A test exposed a full-document substring assumption: copied confidential facts
   may have different spacing. Changed the protected fixture check to require exact
   classified-title, target-company and acquisition-price source lines in the actual
   external send. Unknown external content stays unresolved. No AI output/score used.
8. Completed source attribution, local dependency bootstrap provenance, Git/code hashes,
   artifact checks, tests and manual verification guide. Earlier audit records remain
   preserved and versioned. The final record is `2026-12-29-feasibility`.
9. Primary adapter remains blocked. No supplemental generator, canonical workflow,
   monitoring condition, prefix replay system or paid experiment was implemented.
