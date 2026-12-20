## What and why
<!-- What does this change, and what problem does it solve? -->

## Type
- [ ] Skill instructions (`SKILL.md`, `references/`, `templates/`)
- [ ] Script change (`scripts/`)
- [ ] Plugin (commands, manifests, evals)
- [ ] Team library (org standards, regime card)
- [ ] Tooling / CI / docs

## Checklist
- [ ] `python tools/validate_skill.py` passes locally (static checks and the test suite)
- [ ] Behaviour changes: tried at least one scenario from `tests/scenarios.md` (say which, and what happened); trigger changes: ran `claude plugin eval . --tag trigger`
- [ ] Script changes: still standard library only and offline; a test in `tests/test_scripts.py` covers the new behaviour
- [ ] New files in `references/`, `templates/` or `scripts/` are mentioned in `SKILL.md`
- [ ] Release: `VERSION`, `metadata.version`, `plugin.json` and script `__version__` bumped together; `CHANGELOG.md` updated
- [ ] No secrets, customer data or personal data added
- [ ] Regime cards: primary sources linked, `status` and `last_verified` honest, added to `regimes/INDEX.md`
