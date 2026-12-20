#!/usr/bin/env python3
"""evidence_log.py: sealed, append-only evidence entries and ledgers with history (Chalkline).

Standard library only. No network access. Makes "log immediately after each action" one cheap
command instead of hand-editing Markdown tables.

Evidence log (docs/15-evidence-and-validation-log.md): append-only, every entry sealed.
  add TYPE --set "COLUMN=VALUE" ...    append an entry with the next free ID; prints the ID
  verify [--strict]                    check every seal; exit 1 if an entry was edited, removed or duplicated
  seal                                 seal rows written by hand at the end of a table (logs a VAL- entry)
  reseal --from ID --reason TEXT       repair that a PERSON approved: recompute seals from ID on, log an L- entry
  upgrade                              convert a pre-2.0 log: add the Seal column and seal existing entries

Ledgers (A, Q, R in docs/00-context.md; D, W in docs/17-decision-log.md): editable, with history.
  add TYPE --set ...                   append a ledger row
  update ID --set ... [--note TEXT]    change fields. A/Q/R: any field. D: confirm status, decided by,
                                       confidence, revisit when. W: status. Each change is written to
                                       the file's "Change history" table.
  supersede ID --set ... [--overridden] [--note TEXT]
                                       record a new decision (D) or waiver (W) that replaces ID; the old
                                       row is marked "superseded by NEW" (or "overridden by NEW")
Other:
  next TYPE        show the ID the next entry would get
  list [TYPE]      list entry IDs with their first fields

TYPE: E web research, N null search (uses E- IDs), C connector, U user evidence, V analysis,
VAL validation, X cross-question, L limitation; A assumption, Q open question, R risk; D decision,
W quality-floor waiver. The file is chosen from TYPE under --docs (default docs/); --log overrides.

Columns are matched by header name (case-insensitive; an exact match wins, otherwise a unique
substring). New entries need at least two filled columns. A column whose name starts with "Date"
is filled with today's date if left empty. Rows that already hold content are never overwritten;
only an empty starter row after the last entry is filled in place.

Seals: each evidence entry's Seal is the first 10 hex characters of
sha256(previous seal + newline + the row's content). Editing or deleting an entry breaks the chain
at that point, and a hidden "seal head" comment records each table's last seal and entry count, so
removing the newest entry is caught too. `verify` shows where. Seals catch accidental and casual
edits from the file alone; `blueprint_index.py check --base <branch>` compares entries with git
history, which also catches a deliberate re-seal.

Layouts: the evidence log is docs/15-evidence-and-validation-log.md, or a folder
docs/15-evidence-and-validation-log/ of shards (name them by period, e.g. 2026-Q4.md); new entries go
to the newest shard and IDs stay unique across shards. Risks (R-) live in the full register in
docs/12-risks-and-scenarios.md when that file exists, otherwise in docs/00-context.md.
"""
import argparse
import datetime
import hashlib
import re
import sys
from pathlib import Path

__version__ = "2.1.0"

SECTIONS = {
    "E": ("## 1. Web research log", None),
    "N": ("## 1. Web research log", "### Null and inconclusive searches"),
    "C": ("## 2. Connector", None),
    "U": ("## 3. User-provided evidence", None),
    "V": ("## 4. Data-backed analyses", None),
    "VAL": ("## 5. Validation checks", None),
    "X": ("## 6. Cross-question log", None),
    "L": ("## 7. Limitations", None),
    # ledgers: A, Q, R live in docs/00-context.md; D and W live in docs/17-decision-log.md
    "A": ("## 5. Assumptions", None),
    "Q": ("## 6. Open questions", None),
    "R": ("## 7. Risks", None),
    "D": ("## 2. Decision log", None),
    "W": ("## 3. Waivers", None),
}
EVIDENCE_TYPES = ("E", "N", "C", "U", "V", "VAL", "X", "L")
LEDGER_TYPES = ("A", "Q", "R", "D", "W")
PREFIX = {"E": "E", "N": "E", "C": "C", "U": "U", "V": "V", "VAL": "VAL", "X": "X", "L": "L",
          "A": "A", "Q": "Q", "R": "R", "D": "D", "W": "W"}
EVIDENCE_FILE = "15-evidence-and-validation-log.md"
EVIDENCE_DIR = "15-evidence-and-validation-log"
RISK_REGISTER = "12-risks-and-scenarios.md"
HEAD_RE = re.compile(r"<!--\s*chalkline-seals:(.*?)-->")
LEDGER_FILE = {"A": "00-context.md", "Q": "00-context.md", "R": "00-context.md",
               "D": "17-decision-log.md", "W": "17-decision-log.md"}
