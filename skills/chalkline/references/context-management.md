# Context Management: the Context Tree

**Problem:** a full blueprint is 16+ documents and grows with every feature, decision and piece of evidence. Loading all of it into an AI's context is slow, expensive, and eventually impossible; loading too little means missing a dependency. Meanwhile several people edit the files, and nobody knows which summaries or dependent sections went stale after a change.

**Solution:** a **Context Tree**: four small layers, implemented by `scripts/blueprint_index.py` (Python standard library only, no network access).

## Contents
- What a Merkle tree does here, and what it does not
- The four layers
- Commands
- Workflows
- Loading policy
- Conventions that make it work
- Sharding and archiving
- If you cannot run code
- Working in a team on GitHub
- Limits and honesty

## What a Merkle tree does here, and what it does not

A Merkle tree gives every part of the blueprint a fingerprint (a hash) built from the fingerprints of its children:

```mermaid
flowchart TB
    R["Root hash (whole blueprint)"] --> D1["02-prd.md hash"]
    R --> D2["05-system-design.md hash"]
    R --> D3["15-evidence-log.md hash"]
    D1 --> S1["Section 6 hash"]
    D1 --> S2["Section 7 hash"]
    S1 --> L1["leaf: FR table text"]
```

- A **leaf** is one section's own text. A **parent** hash combines its own text and its children's hashes. The **root** summarises everything.
- **Change anywhere changes the root.** Comparing two trees finds exactly which sections differ by walking down only the branches whose hashes differ. For a 1.2-million-token blueprint, a one-line edit shows up as one changed section in under a second (tested).
- It also gives **cheap integrity checks**: CI can confirm in a second that the generated index matches the files, and the evidence log can be checked as append-only.

What it does **not** do: a hash does not know what is *relevant* to a task, and it does not understand meaning. Deciding what to load needs the other layers (reference graph, summaries, packing). The tree answers "what changed, and where?"; the rest answers "what do I need?".

## The four layers

1. **Merkle tree (change detection).** Sections (split by Markdown headings, ignoring code fences) → documents → root. Whitespace and line endings are normalised, so Windows and Linux teammates get identical hashes.
2. **ID graph (dependencies).** The script finds IDs such as `FR-12`, `NFR-3`, `D-004`, `A-002`, `Q-007`, `R-003`, `T-05`, `E-017`, `ADR-004` in the text. Multi-letter prefixes take 1 to 4 digits; single-letter prefixes take 2 to 4 (so `W-2` or `E-2` in prose are not IDs; the helper always writes three digits). An ID is **defined** where it opens a row of a table whose first column is headed `ID`, a heading, or a list item, and **referenced** wherever else it appears (so a table headed "Evidence ids" or "Decision (D- id)" only references). A row that holds only an ID (a template starter row) is a **placeholder**, not a definition; `lint` also reports IDs defined in more than one place. HTML comments are ignored, and a doc can exclude look-alikes with `<!-- ids:ignore C-130 -->`. So the tool can say: "FR-12 is defined in `02-prd.md#6-functional-requirements` and referenced in these 9 sections", flag **dangling** references (an ID defined nowhere) and **orphans** (defined, never referenced), and compute **impact**: if FR-12's defining section changed, which other sections cite it and need re-checking.
3. **Summaries and INDEX (navigation).** Each document opens with a `> 3-line summary:` line. The script copies it into the generated `docs/INDEX.md` with token sizes, hashes, an ID registry and an outline. A document whose content changed but whose summary line did not is flagged "summary may be stale" until someone reviews it and runs `ack`.
4. **Pack (loading recipes).** `pack FR-12 --budget 6000` assembles a bundle: the defining section, the sections that cite it, and (one hop) the definitions of IDs those sections cite, filling a token budget and reporting what was left out.

## Commands

Run from the project root; `--docs` defaults to `docs`.

