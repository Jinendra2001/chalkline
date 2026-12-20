---
description: "Chalkline: check whether the code still matches the blueprint"
argument-hint: "[optional: scope, e.g. a milestone or folder]"
---

First load the Chalkline skill with the Skill tool (`chalkline:chalkline`) and follow it; its reference files are in `${CLAUDE_PLUGIN_ROOT}/skills/chalkline/references/`.

Run a **drift review** (`references/drift-review.md`): run `drift_check.py` for the traceability signals (the project's `tools/chalkline/drift_check.py` when it exists, otherwise the skill's copy), review the riskiest decisions, threats and floor items against the code, and write `docs/reviews/drift-YYYY-MM-DD.md`. Record changed decisions with `supersede`; never edit old ones.

Scope, if given: $ARGUMENTS
