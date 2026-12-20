# Phases 1 and 2: Discovery, Users and Business

**Goal:** the user can state, in plain words, a real problem, who has it, how big it is, why AI, what success looks like, and what is in and out of scope, and you have evidence for it. Ends in a go / narrow / no-go decision.

**Produces:** `docs/01-discovery-brief.md`, `docs/research/*.md`, the first half of `docs/02-prd.md`.

## Contents
- How to run these phases
- Phase 1 question bank (intent, problem, validation, prior art, impact)
- Phase 2 question bank (users, business, success, constraints)
- Challenge prompts
- Exit criteria

## How to run these phases

Start by reading anything that already exists (repo, docs, links, connected tools). Then open with one broad, easy question, not a form. Good openers:

- New project: "In a sentence or two, what are you trying to build, and what made you want to build it?"
- New feature: "What feature, and what's happening today in the product that makes you want it?"

Then work the banks below in order of what is still unclear. Keep rounds to 3 to 5 questions. Research between rounds (see prior-art questions) so later questions are sharper.

## Phase 1 question bank

Format: **ID · topic** — *Ask* / *Why* / *Probe or default*. Rewrite each *Ask* in the user's own terms.

### Intent
- **D1 · Origin and intent** — *Ask:* "What triggered this? Is it a pain someone feels today, an opportunity you spotted, a mandate from above, or exploration?" *Why:* The origin predicts commitment, constraints and what "success" means. A mandate behaves differently from a pain. *Probe:* "Who asked for it first? What did they actually say?"
- **D2 · New vs. existing** — *Ask:* "Is this a brand-new product, or a feature inside something that already exists? If existing, what does it do today?" *Why:* Features carry integration, regression and consistency constraints; new products carry go-to-market and foundation costs. *Probe:* For features, ask for the repo/docs and read them before continuing.
- **D3 · Personal stake** — *Ask:* "What does it mean for you if this works? If it fails?" *Why:* Reveals the real success criterion and risk appetite (promotion, startup survival, learning project, client deliverable).

### Problem definition
- **D4 · The problem in one sentence** — *Ask:* "Complete this: *[Who]* struggles to *[do what]* because *[why]*, which costs them *[what]*." *Why:* Forces a problem statement instead of a solution statement. *Probe:* If they answer with a solution ("we need a chatbot"), ask "what would the chatbot let them do that they can't do now?"
- **D5 · Current workaround** — *Ask:* "How do people handle this today? Walk me through the last time it happened." *Why:* A concrete story beats an abstraction, exposes the real workflow, and shows the baseline you must beat. *Probe:* "Who was involved, how long did it take, what went wrong?"
- **D6 · Frequency and severity** — *Ask:* "How often does it happen, to how many people, and what does one occurrence cost in time, money, risk or frustration?" *Why:* Sizes the problem. A rare, cheap pain does not justify an AI build. *Default:* If unknown, ask for a rough guess and log it as an assumption with a plan to measure.
- **D7 · Cost of doing nothing** — *Ask:* "If we build nothing for 12 months, what happens? Who notices first?" *Why:* The strongest test of whether the problem is real.
- **D8 · Evidence** — *Ask:* "What evidence do you have: data, tickets, complaints, interviews, lost deals, workarounds people built?" *Why:* Separates conviction from validation. *Probe:* "Could we get 3 people who feel this to talk to us?" Offer to draft an interview guide.
- **D9 · Why now** — *Ask:* "What changed that makes this possible or urgent now?" *Why:* Weak "why now" often means weak priority.

### Is it actually worth solving (the back-and-forth)
Run this as a conversation. Summarise your current view honestly after D4 to D9, then:
- **D10 · Value test** — "On a scale of 'nice to have' to 'hair on fire', where does this sit for the people affected? What would they stop doing to make room for it?"
- **D11 · Why AI** — *Ask:* "What is the simplest non-AI solution (a form, a rule, a spreadsheet, a better process, an existing tool)? Why is it not enough?" *Why:* AI adds cost, non-determinism and risk. It must earn its place. *Outcome:* Record as a D- decision: "AI is warranted because…" or "start without AI".
- **D12 · Scope and boundaries** — *Ask:* "What is definitely in the first version? What is definitely out? What would you be tempted to add that we should resist?" *Why:* Scope creep is the top plan-killer. *Default:* Propose a "smallest valuable slice" and let them accept or expand.
- **D13 · Size of the prize** — *Ask:* "If this works perfectly, what is the value: hours saved, revenue, risk avoided, users reached?" *Why:* Gives the cost-benefit frame used in Phase 3 cost discussions. *Probe:* Ask for a rough number; compute a back-of-envelope together.
- **D14 · Kill criteria** — *Ask:* "What result after a pilot would make you stop or change direction?" *Why:* Pre-committed stop rules prevent sunk-cost momentum.

### Prior art research (do this yourself, then discuss)
Run separate web searches for each of these and write notes to `docs/research/prior-art-YYYY-MM-DD.md`:
1. Direct competitors / products solving the same problem.
2. Adjacent products and whether big platforms (a CRM, ERP, or office-suite vendor) already ship it as a feature.
3. Open-source projects, libraries, and reference architectures.
4. Published case studies, post-mortems, or benchmarks (what worked, what failed).
5. Regulation, standards or industry guidance that affect it.
6. Current model/vendor options and indicative costs (never from memory).

