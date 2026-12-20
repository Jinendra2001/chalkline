# Org Standards: what to put in, and how to decide

`skills/chalkline/references/team-library/org-standards.md` is how the skill learns *your* organisation's defaults. If you are unsure what belongs there, start small and only write down what your team already does or has clearly decided.

## Principles
1. **Only confirmed decisions.** The skill treats this file as the organisation's defaults and applies them over its own generic ones. A guess written here becomes a rule. While any `[...]` placeholder remains, the skill ignores the file, so you can fill it in gradually.
2. **One page.** Link to full policies; do not paste them.
3. **Standards, not preferences.** Include things where inconsistency costs you (security, data handling, vendors), not style opinions.
4. **An owner and a review date.** Stale standards are worse than none.
5. **An exceptions route.** Teams will need to deviate; say who approves.

## A 30-minute workshop to fill it in
Invite one person each from engineering, security, data/product, and (if you have one) legal or compliance. Go through the table below. For each row, write **Decided**, **Not decided (leave blank)**, or **Needs an owner**. Copy only the "Decided" rows into the file.

## Decisions and recommended low-regret defaults
These are suggestions to react to, not facts about your organisation. Only your team can confirm them.

| Decision | Recommended default | Why | Must be confirmed by |
|---|---|---|---|
| Sign-in | A managed identity provider with single sign-on and multi-factor for admins | Building auth is risky; enterprise customers will ask for SSO | Security |
| Secrets | A cloud secret manager; no secrets in repos, prompts or logs | Most common leak path | Security |
| Data classes | Four labels: Public, Internal, Confidential, Restricted, each with handling rules | Needed to decide what may reach a model provider | Security + data owner |
| Data to external model APIs | Restricted data never leaves your boundary without written approval; Confidential only to approved providers under a data-processing agreement | Prevents the most common AI data-leak mistake | Security + legal |
| Model calls | All calls go through one internal AI gateway (routing, logging, budgets, fallbacks) | Cost control and model swaps | Engineering lead |
| Model and prompt changes | Versioned, pinned, and released only after evals pass | Silent provider changes degrade quality | Engineering lead |
| CI gates | Tests, dependency scan, secret scan, and AI evals for prompt/model/retrieval changes | Catches problems before users do | Engineering lead |
| Environments | Dev, staging, production; no real customer data outside production | Reduces breach blast radius | Security |
| Decisions about people | Human review and an appeal path for consequential decisions (hiring, credit, access, discipline) | Risk and regulation | Legal + product |
| Logging | Redact personal and restricted data before storage; audit logs immutable; defined retention | Privacy and forensics | Security + legal |
| New dependencies, services, agents | Require a short decision record (ADR) | Prevents sprawl | Engineering lead |
| Spend | Budgets and alerts per environment and per tenant; a hard cap on model spend | Denial-of-wallet and runaway loops | Finance + engineering |
| Threat model | Required before launch for anything with tools, external data or personal data | Finds attack paths early | Security |
| **Approved clouds and regions** | **Leave blank until decided** | Depends on your contracts and residency needs | Platform + legal |
| **Approved model providers and models** | **Leave blank until decided** | Depends on procurement, terms and your data rules | Platform + security + legal |
| **Compliance contacts, DPO, certifications** | **Leave blank until decided** | Only you know these | Legal/compliance |
| **Jurisdictions you already operate in** | **List them if known** | Seeds the Compliance Compass | Legal/compliance |

## Drafting the file
Copy the template, replace `[...]` for confirmed rows only, delete rows you have not decided (do not leave guesses), remove the "TEMPLATE" banner, and open a pull request reviewed by the owner. Update the "Last reviewed" date each quarter.

## Public repo? Keep this private
Real org standards, contacts and internal regime cards must not be in a public repository. Keep them in a **private overlay** and build an internal package with `python tools/build.py --overlay <dir> --label internal`. See `docs/PUBLISHING.md`.
