# qvc00/echo-dot-assist: branch fork-sync

This branch holds no firmware. It is the fork's default branch only so that the scheduled workflow
[`sync.yml`](.github/workflows/sync.yml) runs (GitHub runs schedules from the default branch alone).

- **The firmware** is [Gamer92000/echo-dot-assist](https://github.com/Gamer92000/echo-dot-assist): read its README and
  wiki.
- **This fork's releases** come from the branch
  [`release`](https://github.com/qvc00/echo-dot-assist/tree/release): upstream's latest stable release with a few
  fixes on top. What they are and how releases come about:
  [`FORK.md`](https://github.com/qvc00/echo-dot-assist/blob/release/FORK.md).
- **`sync.yml`** merges each new stable upstream release into `release` (daily); a clean merge is published by
  `build.yml`, a conflict opens an issue and is resolved by hand.
- **`heartbeat.txt`**: the time of the last keepalive commit (GitHub turns a public fork's schedule off after 60 days
  without activity).
