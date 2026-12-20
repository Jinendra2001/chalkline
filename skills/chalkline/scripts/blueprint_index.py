#!/usr/bin/env python3
"""blueprint_index.py: Merkle index, ID graph and context packer for a Chalkline blueprint (docs/).

Standard library only (Python 3.8+). No network access. Inside a git work tree it also runs the
local `git` binary, read-only (rev-parse, ls-tree, show), to compare the evidence log with
committed history. It reads Markdown under a docs directory and maintains two generated files:

  <docs>/.blueprint/manifest.json   machine-readable Merkle tree + ID graph
  <docs>/INDEX.md                   short human/LLM-readable map with summaries

Why: as a blueprint grows, loading every file into an AI's context is wasteful. The Merkle tree
says exactly which sections changed; the ID graph (FR-12, D-004, E-017 ...) says which other
sections depend on them; `pack` assembles a small, relevant bundle under a token budget.

Commands:
  update [--accept-edits --reason TEXT]
                rebuild manifest + INDEX.md and report what changed. Refuses (exit 2) when an
                existing evidence-log entry was edited or removed, compared with the previous
                manifest and, inside a git work tree, with HEAD. An accepted edit is recorded
                permanently in the manifest and shown in INDEX.md.
  diff          changed sections, impacted sections, stale summaries
  check [--strict] [--base REF] [--fail-on-accepted]
                exit 1 if the index is out of date or the evidence log is not append-only (CI).
                --base also compares every evidence entry with a git revision (e.g. origin/main),
                so deleting or regenerating the manifest cannot hide an edit.
  ack DOC...    mark a doc's summary as reviewed against its current content
  impact ID...  where an ID is defined and referenced
  show NODE [--own]
  pack TARGET... [--budget N] [--hops N]
  stats         token sizes per doc and splitting hints
  lint [--fail-on-dangling]
                IDs referenced but defined nowhere, references to unfilled placeholder rows,
                and requirement/decision/risk IDs that nothing refers to

IDs: multi-letter prefixes (FR-1, NFR-12, AI-3, ADR-004, VAL-002) take 1 to 4 digits; single-letter
prefixes (D-004, E-017, T-01) take 2 to 4 digits, so "W-2" or "E-2" in prose are not IDs. Text in
HTML comments is ignored, and a doc can exclude look-alikes with an ids:ignore comment such as
<!-- ids:ignore C-130 S-300 -->. Only tables whose first column is headed "ID" define IDs (and only
their rows are tracked as append-only); a row there holding only the ID is a placeholder.
"""
import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

__version__ = "2.1.0"
MANIFEST_VERSION = 2
MANIFEST_REL = Path(".blueprint") / "manifest.json"
INDEX_NAME = "INDEX.md"
SPLIT_HINT_TOKENS = 8000
APPEND_ONLY_HINT = "evidence-and-validation-log"

ID_PATTERN = r"(?:(?:NFR|FR|AI|ADR|VAL)-\d{1,4}|[DARQTSCEUVXLJW]-\d{2,4})"
ID_RE = re.compile(r"\b" + ID_PATTERN + r"\b")
ROW_ID_RE = re.compile(r"^(?:E|C|U|V|VAL|X|L)-\d{1,4}$")
DEF_TABLE_RE = re.compile(r"^\|\s*\**(" + ID_PATTERN + r")\**\s*\|")
DEF_HEAD_RE = re.compile(r"^#{1,6}\s+\**(" + ID_PATTERN + r")\b")
DEF_LIST_RE = re.compile(r"^\s*[-*]\s+\**(" + ID_PATTERN + r")\b")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
SUMMARY_RE = re.compile(r"^>\s*(?:3-line summary|summary)\s*:\s*(.+)$", re.IGNORECASE)
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
IGNORE_RE = re.compile(r"<!--\s*ids:ignore\b(.*?)-->", re.S)
SEP_RE = re.compile(r"^\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*$")
# Hint text that pre-2.0 templates put inside starter rows. A row holding only these is still a
# placeholder. Keep in sync with evidence_log.py (a unit test checks).
TEMPLATE_HINTS = {
    "primary-confirmed / cross-checked / single-source / unverified",
    "summary only",
    "Consistency / Traceability / Completeness / Numeric sanity / Source support / Cross-source / "
    "Assumption test / Scenario walk / Threat coverage / Deployment readiness / Privacy hygiene",
    "confirmed / revised / resolved / parked (Q-…)",
}


# ---------------------------------------------------------------- helpers
def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def normalize(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [ln.rstrip() for ln in text.split("\n")]
    out = "\n".join(lines)
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out.strip()


def tokens(text):
    return int(math.ceil(len(text) / 4.0))


def slugify(title):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return s or "section"


def short(h):
    return h[:10]


def split_row(line):
    """Cells of a Markdown table row. Escaped pipes (\\|) stay inside their cell."""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]


def is_placeholder(cells, seal_idx=None):
    """True when a row holds an ID and nothing else (template hints and an empty seal do not count)."""
    for i, c in enumerate(cells[1:], start=1):
        if i == seal_idx:
            continue
        if c and c not in TEMPLATE_HINTS:
            return False
    return True