```bash
python scripts/blueprint_index.py update                 # rebuild manifest + INDEX.md, report changes
python scripts/blueprint_index.py diff                   # what changed, what is impacted, which summaries are stale
python scripts/blueprint_index.py check [--strict]       # for CI: exit 1 if index is out of date (strict: also stale summaries)
python scripts/blueprint_index.py check --base origin/main   # also compare every evidence entry with git history
python scripts/blueprint_index.py ack 02-prd.md          # mark a doc's summary as reviewed
python scripts/blueprint_index.py impact FR-12 D-004     # where defined, where referenced, dangling/orphan
python scripts/blueprint_index.py show 02-prd.md#6-functional-requirements [--own]
python scripts/blueprint_index.py pack FR-12 --budget 6000 [--hops 1]
python scripts/blueprint_index.py pack 05-system-design.md --budget 3000
python scripts/blueprint_index.py stats                  # tokens per doc, splitting hints
python scripts/blueprint_index.py lint [--fail-on-dangling]   # dangling IDs, references to unfilled placeholders, orphans
python scripts/blueprint_index.py update --accept-edits --reason "..."   # a PERSON accepts an edit; recorded in manifest and INDEX
python scripts/evidence_log.py verify                     # check the evidence log's seals (no manifest needed)
```

When the skill is installed, the scripts live in `<skill folder>/scripts/`. Project repos get a copy in `tools/chalkline/` (`python tools/install.py --wire <project>` from the Chalkline repo) so CI and teammates can run them without the skill.

Generated files: `docs/.blueprint/manifest.json` and `docs/INDEX.md`. They are deterministic (no timestamps), so they diff cleanly and CI can check them exactly. Never edit them by hand.

**Append-only evidence log: three layers.** For files whose path contains `evidence-and-validation-log`:
1. **Seals (in the file).** `evidence_log.py add` gives every entry a Seal chained to the previous entry. `evidence_log.py verify` finds an edited, inserted or deleted row from the file alone, and `add` refuses to append to a broken log.
2. **Manifest.** `update` tracks a content hash of every filled entry (whitespace and the Seal column ignored, so a Markdown formatter cannot trigger it). An edited or removed entry makes `update` refuse (exit 2) and `check` fail.
3. **Git.** Inside a git work tree `update` also compares entries with `HEAD`, and `check --base origin/main` in CI compares them with the target branch, so deleting or regenerating the manifest cannot hide an edit.
The fix is always the same: restore the row and append a new entry that corrects or supersedes it. `update --accept-edits --reason "..."` and `evidence_log.py reseal` exist for exceptions a **person** approves; both leave a permanent, visible record (INDEX.md and an L- entry). Never run them on your own initiative.

## Workflows

**After finishing a phase (every tier above Spark):**
1. Update the docs and the evidence log.
2. `update`, read the report, and open every section listed under *Impacted*; fix or confirm.
3. For each doc listed as having a stale summary, re-read its summary line, correct it if needed, then `ack <doc>`.
4. Log the run as a VAL- entry (consistency check) with the root hash.

**Resuming a project (new session, new person, new week):**
1. Read `AGENTS.md` (Claude Code loads it through `CLAUDE.md`) and `docs/INDEX.md` (a few thousand tokens), then `00-context.md`.
2. Run `diff`. If the tree changed since the last recorded root hash, find out what and why (git log), and read only those sections.
3. Load by need (policy below). Do not re-read the whole blueprint.

**Before implementing a task (for Claude Code or a developer):**
1. Pick the requirement or task ID.
2. `pack <ID> --budget 6000`. This gives the requirement, the components, data, tests and decisions that cite it.
3. If the pack reports omitted sections that look important, raise the budget or `show` them.

**Before merging or releasing:**
1. `check --strict` in CI.
2. Review the INDEX diff in the pull request; it is a readable summary of what the change touched.

**After a merge conflict in generated files:** resolve the real Markdown conflicts first, then run `update` to regenerate `manifest.json` and `INDEX.md`; do not hand-merge them.

## Loading policy

| Level | What | Typical size | When |
|---|---|---|---|
| **L0** | `AGENTS.md` (via `CLAUDE.md`) + `INDEX.md` | 3 to 6k tokens | Always, at the start |
| **L1** | `00-context.md` + the 3-line summaries and outline | 2 to 4k | Resume, planning, status |
| **L2** | A `pack` bundle or `show` of single sections | 3 to 8k | Implementing or reviewing a specific requirement, decision, threat or test |
| **L3** | A whole document | 2 to 20k | Only when working on that document itself |
| **Never wholesale** | The evidence log, ADR folder, session log history | grows without bound | Look up by ID or `pack E-017` |