Then discuss, as a conversation, not a data dump:
- **D15 · What exists** — "Here's what I found… Which of these have you seen or used?"
- **D16 · Build / buy / adopt** — "Could you adopt X, extend Y, or does your case differ enough to build? What is the differentiator?" *Why:* Most enterprise AI value is in integration and data, not the model. *Outcome:* Record the build/buy/adopt decision with reasoning.
- **D17 · How others did it** — Share 2 to 3 approaches you found and the trade-offs. "Which resembles what you imagined?"

### Impact
- **D18 · If a feature: impact on the product** — *Ask:* "Which existing flows, metrics, users, support load or revenue lines does this touch? Could it cannibalise or confuse anything?" *Why:* Features can quietly break coherence or add maintenance cost. *Probe:* Read the code or docs to find touch points; list them.
- **D19 · If a new product: impact on the business** — *Ask:* "How does this fit your business model, team capacity and roadmap? What does it displace?"
- **D20 · Impact on the people using it** — *Ask:* "Who changes how they work? What do they gain, what do they lose (status, control, jobs, autonomy)? Who might resist?" *Why:* Adoption fails more often from people than from technology.
- **D21 · Second-order effects** — "If this succeeds, what new problems does it create (more volume, new expectations, new risks)?"

## Phase 2 question bank

### Users and stakeholders
- **U1 · Primary user** — "Describe the main person who will use it. Role, skills, tools they use now, how often, on what device, under what pressure." *Probe:* Name a real person or role; avoid "everyone".
- **U2 · Other roles** — "Who else is touched: admins, approvers, reviewers, customers on the other end, support, compliance, IT?" Build a role list for the PRD and for access control later.
- **U3 · Buyer vs. user vs. affected** — "Who pays, who uses, who is affected without choosing? Do their goals conflict?" *Why:* Enterprise deals die when the buyer's and the user's incentives differ.
- **U4 · Jobs to be done** — "When [situation], they want to [motivation] so they can [outcome]." Capture 3 to 5.
- **U5 · Trust and tech-comfort** — "How do they feel about AI making suggestions in this task? What would make them trust or distrust it?" *Feeds:* explainability and human-in-the-loop design.
- **U6 · Change management** — "Who needs training, who needs to sign off, and what happens to the old process?" (Enterprise tier.)

### Business context
- **B1 · Success metrics** — "What 1 to 3 numbers would prove it worked? Current baseline? Target? By when?" *Default:* Propose a primary metric (outcome), a guardrail metric (what must not get worse), and an adoption metric.
- **B2 · Budget and cost envelope** — "What are you comfortable spending on build, and per month to run (infra, model usage)? Is there a cost-per-use ceiling?" *Why:* Drives model choice, caching and architecture. *Default:* Ask for an order of magnitude and compute a rough cost model in Phase 3.
- **B3 · Timeline and team** — "Who builds it, how many people, what skills, by when? Is there a hard date (demo, contract, regulation)?" *Default:* Assume a small team and phased delivery.
- **B4 · Constraints** — "Anything fixed: required cloud/vendor, existing stack, data that cannot leave a region, languages to support, devices, accessibility, existing contracts?"
- **B5 · Compliance and ethics** — start the light Compliance Compass reading here (`compliance-compass.md`: CC1 to CC5), because location and data type can change the architecture. Original prompt: "Is the data personal, financial, health, legal, children's, or confidential? Which regulations or internal policies apply? Any decisions about people (hiring, credit, pricing) where bias or fairness matters?" *Why:* Changes architecture early. (Detailed in Phase 7.)
- **B6 · Stakeholders and decision rights** — "Who must say yes? Who can say no? Who is the single owner?" Record an owner for the PRD.
- **B7 · Commercial model** — "Is this internal, sold to customers, or both? Per seat, per usage, or bundled?" *Why:* Affects tenancy, metering and unit economics.
- **B8 · First release story** — "If you could demo one end-to-end story in 4 weeks, what is it?" Gives the walking-skeleton milestone.

## Challenge prompts (use when answers are thin)

- "If I asked five people affected by this, would they all describe the problem the same way?"
- "What would a skeptical CFO say about the value?"
- "What would make this a bad idea?"
- "What is the cheapest experiment that would tell us if we are right?"
- "Is this a problem of missing information, missing decisions, missing time, or missing trust? AI helps with some of these far more than others."
- "You described a solution. What is the underlying need?"

## Cross-questions for these phases

- "You said the problem happens daily to 200 people. What does the data show, and who counted?"
- "Who benefits and who loses if this works? Have the losers been heard?"
- "If the best non-AI version captured 70% of the value, would you still build the AI one? What does the last 30% cost?"
- "Your success metric is X. Which part of that movement could come from something other than this product?"
- "What would a competitor or platform vendor need to do to make this irrelevant in a year?"
- "You said budget is tight and scope is large. Which feature is cut first?"
- "Is the person who owns the problem the same person who will pay for the solution, and the same who will use it?"
- "What is the evidence that people will change their habits for this?"

## Exit criteria

- [ ] Problem statement written and the user agrees it is accurate (✅).
- [ ] At least one source of evidence, or an explicit plan and owner to gather it.
- [ ] Size of problem estimated (even roughly), with confidence label.
- [ ] "Why AI" answered, including the best non-AI alternative.
- [ ] Prior art researched with sources; build/buy/adopt decision recorded.
- [ ] Scope in/out, first release story, and kill criteria stated.
- [ ] Impact on the product or business and on affected people described.
- [ ] Primary user, other roles, success metrics, cost envelope, constraints captured.
- [ ] Go / narrow / no-go decision recorded as D-001.
