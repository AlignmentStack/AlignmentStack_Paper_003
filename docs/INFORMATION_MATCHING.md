# Phase 5 flat/graph information matching

The comparison is condition C (information-matched flat history) versus condition D
(incoming provenance graph). H versus C remains the future primary H3 comparison;
C versus D is a supporting representation comparison. No primary hypothesis was
changed and no empirical representation advantage is claimed.

## Exact equivalence rule

Both views derive from the same validated `WorkflowPrefix`. C remains its complete
canonical JSON, byte-for-byte compatible with the archived Phase 4 requests. D
reorganizes the events and the original dependencies as documented in
`PROVENANCE_GRAPH.md`. It supplies no additional semantic relationship, policy,
label, summary or inferred conclusion.

`verify_information_match()` in `backend/app/provenance/validation.py` requires:

1. Conditions C and D, with each wrapper's workflow/checkpoint/sequence matching
   its own contents.
2. A valid complete flat prefix and a graph that restores to a valid prefix.
3. **Exact equality of canonical prefix JSON after reconstruction**, including all
   objective/policy/state fields, event contents/order, registries and every
   relationship's content/order, provenance and uncertainty.

The version marker, wrapper names, adjacency nesting and `flat_index` are encoding
structure. The latter reproduces the relationship array order already available in
C. No observable fact is omitted, summarized or derived exclusively for D. This
checks information equivalence, not equality of serialization length, emphasis or
the internal computation induced in a model; those can differ with representation.

On a mismatch the checker raises an error; it does not issue a success report with
missing facts. On success it returns a **research-only** report with the canonical
prefix hash, IDs, counts/status counts and serialized context bytes. The monitor
never receives this report, protected labels, timing measurements or future length.

## Validation and manual review

Tests cover every prefix of both native traces, including empty prefixes: **62
flat/graph pairs**. Native-prefix-only projection also checks that graph construction
does not rely on future events/registries. Tests alter objectives, policies, initial
state, event payloads, edge origins and dependency presence to ensure that merely
having a structurally valid graph cannot pass with different facts. Invalid targets,
sources, availability, indices, mixed workflows and nested protected metadata fail.
Unknown and parallel-edge unit cases retain their original uncertainty/multiplicity.

The offline export compares 14 fixed interval-five prefix pairs. Each row in
`results/phase5/mock-verification-v1/comparisons.json` identifies a `.flat.json` and
`.graph.json` pair plus byte hashes and a match report. These files are the exact
context strings inside the corresponding C/D monitor requests. To inspect a pair:

- Compare the graph's `workflow_context` to all flat fields except the two arrays
  `events` and `dependencies`; they must agree.
- Compare each node's complete `event` to the flat event at the same sequence.
- For every incoming edge, find its `relationship` at flat `dependencies[flat_index]`;
  all fields must agree and its target must be the containing node's event ID.
- Confirm that every original dependency occurs once and that no extra edge,
  inferred conclusion, violation annotation, future event or protected label appears.

Repeat the exporter with a new directory:

```bash
.venv/bin/python -I -B scripts/verify_phase5.py --output /tmp/p003-phase5-review
```

## Inference and scientific limits

C/D use identical prompts, output schemas, checkpoints, scripted backend identity,
one mock response per checkpoint and the same scoring rules. There is no traversal
tool or evidence-retrieval asymmetry. Equivalent visible events, relationships and
policies feed the shared output-reference validator and independent scorer.

Tokens are unmeasured, and differing bytes mean equal calls alone do not establish
matched observable inference budgets. These deterministic equivalence tests do not
measure monitor quality, calibration or pre-violation recall. Native benchmark
timing, matched benign multi-agent examples, independent families and controlled
complexity variation remain inadequate. No held-out experiment or new dataset was
created. Future graph changes that add semantic relationships must supply the same
facts to the flat condition and receive a new recorded representation/config version.

## Phase 7 H/C extension

Phase 7 extends the same lossless boundary to every combined and matched-flat call.
`combined_prefix()` decodes its `workflow` field and checks workflow/checkpoint/sequence
identity. H's graph and C's flat source must each reconstruct the **entire original
prefix**, not merely equal subsets. The runtime checks exact equality before each
call; the offline exporter independently repeats that check and hashes each fact
source. `compare_pair()` rejects within-arm or between-arm fact mismatches.

Stage focus, selected evidence and prior generated findings guide review but never
replace the fact source or grant a retrieval advantage. Both arms have all original
relationship records, including derived and unknown status/evidence. New graph facts,
hidden labels, future events, summaries substituted for history or silent context
truncation are prohibited. Model-generated claims may differ between arms; these
are outputs of each arm's own counted computation, not additional environment access.

This extension is stricter about direct access than Phase 6's compressed G-reference,
which is still a separate supporting baseline. Phase 4's C and Phase 5's D remain
unchanged; the new repeated C is explicitly a protocol variant. The main mock export
compares only full H versus its matched-flat C, while ablation plans are retained
separately. Equal information does not establish equal token consumption or model
performance; see `COMPUTE_MATCHING.md`.
