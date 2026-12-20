# Compliance Compass

**Purpose:** work out which laws, standards and contractual obligations apply to *this* project, for *whoever* is using the skill, wherever they are. Compliance depends on the people whose data is touched, the data itself, where it is stored and processed, who the organisation is, and what the AI does. It is a discovery problem solved per project with evidence, not a fixed checklist for one country.

**Produces:** `docs/16-compliance-profile.md`; requirements into `02` (NFR), controls into `08`, retention into `06`, policy packs into `10`, regions into `13`, risks into `12`, sources into `15`. Proposed regime cards for the team library (see `team-library/README.md`).

## Contents
- Principles
- The five axes
- Process
- Question bank
- Fallbacks when jurisdiction is unknown or broad
- Compliance as configuration (policy packs)
- Regime cards and the team library
- Search starting points (not facts)
- Cross-questions
- Honesty rules
- Exit criteria

## Principles

1. **Never assume a jurisdiction.** Do not infer it from where the user seems to be, their language, or their company name. Ask. The same skill is used by teams in many countries, and one product often serves several.
2. **Evidence, not memory.** Laws change, get amended, and have staged effective dates. Every regime-specific statement comes from a primary source you fetched, with an evidence-log ID and a "last verified" date. Never state obligations, thresholds, penalties or deadlines from memory.
3. **Negative findings need evidence too.** "GDPR does not apply" or "HIPAA does not apply" is a claim with a reason, an evidence ID, and a reviewer.
4. **Never say "compliant".** Say "designed to support X; requires review by qualified counsel". You are not a lawyer.
5. **Design for change.** Make jurisdiction a configuration and a documentation exercise, not a rewrite (baseline plus policy packs, below).
6. **Start early, finish late.** A light reading in Phase 2 (it can change architecture), the full compass in Phase 7, region and contract checks in Phase 9, and a re-verification before launch.

## The five axes

Read the compass along all five; each can trigger different regimes.

