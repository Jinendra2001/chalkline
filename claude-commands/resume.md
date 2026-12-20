---
description: "Chalkline: resume an existing blueprint and report what changed"
argument-hint: "[optional: what you want to work on]"
---

First load the Chalkline skill with the Skill tool (`chalkline:chalkline`) and follow it; its reference files are in `${CLAUDE_PLUGIN_ROOT}/skills/chalkline/references/`.

If only an Instant brief exists in chat or `docs/instant-plan.md`, follow the Instant continuation rules and stop unless the user requested a deeper plan. For an existing blueprint, read `docs/00-context.md` (and `docs/INDEX.md` first if it exists; then run `blueprint_index.py diff`), run `evidence_log.py verify` if the evidence log exists, summarise where things stand and what is stale, then continue from the open items. Use the project's `tools/chalkline/` copy of the scripts when it exists.

Focus, if given: $ARGUMENTS
