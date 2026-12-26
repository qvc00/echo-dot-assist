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
| ESPHome: `cancel()` lets go of a run's reply only, never an announcement (the timeout below is a new caller) | `46db8ff0` | `zakleszczenie-timeout` | `main` `93ea5577` (cherry-pick) |
| Timeout (30 s in LISTENING or THINKING): Home Assistant is told to stop, as by the button | `297ffa1c` | `zakleszczenie-timeout` | – |
| ESPHome: a run still open in Home Assistant is dropped at the next start (a reply cut while its LLM talks) | `a2a255b5` | `zakleszczenie-timeout` | – |
| Sendspin: voice stop setting (`sendspin_voice_stop`, on by default; off leaves `<wake word>, stop` to Home Assistant) | `4a58452f` | `sendspin-voice-stop` | – |
| Arbitration score setting (`arbitration_score`: the front end's, as before, by default / by loudness / by voice; the network falls back to the front end's while one Echo scores another way) | `da07a401` | `arbitration-score` | – |

Each fix is a cherry-pick (`-x`) of its topic branch without the topic branch's `CHANGELOG.md`, `PLAN.md` and
`docs/` changes, so merging a new upstream release rarely conflicts. `git diff <upstream tag> release` shows the
fixes and this file, nothing else. When upstream takes a fix, its version wins and the row goes.

## Releases

- `release` is upstream's latest stable tag (never a beta), merged, plus the fixes above. A push to `release` makes
  `build.yml` build, sign (environment `release`) and publish `v<commit time>`.
- New stable upstream releases come in by themselves: `sync.yml` on the default branch `fork-sync` checks upstream's
  latest stable release daily and merges it into `release`. A clean merge is pushed and published as above (nothing
  is published unless every build and test passes). A merge that conflicts opens an issue and is resolved by hand: a
  branch from `release`, upstream's changes win and the fixes go on anew, CI through a pull request to `release`,
  then the branch is pushed to `release`. A clean merge whose build fails is put right the same way.
- When upstream takes a fix, the merge may well be clean: its row above then goes by hand.
- `main` of this fork is not used: a push there would publish a beta.