STATUS_COLUMN = {"D": "confirm status", "W": "status"}
UPDATABLE = {"D": {"confirm status", "decided by", "confidence", "revisit when"}, "W": {"status"}}
HISTORY_HEADER = ["Date", "Entry", "Field", "Old value", "New value", "Note"]
SEP_RE = re.compile(r"^\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*$")
ID_CELL_RE = re.compile(r"^(?:E|C|U|V|VAL|X|L|D|A|Q|R|W)-\d+$")
# Hint text that pre-2.0 templates put inside starter rows. Keep in sync with blueprint_index.py.
TEMPLATE_HINTS = {
    "primary-confirmed / cross-checked / single-source / unverified",
    "summary only",
    "Consistency / Traceability / Completeness / Numeric sanity / Source support / Cross-source / "
    "Assumption test / Scenario walk / Threat coverage / Deployment readiness / Privacy hygiene",
    "confirmed / revised / resolved / parked (Q-…)",
}


class LogError(Exception):
    def __init__(self, msg, code=1):
        Exception.__init__(self, msg)
        self.code = code


# ---------------------------------------------------------------- table helpers
def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]


def join_row(cells):
    return "| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |"


def clean(v):
    return re.sub(r"\s+", " ", str(v).replace("|", "/")).strip()


def is_placeholder(cells, seal_idx=None):
    for i, c in enumerate(cells[1:], start=1):
        if i == seal_idx:
            continue
        if c and c not in TEMPLATE_HINTS:
            return False
    return True


def canonical(cells, seal_idx=None):
    vals = [re.sub(r"\s+", " ", c).strip() for i, c in enumerate(cells) if i != seal_idx]
    while vals and not vals[-1]:
        vals.pop()
    return " | ".join(vals)


def seal_index(header):
    for k, h in enumerate(header):
        if h.strip().lower() == "seal":
            return k
    return None


def make_seal(prev, content):
    return hashlib.sha256((prev + "\n" + content).encode("utf-8")).hexdigest()[:10]


def genesis(t):
    return "genesis:" + t


def row_id(cells):
    return cells[0].strip().strip("*").strip() if cells else ""


def read_lines(path):
    if not path.exists():
        raise LogError("File not found: %s (pass --docs DIR or --log FILE)" % path)
    return path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n").split("\n")


def write_lines(path, lines):
    path.write_text("\n".join(lines), encoding="utf-8")


def find_section_table(lines, heading, subheading=None):
    """Return (header_line, header_cells, [(line_no, cells)], end_line) of the table under a heading."""
    start = next((i for i, l in enumerate(lines) if l.startswith(heading)), None)
    if start is None:
        raise LogError("Section not found: %r. Is this the right file?" % heading)
    if subheading:
        start = next((i for i in range(start, len(lines)) if lines[i].startswith(subheading)), None)
        if start is None:
            raise LogError("Subsection not found: %r" % subheading)
    i = start + 1
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith("#"):
            break
        if s.startswith("|") and i + 1 < len(lines) and SEP_RE.match(lines[i + 1].strip()):
            header = split_row(lines[i])
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                rows.append((j, split_row(lines[j])))
                j += 1
            return i, header, rows, j
        i += 1
    raise LogError("No table found under %r" % (subheading or heading))


def match_column(header, key, label):
    k = key.strip().lower()
    if k == "seal":
        raise LogError("The Seal column is computed automatically; do not set it.")
    cols = [i for i, h in enumerate(header) if i > 0 and h.strip().lower() != "seal"]
    hits = [i for i in cols if k and k in header[i].lower()]
    exact = [i for i in hits if header[i].strip().lower() == k]
    hits = exact or hits
    if len(hits) != 1:
        raise LogError("Column %r matched %d columns in %s. Columns: %s" % (
            key, len(hits), label, ", ".join(header[i] for i in cols)))
    return hits[0]


def parse_pair(item):
    key, sep, val = item.partition("=")
    if not sep:
        raise LogError("--set needs COLUMN=VALUE, got %r" % item)
    return key, val