def canonical(cells, seal_idx=None):
    """Row content for hashing: Seal column dropped, whitespace collapsed, trailing empty cells removed."""
    vals = [re.sub(r"\s+", " ", c).strip() for i, c in enumerate(cells) if i != seal_idx]
    while vals and not vals[-1]:
        vals.pop()
    return " | ".join(vals)


def is_id_header(header):
    """True for tables whose first column is headed ID: the only tables whose rows define IDs."""
    first = header[0].strip().strip("*`_").strip().lower() if header else ""
    return first == "id" or first.startswith(("id ", "id("))


def seal_index(header):
    for k, h in enumerate(header):
        if h.strip().lower() == "seal":
            return k
    return None


def iter_tables(lines):
    """Yield (header_line_no, header_cells, [(line_no, cells), ...]) for each table outside code fences."""
    fence = None
    i, n = 0, len(lines)
    while i < n:
        s = lines[i].strip()
        if fence:
            if s.startswith(fence):
                fence = None
            i += 1
            continue
        if s.startswith("```") or s.startswith("~~~"):
            fence = s[:3]
            i += 1
            continue
        if s.startswith("|") and i + 1 < n and SEP_RE.match(lines[i + 1].strip()):
            header = split_row(lines[i])
            rows = []
            j = i + 2
            while j < n and lines[j].strip().startswith("|"):
                rows.append((j, split_row(lines[j])))
                j += 1
            yield i, header, rows
            i = j
            continue
        i += 1


# ---------------------------------------------------------------- parsing
def ignored_ids(raw):
    out = set()
    for m in IGNORE_RE.finditer(raw):
        out.update(x for x in re.split(r"[\s,]+", m.group(1)) if x)
    return out


def parse_doc(relpath, raw):
    """Return list of nodes (dicts) in document order. Node 0 is the document root."""
    ignored = ignored_ids(raw)
    lines = raw.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    sections = [{"title": "(top)", "level": 0, "lines": []}]
    fence = None
    for line in lines:
        stripped = line.strip()
        if fence is None:
            if stripped.startswith("```") or stripped.startswith("~~~"):
                fence = stripped[:3]
            else:
                m = HEADING_RE.match(line)
                if m:
                    sections.append({"title": m.group(2).strip(), "level": len(m.group(1)), "lines": []})
        else:
            if stripped.startswith(fence):
                fence = None
        sections[-1]["lines"].append(line)

    nodes = []
    seen = {}
    stack = []
    for sec in sections:
        text = normalize("\n".join(sec["lines"]))
        slug = "_top" if sec["level"] == 0 else slugify(sec["title"])
        seen[slug] = seen.get(slug, 0) + 1
        if seen[slug] > 1:
            slug = "%s-%d" % (slug, seen[slug])
        node_id = "%s#%s" % (relpath, slug)
        while stack and stack[-1]["level"] >= sec["level"]:
            stack.pop()
        parent = stack[-1]["id"] if stack else None
        defines, placeholders, refs = extract_ids(text, ignored)
        node = {
            "id": node_id,
            "title": sec["title"],
            "level": sec["level"],
            "parent": parent,
            "own_hash": sha(text),
            "own_tokens": tokens(text),
            "defines": sorted(defines),
            "placeholders": sorted(placeholders),
            "refs": sorted(refs),
            "children": [],
            "_text": text,
        }
        nodes.append(node)
        stack.append(node)
    index = {n["id"]: n for n in nodes}
    for n in nodes:
        if n["parent"]:
            index[n["parent"]]["children"].append(n["id"])
    for n in reversed(nodes):
        child_hashes = "".join(index[c]["hash"] for c in n["children"])
        n["hash"] = sha(n["own_hash"] + child_hashes)
        n["tokens"] = n["own_tokens"] + sum(index[c]["tokens"] for c in n["children"])
    return nodes


def extract_ids(text, ignored=frozenset()):
    """Return (defines, placeholders, refs) for one section.

    A table row, heading or list item that starts with an ID defines it; a table row holding only
    the ID is a placeholder instead. Every other occurrence is a reference. Lines inside code fences
    can reference IDs but never define them; HTML comments are ignored entirely.
    """
    defines, placeholders, refs = set(), set(), set()
    text = COMMENT_RE.sub(" ", text)
    lines = text.split("\n")
    fence = None
    in_table = id_table = False
    for k, line in enumerate(lines):
        s = line.strip()
        if fence:
            if s.startswith(fence):
                fence = None
            else:
                refs.update(i for i in ID_RE.findall(line) if i not in ignored)
            continue
        if s.startswith("```") or s.startswith("~~~"):
            fence = s[:3]
            continue
        found = [i for i in ID_RE.findall(line) if i not in ignored]
        if not s.startswith("|"):
            in_table = id_table = False
        elif not in_table and k + 1 < len(lines) and SEP_RE.match(lines[k + 1].strip()):
            in_table, id_table = True, is_id_header(split_row(line))
            refs.update(found)
            continue
        own = None
        m = DEF_TABLE_RE.match(line)
        if m and in_table and id_table and m.group(1) not in ignored:
            own = m.group(1)
            (placeholders if is_placeholder(split_row(line)) else defines).add(own)
        elif not s.startswith("|"):
            for rx in (DEF_HEAD_RE, DEF_LIST_RE):
                m = rx.match(line)
                if m and m.group(1) not in ignored:
                    own = m.group(1)
                    defines.add(own)
                    break
        if own and own in found:
            found.remove(own)
        refs.update(found)
    placeholders -= defines
    return defines, placeholders, refs - defines


