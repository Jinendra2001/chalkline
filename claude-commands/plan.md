---
description: "Chalkline: full guided planning for an AI product, feature, agent or RAG system"
argument-hint: "[your idea, or the feature to add]"
---

First load the Chalkline skill with the Skill tool (`chalkline:chalkline`) and follow it; its reference files are in `${CLAUDE_PLUGIN_ROOT}/skills/chalkline/references/`.

Start at Step 0: detect the work mode and collaboration mode, propose a depth tier and time budget, scaffold `docs/00-context.md`, `docs/15-evidence-and-validation-log.md` and `docs/17-decision-log.md`, then work through the phases.

What the user wants to plan: $ARGUMENTS

If nothing was given, ask what they want to build, in one line.
