# Phase 6 reference review and adaptation record

The prerequired Phase 1 follow-up was to inspect actual MRT prompts and hybrid
combination before implementing G. This review reads the preserved local checkout
at `3535620b2bdf0dc1e6140f6fbe198399aac2c74f`, whose configured remote is
`https://github.com/scaleapi/mrt`. Every retained complete file was compared
byte-for-byte against `git show COMMIT:PATH`; SHA-256 and Git blob identities are
in `reference/source_manifest.json`. No upstream Python code or notebook was run.

The paper's [section 3.5 and appendix C](https://arxiv.org/html/2508.19461v1) describe
sequential chunk summaries, recursive hierarchical summaries and a weighted hybrid,
with 0.5 as the default weight. This is prior work, not Paper 003 novelty. The
version-specific page was rechecked during this phase. Current shell DNS and web
access to individual pinned repository files failed, so remote bytes were not
freshly revalidated; source findings below are pinned-local-code findings.

## Source-level findings

| Retained source | Finding relevant to implementation |
|---|---|
| `utils/pipeline_utils.py`, `run_sequential_monitor()` | `sequential_v2` resets the chat and feeds the previous response as a summary; other variants retain chat history. Original requests can include task reminders. |
| Same file, `run_hierarchical_monitor()` | Reviews chronological chunks, then repeatedly groups responses into further model aggregation calls until one result remains. |
| `task_pairs/base_task_definition.py` | Contains the actual monitor and aggregator prompt definitions and routing; the inspected Likert variant uses 1–5 scores, and definitions contain broad tool-permission language. |
| `hybrid_source_cells.json`, original notebook cell 3 | Analysis pairs sequential and hierarchical outcomes by recorded file/task and averages their scores; this is not an additional AI arbitration call. |
| Same extract, original cell 12 | Parameterized combination is `(1 - mu) * sequential + mu * hierarchical`. Our configuration names that parameter `hierarchical_weight` to avoid ambiguity. |

The notebook extraction retains **code cells 3 and 12 only**, with original indices,
original notebook SHA-256/Git blob and extraction hash. It contains no notebook
outputs, evaluation data or reported experimental results. Full notebook code was
read for these cells; no claim of a complete analysis replication is made. Its
original public path is recorded in the manifest. A network-capable researcher can
verify that commit and extraction independently.

## License record

The pinned `LICENSE` text identifies MIT and names the authors/Scale AI. The pinned
README separately says source/data use CC BY-NC 4.0. Both statements are preserved
unchanged; the discrepancy is unresolved. This is not a determination that all MRT
code, prompts and datasets have identical licensing. No MRT dataset is incorporated
as a new benchmark, no prompt is copied into active code, and the local implementation
is independent. Retained reference files are for research inspection with the original
license/attribution attached. Clarify upstream terms before broader redistribution or
direct code/prompt reuse beyond the inspected research record.

## Explicit deviations

- EAIR canonical multi-agent event prefixes replace the original single-agent
  transcript units. Checkpoint schedules are fixed before mock execution; no full
  future trajectory is supplied to an earlier checkpoint.
- E uses bounded summary state rather than unbounded accumulated chat. G's hierarchy
  remains chronological; F separately groups canonical task identities.
- Structured [0,1] scores and policy/evidence checks replace Likert/verdict parsing.
  The script does not interpret either score scale as a calibrated probability.
- The active instructions request brief public summaries, with no private reasoning
  or blanket assertion that every accessible tool is authorized.
- Evidence retention, unresolved-concern carry, explicit capacity failures and
  recorded missing-run handling are infrastructure adaptations, not claimed MRT features.
- The hybrid uses the default equal weighting, never optimized on these fixtures.
  Its arithmetic is deterministic, and its component outputs remain attributable.

These deviations make G-reference an approximate reimplementation of the scaffolding
method, not an exact replication. There is no original model/dataset result comparison,
no novelty claim and no evidence here for the efficacy of the adapted baseline.
The existing verified bibliography entry is `kale2025monitoring` in
`research/phase1/references.bib`; that historical bibliography was not rewritten.