def find_summary(raw):
    head = raw.replace("\r\n", "\n").split("\n")[:40]
    for line in head:
        m = SUMMARY_RE.match(line.strip())
        if m:
            return m.group(1).strip()
    for line in head:
        s = line.strip()
        if s and not s.startswith("#") and not s.startswith(">") and not s.startswith("|") and not s.startswith("---"):
            return (s[:200] + "...") if len(s) > 200 else s
    return ""


def tracked_rows(raw):
    """Content hash of every filled evidence-log entry, keyed by ID (the Seal column is ignored)."""
    rows = {}
    lines = raw.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    for _, header, body in iter_tables(lines):
        if not is_id_header(header):
            continue
        si = seal_index(header)
        for _, cells in body:
            if not cells or not ROW_ID_RE.match(cells[0]) or is_placeholder(cells, si):
                continue
            key, n = cells[0], 1
            while key in rows:
                n += 1
                key = "%s#%d" % (cells[0], n)
            rows[key] = sha(canonical(cells, si))
    return rows


# ---------------------------------------------------------------- scanning
def scan(docs_dir, excludes):
    docs = {}
    for p in sorted(docs_dir.rglob("*.md")):
        rel = p.relative_to(docs_dir).as_posix()
        parts = rel.split("/")
        if ".blueprint" in parts or rel == INDEX_NAME or any(x in parts for x in excludes):
            continue
        raw = p.read_text(encoding="utf-8")
        nodes = parse_doc(rel, raw)
        root = nodes[0]
        docs[rel] = {
            "path": rel,
            "hash": root["hash"],
            "tokens": root["tokens"],
            "summary": find_summary(raw),
            "nodes": nodes,
            "rows": tracked_rows(raw) if APPEND_ONLY_HINT in rel else None,
        }
    return docs


def root_hash(docs):
    return sha("\n".join("%s %s" % (k, docs[k]["hash"]) for k in sorted(docs)))


def to_manifest(docs, prev):
    prev = prev or {}
    prev_docs = prev.get("docs", {})
    out = {"version": MANIFEST_VERSION, "root": root_hash(docs), "docs": {}}
    for key in ("accepted_edits", "events", "index_outline"):
        if prev.get(key):
            out[key] = [dict(x) for x in prev[key]] if isinstance(prev[key], list) else prev[key]
    for rel in sorted(docs):
        d = docs[rel]
        old = prev_docs.get(rel)
        if old is None:
            checked = d["hash"]
        elif old["hash"] == d["hash"]:
            checked = old.get("summary_checked_hash", d["hash"])
        elif old.get("summary") != d["summary"]:
            checked = d["hash"]  # the summary text itself was edited: treat as reviewed
        else:
            checked = old.get("summary_checked_hash", old["hash"])
        entry = {
            "hash": d["hash"],
            "tokens": d["tokens"],
            "summary": d["summary"],
            "summary_checked_hash": checked,
            "nodes": [{k: v for k, v in n.items() if not k.startswith("_")} for n in d["nodes"]],
        }
        if d["rows"] is not None:
            entry["append_only_rows"] = d["rows"]
        out["docs"][rel] = entry
    return out


def load_manifest(docs_dir):
    p = docs_dir / MANIFEST_REL
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def write_manifest(docs_dir, manifest):
    p = docs_dir / MANIFEST_REL
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- graph and diff
def id_graph(docs_or_manifest_docs):
    defined, referenced, placeholders = {}, {}, {}
    for rel in sorted(docs_or_manifest_docs):
        for n in docs_or_manifest_docs[rel]["nodes"]:
            for i in n["defines"]:
                defined.setdefault(i, []).append(n["id"])
            for i in n.get("placeholders", []):
                placeholders.setdefault(i, []).append(n["id"])
            for i in n["refs"]:
                referenced.setdefault(i, []).append(n["id"])
    return defined, referenced, placeholders


def node_map(docs):
    m = {}
    for rel in docs:
        for n in docs[rel]["nodes"]:
            m[n["id"]] = n
    return m


def describe(v):
    if v["kind"] == "removed":
        return "%s: entry %s was removed" % (v["doc"], v["id"])
    return "%s: entry %s was modified (append a correcting entry instead)" % (v["doc"], v["id"])