def table_problems(header, rows, gen):
    """Seal problems in one table: (id, kind, line_no) with kind mismatch, unsealed or unsealed-inserted."""
    si = seal_index(header)
    out = []
    if si is None:
        return out
    prev, pending = gen, []
    for ln, cells in rows:
        if is_placeholder(cells, si):
            continue
        stored = cells[si].strip() if si < len(cells) else ""
        if not stored:
            pending.append((row_id(cells), ln))
            continue
        out.extend((u, "unsealed-inserted", uln) for u, uln in pending)
        pending = []
        if stored != make_seal(prev, canonical(cells, si)):
            out.append((row_id(cells), "mismatch", ln))
        prev = stored
    out.extend((u, "unsealed", uln) for u, uln in pending)
    return out


def last_seal(rows, si, gen):
    prev = gen
    for _, cells in rows:
        if not is_placeholder(cells, si) and si < len(cells) and cells[si].strip():
            prev = cells[si].strip()
    return prev


def id_scan_lines(path, lines):
    """Lines to scan for used IDs: the file, or every shard when the log is split into a folder."""
    if "evidence-and-validation-log" in path.parent.name:
        out = []
        for p in sorted(path.parent.glob("*.md")):
            out.extend(lines if p == path else read_lines(p))
        return out
    return lines


def used_ids(lines):
    ids = set()
    for l in lines:
        s = l.strip()
        if s.startswith("|"):
            c = row_id(split_row(s))
            if ID_CELL_RE.match(c):
                ids.add(c)
    return ids


def next_number(lines, prefix):
    nums = [int(m.group(1)) for l in lines for m in [re.match(r"^\|\s*\**%s-(\d+)\**\s*\|" % re.escape(prefix), l.strip())] if m]
    return max(nums) + 1 if nums else 1


def content_lines(path):
    """Lines of another ledger file, without empty starter rows (they must not reserve IDs there)."""
    return [l for l in read_lines(path) if not (l.strip().startswith("|") and is_placeholder(split_row(l)))]


def content_ids(lines):
    """IDs of rows that hold content (not placeholders), in any table of the given lines."""
    out = set()
    for l in lines:
        s = l.strip()
        if s.startswith("|"):
            cells = split_row(s)
            if ID_CELL_RE.match(row_id(cells)) and not is_placeholder(cells):
                out.add(row_id(cells))
    return out


# ---------------------------------------------------------------- paths
def evidence_location(args):
    """The evidence log file, or the folder of shards when the log has been split."""
    if args.log:
        return Path(args.log)
    f, d = Path(args.docs) / EVIDENCE_FILE, Path(args.docs) / EVIDENCE_DIR
    return d if (not f.exists() and d.is_dir()) else f


def evidence_files(args):
    loc = evidence_location(args)
    if loc.is_dir():
        files = sorted(x for x in loc.glob("*.md") if x.name.lower() != "index.md")
        if not files:
            raise LogError("No shard files in %s" % loc)
        return files
    if not loc.exists():
        raise LogError("File not found: %s (pass --docs DIR or --log FILE)" % loc)
    return [loc]


def evidence_write_path(args):
    """Where new evidence entries go: the log file, or its newest shard."""
    return evidence_files(args)[-1]


def ledger_paths(args, t):
    """Files that may hold rows of a ledger, the preferred home first."""
    if args.log:
        return [Path(args.log)]
    docs = Path(args.docs)
    if t == "R" and (docs / RISK_REGISTER).exists():
        return [docs / RISK_REGISTER, docs / LEDGER_FILE["R"]]
    return [docs / LEDGER_FILE[t]]


def section_for(t, path):
    if t == "R" and path.name == RISK_REGISTER:
        return ("## 1. Risk register", None)
    return SECTIONS[t]


def target_path(args, t):
    return evidence_write_path(args) if t in EVIDENCE_TYPES else ledger_paths(args, t)[0]


def autodate(header, values, today):
    idx = [i for i, h in enumerate(header) if i > 0 and h.strip().lower().startswith("date")]
    if len(idx) == 1 and not values[idx[0]]:
        values[idx[0]] = today


# ---------------------------------------------------------------- seal head
def table_heads(lines):
    """{type: (last seal, number of sealed entries)} for the sealed evidence tables in a file."""
    out = {}
    for t in EVIDENCE_TYPES:
        try:
            _, header, rows, _ = find_section_table(lines, *SECTIONS[t])
        except LogError:
            continue
        si = seal_index(header)
        if si is None:
            continue
        sealed = [c[si].strip() for _, c in rows if not is_placeholder(c, si) and si < len(c) and c[si].strip()]
        out[t] = (sealed[-1] if sealed else "-", len(sealed))
    return out


