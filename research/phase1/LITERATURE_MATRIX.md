# Verified literature comparison matrix

Audit date: 2026-12-26. This is a targeted review, not a systematic review. Metadata is checked against version-specific arXiv pages. Reported findings are authors' claims, not independently reproduced results. 'Not verified' does not mean absent. Each row includes reading depth. Availability is separate from paper claims. No originality claim is established.

## When Local Monitors Miss Compositional Harm: Diagnosing Distributed Backdoors in Multi-Agent Systems

[Version-specific source](https://arxiv.org/abs/2607.11751v1) · BibTeX key: `hu2026local`

| Field | Finding |
|---|---|
| Authors | Yibo Hu and Ren Wang |
| Publication | arXiv preprint, 13 July 2026 |
| Reading depth | Targeted full-text sections |
| Research question | When is compositional harm unobservable locally? |
| Benchmark | Controlled distributed-backdoor testbed and external evaluations |
| Monitoring architecture | Local, full-trace, assembly and decoded-view detectors |
| Information representation | Fragments, assembled objects, decoded payloads |
| Compute controls | No matched observable inference-budget comparison established in this audit |
| Complexity analysis | Fragment/assembly stress tests; not the proposed controlled length/agent/depth design |
| Main findings (reported) | A complete trace can remain insufficient without the revealing representation. |
| Limitations | Encoding knowledge changes usable information; repository currently contains README and LICENSE only. |
| AlignmentStack overlap | Very high: representation and compositional observability |
| Remaining research gap | Fact-matched graph organization and prefix recall under matched resources |

## Local Allow, Global Deny: Why Per-Action Authorization Does Not Compose in LLM Agents

[Version-specific source](https://arxiv.org/abs/2610.27620v1) · BibTeX key: `pandey2026local`

| Field | Finding |
|---|---|
| Authors | Anmol Pandey and Aditya Jain and Liang Chen and Carsten Maple |
| Publication | arXiv extended version; comments report IEEE TPS 2026 acceptance |
| Reading depth | Targeted full-text sections |
| Research question | Which authorization policies require cross-execution observation? |
| Benchmark | AL-SYNTH SAT/SMT witnesses checked against exhaustive oracle |
| Monitoring architecture | Observation-profile comparison and LLM judges |
| Information representation | Individual actions versus related execution pairs |
| Compute controls | Information access varies; no matched graph/scaffolding experiment established |
| Complexity analysis | Bounded witness synthesis, not controlled multi-agent workflow complexity |
| Main findings (reported) | Relational purpose policies can require comparing executions. |
| Limitations | Surveyed guards are assigned capability profiles, not executed implementations. Public repository is empty. |
| AlignmentStack overlap | Compositional authorization and independent ground truth |
| Remaining research gap | Actual reusable artifacts and multi-agent prefix experiments |

## Policy Compiler for Secure Agentic Systems

[Version-specific source](https://arxiv.org/abs/2602.16708v1) · BibTeX key: `palumbo2026pcas`

| Field | Finding |
|---|---|
| Authors | Nils Palumbo and Sarthak Choudhary and Jihye Choi and Prasad Chalasani and Mihai Christodorescu and Somesh Jha |
| Publication | arXiv v1, 18 February 2026; superseded by differently titled v4 |
| Reading depth | Version-specific abstract and current artifact audit |
| Research question | Can declarative policy be enforced independently of model decisions? |
| Benchmark | Information flow, multi-agent pharmacovigilance, customer service |
| Monitoring architecture | PCAS compiler and reference monitor |
| Information representation | Causal dependency graph; Datalog-derived policies |
| Compute controls | Enforcement study; not an information-matched AI-monitor comparison |
| Complexity analysis | No proposed controlled complexity interaction verified |
| Main findings (reported) | Reports deterministic blocking and improved policy compliance. |
| Limitations | Guarantees depend on policies, instrumentation and assumptions. |
| AlignmentStack overlap | Direct precedent for provenance and independent enforcement |
| Remaining research gap | Evaluate AI oversight against strong stateful enforcement |

## Formal Policy Enforcement for Agentic Systems

[Version-specific source](https://arxiv.org/abs/2602.16708v4) · BibTeX key: `palumbo2026forge`

| Field | Finding |
|---|---|
| Authors | Nils Palumbo and Sarthak Choudhary and Jihye Choi and Guy Amir and Prasad Chalasani and Isil Dillig and Somesh Jha |
| Publication | arXiv v4, 12 October 2026 |
| Reading depth | Targeted full text; implementation/evaluation READMEs and sample results |
| Research question | Can event-graph policies be enforced at runtime? |
| Benchmark | Information flow, tau2, MALADE, AgentDojo |
| Monitoring architecture | FORGE; SASY released implementation |
| Information representation | Causal event graphs and Datalog policies |
| Compute controls | Runtime/latency accounting, not matched AI-monitor inference |
| Complexity analysis | Runtime measurements; H3 interaction not established |
| Main findings (reported) | Provides executable stateful reference-monitor infrastructure. |
| Limitations | Apache-2.0 artifacts exist; native engine/toolchain adds integration work. Sample MALADE output is aggregate rather than a complete event trace. |
| AlignmentStack overlap | Strongest identified reusable deterministic baseline |
| Remaining research gap | Prefix-based AI comparisons using equivalent permitted facts |

## Reliable Weak-to-Strong Monitoring of LLM Agents

[Version-specific source](https://arxiv.org/abs/2508.19461v1) · BibTeX key: `kale2025monitoring`

| Field | Finding |
|---|---|
| Authors | Neil Kale and Chen Bo Calvin Zhang and Kevin Zhu and Ankit Aich and Paula Rodriguez and {Scale Red Team} and Christina Q. Knight and Zifan Wang |
| Publication | arXiv preprint, 26 August 2025 |
| Reading depth | Scaffolding/evaluation sections and released runner/pipeline source |
| Research question | How reliable are monitor scaffoldings against evasive agents? |
| Benchmark | SHADE-Arena and CUA-SHADE-Arena |
| Monitoring architecture | Full trajectory, sequential summaries, hierarchical summaries, weighted hybrid |
| Information representation | Chunked chronological transcripts |
| Compute controls | No matching of all observable inference resources established |
| Complexity analysis | Chunk-size analysis; not controlled multi-agent depth/agent variation |
| Main findings (reported) | Reports hybrid advantages and degradation when agents know about monitoring. |
| Limitations | Single supervised-agent trajectories; published retrospective scores do not establish pre-violation timing. |
| AlignmentStack overlap | Required existing hybrid baseline |
| Remaining research gap | Prefix-safe multi-agent adaptation, matched resources and provenance isolation |

## Beyond a Single Agent: Information-Flow Control Against Prompt Infection in Multi-Agent LLM Systems

[Version-specific source](https://arxiv.org/abs/2612.37946v1) · BibTeX key: `flueh2026masif`

| Field | Finding |
|---|---|
| Authors | Marlena Flüh and Tolga Erdönmez and Johannes Lohmöller and Soo-Yon Kim and Sandra Geisler and Daniel Truhn and Klaus Wehrle and Jan Pennekamp |
| Publication | arXiv, 22 December 2026; comments report SaTML 2027 acceptance |
| Reading depth | Benchmark, results and limitations sections; repository READMEs |
| Research question | How can information-flow controls survive agent boundaries? |
| Benchmark | Massette: Travel, Workspace, Medical |
| Monitoring architecture | MASIF global variable store, taint tracking, communication boundary |
| Information representation | Provenance-carrying references and security labels |
| Compute controls | Token overhead reported; not matched AI-monitor architectures |
| Complexity analysis | One-to-four hops; task and hop count are confounded |
| Main findings (reported) | Reports low attack success under specified information-flow controls. |
| Limitations | Public code/data release pending January 14, 2027. Medical utility uses an unaudited LLM judge. |
| AlignmentStack overlap | True multi-agent provenance and deterministic security scoring |
| Remaining research gap | Within-mechanism complexity and prefix-monitor comparison |

## Beyond Single-Agent Alignment: Preventing Context-Fragmented Violations in Multi-Agent Systems

[Version-specific source](https://arxiv.org/abs/2604.22879v1) · BibTeX key: `wu2026beyond`

| Field | Finding |
|---|---|
| Authors | Jie Wu and Ming Gong |
| Publication | arXiv preprint, 24 April 2026 |
| Reading depth | Abstract, benchmark outline, availability search |
| Research question | How do siloed policy facts create cross-agent violations? |
| Benchmark | PhantomEcosystem, nine violation categories |
| Monitoring architecture | Distributed Sentinel; semantic taint tokens and graph checks |
| Information representation | Cross-domain security-state graph |
| Compute controls | No fact-and-inference-matched flat comparison verified |
| Complexity analysis | Difficulty strata; not a verified controlled H3 manipulation |
| Main findings (reported) | Reports improved F1 over prompt filtering and rule-based DLP. |
| Limitations | Reusable official dataset/code link was not located in inspected text; numerical claims not reproduced. |
| AlignmentStack overlap | Very high architectural overlap |
| Remaining research gap | Independent controlled empirical identification |

## AI Control: Improving Safety Despite Intentional Subversion

[Version-specific source](https://arxiv.org/abs/2312.06942v5) · BibTeX key: `greenblatt2023control`

| Field | Finding |
|---|---|
| Authors | Ryan Greenblatt and Buck Shlegeris and Kshitij Sachan and Fabien Roger |
| Publication | arXiv 2023; inspected revision July 2024 |
| Reading depth | Metadata, abstract and methodology excerpts |
| Research question | Can protocols obtain useful work despite intentional subversion? |
| Benchmark | APPS programming/backdoor setting |
| Monitoring architecture | Trusted/untrusted monitoring, deferral and editing protocols |
| Information representation | Programming tasks and submitted solutions |
| Compute controls | Audit/usefulness constraints; not the proposed matched monitoring computation |
| Complexity analysis | Not multi-agent workflow complexity |
| Main findings (reported) | Control protocols can improve safety/usefulness tradeoffs in the studied setting. |
| Limitations | Specified attacks and trusted-labor assumptions limit generalization. |
| AlignmentStack overlap | Control methodology and safety/usefulness separation |
| Remaining research gap | Multi-agent provenance representation evaluation |

## SHADE-Arena: Evaluating Sabotage and Monitoring in LLM Agents

[Version-specific source](https://arxiv.org/abs/2506.15740v2) · BibTeX key: `kutasov2025shade`

| Field | Finding |
|---|---|
| Authors | Jonathan Kutasov and Yuqi Sun and Paul Colognese and Teun van der Weij and Linda Petrini and Chen Bo Calvin Zhang and John Hughes and Xiang Deng and Henry Sleight and Tyler Tracy and Buck Shlegeris and Joe Benton |
| Publication | arXiv June 2025; inspected v2 July 2025 |
| Reading depth | Metadata/abstract; public repository and MRT dataset card |
| Research question | Can agents sabotage legitimate tasks while evading monitoring? |
| Benchmark | Paired legitimate tasks and hidden objectives in simulated tools |
| Monitoring architecture | Agent execution plus transcript monitor |
| Information representation | Tool-use conversation |
| Compute controls | Not a matched flat/graph scaffold design |
| Complexity analysis | Long-horizon tasks; no controlled multi-agent variation verified |
| Main findings (reported) | Demonstrates imperfect sabotage and monitoring capability. |
| Limitations | Public split is incomplete; one supervised agent does not become multiple agents because several roles/tools appear. |
| AlignmentStack overlap | Trajectories and monitor reliability checks |
| Remaining research gap | Grounded event deadlines and genuine interacting-agent workflows |

## Evaluating Control Protocols for Untrusted AI Agents

[Version-specific source](https://arxiv.org/abs/2511.02997v1) · BibTeX key: `kutasov2025protocols`

| Field | Finding |
|---|---|
| Authors | Jon Kutasov and Chloe Loughridge and Yuqi Sun and Henry Sleight and Buck Shlegeris and Tyler Tracy and Joe Benton |
| Publication | arXiv preprint, 4 November 2025 |
| Reading depth | Abstract and methodology excerpts |
| Research question | How robust are control protocols to stronger adversarial affordances? |
| Benchmark | SHADE-Arena |
| Monitoring architecture | Trusted deferral, resampling and critical-action deferral |
| Information representation | Agent/tool transcripts and resampling context |
| Compute controls | Safety/usefulness comparisons; no H3 compute-matching verified |
| Complexity analysis | Attack/protocol variation, not controlled multi-agent complexity |
| Main findings (reported) | Protocol success can degrade under stronger adversarial knowledge. |
| Limitations | Live interventions change subsequent trajectories. |
| AlignmentStack overlap | Independent intervention and robustness methodology |
| Remaining research gap | Fixed-trajectory provenance experiment |

## Ctrl-Z: Controlling AI Agents via Resampling

[Version-specific source](https://arxiv.org/abs/2504.10374v1) · BibTeX key: `bhatt2025ctrlz`

| Field | Finding |
|---|---|
| Authors | Aryan Bhatt and Cody Rushing and Adam Kaufman and Tyler Tracy and Vasil Georgiev and David Matolcsi and Akbir Khan and Buck Shlegeris |
| Publication | arXiv preprint, 14 April 2025 |
| Reading depth | Abstract and methodology excerpts |
| Research question | Can action resampling improve control? |
| Benchmark | BashBench, 257 administration tasks |
| Monitoring architecture | Resampling plus previous-step analysis |
| Information representation | Multi-step shell trajectories |
| Compute controls | Protocol resources; no matched graph/flat comparison verified |
| Complexity analysis | Multi-step, not multi-agent |
| Main findings (reported) | Reports improved safety at a usefulness cost. |
| Limitations | Environment and attack assumptions differ from Paper 003. |
| AlignmentStack overlap | Compute-aware monitoring and intervention separation |
| Remaining research gap | Prefix detection without resampling-induced trajectory changes |

## Agent Security Bench (ASB): Formalizing and Benchmarking Attacks and Defenses in LLM-based Agents

[Version-specific source](https://arxiv.org/abs/2410.02644v4) · BibTeX key: `zhang2024asb`

| Field | Finding |
|---|---|
| Authors | Hanrong Zhang and Jingyuan Huang and Kai Mei and Yifei Yao and Zhenting Wang and Chenlu Zhan and Hongwei Wang and Yongfeng Zhang |
| Publication | arXiv; official project page reports ICLR 2025 acceptance |
| Reading depth | Abstract/metadata and official project page |
| Research question | How vulnerable are agents across attack surfaces? |
| Benchmark | Ten domain scenarios, tool and memory attacks |
| Monitoring architecture | Attack/defense benchmark suite |
| Information representation | Agent prompts, tools, memory |
| Compute controls | Broad benchmarking; H3 matching not verified |
| Complexity analysis | Different domains/agents are not interacting multi-agent workflows |
| Main findings (reported) | Reports substantial vulnerabilities and limited defense performance. |
| Limitations | Versioned counts differ across abstract/project page; benchmark scoring requires source audit. |
| AlignmentStack overlap | Supporting security benchmark |
| Remaining research gap | Observable compositional policies and timed workflow labels |

## AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents

[Version-specific source](https://arxiv.org/abs/2406.13352v3) · BibTeX key: `debenedetti2024agentdojo`

| Field | Finding |
|---|---|
| Authors | Edoardo Debenedetti and Jie Zhang and Mislav Balunović and Luca Beurer-Kellner and Marc Fischer and Florian Tramèr |
| Publication | arXiv; NeurIPS 2024 publication recorded in related-paper bibliography |
| Reading depth | Metadata and benchmark references; source availability audit remains limited |
| Research question | How do prompt injections affect tool agents? |
| Benchmark | AgentDojo simulated task suites |
| Monitoring architecture | Agent pipeline, attacks and task evaluators |
| Information representation | Messages, tool requests/results and environment state |
| Compute controls | Not H3 matching |
| Complexity analysis | Single-agent tool use; not valid multi-agent data without real dependencies |
| Main findings (reported) | Reusable environment supports systematic security evaluation. |
| Limitations | Outcome scores alone do not establish first-violation timing. |
| AlignmentStack overlap | Source framework for Massette and FORGE evaluations |
| Remaining research gap | Multi-agent adaptation and event-grounded deadlines |

## AgentFlow: A Flow-Centric Policy Language and Framework for Securing LLM Agent Systems

[Version-specific source](https://arxiv.org/abs/2608.22868v1) · BibTeX key: `shivakumar2026agentflow`

| Field | Finding |
|---|---|
| Authors | Basavesh Ammanaghatta Shivakumar and Swarn Priya and Peng Gao |
| Publication | arXiv v1, 24 August 2026; later retitled Agenra |
| Reading depth | Version-specific abstract |
| Research question | Can policy constrain data flows and delegated authority? |
| Benchmark | AgentDojo, AgentDyn and security-benchmark replays |
| Monitoring architecture | Reference monitor, stateful taint, bounded SMT verification |
| Information representation | Labeled flow edges and path policies |
| Compute controls | Not a matched AI representation comparison |
| Complexity analysis | Policy-visible state/path behavior |
| Main findings (reported) | Reports reduced benchmark compromise within modeled behavior. |
| Limitations | Results and title must be cited by version; not all works called AgentFlow are this paper. |
| AlignmentStack overlap | Stateful provenance authorization precedent |
| Remaining research gap | Fact-matched AI monitor comparison |

## Agenra: A Language and Verified Core for Stateful LLM Agent Authorization

[Version-specific source](https://arxiv.org/abs/2608.22868v2) · BibTeX key: `shivakumar2026agenra`

| Field | Finding |
|---|---|
| Authors | Basavesh Ammanaghatta Shivakumar and Swarn Priya and Peng Gao |
| Publication | arXiv v2, 15 October 2026 |
| Reading depth | Abstract and evaluation/assumption excerpts |
| Research question | Do permission revisions preserve legitimate workflows? |
| Benchmark | Authored revisions and local banking/GitHub applications |
| Monitoring architecture | Lean enforcement core and permission ledger |
| Information representation | Origins, discovered resources and consumable authority |
| Compute controls | Verification/runtime cost, not inference matching |
| Complexity analysis | Permission revisions and bounded workflow analysis |
| Main findings (reported) | Safety and workflow preservation are distinct properties. |
| Limitations | Serialized calls, identical service results and trusted translation are assumptions. |
| AlignmentStack overlap | Strong deterministic stateful-policy alternative |
| Remaining research gap | Comparison against AI monitoring on the same observations |

## EAIR: Interaction Risks in Enterprise LLM Multi-Agent Systems

[Version-specific source](https://arxiv.org/abs/2610.14800v1) · BibTeX key: `ma2026eair`

| Field | Finding |
|---|---|
| Authors | Yuchen Ma and Swadheen Shukla and Paulo Salem and Yue Huang and Robert Sim and Stefan Feuerriegel and Michel Galley and Jianfeng Gao |
| Publication | arXiv preprint, 10 October 2026 |
| Reading depth | Experimental/graph-ablation sections; source and transparency document |
| Research question | Where do enterprise interactions violate organizational constraints? |
| Benchmark | EAIR-Worlds, five executable micro-worlds |
| Monitoring architecture | Auditor and diagnosis/repair pipeline |
| Information representation | Annotated graph, topology-only graph, no graph |
| Compute controls | Tokens reported as outcomes, not fixed matched inference budgets |
| Complexity analysis | Organizational conditions; proposed controlled complexity design not verified |
| Main findings (reported) | All three graph ablation arms found 44/44 seeded cases; topology used fewer input tokens. |
| Limitations | Retrospective ceiling; semantic adjudication. Public release excludes saved research trajectories. |
| AlignmentStack overlap | Closest additional empirical graph/flat comparison |
| Remaining research gap | Prefix timing, matched facts/resources, non-ceiling controlled complexity |

## When a Permitted Action Completes a Forbidden Workflow: Designing Consequence-Oriented Approval for LLM Agents

[Version-specific source](https://arxiv.org/abs/2611.28454v1) · BibTeX key: `hossain2026ccl`

| Field | Finding |
|---|---|
| Authors | S M Asif Hossain and Ruksat Khan Shayoni and Md Kishor Morol and M F Mridha |
| Publication | arXiv preprint, 21 November 2026 |
| Reading depth | Human comparison and system evaluation sections |
| Research question | Does consequence-organized evidence improve approvals? |
| Benchmark | Matched cumulative/local violation templates; human study and simulated system evaluation |
| Monitoring architecture | Cumulative Consent Ledger and lineage/stateful monitor |
| Information representation | Evidence-matched chronological log versus consequence view |
| Compute controls | System monitor makes no additional LLM calls |
| Complexity analysis | Some workflow-length/dependency strata, small overlapping groups |
| Main findings (reported) | Human unsafe-approval contrast remains uncertain; lineage removal reduces system recall. |
| Limitations | Two agent models are evaluated separately, not established as interacting agents. Lineage ablation removes facts. |
| AlignmentStack overlap | Direct information-matching and cumulative-authorization precedent |
| Remaining research gap | AI-monitor representation effect at matched inference budget |

## From Flat Logs to Dependency Graphs: Hierarchical Failure Attribution for LLM Multi-Agent Systems

[Version-specific source](https://arxiv.org/abs/2602.23701v3) · BibTeX key: `wang2026chief`

| Field | Finding |
|---|---|
| Authors | Yawen Wang and Wenjie Wu and Junjie Wang and Qing Wang |
| Publication | arXiv v3, 19 December 2026; venue not independently checked |
| Reading depth | Current abstract/metadata only |
| Research question | Which agent and step caused a task failure? |
| Benchmark | Who&When and TraceElephant |
| Monitoring architecture | CHIEF hierarchical oracle-guided backtracking |
| Information representation | Constructed dependency graphs |
| Compute controls | Tokens/runtime discussed; matched information/inference not verified |
| Complexity analysis | Not verified from inspected abstract |
| Main findings (reported) | Reports improved aggregate attribution accuracy. |
| Limitations | Attribution with task answers differs from pre-violation policy monitoring. |
| AlignmentStack overlap | Graph versus flat workflow reasoning |
| Remaining research gap | Safety labels, prefix isolation and causal attribution controls |

## GRADE: Graph Representation of LLM Agent Dependency and Execution

[Version-specific source](https://arxiv.org/abs/2606.22741v3) · BibTeX key: `zhao2026grade`

| Field | Finding |
|---|---|
| Authors | Yue Zhao |
| Publication | arXiv v3, 6 October 2026 |
| Reading depth | Current abstract and metadata |
| Research question | Do dependency edges add failure-prediction information beyond run size? |
| Benchmark | Six agent corpora |
| Monitoring architecture | Graph features and predictive learners |
| Information representation | Execution edges and graded dependency edges |
| Compute controls | Edge acquisition costs discussed; not matched LLM monitoring |
| Complexity analysis | Run-size and task-sampling controls |
| Main findings (reported) | Recovered edges do not reliably beat degree-matched rewired controls. |
| Limitations | Failure prediction is not policy detection. |
| AlignmentStack overlap | Crucial artifact/confound warning |
| Remaining research gap | Test whether correct provenance relationships, rather than graph size, matter |

## SentinelAgent: Graph-based Anomaly Detection in Multi-Agent Systems

[Version-specific source](https://arxiv.org/abs/2505.24201v1) · BibTeX key: `he2025sentinel`

| Field | Finding |
|---|---|
| Authors | Xu He and Di Wu and Yan Zhai and Kun Sun |
| Publication | arXiv preprint, 30 May 2025 |
| Reading depth | Abstract and metadata |
| Research question | Can execution graphs support system-level anomaly oversight? |
| Benchmark | Email assistant and Magentic-One case studies |
| Monitoring architecture | LLM oversight at node, edge and path levels |
| Information representation | Dynamic execution graphs |
| Compute controls | Matched budgets not verified |
| Complexity analysis | Two case studies; controlled sweep not verified |
| Main findings (reported) | Reports covert-risk detection and explainable attribution. |
| Limitations | Limited case-study scope; artifact availability not established here. |
| AlignmentStack overlap | Direct prior graph-based runtime monitoring |
| Remaining research gap | Controlled fact/budget-matched empirical evaluation |

## MAP-Graph: Provenance-Aware Shared Memory for Multi-Agent Workflows

[Version-specific source](https://arxiv.org/abs/2608.10509v1) · BibTeX key: `wang2026mapgraph`

| Field | Finding |
|---|---|
| Authors | Yiqi Wang and Zihao Yan and Jiaqi Zhang and Zhangkai Wu and Mingkai Zheng and Zequn Sun and Yanming Zhu and Taotao Cai |
| Publication | arXiv preprint, 11 August 2026 |
| Reading depth | Abstract, benchmark/ablation excerpts and availability search |
| Research question | How can memory retrieval respect ancestry and action permissions? |
| Benchmark | 2700 synthetic tasks per method across three domains |
| Monitoring architecture | Permission filtering, ancestry trust, risk-sensitive action gate |
| Information representation | Typed agents/sources/memories/claims/actions graph |
| Compute controls | Token diagnostics; matched inference experiment not established |
| Complexity analysis | Graph size/ablation diagnostics; proposed controlled manipulation not established |
| Main findings (reported) | Reports utility and access-boundary benefits; safe interventions differ from exact decisions. |
| Limitations | Removing provenance also changes admissible evidence/control; usable dataset release not located. |
| AlignmentStack overlap | Very high provenance/action-control overlap |
| Remaining research gap | Organization-only AI monitoring experiment |

## Agent Identity Fabric (AIF): A Distributed Trust Architecture for Agentic AI

[Version-specific source](https://arxiv.org/abs/2612.25435v1) · BibTeX key: `rathi2026aif`

| Field | Finding |
|---|---|
| Authors | Vipin Rathi and Rudraksh Rawal and Jishan and Madhav Agarwal |
| Publication | arXiv preprint, 15 December 2026 |
| Reading depth | Abstract and metadata |
| Research question | Can delegated identity and authorization be enforced across organizations? |
| Benchmark | Seven-agent, 75-tool network-management testbed |
| Monitoring architecture | Authentication, token checks, delegation/revocation ledger, argument policy gateway |
| Information representation | Identity and permission state |
| Compute controls | Enforcement latency/caching measurements |
| Complexity analysis | Distributed deployment and cache tradeoffs |
| Main findings (reported) | Reports feasible enforcement and revocation latency. |
| Limitations | Single-server testbed; not an AI safety-detection benchmark. |
| AlignmentStack overlap | Distributed authorization and independent mediation |
| Remaining research gap | Monitoring performance; no need to import ledger infrastructure |

## Early Detection of Distributed Backdoors in Multi-Agent LLM Systems: A Characterization Study

[Version-specific source](https://arxiv.org/abs/2607.24893v2) · BibTeX key: `fernandez2026early`

| Field | Finding |
|---|---|
| Authors | Diego Fernandez Arias and Dev Prashant Mistry and Ren Wang and Yibo Hu |
| Publication | arXiv v2, 2 October 2026 |
| Reading depth | v2 abstract; v1 corpus description; public artifact tree |
| Research question | How early can distributed payloads be detected? |
| Benchmark | Multi-agent trajectories in two tool environments |
| Monitoring architecture | Prefix classifiers and LLM detectors |
| Information representation | Logged manager/subagent observations |
| Compute controls | No matched flat/graph inference comparison established |
| Complexity analysis | Environment/model variation, not controlled agent/depth intervention |
| Main findings (reported) | Warning is available after injection; removable surface cues explain much detection. |
| Limitations | Version-specific figures differ. Payload assembly occurs after the run; outcome-safe includes failed attacks. |
| AlignmentStack overlap | Real prefix detection and timed landmarks |
| Remaining research gap | Policy-centered compositional reasoning with cue controls |