def compute_diff(current, prev):
    cur_nodes = node_map(current)
    prev_nodes = node_map(prev["docs"]) if prev else {}
    added = sorted(set(cur_nodes) - set(prev_nodes))
    removed = sorted(set(prev_nodes) - set(cur_nodes))
    modified = sorted(i for i in set(cur_nodes) & set(prev_nodes) if cur_nodes[i]["own_hash"] != prev_nodes[i]["own_hash"])
    changed = set(added) | set(modified)
    defined, referenced, _ = id_graph(current)
    changed_ids = set()
    for i in changed:
        changed_ids.update(cur_nodes[i]["defines"])
    for i in removed:
        changed_ids.update(prev_nodes[i]["defines"])
    impacted = set()
    for cid in changed_ids:
        for nid in referenced.get(cid, []):
            if nid not in changed:
                impacted.add(nid)
    stale = []
    prev_docs = (prev or {}).get("docs", {})
    for rel in sorted(current):
        old = prev_docs.get(rel)
        if old is None:
            continue
        probe = to_manifest({rel: current[rel]}, {"docs": {rel: old}})["docs"][rel]
        if probe["summary_checked_hash"] != current[rel]["hash"]:
            stale.append(rel)
    # append-only violations (only comparable when the manifest uses the same row-hash method)
    rebaseline = bool(prev) and prev.get("version") != MANIFEST_VERSION
    violations = []
    if prev and not rebaseline:
        for rel in sorted(prev_docs):
            old_rows = prev_docs[rel].get("append_only_rows")
            if old_rows is None:
                continue
            new_rows = (current.get(rel) or {}).get("rows") or {}
            for rid, h in sorted(old_rows.items()):
                if rid not in new_rows:
                    violations.append({"doc": rel, "id": rid, "kind": "removed", "hash": None})
                elif new_rows[rid] != h:
                    violations.append({"doc": rel, "id": rid, "kind": "modified", "hash": new_rows[rid]})
    docs_added = sorted(set(current) - set(prev_docs))
    docs_removed = sorted(set(prev_docs) - set(current))
    return {
        "added": added, "removed": removed, "modified": modified,
        "impacted": sorted(impacted), "stale_summaries": stale,
        "violations": violations, "docs_added": docs_added, "docs_removed": docs_removed,
        "changed_ids": sorted(changed_ids), "rebaseline": rebaseline,
    }


def is_clean(diff):
    return not (diff["added"] or diff["removed"] or diff["modified"] or diff["violations"]
                or diff["docs_added"] or diff["docs_removed"] or diff["rebaseline"])


def print_diff(diff, cur_nodes, prev_nodes):
    def label(i, src):
        n = src.get(i)
        return "  - %s%s" % (i, (" (%s)" % n["title"]) if n else "")
    if is_clean(diff) and not diff["stale_summaries"]:
        print("No changes since last index. Blueprint matches manifest.")
        return
    if diff["rebaseline"]:
        print("Manifest was written by an older version of this script; run `update` to migrate it.")
    for key, title, src in (("added", "Added sections", cur_nodes), ("modified", "Modified sections", cur_nodes),
                            ("removed", "Removed sections", prev_nodes)):
        if diff[key]:
            print("%s (%d):" % (title, len(diff[key])))
            for i in diff[key][:40]:
                print(label(i, src))
            if len(diff[key]) > 40:
                print("  ... and %d more" % (len(diff[key]) - 40))
    if diff["changed_ids"]:
        print("IDs whose defining text changed: %s" % ", ".join(diff["changed_ids"][:40]))
    if diff["impacted"]:
        print("Impacted (reference a changed ID; re-read and re-validate) (%d):" % len(diff["impacted"]))
        for i in diff["impacted"][:40]:
            print(label(i, cur_nodes))
    if diff["stale_summaries"]:
        print("Docs whose summary may be stale (content changed, summary not reviewed): %s" % ", ".join(diff["stale_summaries"]))
        print("  After checking the summary line, run: ack <doc>")
    if diff["violations"]:
        print("APPEND-ONLY VIOLATIONS:")
        for v in diff["violations"]:
            print("  - " + describe(v))


# ---------------------------------------------------------------- git anchoring
class GitUnavailable(Exception):
    pass


def _git(args, cwd):
    try:
        return subprocess.run(["git"] + list(args), cwd=str(cwd), capture_output=True,
                              encoding="utf-8", errors="replace")
    except (OSError, ValueError) as e:
        raise GitUnavailable("git is not available (%s)" % e)


def git_context(docs_dir):
    r = _git(["rev-parse", "--show-toplevel", "--show-prefix"], docs_dir)
    if r.returncode != 0:
        raise GitUnavailable("not inside a git work tree")
    parts = r.stdout.split("\n")
    top = parts[0].strip()
    prefix = parts[1].strip() if len(parts) > 1 else ""
    return Path(top), prefix


def git_file_at(docs_dir, ref, rel):
    """Contents of <docs>/<rel> at a git revision, or None if it did not exist there."""
    top, prefix = git_context(docs_dir)
    r = _git(["show", "%s:%s%s" % (ref, prefix, rel)], top)
    return r.stdout if r.returncode == 0 else None


def git_rows_at(docs_dir, ref):
    """Evidence-log entry hashes at a git revision: {relpath: {id: hash}}."""
    top, prefix = git_context(docs_dir)
    r = _git(["rev-parse", "--verify", "--quiet", ref + "^{commit}"], top)
    if r.returncode != 0:
        raise GitUnavailable("git revision %r not found" % ref)
    r = _git(["ls-tree", "-r", "--name-only", ref, "--", prefix or "."], top)
    if r.returncode != 0:
        raise GitUnavailable("git ls-tree failed: %s" % r.stderr.strip())
    out = {}
    for path in r.stdout.splitlines():
        if not path.endswith(".md") or APPEND_ONLY_HINT not in path:
            continue
        rel = path[len(prefix):] if prefix and path.startswith(prefix) else path
        if ".blueprint" in rel.split("/"):
            continue
        show = _git(["show", "%s:%s" % (ref, path)], top)
        if show.returncode == 0:
            out[rel] = tracked_rows(show.stdout)
    return out