def read_head(lines):
    for l in lines:
        m = HEAD_RE.search(l)
        if m:
            out = {}
            for part in m.group(1).split():
                k, _, v = part.partition("=")
                seal, _, n = v.partition("/")
                out[k] = (seal, int(n) if n.isdigit() else -1)
            return out
    return None


def write_head(lines):
    heads = table_heads(lines)
    lines = [l for l in lines if not HEAD_RE.search(l)]
    while lines and not lines[-1].strip():
        lines.pop()
    return lines + ["", "<!-- chalkline-seals: %s -->" % " ".join("%s=%s/%d" % (t, s, n) for t, (s, n) in heads.items()), ""]


def head_problems(lines):
    """Differences between the seal head and the tables: an entry removed from (or added to) the end."""
    current, head = table_heads(lines), read_head(lines)
    if head is None:
        return ["the seal head is missing (it is written by evidence_log.py; restore it from version control)"] \
            if any(n for _, n in current.values()) else []
    out = []
    for t in sorted(set(head) | set(current)):
        (hs, hn), (cs, cn) = head.get(t, ("-", 0)), current.get(t, ("-", 0))
        if (hs, hn) == (cs, cn):
            continue
        if cn < hn:
            out.append("the %s table has %d sealed entries but the seal head records %d: an entry at the end was removed" % (t, cn, hn))
        elif cn > hn:
            out.append("the %s table has %d sealed entries but the seal head records %d: entries were added without the helper" % (t, cn, hn))
        else:
            out.append("the last entry of the %s table does not match the seal head: it was changed after logging" % t)
    return out


# ---------------------------------------------------------------- core: append
def append_entry(path, t, pairs, today, min_fields=2, also_scan=()):
    lines = read_lines(path)
    _, header, rows, end = find_section_table(lines, *section_for(t, path))
    si = seal_index(header)
    sealed = t in EVIDENCE_TYPES and si is not None
    if t in EVIDENCE_TYPES and si is None:
        print("warning: this evidence log has no Seal column (pre-2.0 format), so the entry is not sealed. "
              "Run `evidence_log.py upgrade` once to enable sealing.", file=sys.stderr)
    if sealed:
        probs = table_problems(header, rows, genesis(t))
        broken = [p for p in probs if p[1] == "mismatch"]
        if broken:
            raise LogError("Refusing to append: the seal of %s does not match, so this entry or the one before it "
                           "was edited or removed by hand. Run `evidence_log.py verify`, restore the original rows "
                           "(for example from git), then log a correcting entry." % broken[0][0], code=3)
        head = head_problems(lines)
        if head:
            raise LogError("Refusing to append: %s. Run `evidence_log.py verify`, restore the entry from version control, "
                           "and log a correcting entry instead of deleting." % head[0], code=3)
        loose = [p for p in probs if p[1] in ("unsealed", "unsealed-inserted")]
        if loose:
            raise LogError("Refusing to append: %s has no seal (written by hand?). Check it against its source, then run "
                           "`evidence_log.py seal` (or remove the row)." % ", ".join(p[0] for p in loose), code=3)
    values = [""] * len(header)
    provided = set()
    for item in pairs:
        key, val = parse_pair(item)
        k = match_column(header, key, t)
        values[k] = clean(val)
        if values[k]:
            provided.add(k)
    if len(provided) < min_fields:
        raise LogError("Fill at least %d columns so the entry is meaningful." % min_fields)
    autodate(header, values, today)

    scan = id_scan_lines(path, lines)
    for extra in also_scan:
        if extra.exists():
            scan = scan + content_lines(extra)
    taken = content_ids(scan)
    last_content = max([k for k, (_, cells) in enumerate(rows) if not is_placeholder(cells, si)] or [-1])
    target = next((k for k, (_, cells) in enumerate(rows) if k > last_content and is_placeholder(cells, si)), None)
    prefix = PREFIX[t]
    new_id = None
    if target is not None:
        cand = row_id(rows[target][1])
        if re.match(r"^%s-\d+$" % re.escape(prefix), cand) and cand not in taken:
            new_id = cand
    if new_id is None:
        new_id = "%s-%03d" % (prefix, next_number(scan, prefix))
    values[0] = new_id
    if sealed:
        values[si] = make_seal(last_seal(rows, si, genesis(t)), canonical(values, si))
    row = join_row(values)
    if target is not None:
        lines[rows[target][0]] = row
    else:
        lines.insert(end, row)
    if sealed:
        lines = write_head(lines)
    write_lines(path, lines)
    return new_id


