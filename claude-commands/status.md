---
description: "Chalkline: show where the plan stands, what needs your OK, and what is next"
---

First load the Chalkline skill with the Skill tool (`chalkline:chalkline`) and follow it; its reference files are in `${CLAUDE_PLUGIN_ROOT}/skills/chalkline/references/`.

Keep this request read-only. If only an Instant brief exists, report its decision, biggest unknown and next action, then stop. If there is no plan, say so and stop. For a blueprint, read `docs/00-context.md`, `docs/17-decision-log.md`, the summary (section 0) of `docs/15-evidence-and-validation-log.md`, and `docs/INDEX.md` if present. Show the clarity table, the decision digest with everything pending the user's OK, open waivers, the weakest evidence behind the biggest decision, and the next three steps. Do not start new questions unless the user asks.

$ARGUMENTS