Budget rule of thumb: keep the working set under roughly a quarter to a third of the model's context window, so there is room for the code and the conversation.

## Conventions that make it work

- **Stable headings.** A section's identity is its heading text. Renaming it looks like a delete plus an add; prefer stable names and rely on IDs for cross-references.
- **IDs in the first cell** of table rows (or at the start of headings and list items) where something is *defined*; cite IDs everywhere else instead of copying text. One source of truth, many references.
- **One idea per `##` section**, ideally under about 1,500 tokens. Big sections cannot be packed cleanly.
- **Summary line on every doc:** `> 3-line summary: a · b · c`.
- **Reference by ID, not by prose** ("see D-004", not "as decided earlier").
- **Do not put secrets or restricted data** in docs; the index copies summaries and ID names into `INDEX.md`.

## Sharding and archiving

- **Large documents (over about 8,000 tokens; `stats` flags them):** convert to a folder with an `index.md` and one file per area, keeping the number prefix (`02-prd/index.md`, `02-prd/checkout.md`, `02-prd/admin.md`). The tree handles folders naturally. Each part keeps its own summary line.
- **Feature work:** put it under `docs/features/<name>/` (see `work-modes.md`) and link from the root docs, so the main files stay small.
- **Session log in `00-context.md`:** roll entries older than about 20 into `docs/archive/session-log-YYYY.md`; keep the last 10 visible.
- **Closed items:** move resolved Q-, expired A-, closed R- rows to `docs/archive/ledger-closed.md` and leave the IDs resolvable (the archive is indexed too).
- **Evidence log:** shard by quarter into `docs/15-evidence-and-validation-log/2026-Q4.md` with an `index.md` summary (move the old file's content into the first shard and delete the file). The folder name keeps the append-only protection; `evidence_log.py` verifies every shard, adds new entries to the newest shard (by file name), and keeps IDs unique across shards.
- **ADRs:** one file each; superseded ones keep their status line and stay in place.

## If you cannot run code

Some environments (chat-only) cannot run the script. Fall back to a manual index:
- Maintain `docs/INDEX.md` by hand: one row per doc with the 3-line summary, an "updated" date and an approximate size, plus an ID registry (which doc defines which ID range).
- After each change, list in `00-context.md` which IDs changed and which docs cite them; re-check those.
- Load by summary first, then single sections; never the whole set.
Tell the user the limitation, and that running the script in Claude Code, a code-execution-enabled chat, or CI gives exact answers.

## Working in a team on GitHub

- Commit `docs/.blueprint/manifest.json` and `docs/INDEX.md`. Add the CI workflow from `assets/ci/chalkline-check.yml` so pull requests fail when the index is stale, an evidence entry differs from the target branch, a seal is broken, or (optionally, strict) summaries were not reviewed. Edits accepted in a PR are printed for the reviewer.
- Add `docs/` to CODEOWNERS so the owners of each area review changes to it.
- Sectioned documents reduce merge conflicts; two people editing different sections rarely collide.
- The INDEX diff in a PR is a quick, readable overview of what a change touched.
- Treat `.gitattributes` `* text=auto eol=lf` as recommended so line endings stay consistent (the hashes already normalise them).

## Limits and honesty

- A hash detects **change**, not **meaning**. A reworded sentence and a reversed decision both just "changed"; a person or the AI must read the section.
- **Stale-summary detection is a heuristic:** it flags documents whose content changed since the summary was last reviewed, not whether the summary is actually wrong.
- **ID extraction is regex-based.** Dependencies that are only described in prose, with no ID, are invisible to it. This is one reason to cite IDs.
- It is **not a security boundary on its own.** Someone with write access can rewrite a row and recompute its seal, or rewrite history in a branch. What makes that visible is `check --base` against a protected branch, required reviews (CODEOWNERS on `docs/`), and signed commits. Seals and the manifest catch mistakes and unreviewed edits early; git and review catch the rest.
- Token counts are estimates (characters ÷ 4).
- Semantic search (embeddings) is deliberately **not** included: for a structured, ID-rich blueprint the reference graph plus summaries is cheaper, deterministic and auditable. Add embeddings later only if you find that keyword and ID lookup are not enough.
