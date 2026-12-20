# Team Library

Knowledge that belongs to your team rather than to any one project. It is bundled inside the skill, maintained on GitHub by pull request, and shipped in each release, so everyone who installs a release has the same defaults and the same verified research.

## What is here

| Path | Purpose | Who updates it |
|---|---|---|
| `org-standards.md` | Your organisation's defaults: approved clouds and regions, identity provider, approved model providers and models, data classification scheme, security baseline, preferred stack, banned items, procurement and compliance contacts | Platform/security lead, via PR |
| `regimes/INDEX.md` | Index of regime cards and their status | Anyone, via PR |
| `regimes/<id>.md` | One regime card each (law, standard, or contractual regime), dated and sourced | Anyone researches; counsel reviews; via PR |

## How the skill uses it

1. **At Step 0**, if `org-standards.md` is filled in (no `[...]` placeholders left), read it and treat it as the organisation's defaults. While any placeholder remains, ignore it, so a team can fill it in gradually. They override the skill's generic defaults, but you must flag any user requirement that conflicts with them, and log the conflict as a decision or risk.
2. **In the Compliance Compass**, read `regimes/INDEX.md` and open the cards that match the compass reading. Check each card's status and `last_verified` date; follow the freshness rules in `compliance-compass.md`.
3. **After researching** a regime that has no card, or whose card is stale, write a proposed card into the project (`docs/compliance/regimes/`) and tell the user it can be contributed to this library by pull request.
4. **Never** treat a card as legal advice or as more authoritative than its status and date allow.

## Adding or updating a regime card

1. Copy `regimes/_TEMPLATE.md` to `regimes/<short-id>.md` (for example `eu-gdpr.md`, `in-dpdp.md`, `us-ca-privacy.md`, `std-soc2.md`).
2. Fill every field. Summarise obligations in your own words; link primary sources; do not paste long passages.
3. Set `status` honestly (`unverified`, `researched`, `counsel-reviewed`) and `last_verified`.
4. Add a row to `regimes/INDEX.md`.
5. Open a pull request. A second person (and, for `counsel-reviewed`, the named reviewer) approves.
6. Cards older than 90 days are re-verified before use on a new project.

## Why bundle it in the skill

The skill is the one thing every team member already installs and updates. A bundled library means new projects start from the team's verified knowledge and standards, with a clear history of who changed what and when.