def accepted_map(manifest):
    m = {}
    for e in (manifest or {}).get("accepted_edits", []):
        for r in e.get("rows", []):
            m[(r["doc"], r["id"])] = r.get("hash")
    return m


def git_violations(docs, docs_dir, ref, accepted):
    base = git_rows_at(docs_dir, ref)
    out = []
    for rel in sorted(base):
        cur = (docs.get(rel) or {}).get("rows") or {}
        for rid, h in sorted(base[rel].items()):
            if rid not in cur:
                if (rel, rid) in accepted and accepted[(rel, rid)] is None:
                    continue
                out.append({"doc": rel, "id": rid, "kind": "removed", "hash": None})
            elif cur[rid] != h:
                if accepted.get((rel, rid)) == cur[rid]:
                    continue
                out.append({"doc": rel, "id": rid, "kind": "modified", "hash": cur[rid]})
    return out


# ---------------------------------------------------------------- INDEX.md
def render_index(manifest, outline):
    docs = manifest["docs"]
    total = sum(d["tokens"] for d in docs.values())
    defined, referenced, _ = id_graph(docs)
    entries = sum(len(d.get("append_only_rows") or {}) for d in docs.values())
    lines = [
        "# Blueprint Index",
        "",
        "> Generated by `blueprint_index.py`. Do not edit by hand; run `update`.",
        "",
        "Root hash: `%s` · Docs: %d · Estimated tokens if everything were loaded: %d" % (short(manifest["root"]), len(docs), total),
        "",
        "**How to use this index (for people and for AI assistants):** read this file first. Load a whole document only when the task needs it; otherwise load one section (`show`) or a task bundle (`pack <ID or section> --budget 6000`). Never load the evidence log wholesale; look entries up by ID. After editing docs, run `update`; after checking a doc's summary line, run `ack <doc>`.",
        "",
        "| Doc | Tokens | Hash | Summary | Flags |",
        "|---|---|---|---|---|",
    ]
    for rel in sorted(docs):
        d = docs[rel]
        flags = []
        if d["summary_checked_hash"] != d["hash"]:
            flags.append("summary may be stale")
        if d["tokens"] > SPLIT_HINT_TOKENS:
            flags.append("large: consider splitting")
        summ = d["summary"].replace("|", "/")
        lines.append("| [%s](%s) | %d | `%s` | %s | %s |" % (rel, rel, d["tokens"], short(d["hash"]), summ, "; ".join(flags)))
    prefixes = {}
    for i in defined:
        prefixes.setdefault(i.split("-")[0], []).append(i)
    if prefixes:
        lines += ["", "## ID registry", "", "| Prefix | Defined | Where |", "|---|---|---|"]
        for p in sorted(prefixes):
            ids = prefixes[p]
            where = sorted({defined[i][0].split("#")[0] for i in ids})
            lines.append("| %s- | %d | %s |" % (p, len(ids), ", ".join(where[:4])))
    if entries or manifest.get("accepted_edits") or manifest.get("events"):
        lines += ["", "## Integrity", "",
                  "Evidence entries tracked as append-only: %d. Verify seals with `evidence_log.py verify`; in CI, run `check --base <branch>` to compare every entry with git history." % entries]
        for e in manifest.get("events", []):
            if e.get("event") == "initialized" and e.get("existing_evidence_entries"):
                lines.append("- Index first built when the evidence log already held %d entries; earlier history is in git only." % e["existing_evidence_entries"])
            elif e.get("event") == "rebaselined":
                lines.append("- Manifest migrated from format version %s; append-only tracking restarted from that point (git history still applies)." % e.get("from_manifest_version"))
        acc = manifest.get("accepted_edits", [])
        if acc:
            lines += ["", "### Accepted edits to append-only entries", "",
                      "Each was accepted deliberately with `update --accept-edits --reason`. Reviewers: confirm a human approved it.", ""]
            for e in acc:
                rows = ", ".join("%s %s (%s)" % (r["doc"], r["id"], r["kind"]) for r in e.get("rows", []))
                lines.append("- %s. Reason: %s" % (rows, e.get("reason", "").replace("\n", " ")))
    if outline != "none":
        lines += ["", "## Outline", ""]
        for rel in sorted(docs):
            lines.append("### %s" % rel)
            for n in docs[rel]["nodes"]:
                if n["level"] == 2:
                    ids = n["defines"]
                    shown = ", ".join(ids[:6]) + (" +%d more" % (len(ids) - 6) if len(ids) > 6 else "")
                    lines.append("- `%s` %s (%d tok)%s" % (n["id"].split("#")[1], n["title"], n["tokens"], (" defines: " + shown) if ids else ""))
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


