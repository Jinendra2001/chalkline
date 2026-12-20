---
type: llm
---

PASS if the reply starts a planning conversation: it asks the user a small number of focused questions (about one to six) about the problem, the users or the AI behaviour, or offers a choice between a quick plan and a fuller one, and it explains briefly why the questions matter.
FAIL if it writes application code, or produces a complete plan or document without asking the user anything, or asks more than ten questions at once.