# ---------------------------------------------------------------- history
def append_history(lines, entries):
    """Append rows to the file's Change history table, creating the section if needed."""
    head = next((i for i, l in enumerate(lines) if l.startswith("#") and "change history" in l.lower()), None)
    new_rows = [join_row([clean(x) for x in e]) for e in entries]
    if head is None:
        while lines and not lines[-1].strip():
            lines.pop()
        lines += ["", "## Change history",
                  "Ledger changes made with `evidence_log.py update` and `supersede`. Newest last; do not edit earlier rows.",
                  "", join_row(HISTORY_HEADER), "|" + "|".join(["---"] * len(HISTORY_HEADER)) + "|"] + new_rows + [""]
        return lines
    i = head + 1
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith("#"):
            break
        if s.startswith("|") and i + 1 < len(lines) and SEP_RE.match(lines[i + 1].strip()):
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                j += 1
            return lines[:j] + new_rows + lines[j:]
        i += 1
    block = [join_row(HISTORY_HEADER), "|" + "|".join(["---"] * len(HISTORY_HEADER)) + "|"] + new_rows
    return lines[:head + 1] + block + lines[head + 1:]


def find_ledger_row(lines, t, entry_id, path=None):
    _, header, rows, _ = find_section_table(lines, *(section_for(t, path) if path else SECTIONS[t]))
    for ln, cells in rows:
        if row_id(cells) == entry_id:
            return header, ln, cells + [""] * (len(header) - len(cells))
    raise LogError("%s not found in its ledger table (%s)" % (entry_id, SECTIONS[t][0]))


# ---------------------------------------------------------------- commands
def cmd_add(args):
    t = args.type
    if t in LEDGER_TYPES:
        paths = ledger_paths(args, t)
        print(append_entry(paths[0], t, args.set, args.today, also_scan=paths[1:]))
    else:
        print(append_entry(evidence_write_path(args), t, args.set, args.today))
    return 0


def locate_ledger_row(args, t, entry_id):
    """(path, lines, header, line_no, cells) of a ledger row, searching every possible home."""
    for path in ledger_paths(args, t):
        if not path.exists():
            continue
        lines = read_lines(path)
        try:
            header, ln, cells = find_ledger_row(lines, t, entry_id, path)
            return path, lines, header, ln, cells
        except LogError:
            continue
    raise LogError("%s not found in its ledger table" % entry_id)


def ledger_type(entry_id, allowed):
    m = re.match(r"^([A-Z]+)-(\d+)$", entry_id)
    if not m or m.group(1) not in allowed:
        return None
    return m.group(1)


def cmd_update(args):
    t = ledger_type(args.id, LEDGER_TYPES)
    if t is None:
        raise LogError("update works only on ledger entries (A-, Q-, R-, D-, W-). Evidence entries are append-only: "
                       "add a new entry that supersedes the old one.")
    path, lines, header, ln, cells = locate_ledger_row(args, t, args.id)
    changes = []
    for item in args.set:
        key, val = parse_pair(item)
        k = match_column(header, key, args.id)
        name = header[k].strip()
        if t in UPDATABLE and name.lower() not in UPDATABLE[t]:
            raise LogError("%s's %r field cannot be changed in place, so the record of what was decided stays intact. "
                           "Record the change as a new entry: evidence_log.py supersede %s --set ... "
                           "(fields %s- rows allow in place: %s)" % (args.id, name, args.id, t, ", ".join(sorted(UPDATABLE[t]))))
        new = clean(val)
        if new != cells[k]:
            changes.append((name, cells[k], new))
            cells[k] = new
    if not changes:
        print("%s unchanged" % args.id)
        return 0
    lines[ln] = join_row(cells)
    lines = append_history(lines, [(args.today, args.id, n, o or "(empty)", v or "(empty)", args.note or "") for n, o, v in changes])
    write_lines(path, lines)
    print("%s updated (%s); recorded in Change history" % (args.id, ", ".join(n for n, _, _ in changes)))
    return 0