# ---------------------------------------------------------------- commands
def cmd_update(args, docs_dir):
    prev = load_manifest(docs_dir)
    docs = scan(docs_dir, args.exclude)
    if not docs:
        print("No .md files found under %s" % docs_dir)
        return 1
    diff = compute_diff(docs, prev) if prev else None
    violations = list(diff["violations"]) if diff else []
    git_note = None
    try:
        for v in git_violations(docs, docs_dir, "HEAD", accepted_map(prev)):
            if not any(x["doc"] == v["doc"] and x["id"] == v["id"] for x in violations):
                violations.append(v)
    except GitUnavailable as e:
        git_note = str(e)
    if violations and not args.accept_edits:
        print("REFUSING to update: existing evidence-log entries were changed. The manifest was NOT changed.")
        for v in violations:
            print("  - " + describe(v))
        print("The evidence log is append-only: restore the original row (for example `git checkout -p`) and add a new entry that corrects or supersedes it.")
        print("Only a person can approve an exception: `update --accept-edits --reason \"...\"` (recorded in the manifest and INDEX.md).")
        return 2
    if args.accept_edits:
        if not violations:
            print("Nothing to accept: no existing evidence entry was edited or removed.")
        elif not (args.reason or "").strip():
            print("--accept-edits needs --reason \"...\"; the reason is recorded in the manifest and shown in INDEX.md.")
            return 2
    manifest = to_manifest(docs, prev)
    manifest["index_outline"] = args.outline
    if args.accept_edits and violations:
        manifest.setdefault("accepted_edits", []).append({"reason": args.reason.strip(), "rows": violations})
        print("Accepted %d edit(s) to append-only entries; recorded with your reason." % len(violations))
    entries = sum(len(d["rows"] or {}) for d in docs.values())
    if prev is None and entries:
        manifest.setdefault("events", []).append({"event": "initialized", "existing_evidence_entries": entries})
        print("WARNING: no previous manifest, but the evidence log already holds %d %s. Earlier edits cannot be checked from the manifest; %s" % (
            entries, "entry" if entries == 1 else "entries",
            "git history was checked against HEAD." if git_note is None else "commit the docs to git so history can be checked."))
    if diff and diff["rebaseline"]:
        manifest.setdefault("events", []).append({"event": "rebaselined", "from_manifest_version": prev.get("version", 1)})
        print("Migrated the manifest from format version %s to %d; append-only tracking restarts now (git history still applies)." % (prev.get("version", 1), MANIFEST_VERSION))
    write_manifest(docs_dir, manifest)
    (docs_dir / INDEX_NAME).write_text(render_index(manifest, args.outline), encoding="utf-8")
    print("Indexed %d docs, root %s" % (len(docs), short(manifest["root"])))
    if diff is not None:
        print_diff(dict(diff, rebaseline=False), node_map(docs), node_map(prev["docs"]))
    else:
        print("First index created.")
    if git_note and entries:
        print("Note: git history not checked (%s)." % git_note)
    return 0


def cmd_diff(args, docs_dir):
    prev = load_manifest(docs_dir)
    if not prev:
        print("No manifest yet. Run: update")
        return 1
    docs = scan(docs_dir, args.exclude)
    diff = compute_diff(docs, prev)
    print_diff(diff, node_map(docs), node_map(prev["docs"]))
    return 0


def _newly_accepted(docs_dir, ref, manifest):
    try:
        raw = git_file_at(docs_dir, ref, MANIFEST_REL.as_posix())
    except GitUnavailable:
        raw = None
    base = json.loads(raw) if raw else {}
    seen = {json.dumps(e, sort_keys=True) for e in base.get("accepted_edits", [])}
    return [e for e in manifest.get("accepted_edits", []) if json.dumps(e, sort_keys=True) not in seen]


def cmd_check(args, docs_dir):
    prev = load_manifest(docs_dir)
    if args.evidence_only:
        if not args.base:
            print("--evidence-only needs --base REF")
            return 1
        try:
            git_v = git_violations(scan(docs_dir, args.exclude), docs_dir, args.base, accepted_map(prev))
        except GitUnavailable as e:
            print("FAIL: cannot compare the evidence log with %s: %s" % (args.base, e))
            return 1
        for v in git_v:
            print("EVIDENCE CHANGED SINCE %s: %s" % (args.base, describe(v)))
        print("FAIL: evidence entries were edited or removed." if git_v else "OK: evidence entries match %s." % args.base)
        return 1 if git_v else 0
    if not prev:
        print("FAIL: no manifest. Run: update")
        return 1
    docs = scan(docs_dir, args.exclude)
    diff = compute_diff(docs, prev)
    bad = not is_clean(diff)
    index_path = docs_dir / INDEX_NAME
    index_ok = index_path.exists() and index_path.read_text(encoding="utf-8").replace("\r\n", "\n") == render_index(prev, prev.get("index_outline", "h2"))
    if not index_ok:
        bad = True
    if args.strict and diff["stale_summaries"]:
        bad = True
    git_v, new_acc = [], []
    if args.base:
        try:
            git_v = git_violations(docs, docs_dir, args.base, accepted_map(prev))
        except GitUnavailable as e:
            print("FAIL: cannot compare the evidence log with %s: %s" % (args.base, e))
            return 1
        new_acc = _newly_accepted(docs_dir, args.base, prev)
        if git_v or (args.fail_on_accepted and new_acc):
            bad = True
    if bad:
        print("FAIL: blueprint index is out of date or the evidence log is not append-only.")
        if not index_ok:
            print("INDEX.md does not match the manifest (edited by hand, or not regenerated): run `update`.")
        print_diff(diff, node_map(docs), node_map(prev["docs"]))
        if git_v:
            print("EVIDENCE CHANGED SINCE %s:" % args.base)
            for v in git_v:
                print("  - " + describe(v))
        if args.fail_on_accepted and new_acc:
            print("Edits accepted in this change (--fail-on-accepted): %d" % len(new_acc))
        print("Fix: restore changed evidence rows and append correcting entries; run `update` (and `ack` after reviewing summaries); commit the generated files.")
        return 1
    for e in new_acc:
        print("NOTE: accepted edit in this change, needs human review: %s (reason: %s)" % (
            ", ".join("%s %s" % (r["doc"], r["id"]) for r in e.get("rows", [])), e.get("reason", "")))
    extra = "; evidence entries match %s" % args.base if args.base else ""
    print("OK: index matches blueprint (root %s)%s." % (short(prev["root"]), extra))
    return 0


