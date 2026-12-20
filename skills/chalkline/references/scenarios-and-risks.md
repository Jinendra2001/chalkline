# Phase 10: Scenarios and Risks

**Goal:** stress-test the plan against realistic situations so the user sees where it is weak while it is still cheap to fix, and leaves with runbooks and a risk register, not just hopes.

**Produces:** `docs/12-risks-and-scenarios.md`; new R- items and sometimes new requirements in earlier docs.

## Contents
- How to generate scenarios
- Scenario format
- Scenario categories and seeds
- Real public cases to learn from
- Standard scenario walk-throughs
- Pre-mortem
- Risk register guidance
- Exit criteria

## How to generate scenarios

Scenarios must be **specific to this project**: use the user's product, users, data, and decisions already made. "What if the AI is wrong?" is generic. "A claims adjuster at an insurer gets a recommendation to deny a claim, citing a policy clause that was superseded last month; what happens?" is a scenario.

Method:
1. Take each major decision and component from Phases 3 to 7.
2. For each, ask: how could this fail, be misused, or surprise us?
3. Write 6 to 12 scenarios (Spark: 3 to 5). Prioritise by likelihood × impact.
4. Walk each one with the user: "Here is what the current design does. Is that acceptable?" Fix the design when the answer is no.
5. Ask the user for their own worst-case stories; people usually have one ready.

Do not claim personal experience ("I have seen…"). Use real public cases (below, verified by search) and the user's own history.

## Scenario format

```
S-NN · Title
Situation: concrete story in the user's domain
Trigger: what starts it
Current design response: what the system would do today (link to docs)
Impact if it goes badly: who is harmed, how much
Detection: how we would notice, and how fast
Response: who does what, in what order
Prevention / design change: what we change now
Linked: FR-/NFR-/R-/A- ids; eval case id
```

## Scenario categories and seeds

Rewrite each seed in the user's domain.

- **Wrong or fabricated answer:** a confident recommendation based on outdated, misread or invented data.
- **Conflicting sources:** two policies or systems disagree.
- **Missing data:** the case lacks a field the logic depends on.
- **Provider outage or degradation:** model API down, slow, rate-limited or silently changed.
- **Model/version change:** a provider updates or retires a model and quality shifts.
- **Prompt injection / malicious document:** an uploaded file or email contains instructions for the AI.
- **Cross-tenant or cross-user leak:** a user sees another's data through retrieval or cache.
- **Cost blowout:** a loop, an abusive user, or a big import multiplies token spend.
- **Scale spike or bulk import:** 100× records or a customer onboarding with a huge backlog.
- **Knowledge decay:** nobody updated the policy documents for six months.
- **User distrust / over-trust:** users ignore good advice, or accept bad advice without checking.
- **Language failure:** worse quality or tone in a non-English or mixed-language case.
- **Regulatory change or audit request:** a regulator asks "why did the system decide X for person Y?"
- **Data subject request:** a user demands deletion of all their data.
- **Staff turnover / ownership gap:** the one person who understood the prompts leaves.
- **Integration failure:** an upstream system changes its API or sends malformed data.
- **Adoption failure:** the system works but frontline staff bypass it.
- **Edge-case harm:** vulnerable user, safety-relevant case, or high-stakes decision.
- **Bad release:** a prompt, model, schema or config change degrades quality or breaks a flow in production; can we detect it and roll back in minutes?
- **Failed migration:** a schema change or backfill stalls halfway on a large tenant.
- **Silent provider change:** the model behaves differently with no announcement; scores drift.
- **Region or cloud outage:** a dependency in one region fails; what is the failover and who decides?
- **Secret leak:** a key appears in a repo, log or prompt; how fast can it be revoked and what was exposed?
- **Compromised dependency or tool:** a package, connector or MCP server turns malicious or changes its behaviour.
- **Indirect prompt injection through a document** that causes an unwanted action or data leak (use the threat model in `14`).
- **Support-access abuse:** a staff member views a customer's data without a legitimate reason.
- **Failed restore:** the backup exists but the restore does not work or takes far longer than the RTO.

## Real public cases to learn from

Use these as prompts for discussion, but **verify the details with web search and cite sources before presenting them** (facts and outcomes can be misremembered).

- A major airline's website chatbot gave a customer incorrect refund-policy information, and a tribunal held the airline responsible for what its chatbot said (2024). *Lesson:* the company owns the AI's statements; ground answers in the real policy and test policy questions.
- A city government's business-advice chatbot was reported to give guidance that contradicted the law (2024). *Lesson:* high-stakes advice needs authoritative sources, abstention, and disclaimers backed by design, not just text.
- Lawyers were sanctioned after submitting court filings with AI-fabricated case citations (2023). *Lesson:* verify citations/references with code against a real database before showing them.
- Engineers at a large manufacturer reportedly pasted confidential source code into a public chatbot (2023). *Lesson:* data-handling policy, approved tools, and technical controls.
- A delivery company's customer-service chatbot was manipulated into swearing and criticising the company (2024); a car dealership's chatbot was manipulated into agreeing to absurd offers (2023). *Lesson:* guardrails, scope limits, no commitments without a human or a system of record.
- A large online retailer reportedly scrapped an experimental hiring model after finding it disadvantaged women (reported 2018). *Lesson:* bias testing on historical data, human review for decisions about people.
- A real-estate platform wound down its algorithmic home-buying business after large losses (2021). *Lesson:* model error compounds when decisions are automated at scale; use guardrails, limits and staged autonomy.