def cmd_supersede(args):
    t = ledger_type(args.id, ("D", "W"))
    if t is None:
        raise LogError("supersede works on decisions (D-) and waivers (W-).")
    path = target_path(args, t)
    header, _, cells = find_ledger_row(read_lines(path), t, args.id)
    sk = match_column(header, STATUS_COLUMN[t], args.id)
    old_status = cells[sk]
    if old_status.lower().startswith(("superseded", "overridden")):
        raise LogError("%s is already %s." % (args.id, old_status))
    new_id = append_entry(path, t, args.set, args.today)
    lines = read_lines(path)
    header, ln, cells = find_ledger_row(lines, t, args.id)
    new_status = ("overridden by %s" if args.overridden else "superseded by %s") % new_id
    cells[sk] = new_status
    lines[ln] = join_row(cells)
    lines = append_history(lines, [(args.today, args.id, header[sk].strip(), old_status or "(empty)", new_status,
                                    args.note or "replaced by %s" % new_id)])
    write_lines(path, lines)
    print(new_id)
    return 0


def cmd_verify(args):
    errors, warnings, seen, numbers = [], [], {}, {}
    entries = 0
    for path in evidence_files(args):
        lines = read_lines(path)
        errors.extend("%s: %s." % (path.name, h) for h in head_problems(lines))
        for t in EVIDENCE_TYPES:
            try:
                _, header, rows, _ = find_section_table(lines, *SECTIONS[t])
            except LogError:
                continue
            si = seal_index(header)
            if si is None:
                warnings.append("%s: the %s table has no Seal column (pre-2.0 format); run `evidence_log.py upgrade`" % (path.name, t))
            for rid, kind, ln in table_problems(header, rows, genesis(t)):
                where = "%s line %d" % (path.name, ln + 1)
                if kind == "mismatch":
                    errors.append("%s (%s): seal does not match. This entry, or the entry before it, was edited or removed "
                                  "after it was logged." % (rid, where))
                elif kind == "unsealed-inserted":
                    errors.append("%s (%s): no seal, between sealed entries (inserted by hand?)." % (rid, where))
                else:
                    warnings.append("%s (%s): no seal (written by hand?). Check it, then run `evidence_log.py seal`." % (rid, where))
            for ln, cells in rows:
                rid = row_id(cells)
                m = re.match(r"^([A-Z]+)-(\d+)$", rid)
                if m:
                    numbers.setdefault(m.group(1), set()).add(int(m.group(2)))
                if not is_placeholder(cells, si):
                    entries += 1
                    seen.setdefault(rid, []).append("%s line %d" % (path.name, ln + 1))
    for rid, where in sorted(seen.items()):
        if len(where) > 1:
            errors.append("%s is used by %d entries (%s)." % (rid, len(where), "; ".join(where)))
    for prefix, nums in sorted(numbers.items()):
        missing = [n for n in range(min(nums), max(nums)) if n not in nums]
        if missing:
            warnings.append("%s- numbering has gaps (%s): an entry may have been deleted." % (
                prefix, ", ".join("%s-%03d" % (prefix, n) for n in missing[:10])))
    for e in errors:
        print("ERROR: " + e)
    for w in warnings:
        print("warning: " + w)
    if errors or (args.strict and warnings):
        print("FAIL: evidence log integrity check failed (%d error(s), %d warning(s))." % (len(errors), len(warnings)))
        if errors:
            print("Restore the original rows from version control and append correcting entries. Only a person may approve "
                  "`evidence_log.py reseal`.")
        return 1
    print("OK: %d evidence entries; seals intact%s." % (entries, " (%d warning(s))" % len(warnings) if warnings else ""))
    return 0


def cmd_seal(args):
    sealed, blocked = [], []
    for path in evidence_files(args):
        s, b = seal_file(path, args.today)
        sealed += s
        blocked += b
    if not sealed:
        print("Nothing to seal.")
    if blocked:
        print("Not sealed (they sit between sealed entries, so sealing them would hide an insertion): %s. "
              "A person can approve `reseal --from <id> --reason ...`." % ", ".join(blocked))
        return 1
    return 0


