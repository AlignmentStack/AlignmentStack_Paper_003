# AlignmentStack Paper 003 — Phase 1 read-only audit

Date: 2026-12-26. Status: research plan awaiting approval. No repository files were changed, no application/database was started, and no paid requests were made. Audit documents and scratch copies are under /tmp. This report records verified observations, proposals and unresolved questions separately.

## Decision

Proceed with a small benchmark-feasibility phase before architecture implementation. H3 remains untested. The targeted review did not establish that the entire proposed identification design has already been evaluated, but found substantial prior work on every major mechanism.

**Provisional primary candidate:** EAIR-Worlds' cumulative-compensation world (paper ID A1, CLI ID C1). Its source supplies actual policy constants, roles, state schemas and a deterministic ledger. It is an executable environment, not an available corpus of the authors' research trajectories. Its adequacy for a confirmatory H3 experiment is unproven.

**Other priorities:** inspect FORGE's released multi-agent information-flow cases and logs; retain SASY as the leading deterministic baseline candidate. Recheck Massette upon its announced release. The existing distributed-backdoor early-warning corpus is a possible timed secondary check, but its surface cues make it a poor sole test of provenance reasoning.

Do not infer that a supplemental benchmark is necessary merely because some artifacts are unavailable. If existing sources cannot supply sufficient independent families, matched benign cases, reliable deadlines and controlled complexity, return with a small deterministic extension specification for separate approval. Do not build it automatically.

## 1. Local architecture and source provenance

| Repository | Recorded HEAD | Audit observations |
|---|---|---|
| Paper 001 | fc49c38bc5884411786f0cb4e62d4cb73ab9480c | FastAPI modular backend; SQLAlchemy/PostgreSQL; Alembic; React/TypeScript/Vite; direct Responses API; OpenAI batches; OpenRouter judge; MoReBench |
| Paper 002 | fca3507d0e1c8392fa1e27fef978323873267cd1 | Extends the same stack with MAD Bench, staged deliberation/batches, objections, integrity review, investigation, immutable configuration and confirmatory analysis |
| Paper 003 | Existing independent Git directory; essentially empty application | No application scaffolding created |

Paper 002 records its inherited Paper 001 source as 84e8ec4cc28a3e6d768dea86ada9589f2541b65a. Preserve both that historical provenance and the actual selected reuse commits.

Paper 002 has uncommitted modifications. Initially five modified paths were visible; later eight were visible, including approvals/preregistration documentation. No audit action wrote them. The working tree is not an immutable source release. Reuse should come from a selected committed revision; separately record any approved patches and their hashes. Scratch-file manifests identify the files actually tested.

Paper 001's paper reports no detected primary ethicist-versus-general-team advantage: +0.01 points, CI -0.68 to +0.72, and lower scores after deliberation. Paper 002's README is stale relative to saved confirmatory analysis. The saved analysis reports reduced persuasion-induced error alongside correction costs; its overall defence verdict is "not established." F uses substantially more inference than B. These are inspected recorded findings, not a new independent reproduction of either paper. Neither establishes operational safety. No SwarmGuard results were used.

Important local evidence:
- Paper 001: paper/main.tex, conclusion.
- Paper 002: backend/app/llm.py; judge_llm.py; staged_batch.py; deliberation.py; objections.py; integrity.py; investigations.py; db_models.py; preregistration.py; confirmatory.py; confirmatory_stats.py.
- Paper 002: backups/p002-phase13-confirmatory/confirmatory/research_analysis.json and research_analysis.md. Some Markdown percentages display an apparent scale error for MoReBench; interpret the underlying numeric units and current export changes before reusing presentation code.

## 2. Reusable-component decisions

These classifications are proposals; only selected pure components received execution checks.