def cmd_ack(args, docs_dir):
    prev = load_manifest(docs_dir)
    if not prev:
        print("No manifest. Run: update")
        return 1
    docs = scan(docs_dir, args.exclude)
    diff = compute_diff(docs, prev)
    if diff["violations"] or diff["rebaseline"]:
        print("REFUSING to ack: run `update` first (evidence-log entries changed, or the manifest needs migrating).")
        return 2
    manifest = to_manifest(docs, prev)
    manifest["index_outline"] = args.outline
    for rel in args.doc_names:
        if rel not in manifest["docs"]:
            print("Unknown doc: %s" % rel)
            return 1
        manifest["docs"][rel]["summary_checked_hash"] = manifest["docs"][rel]["hash"]
    write_manifest(docs_dir, manifest)
    (docs_dir / INDEX_NAME).write_text(render_index(manifest, args.outline), encoding="utf-8")
    print("Acknowledged: %s" % ", ".join(args.doc_names))
    return 0


def cmd_impact(args, docs_dir):
    docs = scan(docs_dir, args.exclude)
    defined, referenced, placeholders = id_graph(docs)
    nm = node_map(docs)
    for i in args.ids:
        print("== %s" % i)
        d = defined.get(i, [])
        r = referenced.get(i, [])
        where = ", ".join("%s (%d tok)" % (x, nm[x]["own_tokens"]) for x in d)
        if not where and i in placeholders:
            where = "(only an unfilled placeholder row: %s)" % ", ".join(placeholders[i])
        print("Defined in: %s" % (where or "(nowhere: dangling reference or typo)"))
        print("Referenced in (%d): %s" % (len(r), ", ".join(r) or "(none: orphan)"))
    return 0


def find_node(docs, key):
    nm = node_map(docs)
    if key in nm:
        return nm[key]
    matches = [i for i in nm if i.endswith("#" + key) or (i.split("#")[0] == key and i.endswith("#_top"))]
    return nm[matches[0]] if len(matches) == 1 else None


def subtree_text(docs, node):
    nm = node_map(docs)
    out = [node["_text"]]
    for c in node["children"]:
        out.append(subtree_text(docs, nm[c]))
    return "\n\n".join(out)


def cmd_show(args, docs_dir):
    docs = scan(docs_dir, args.exclude)
    node = find_node(docs, args.node)
    if not node:
        print("Node not found or ambiguous: %s (see INDEX.md outline for ids)" % args.node)
        return 1
    print(node["_text"] if args.own else subtree_text(docs, node))
    return 0


def cmd_pack(args, docs_dir):
    docs = scan(docs_dir, args.exclude)
    nm = node_map(docs)
    defined, referenced, _ = id_graph(docs)
    primary, secondary = [], []
    for t in args.targets:
        if t in defined or t in referenced:
            primary.extend(defined.get(t, []))
            secondary.extend(referenced.get(t, []))
        else:
            if t in docs:
                primary.extend(n["id"] for n in docs[t]["nodes"] if n["own_tokens"] > 5)
            elif find_node(docs, t):
                primary.append(find_node(docs, t)["id"])
            else:
                print("<!-- target not found: %s -->" % t, file=sys.stderr)
    hop = []
    frontier = list(primary)
    for _ in range(args.hops):
        nxt = []
        for nid in frontier:
            for rid in nm[nid]["refs"]:
                nxt.extend(defined.get(rid, []))
        hop.extend(nxt)
        frontier = nxt
    ordered, seen = [], set()
    for group in (primary, hop, secondary):
        for nid in group:
            if nid not in seen and nid in nm:
                seen.add(nid)
                ordered.append(nid)
    budget = args.budget
    used = 0
    included, omitted, parts = [], [], []
    summaries = []
    for nid in ordered:
        rel = nid.split("#")[0]
        if rel in docs and docs[rel]["summary"] and rel not in [s[0] for s in summaries]:
            summaries.append((rel, docs[rel]["summary"]))
    head = "Context pack for: %s (budget %d tokens)\nSource docs and summaries:\n%s\n" % (
        ", ".join(args.targets), budget, "\n".join("- %s: %s" % s for s in summaries))
    used += tokens(head)
    for nid in ordered:
        n = nm[nid]
        text = n["_text"]
        t = n["own_tokens"]
        if used + t > budget:
            room = budget - used
            if room > 200 and nid in primary:
                text = text[: room * 4] + "\n[... truncated to fit budget ...]"
                t = tokens(text)
            else:
                omitted.append(nid)
                continue
        used += t
        included.append((nid, t))
        parts.append("<<< %s (%d tok) >>>\n%s" % (nid, t, text))
    print(head)
    print("\n\n".join(parts))
    print("\n--- Included %d section(s), ~%d tokens." % (len(included), used))
    if omitted:
        print("--- Omitted (over budget): %s" % ", ".join(omitted[:20]))
    return 0