Search for recent, domain-specific incidents too (the user's industry), and add them to `docs/research/`.

## Standard scenario walk-throughs

Adapt these to the project. They also serve as "first-principles" questions to ask the user.

### "We want to use AI to transform our business." (customer says)
First five steps before designing anything:
1. **Clarify outcomes:** which business results (revenue, cost, risk, speed, experience) matter most, with numbers.
2. **Map candidate use cases** from pain points and workflows; score by value, feasibility, data readiness, risk.
3. **Assess data and systems readiness:** what data exists, quality, access, integration paths.
4. **Assess people, process and governance:** owners, skills, change impact, policies, compliance, budget.
5. **Choose a thin, measurable pilot** with success metrics, a decision gate, and an explicit "stop" rule; plan scale-up only after evidence.

### "The application produced an incorrect recommendation."
Runbook:
1. **Contain:** if the harm is ongoing, switch to human review or disable the path.
2. **Reproduce** from the trace and logs (input, retrieved evidence, prompt/model/config versions, output).
3. **Locate the failing stage:** source data → ingestion → retrieval → prompt/context → model → post-processing/verification → presentation/UI → user action.
4. **Classify the cause:** bad data, stale knowledge, retrieval miss, ambiguous instruction, model limitation, missing rule, missing verification, UI misleading.
5. **Fix at the right layer** (data fix, knowledge update, retrieval tuning, prompt/schema change, code rule, verification check, UX change); avoid just adding more prompt text.
6. **Add a regression eval** and sweep for similar cases.
7. **Release through the gate**; monitor the relevant metric.
8. **Communicate** to affected users; **review** what detection or design change would have caught it earlier.

### "Explain a technically complex part to a business executive."
Ask the user to try, then help with this shape: the business problem in a sentence → what the system does in 3 plain sentences (use an analogy) → how we know it is right (evidence, tests, human checks) → what could go wrong and what we do about it → cost and value → the decision needed. No jargon; every claim ties to money, risk or time. Save the result as the executive summary in `01`.

### "What is the hardest technical problem you expect?"
Ask the user (and answer for yourself) which part is the least understood: data access, accuracy on messy real data, latency at scale, integration with a legacy system, evaluation without ground truth, multi-tenant isolation, change adoption. Plan a **spike** (a timeboxed experiment with a pass/fail question) for the top one in M1.

### "What is the biggest challenge in building enterprise AI?"
Discuss with the user; typical honest answers: data readiness and access; defining "correct" and proving it; integration with existing systems; trust and adoption; governance and cost control at scale; keeping quality stable as models and data change. Ask which applies most here and add it to the risk register.

### Coding, testing, deploying
Turn these into planning questions answered in `11` and `09`: how will the code be organised (P3), how will it be tested before the first demo (T12), how will it be deployed and rolled back (P5, P6, P8).

## Game days

For Standard and Enterprise: rehearse the top 3 scenarios as drills (provider outage, bad prompt release with rollback, injected document), with a timer. Record what was slow or unclear, fix runbooks, and log the drill in the evidence log as a validation (VAL-). Repeat at least quarterly.

## Pre-mortem

Say: "Imagine it is 12 months from now and this project clearly failed. Write the headline." Ask for 5 reasons, each from different angles (users, data, tech, org, money, regulation). Rank them. Add each as an R- with mitigation, trigger and owner. Offer your own additions from the research and the scenarios.

## Risk register guidance

Columns: ID · risk · category · likelihood (L/M/H) · impact (L/M/H) · early-warning signal · mitigation · contingency · owner · status. Keep it live in `12`; reference IDs from other docs. Always include at least: data access, accuracy on real data, adoption, vendor/model dependency, cost, security/privacy, key-person dependency, scope creep.

## Cross-questions for this phase

- "Which scenario did we leave out because it felt uncomfortable?"
- "For the scenario you rated low likelihood, what is the impact if you're wrong, and would you notice?"
- "Who is on call when this scenario happens at 2 a.m. on a holiday?"
- "Does any mitigation depend on a person remembering to do something?"
- "What did the pre-mortem reveal that the design doesn't yet address?"

## Exit criteria

- [ ] 6 to 12 project-specific scenarios (Spark: 3 to 5) walked with the user.
- [ ] Design changes triggered by scenarios applied to earlier docs.
- [ ] Wrong-recommendation runbook adapted to this system.
- [ ] Pre-mortem done; risk register populated with owners.
- [ ] Executive explanation drafted.
- [ ] Hardest-problem spike defined.
