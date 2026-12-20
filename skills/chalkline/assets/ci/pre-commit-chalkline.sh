#!/usr/bin/env bash
# Optional git pre-commit hook for a PROJECT repo with a Chalkline blueprint in docs/.
# Install:  cp pre-commit-chalkline.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
# When docs/ changes it refuses the commit if an evidence entry was edited or removed (seals,
# manifest and HEAD), then regenerates the index so it is committed together with the docs.
set -euo pipefail
PY="${PYTHON:-python3}"
if git diff --cached --name-only | grep -q '^docs/'; then
  if ! git diff --quiet -- docs/; then
    echo "chalkline: docs/ has unstaged changes. Stage or stash them first, so the index matches what you commit." >&2
    exit 1
  fi
  if [ -e docs/15-evidence-and-validation-log.md ] || [ -d docs/15-evidence-and-validation-log ]; then
    "$PY" tools/chalkline/evidence_log.py --docs docs verify
  fi
  "$PY" tools/chalkline/blueprint_index.py --docs docs update
  git add docs/INDEX.md docs/.blueprint/manifest.json
fi