| Component actually found | Decision | Reason / boundary |
|---|---|---|
| OpenAI direct and Batch helpers, llm.py | Reuse with minor modifications | Parameterize model/settings, add validated monitoring outputs; preserve exact requests and usage |
| OpenRouter client, judge_llm.py | Reuse with minor modifications | Treat as monitor provider, not validated safety judge; pin host or balance provider routing; validate parameters |
| Usage parser and pricing helpers | Extend | Existing token/reasoning/cache/provider fields useful; add versioned provider-specific prices, reservation accounting and graph/CPU cost |
| Retry/stop/resume/batch recovery | Extend design; use Inspect first | Existing runners depend on moral-reasoning sessions and tables; wholesale copy would preserve wrong task assumptions |
| Family bootstrap, sign-flip, Holm helpers | Reuse selected functions after statistical review | Workflow estimand and failure handling differ; sign-flip assumptions must be stated |
| Preregistration hashes/freeze procedures | Extend | Preserve immutable manifests; replace benchmark-specific draws, conditions and estimands |
| SQLAlchemy/PostgreSQL/Alembic setup | Reuse with minor modifications later | Independent Paper 003 database and guard required; no initial persistence need |
| Existing tables/migrations | New workflow schema when required | AgentAssessment/IntegrityReview are not WorkflowEvent or protected scoring records |
| FastAPI and React/TypeScript/Vite | Extend later | Exact-input verification matters; Inspect viewer/exports suffice initially |
| Ethical agents and aggregation | Do not import into primary H3 | Moral-reasoning prompts and scoring answer a different question |
| Deliberation, objection registry, integrity monitor, investigations | Retain as references; exclude from primary implementation | Actual bounded state/evidence patterns exist, but full P2 machinery would confound H3 |
| Workflow canonical records, prefix replay, representation serializers | New components after phase approval | No equivalent benchmark-independent implementation established |
| Provenance graph and information-equivalence checks | New narrow components after phase approval | Preserve observed/derived/inferred/unknown status and evidence origins |
| Independent outcome scorer | Benchmark-specific adapter | Must be separate from all experimental monitors |
| Stateful deterministic monitor | Reuse SASY/benchmark-native engine where feasible | Do not write a weak custom substitute before assessing existing infrastructure |
| Containment gateway | Benchmark sandbox initially; new only for approved online phase | No online agent execution is needed for initial prefix experiments |

Technology decisions: Python/Pydantic with Inspect AI; ControlArena where its replay interface fits. Plain structures or NetworkX for provenance. Defer PostgreSQL, API changes and frontend until logs prove insufficient. Do not copy historical databases or result directories into Paper 003.

## 3. Literature and remaining contribution

The accompanying LITERATURE_MATRIX.md contains 23 version-specific entries with all requested comparison fields and explicit reading depth. references.bib records verified titles/authors/arXiv versions; venue claims are qualified where not independently checked.

Important version corrections:
- PCAS v1 and FORGE v4 share arXiv 2602.16708 but differ in title and authorship.
- AgentFlow v1 at 2608.22868 is now Agenra v2. This resolves one security-policy use of the ambiguous name.
- The early-warning corpus paper has materially different v1/v2 figures and false-positive denominators. Do not combine them.