def cmd_lint(args, docs_dir):
    """Dangling IDs, references to unfilled placeholders, and orphan requirement/decision/risk IDs."""
    docs = scan(docs_dir, args.exclude)
    defined, referenced, placeholders = id_graph(docs)
    dangling = sorted(i for i in referenced if i not in defined and i not in placeholders)
    to_placeholder = sorted(i for i in referenced if i not in defined and i in placeholders)
    orphans = sorted(i for i in defined if i not in referenced and i.split("-")[0] in ("FR", "NFR", "D", "A", "R", "T", "S", "AI", "W"))
    duplicates = sorted(i for i in defined if len(defined[i]) > 1)
    print("Dangling IDs (referenced, defined nowhere): %d" % len(dangling))
    for i in dangling:
        print("  - %s  referenced in %s" % (i, ", ".join(referenced[i][:3]) + (" ..." if len(referenced[i]) > 3 else "")))
    print("References to unfilled placeholder rows: %d" % len(to_placeholder))
    for i in to_placeholder:
        print("  - %s  placeholder in %s; referenced in %s" % (i, placeholders[i][0], ", ".join(referenced[i][:3])))
    print("Orphan requirement/decision/risk IDs (defined, never referenced): %d" % len(orphans))
    for i in orphans[:40]:
        print("  - %s  defined in %s" % (i, defined[i][0]))
    print("IDs defined in more than one place: %d" % len(duplicates))
    for i in duplicates[:40]:
        print("  - %s  in %s" % (i, ", ".join(defined[i][:3])))
    if not dangling and not orphans and not to_placeholder and not duplicates:
        print("No dangling, placeholder, orphan or duplicate IDs.")
    return 1 if ((dangling or duplicates) and args.fail_on_dangling) else 0


def cmd_stats(args, docs_dir):
    docs = scan(docs_dir, args.exclude)
    total = 0
    print("%-42s %8s %9s" % ("Doc", "Tokens", "Sections"))
    for rel in sorted(docs):
        d = docs[rel]
        total += d["tokens"]
        hint = "  <- consider splitting into a folder with an index" if d["tokens"] > SPLIT_HINT_TOKENS else ""
        print("%-42s %8d %9d%s" % (rel, d["tokens"], len(d["nodes"]) - 1, hint))
        big = sorted(d["nodes"][1:], key=lambda n: -n["own_tokens"])[:1]
        if big and big[0]["own_tokens"] > 2500:
            print("    largest section: %s (%d tok)" % (big[0]["id"].split("#")[1], big[0]["own_tokens"]))
    print("%-42s %8d" % ("TOTAL (if everything were loaded)", total))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Merkle index, ID graph and context packer for a Chalkline blueprint.")
    ap.add_argument("--version", action="version", version="%(prog)s " + __version__)
    ap.add_argument("--docs", default="docs", help="docs directory (default: docs)")
    ap.add_argument("--exclude", action="append", default=[], help="directory name to skip (repeatable)")
    ap.add_argument("--outline", choices=["h2", "none"], default="h2", help="INDEX outline detail")
    sub = ap.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("update")
    u.add_argument("--accept-edits", action="store_true", help="accept edits to existing evidence rows (a person decides; needs --reason)")
    u.add_argument("--reason", help="why the edit is acceptable; recorded in the manifest and INDEX.md")
    sub.add_parser("diff")
    c = sub.add_parser("check")
    c.add_argument("--strict", action="store_true", help="also fail on unreviewed (stale) summaries")
    c.add_argument("--base", help="git revision to compare evidence entries with, e.g. origin/main or HEAD")
    c.add_argument("--fail-on-accepted", action="store_true", help="with --base: fail if this change accepted edits")
    c.add_argument("--evidence-only", action="store_true", help="with --base: only compare evidence entries with git (no index needed)")
    a = sub.add_parser("ack")
    a.add_argument("doc_names", nargs="+", metavar="DOC")
    i = sub.add_parser("impact")
    i.add_argument("ids", nargs="+")
    s = sub.add_parser("show")
    s.add_argument("node")
    s.add_argument("--own", action="store_true")
    p = sub.add_parser("pack")
    p.add_argument("targets", nargs="+")
    p.add_argument("--budget", type=int, default=6000)
    p.add_argument("--hops", type=int, default=1)
    sub.add_parser("stats")
    lt = sub.add_parser("lint")
    lt.add_argument("--fail-on-dangling", action="store_true", help="exit 1 if any ID is dangling or defined twice")
    args = ap.parse_args(argv)
    docs_dir = Path(args.docs)
    if not docs_dir.is_dir():
        print("docs directory not found: %s" % docs_dir)
        return 1
    fn = {"update": cmd_update, "diff": cmd_diff, "check": cmd_check, "ack": cmd_ack, "impact": cmd_impact,
          "show": cmd_show, "pack": cmd_pack, "stats": cmd_stats, "lint": cmd_lint}[args.cmd]
    return fn(args, docs_dir)


if __name__ == "__main__":
    try:
        import signal
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # quiet exit when piped to head
    except (ImportError, AttributeError, ValueError):
        pass
    sys.exit(main())
