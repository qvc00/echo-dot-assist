# This fork

`qvc00/echo-dot-assist` publishes signed releases of its own: the stable releases of
[Gamer92000/echo-dot-assist](https://github.com/Gamer92000/echo-dot-assist) (its branch `release`) with a few fixes
on top, until upstream has them. An Echo that runs one of this fork's builds takes its online updates from here
(Release channel) and trusts this fork's release key. Everything else is upstream's: read its README and wiki.

## Fixes on top of upstream

| Fix | On `release` | Topic branch | Upstream |
|---|---|---|---|
| Arbitration offset counts in Echo network mode too | `4a6116df` | `arbitration-offset` | PR #343 |
| Wake word sensitivity (`wake_sensitivity`: normal / as while music plays / as while an alarm rings) | `0340aa5a` | `wake-sensitivity` | issue #254 |
| Log: the engine's score of each wake word and near miss | `dad51eec` | `wake-sensitivity` | – |

Each fix is a cherry-pick (`-x`) of its topic branch without the topic branch's `CHANGELOG.md`, `PLAN.md` and
`docs/` changes, so merging a new upstream release rarely conflicts. `git diff <upstream tag> release` shows the
fixes and this file, nothing else. When upstream takes a fix, its version wins and the row goes.

## Releases

- `release` is upstream's latest stable tag (never a beta), merged, plus the fixes above. A push to `release` makes
  `build.yml` build, sign (environment `release`) and publish `v<commit time>`.
- New stable upstream releases are merged into `release` as they come; a merge that conflicts is resolved by hand,
  the fixes laid on anew.
- `main` of this fork is not used: a push there would publish a beta.