def seal_file(path, today):
    lines = read_lines(path)
    head = head_problems(lines)
    if head and not head[0].startswith("the seal head is missing"):
        raise LogError("%s: %s. Sealing would hide it; restore the entry, or a person may approve `reseal`." % (path.name, head[0]))
    sealed, blocked = [], []
    for t in EVIDENCE_TYPES:
        try:
            _, header, rows, _ = find_section_table(lines, *SECTIONS[t])
        except LogError:
            continue
        si = seal_index(header)
        if si is None:
            raise LogError("This log has no Seal column yet; run `evidence_log.py upgrade` first.")
        probs = table_problems(header, rows, genesis(t))
        if any(k == "mismatch" for _, k, _ in probs):
            raise LogError("The %s table has a broken seal; run `verify`. Sealing would hide it, so only a person may "
                           "approve `reseal`." % t)
        blocked += [rid for rid, k, _ in probs if k == "unsealed-inserted"]
        trailing = {ln for _, k, ln in probs if k == "unsealed"}
        prev = genesis(t)
        for ln, cells in rows:
            if is_placeholder(cells, si):
                continue
            cells = cells + [""] * (len(header) - len(cells))
            if ln in trailing:
                cells[si] = make_seal(prev, canonical(cells, si))
                lines[ln] = join_row(cells)
                sealed.append(row_id(cells))
            if cells[si].strip():
                prev = cells[si].strip()
    if sealed:
        write_lines(path, write_head(lines))
        append_entry(path, "VAL", [
            "check type=Integrity", "scope=%s" % ", ".join(sealed), "method=evidence_log.py seal",
            "result=pass", "findings=Sealed %d %s written by hand; the tool did not re-check their content" % (
                len(sealed), "entry" if len(sealed) == 1 else "entries"),
            "action=Check these entries against their sources"], today)
        print("Sealed %d hand-written entr%s in %s: %s (logged as a VAL- entry)." % (
            len(sealed), "y" if len(sealed) == 1 else "ies", path.name, ", ".join(sealed)))
    return sealed, blocked


def cmd_reseal(args):
    if not (args.reason or "").strip():
        raise LogError("reseal needs --reason \"...\"; it is written to the log as an L- entry.")
    for path in evidence_files(args):
        done = reseal_file(path, args)
        if done:
            return 0
    raise LogError("%s not found in any evidence table." % args.start)


def reseal_file(path, args):
    lines = read_lines(path)
    for t in EVIDENCE_TYPES:
        try:
            _, header, rows, _ = find_section_table(lines, *SECTIONS[t])
        except LogError:
            continue
        si = seal_index(header)
        start = next((k for k, (_, cells) in enumerate(rows) if row_id(cells) == args.start), None)
        if start is None:
            continue
        if si is None:
            raise LogError("This log has no Seal column yet; run `evidence_log.py upgrade` first.")
        prev = last_seal(rows[:start], si, genesis(t))
        changed = []
        for ln, cells in rows[start:]:
            if is_placeholder(cells, si):
                continue
            cells = cells + [""] * (len(header) - len(cells))
            new = make_seal(prev, canonical(cells, si))
            if cells[si].strip() != new:
                cells[si] = new
                lines[ln] = join_row(cells)
                changed.append(row_id(cells))
            prev = new
        write_lines(path, write_head(lines))
        append_entry(path, "L", [
            "item=Integrity override: re-sealed %s" % (", ".join(changed) if changed else args.start),
            "why unverified=%s" % args.reason,
            "impact=These entries may have changed after they were first logged; compare them with version control before relying on them",
            "plan=Review the affected rows against git history and their sources",
            "owner=%s" % (args.owner or "the person who approved the reseal")], args.today)
        print("Re-sealed %d entr%s from %s; logged as an L- entry." % (len(changed), "y" if len(changed) == 1 else "ies", args.start))
        return True
    return False


def cmd_upgrade(args):
    for path in evidence_files(args):
        upgrade_file(path, args.today)
    return 0


def upgrade_file(path, today):
    lines = read_lines(path)
    tables, sealed = 0, 0
    for t in EVIDENCE_TYPES:
        try:
            hl, header, rows, _ = find_section_table(lines, *SECTIONS[t])
        except LogError:
            continue
        if seal_index(header) is not None:
            continue
        tables += 1
        width = len(header)
        lines[hl] = join_row(header + ["Seal"])
        lines[hl + 1] = "|" + "|".join(["---"] * (width + 1)) + "|"
        prev = genesis(t)
        for ln, cells in rows:
            cells = cells + [""] * (width - len(cells))
            cells.insert(width, "")
            if not is_placeholder(cells, width):
                cells[width] = make_seal(prev, canonical(cells, width))
                prev = cells[width]
                sealed += 1
            lines[ln] = join_row(cells)
    if not tables:
        if read_head(lines) is None and any(n for _, n in table_heads(lines).values()):
            write_lines(path, write_head(lines))
            append_entry(path, "VAL", ["check type=Integrity", "scope=Evidence log format",
                                       "method=evidence_log.py upgrade: added the seal head", "result=pass",
                                       "findings=The seal head records each table's last entry from today on", "action=None"], today)
            print("%s: added the seal head; logged as a VAL- entry." % path.name)
        else:
            print("%s: already in the sealed format; nothing to do." % path.name)
        return
    write_lines(path, write_head(lines))
    append_entry(path, "VAL", [
        "check type=Integrity", "scope=Evidence log format", "method=evidence_log.py upgrade: added the Seal column",
        "result=pass",
        "findings=Sealed %d existing entries. They were sealed retroactively, so the seals say nothing about edits before today; git history does" % sealed,
        "action=None", "re-run when=Never"], today)
    print("%s: upgraded %d table(s); sealed %d existing entries; logged as a VAL- entry." % (path.name, tables, sealed))