| Axis | Question it answers | Examples of what it triggers |
|---|---|---|
| **1. Who (data subjects and users)** | Where do the people live, and who are they? | Rules that follow the person (their country or state), consumer vs. employee, children, patients, professionals |
| **2. What (data)** | What categories of data are touched? | Personal data, special or sensitive categories (health, biometric, financial, children's, precise location, government ID, beliefs), payment card data, confidential business data, regulated records |
| **3. Where (flows and processing)** | Where is data stored, processed and accessed from? | Residency and transfer rules, sub-processor obligations, model-provider regions, remote staff access, government access risks |
| **4. Who we are** | Where is the organisation, what sector, what role? | Incorporation and establishment rules, sector regulators, controller-vs-processor-type duties, size-based thresholds, flow-down obligations from customers |
| **5. What the AI does** | How does the AI affect people? | Automated decisions, profiling, high-impact domains (employment, credit, insurance, education, essential services, health), disclosure that people are talking to AI, labelling of generated content, biometrics or emotion inference, transparency, human oversight, risk assessments |

## Process

1. **Compass interview** (below): 3 to 5 questions per round, plain language. Record answers as U- entries.
2. **Check the team library first.** If `references/team-library/regimes/` has cards that match the reading, use them. Read the card's "last verified" date.
   - Verified within 90 days and before launch: use it, and re-check the "key obligations" and "effective dates" fields with a quick fetch if the project is high stakes.
   - Older, or marked unverified: treat as a lead, not a fact; re-verify.
3. **Research the gaps.** For each candidate regime not in the library, search for the official source (legislation text, regulator guidance, standards body), fetch and read the relevant parts, and log E- entries. Prefer regulator and government sites. Separate searches per regime.
4. **Build the regime register** in `16`: for each candidate, status (*applies / likely applies / might apply / does not apply (reason) / unknown*), why it was triggered (which axis), evidence IDs, last verified, whether legal review is needed, owner.
5. **Derive requirements.** Turn obligations into engineering and process requirements: lawful-basis and consent tracking, notices, access/correction/deletion/export, retention, residency, records, impact assessments, breach notification, vendor contracts, human review, transparency, logging. Give each an ID (NFR- or FR-) and link it to `02`, `08`, `06`, `10`, `13`, with tests in `09`.
6. **Tag the data-flow diagram with jurisdictions** (below) and create the sub-processor and cross-border registers.
7. **Flag what needs a lawyer.** Maintain a legal-review log: item, why, who, status. Do not hide uncertainty.
8. **Re-verify** on a schedule (90 days, and before launch) and on triggers: new country or customer type, new data category, new feature using AI for decisions, new vendor or model provider region, a regulatory announcement, an incident.
9. **Propose cards.** For every regime you researched, write or update a regime card in the project (`docs/compliance/regimes/<id>.md`) so the user can contribute it to the team library by pull request.

## Question bank

Rewrite in the user's terms. Ask only what is unanswered.

- **CC1 · People and places** — "Who are the people whose data or behaviour this touches (customers, their customers, employees, applicants, patients, students), and which countries do they live in? If the US, which states?" *Why:* many regimes follow the person, not the company.
- **CC2 · Future reach** — "Where do you realistically expect users or customers in the next 12 to 24 months? Is sign-up open to anyone, or restricted?" *Why:* "open to anyone" usually means the strictest-region rules matter. *Default:* design for the broadest realistic scope.
- **CC3 · The organisation** — "Where is the organisation registered and where does the team (including contractors and support staff) work?" 
- **CC4 · Data categories** — "List the data: names, emails, IDs, financial, health, biometrics, location, content users type or upload. Anything sensitive? Anything about children or other vulnerable people?" *Probe:* "What about prompts users type, uploaded files, logs and analytics? Those count."
- **CC4b · Ages and thresholds** — "What are the actual ages of your users? Under 13, 13 to 15, 16 to 17, 18 and over?" *Why:* age thresholds differ by regime and region, so a mixed-age audience can fall under different rules at different ages. Research each regime's age threshold from its primary source (never from memory), map each age band to regimes in the register, and ask how age will be established (self-declaration, parent-created account, verification) and what data that itself collects. For education products, check whether school or education-specific exemptions exist and whether they cover a direct-to-consumer service; treat that as a counsel question, not an assumption.
- **CC5 · Flows and locations** — "Where will data be stored and processed (cloud and regions)? Which vendors see it (model providers, analytics, email, support tools)? Does anyone access production from another country?" 
- **CC6 · Role** — "Do you decide why and how the data is used, do you process it on behalf of customers, or both?" *Why:* duties and contracts differ.
- **CC7 · Sector** — "Is this in or near a regulated sector: finance, insurance, health, telecom, education, government, employment, critical infrastructure? Are your customers in one?" *Why:* sector rules and customer flow-down obligations.
- **CC8 · Decisions about people** — "Does the AI make, recommend or influence decisions about people (hiring, credit, pricing, benefits, access, health, discipline)? Is a human involved, and can the person challenge the outcome?" 
- **CC9 · AI interaction and content** — "Do people interact with the AI directly? Does it generate content that others will see? Does it use biometrics, voice, faces, or infer emotions or traits?" 
- **CC10 · What customers will demand** — "If customers are businesses: what will their security and procurement teams ask for (SOC 2, ISO 27001, data-processing agreements, residency, pen tests, AI governance questionnaires)? By when?" 
- **CC11 · Legal support** — "Who is your legal counsel or compliance owner? Who signs off? Is there a data protection officer or equivalent?" 
- **CC12 · Records and deletion** — "What must we be able to show to a regulator or customer later (logs, consent, decisions)? What must we delete, and how fast?" 
- **CC13 · Incidents** — "If something goes wrong, who must be told, and within what time?" (Verify per regime; do not recall deadlines.)
- **CC14 · Marketing and tracking** — "Do you contact people (email, SMS, push) or track them (cookies, analytics, device IDs)?" 
- **CC15 · IP and content** — "Do you train or fine-tune on third-party data? Do outputs or inputs raise copyright, licence or confidentiality questions? Which model and open-source licences apply?" 
- **CC16 · Trade controls and public sector** — "Any restricted countries or customers, export considerations, or public-sector procurement requirements (accessibility, data sovereignty)?" 

## Fallbacks when jurisdiction is unknown or broad

If the user does not know, says "everywhere", or cannot yet say:

- **Highest-water-mark baseline.** Design to a strict common set of privacy-by-design controls so any regime is a configuration and documentation step later: data minimisation and purpose limitation; recorded lawful basis or consent with versioned text; access, correction, deletion and export across all stores (including embeddings, caches, logs); retention schedule; encryption; audit logging; vendor and sub-processor register with contracts; transparency notices; human review for consequential decisions; impact-assessment records; breach-response procedure; configurable data residency. Label it a baseline, not a legal conclusion, and note its cost honestly.
- **Narrow the launch.** Offer to restrict the first release to known regions or customer types while the picture is clarified; record it as a decision.
- **Log the unknowns** as Q- items with owners and "needed by" milestones, and as risks.

## Compliance as configuration (policy packs)

Make the things that vary by jurisdiction or tenant data, not code. A **policy pack** is a versioned configuration bundle selected per tenant or region. Typical fields:

| Field | Examples |
|---|---|
| Residency | allowed storage and processing regions; allowed model providers and regions |
| Retention | periods per data class; deletion SLAs |
| Consent and notices | text, versions, languages, required checkpoints |
| Logging | redaction level, content retention on/off |
| Human oversight | which decision types require review; override and appeal path |
| Disclosures | "you are talking to AI" text, generated-content labels |
| Data-subject requests | channels, SLAs, identity checks |
| Incident | contacts, notification templates |
| Features | which AI features are enabled in the region |

Record the schema in `16` and `10`; enforce it in the AI gateway, retrieval, logging and deployment. Test per pack (`09`).

## Jurisdiction-tagged data-flow map

Take the data-flow diagram from `05` and add, for each store and flow: data classes, the jurisdictions of the people involved, where it is processed, and the vendor. Highlight every arrow that crosses a border or reaches a sub-processor. Produce two registers in `16`: **cross-border transfers** (from, to, data, mechanism and its evidence ID, owner) and **sub-processors** (vendor, purpose, data, region, contract status, terms evidence ID).

## Regime cards and the team library

A **regime card** is a short, dated, sourced summary of one law, standard or contractual regime (template: `team-library/regimes/_TEMPLATE.md`). It records triggers, key obligations (summarised in your own words, with source links), engineering implications, AI-specific provisions, effective dates and status, last verified date, who verified, and confidence.

Cards are what make the team smarter over time: the first project to research a regime writes the card; later projects reuse and re-verify it; counsel can review and mark it. They live in the skill's `team-library/regimes/` (maintained on GitHub by pull request), and each project keeps its own working copies in `docs/compliance/regimes/`. The index is `team-library/regimes/INDEX.md`.

Card status values: `unverified` (a lead), `researched` (primary source read, no legal review), `counsel-reviewed` (reviewed by a named qualified person on a date). Never present a card as authoritative beyond its status and date.

## Search starting points (not facts)

These are **names to search for**, to be confirmed against current primary sources. Scope, status, thresholds and effective dates must be verified; some are amended or staged. Also search for the user's own jurisdiction even if it is not listed.

- **Data protection and privacy (general):** EU and EEA GDPR and ePrivacy rules; UK GDPR and Data Protection Act; US state privacy laws (and federal sector laws); Canada (federal and provincial); India's DPDP Act and its rules; Singapore PDPA; Japan APPI; South Korea PIPA; China PIPL and related data laws; Hong Kong PDPO; Australia Privacy Act; New Zealand Privacy Act; Brazil LGPD; Mexico, Argentina, Chile and Colombia national laws; UAE and Saudi Arabia national laws and free-zone regimes; Turkey KVKK; South Africa POPIA; Nigeria, Kenya and Egypt data protection laws.
- **AI-specific rules and frameworks:** the EU AI Act; AI and automated-decision rules emerging in other countries and US states; regulator guidance on AI in finance, health, employment; NIST AI Risk Management Framework; ISO/IEC 42001; OECD AI principles.
- **Sector regimes (examples to check by sector):** health data and medical-device or clinical-software rules; payment card security standards; banking, securities and insurance regulator guidance (including model-risk and outsourcing/cloud rules); telecom rules; student and children's privacy rules; employment and anti-discrimination rules for automated hiring; consumer protection and advertising rules for AI claims; critical-infrastructure and operational-resilience rules (EU NIS2 and DORA are examples).
- **Security and assurance standards customers ask for:** SOC 2, ISO/IEC 27001 and 27701, CSA STAR, NIST Cybersecurity Framework, penetration-test and vendor-risk questionnaires.
- **Content and IP:** copyright and database rights, text-and-data-mining rules, model and open-source licence terms.
- **Trade and public sector:** export controls and sanctions, encryption export rules, public-sector procurement, accessibility regulations.

## Cross-questions

- "You said only your home market for now. Is sign-up open to anyone? Will any customer's employees or end customers be elsewhere?"
- "Which regime did you decide does not apply, and what is your evidence? Who confirmed it?"
- "Your model provider processes data outside the region. What covers that transfer, and who checked the contract?"
- "You are processing on behalf of customers. Do their contracts restrict sub-processors, regions or model use?"
- "You said no personal data. What about what users type into prompts, uploaded files, logs and analytics?"
- "Where will your support engineers be sitting when they access production?"
- "If a person asks you to delete everything about them, show me every place it lives, including embeddings, caches, logs and backups."
- "Which decision here could materially affect a person, and what is their route to a human?"
- "When was each regime card last verified, and what would change it before launch?"

## Honesty rules

- Not legal advice. Say so once, clearly, in `16`, and repeat "needs legal review" where it applies.
- No "compliant" or "certified" claims. Use "designed to support".
- Every regime-specific sentence cites an evidence-log ID; if you cannot cite, mark ❓ and add a Q-.
- Show the date: "verified on YYYY-MM-DD".
- If sources conflict or the law is changing, say so and recommend counsel.
- Keep personal or confidential details out of search queries.

## Exit criteria

- [ ] All five axes read; answers logged (U-).
- [ ] Team library checked; each used card's age noted.
- [ ] Regime register complete, with status, trigger axis, evidence IDs, last-verified date and legal-review flag; negative findings justified.
- [ ] Obligations mapped to requirement IDs, controls and tests.
- [ ] Jurisdiction-tagged data-flow map, cross-border register and sub-processor register drafted.
- [ ] Baseline defined (if jurisdiction unknown or broad) and policy-pack schema drafted.
- [ ] Legal-review log started; owners and dates set.
- [ ] Recheck schedule set (90 days and pre-launch); proposed regime cards written.