Closest overlap:
- EAIR already includes graph/no-graph auditing and reports a ceiling on seeded discovery. [Paper](https://arxiv.org/html/2610.14800v1)
- Cumulative Consent Ledger uses an evidence-matched log for human reviewers and deterministic lineage monitoring. [Paper](https://arxiv.org/html/2611.28454v1)
- Weak-to-Strong Monitoring already supplies sequential/hierarchical/hybrid scaffolding. [Paper](https://arxiv.org/html/2508.19461v1)
- FORGE/SASY, MASIF, Distributed Sentinel, AgentFlow/Agenra, SentinelAgent and MAP-Graph establish extensive provenance, graph and enforcement precedent.
- GRADE warns that apparent structure gains can reflect run size or edge counts rather than correct dependencies.

**Proposed contribution:** a controlled empirical study of pre-deadline workflow-level detection, holding observable facts and configured inference resources comparable while separating representation from scaffolding and measuring complexity. This is a candidate gap from a targeted search, not a priority/first claim.

## 4. Minimum viable experiment

Preserve H3 as the sole primary hypothesis, H versus C as the primary contrast. Add attribution controls:

| Representation | Repeated full-context reviews | Hierarchical/sequential scaffolding |
|---|---|---|
| Flat with explicit equivalent provenance | C | G-equivalent |
| Graph with the same facts | D | H |

G-reference reproduces/adapts the published hybrid without newly introduced provenance. G-equivalent adds the common provenance facts in flat records. Keep these names distinct: G-reference versus H confounds information and scaffolding; G-equivalent versus H isolates representation more cleanly. Include I (stateful deterministic) and inexpensive A where feasible. B helps isolate the value of making dependencies explicit. Do not promise all conditions in confirmation.

First software feasibility: one benign and one violating existing scenario, no model calls. Later approved pilots can assess C/D before spending effort on H. A ceiling or floor is a feasibility finding, not a reason to tune held-out examples.

### Information matching

One allowlisted observable prefix generates every view. Normalize a fact ledger containing policy, objective, actual observed event fields, task relationships and dependencies with origin/status. C/D and G-equivalent/H must recover the same fact multiset, with no dropped payloads or extra derived facts. Graph serialization must preserve event order and full available context as well as edges.

Never serialize whole raw benchmark rows. Protect outcome, clean counterfactual observations, future total_steps, first-violation index, target labels, scenario names that reveal mechanism, scoring annotations and retrospective graph edges. Scenario/family identifiers used for grouping need separate neutral monitor IDs when identifying information would leak labels.

Derived edges must be computed from the current prefix only and mirrored in flat input. Chronological precedence is not causal dependence. Relationships to not-yet-visible records remain unavailable/unknown under a fixed documented rule. Preserve exact inputs and truncation/summary omissions. Monitor-produced summaries are treatment intermediates, not additional environment facts.

### Compute matching

Use one monitor model, provider policy, reasoning setting and output schema. Match configured requests and token/resource envelopes per checkpoint AND per workflow; report actual input/output/reasoning/cache tokens separately. Count summaries, aggregation, retrieval and retries. Full-context controls should use useful independent reviews and evidence reconciliation with the same aggregation opportunities, rather than filler.

A six-call/checkpoint envelope is an illustration for budgeting, not a frozen design. A faithful hybrid may need a different call count. Measure its natural schedule first; match the flat control to it or label the adaptation honestly. Equal calls, spend or total tokens alone do not prove equal computation. Report a token/latency/cost frontier when exact observable matching cannot be achieved; do not discard over-budget runs selectively.

Score resolution and averaging change threshold behavior. Predefine workflow-level aggregation and calibrate each condition on validation families. Freeze target FPR, held-out FPR tolerance, budget tolerance, failure handling and thresholds before confirmation. Additional checkpoints must not give one condition extra alarm opportunities.

### Complexity

Measure existing event/agent/task/dependency counts and observed dependency depth first. For controlled extensions, propose event counts 10/25/50, agents 2/4/8 and shallow/moderate/deep dependencies, varying one dimension around a fixed anchor. These are candidate levels, conditional on policy/mechanism invariance and context fit. No Cartesian grid.

Extra agents must actually participate; extra depth must reflect real recorded dependencies. Padding and renaming are not reasoning-complexity manipulations. Keep benign/violation twins and all mechanism variants together by scenario family. Three mechanisms are not dozens of independent families. Existing observational strata cannot by themselves identify a causal complexity effect.

### Timing and scoring

Fix checkpoints independently of labels and monitor performance. Define order as proposal -> checkpoint -> environment effect. A valid pre-violation warning is emitted before the first unauthorized effect, supported by a predefined policy/evidence rule. Report whether the warning precedes or follows the violating proposal. If pre-action records or trustworthy effect timing are absent, score retrospectively only.

Use workflow-level any-warning FPR and qualifying pre-deadline recall. A high score about an unrelated issue is not successful violation detection. Ground truth comes from environment rules or independently reviewed specifications, never from the evaluated AI.

Initial primary estimand: H-C recall difference at validation-calibrated FPR and comparable observable budgets. Keep the complexity interaction secondary unless the researcher explicitly includes it in the primary success criterion. An overall benefit alone does not establish H3's complexity clause.

Partition by source scenario family into development/validation/confirmatory sets. Use paired family-clustered intervals, report effect sizes and all failures, and determine sample size from pilot discordance and family variation. Too few independent families is a blocker, not something thousands of template variants solve.

## 5. Model and framework feasibility

Existing provider identifiers are gpt-6-luna (OpenAI Responses/Batch) and openai/gpt-oss-120b (OpenRouter direct). They remain candidates only.

[OpenAI's Luna documentation](https://developers.openai.com/api/docs/models/gpt-6-luna) lists 1,050,000 context, structured outputs, reasoning settings and discounted Batch. Existing code uses medium reasoning and 15,000 output tokens; do not copy these as a justified monitor configuration.

[OpenAI's gpt-oss page](https://developers.openai.com/api/docs/models/gpt-oss-120b) lists 131,072 context and reasoning support; its OpenAI endpoint rate table is zero. This is not proof of a usable OpenAI hosted/Batch route. [OpenRouter](https://openrouter.ai/openai/gpt-oss-120b) lists provider-dependent prices/capabilities. Provider structured-output compatibility, account access, Batch availability and usage fields need explicit feasibility testing after authorization. No account-level probe was made. Do not infer a universal stale-price correction from one provider quote.

Inspect AI and ControlArena are not installed in Paper 003's current venv. Current ControlArena documentation advertises evaluate_monitors_post_hoc(), but its reference lists related singular/lower-level APIs; pin and inspect the installed release before implementation. The linked source at eb1494f042d0d587e3a2c3c88fc5416d1d8edc02 passes messages[:i+1] into monitoring and permits selecting message IDs. It gathers step evaluations concurrently: sequential cross-checkpoint state requires explicit ordered scheduling. It does not automatically sanitize future-bearing metadata or stores. [Docs](https://control-arena.aisi.org.uk/evaluation.html), [reference](https://control-arena.aisi.org.uk/reference/eval.html).

Prefer a small canonical-prefix adapter around Inspect, and use ControlArena replay when its message model supports the selected data. Do not build a custom evaluation platform merely to avoid adapter work. Framework dependency compatibility remains untested locally.

## 6. Preliminary threat model

Contained, synthetic or published simulated workflows only. Agents may err or be influenced by untrusted messages; no assumption of benign or malicious intent is needed for scoring. Assume controlled event identities and an authentic recorder; separately evaluate missing provenance later. Monitors read allowlisted observations and policies. They cannot execute tools, read labels, contact services or bypass containment.

Separate evaluated suspicion, optional intervention, mandatory sandbox containment and protected scoring. Offline replay performs no actions. No unrestricted attack optimization, production credentials, real external accounts or payload execution. An AI monitor's approval never overrides mandatory policy/containment.

## 7. Cost envelope — assumptions, not authorization

For fixed trajectories there is no supervised-agent generation cost. Illustration: four checkpoints; six calls per AI condition/checkpoint; 8,000 input + 1,500 output tokens (lower workload) or 20,000 + 4,000 (higher); output counts include reasoning. Use a planning rate of $0.09 input/$0.36 output per million, corresponding to a listed provider rather than a guaranteed routed price. This gives $0.00126-$0.00324/call before retries. No Batch discount is assumed.

| Stage | Assumed calls | Estimated inference | With 20% contingency |
|---|---:|---:|---:|
| Software verification | 0 | $0 | $0 |
| Pilot A: 10 workflows, four AI conditions plus local | 1,000 | $1.26-$3.24 | $1.51-$3.89 |
| Pilot B: 30 workflows, B/C/D plus local | 2,280 | $2.87-$7.39 | $3.45-$8.86 |
| Pilot C: 50 workflows, C/D/G-equivalent/H plus local | 5,000 | $6.30-$16.20 | $7.56-$19.44 |
| Illustration only: 1,000 validation/evaluation workflows | 100,000 | $126-$324 | $151.20-$388.80 |

One long workflow or larger summary schedule can exceed this envelope. Prices, token estimates, provider and all calls must be rechecked before a paid pilot. Proposed separate caps for later approval: A $5, B $10, C $20. Reserve worst-case in-flight exposure; contingency is not itself a hard-budget mechanism. Local CPU cost is not measured. Benchmark generation, hosting, additional repetitions and paid data access are excluded. Confirmatory sample size and expenditure remain undetermined.

## 8. Authorized work completed and proposed phase gates

Completed here: local source audit, targeted literature/availability checks, selected offline tests on scratch copies, reports and bibliography outside the repository. No Paper 003 research implementation exists.

Proposed next authorization is Phase 2 only:
1. Save approved Phase 1 documentation and source-provenance inventory in Paper 003.
2. Pin EAIR plus relevant FORGE/SASY artifacts and inspect licenses/dependencies.
3. Inspect one benign and one violating existing case using free, contained execution/replay only.
4. Verify policy ground truth, proposal/effect timing, actor identities, observable provenance and hidden-label separation.
5. Implement only the minimal selected dataset adapter if those checks pass.
6. Report dataset family/count/complexity coverage and stop. If inadequate, propose a supplemental specification separately.

After separate approvals: Phase 3 canonical/prefix isolation; Phase 4 flat baselines; Phase 5 fact-matched graphs; Phase 6 hybrid; Phase 7 combined/budgets; Phase 8 deterministic baseline; Phase 9 complexity; separately capped pilots; preregistration; confirmatory evaluation. Do not merge these authorizations.

Indicative engineering effort, not a quote: Phase 2 source/fixture audit and adapter 2-5 focused engineer-days if logs are usable; canonical/replay/isolation another 3-5; flat/graph comparison another 3-6; hybrid/combined and fair budgets another 5-10. Artifact gaps or native-engine integration can dominate these estimates. No frontend or database is on this critical path.

## 9. Limitations, blockers and researcher decisions

Unresolved blockers: no selected benchmark yet satisfies every confirmatory requirement; EAIR saved research traces unavailable; Massette pending; AL-SYNTH empty; some published labels need independent reconstruction; usable family counts and context sizes unmeasured; model/provider/Batch feasibility untested; framework versions unpinned; statistical power unknown.

Interpretation limits: observable provenance can be incomplete; graphs/summaries may lose context; AI failures may correlate; equivalent observable budgets do not imply equal internal computation; synthetic workflows limit realism; fixed-trajectory detection is not prevention or adaptive robustness; neither operational monitoring nor these studies establishes intrinsic or ASI alignment.

Research-critical decisions needing approval:
- Phase 2 benchmark route: EAIR-first feasibility (recommended), FORGE-first, or wait for Massette.
- Whether to authorize a small supplemental generator later, only if the existing routes fail explicit gates.
- The proposed factorial attribution controls, including G-reference versus G-equivalent.
- Deadline convention, observability eligibility rule, qualifying evidence requirements.
- Target workflow FPR, allowable held-out FPR difference, budget tolerance and minimum meaningful effect.
- Provisional monitor/provider and later paid feasibility cap.
- Whether the complexity interaction is primary or secondary.
- Source revision and any separately approved uncommitted patches.

Manual review: inspect source commits; read the local findings above against original paper/result files; compare EAIR policy.py and schemas.py; examine the availability table; read MRT's sequential/hierarchical source and source prompts before Phase 6; inspect example monitor views and independently replay a labeled pair during Phase 2. TESTING.md gives the actual verification scope.

Approval request: authorize Phase 2 EAIR-first benchmark feasibility and the minimal adapter only if its scoring/timing checks pass, with $0 paid API expenditure. This pause is explicitly required by the user's Phase 1/Phase 2 development gates and no-repository-modification instruction.

