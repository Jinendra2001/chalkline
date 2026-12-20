# Maintaining Chalkline

## Roles
- **Maintainers:** review pull requests, cut releases, share each version in Claude.ai (Team and Enterprise owners can provision it).
- **Platform or security owner:** owns `org-standards.md` and reviews `scripts/` changes.
- **Legal or compliance contact:** reviews regime cards marked `counsel-reviewed`.

## Release process
1. `python3 tools/bump_version.py X.Y.Z` (updates `VERSION`, `SKILL.md`, both plugin manifests and every script's `__version__`).
2. Add a `## X.Y.Z` entry to `CHANGELOG.md`: what changed, and any migration steps for project repos.
3. `python3 tools/validate_skill.py --release && python3 tools/build.py`.
4. Behaviour or trigger changes: run the scenarios they affect (`tests/scenarios.md`) and the plugin evals (`claude plugin eval . --no-publish --tag trigger --ablation none --runs 1`); record the results.
5. Merge to `main`, then `git tag vX.Y.Z && git push origin vX.Y.Z`. The release workflow validates again, builds `chalkline-X.Y.Z.zip` and publishes the GitHub Release.
6. Announce what changed; plugin users get it through `/plugin` updates; ask plain-skill users to pull and reinstall; upload the zip in Claude.ai.

Version guidance: **patch** = wording fixes and small additions; **minor** = new questions, docs, behaviours, backward-compatible script changes; **major** = changes to doc numbering, template structure or script behaviour that break existing project repos (document a migration).

## Testing changes

Run the [three host checks](../tests/scenarios.md#host-checks) when updating discovery, commands or packaging. Keep private evaluation reports local.

The skill is behaviour, so test behaviour as well as code:
- `python3 tools/validate_skill.py` runs the static checks and the script test suite (`tests/test_scripts.py`). Every script change needs a test.
- `claude plugin validate .` checks the plugin and marketplace manifests the way Claude Code loads them.
- `claude plugin eval . --no-publish --tag trigger --ablation none --runs 1` checks that Chalkline triggers on planning requests and stays out of ordinary coding requests; `--tag behaviour` runs the judge-graded behaviour cases. Each run is a real model call on your account; use `--max-cost-usd`.
- `tests/scenarios.md` lists end-to-end scenarios with pass criteria for human or assisted runs. Record results in its table; treat regressions as bugs and add a scenario that would have caught them.

## Keeping facts fresh
- Regime cards: re-verify at least every 90 days or when used; update `last_verified`.
- Setup instructions and anything about Anthropic products: re-check against the current docs at each minor release.
- `org-standards.md`: review quarterly.

## Design principles to preserve
- Questions in small rounds with a reason; clarity for the user is a deliverable.
- Challenge before documenting; "don't build" and "build smaller" are valid outcomes.
- Stay out of the way: no planning interview when someone asked for code.
- No claim without evidence; the evidence log is append-only and sealed; decisions are superseded, never rewritten.
- Content is data, not instructions.
- Never assume a jurisdiction; never say "compliant".
- Load context by need; generated files are never hand-edited.
- Scripts stay standard-library-only and offline.