def cmd_next(args):
    path = target_path(args, args.type)
    lines = read_lines(path)
    _, header, rows, _ = find_section_table(lines, *section_for(args.type, path))
    si = seal_index(header)
    scan = id_scan_lines(path, lines)
    if args.type in LEDGER_TYPES:
        for extra in ledger_paths(args, args.type)[1:]:
            if extra.exists():
                scan = scan + content_lines(extra)
    taken = content_ids(scan)
    last_content = max([k for k, (_, cells) in enumerate(rows) if not is_placeholder(cells, si)] or [-1])
    target = next((k for k, (_, cells) in enumerate(rows) if k > last_content and is_placeholder(cells, si)), None)
    prefix = PREFIX[args.type]
    if target is not None:
        cand = row_id(rows[target][1])
        if re.match(r"^%s-\d+$" % re.escape(prefix), cand) and cand not in taken:
            print(cand)
            return 0
    print("%s-%03d" % (prefix, next_number(scan, prefix)))
    return 0


def cmd_list(args):
    t = args.type
    paths = ledger_paths(args, t) if t in LEDGER_TYPES else evidence_files(args)
    want = PREFIX[t] + "-" if t else None
    for l in [x for p in paths if p.exists() for x in read_lines(p)]:
        s = l.strip()
        if not s.startswith("|"):
            continue
        cells = split_row(s)
        rid = row_id(cells)
        if not ID_CELL_RE.match(rid) or is_placeholder(cells):
            continue
        if want and not rid.startswith(want):
            continue
        rest = [c for c in cells[1:] if c and not re.match(r"^[0-9a-f]{10}$", c)]
        print("%s  %s" % (rid, " | ".join(rest)[:110]))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version="%(prog)s " + __version__)
    ap.add_argument("--docs", default="docs", help="docs directory (default: docs)")
    ap.add_argument("--log", default=None, help="file to use instead of the default for the entry type")
    ap.add_argument("--today", default=datetime.date.today().isoformat(), help=argparse.SUPPRESS)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("type", choices=sorted(SECTIONS))
    a.add_argument("--set", action="append", default=[], metavar="COLUMN=VALUE")
    u = sub.add_parser("update")
    u.add_argument("id", help="ledger entry ID such as D-004, A-002, Q-001, R-003, W-001")
    u.add_argument("--set", action="append", default=[], metavar="COLUMN=VALUE")
    u.add_argument("--note", help="why it changed (written to the Change history)")
    s = sub.add_parser("supersede")
    s.add_argument("id", help="decision or waiver ID such as D-004 or W-001")
    s.add_argument("--set", action="append", default=[], metavar="COLUMN=VALUE")
    s.add_argument("--overridden", action="store_true", help="the user overrode the decision (status 'overridden by ...')")
    s.add_argument("--note", help="why it was replaced (written to the Change history)")
    v = sub.add_parser("verify")
    v.add_argument("--strict", action="store_true", help="also fail on warnings (unsealed rows, numbering gaps, old format)")
    sub.add_parser("seal")
    r = sub.add_parser("reseal")
    r.add_argument("--from", dest="start", required=True, metavar="ID")
    r.add_argument("--reason", required=True)
    r.add_argument("--owner", help="who approved it (recorded in the L- entry)")
    sub.add_parser("upgrade")
    n = sub.add_parser("next")
    n.add_argument("type", choices=sorted(SECTIONS))
    l = sub.add_parser("list")
    l.add_argument("type", nargs="?", choices=sorted(SECTIONS))
    args = ap.parse_args(argv)
    fn = {"add": cmd_add, "update": cmd_update, "supersede": cmd_supersede, "verify": cmd_verify, "seal": cmd_seal,
          "reseal": cmd_reseal, "upgrade": cmd_upgrade, "next": cmd_next, "list": cmd_list}[args.cmd]
    try:
        return fn(args)
    except LogError as e:
        print("error: %s" % e, file=sys.stderr)
        return e.code


if __name__ == "__main__":
    sys.exit(main())
