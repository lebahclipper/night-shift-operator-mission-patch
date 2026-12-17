# Night Shift Operator: Retro-Futuristic Mission Patch

[![make.fun bounty](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=makefun_bounty)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/lebahclipper/night-shift-operator-mission-patch/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=makefun_bounty)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/lebahclipper/night-shift-operator-mission-patch/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=makefun_bounty)

A stdlib-only Python program that procedurally draws one original
high-contrast retro-futuristic mission patch for an autonomous night-shift
AI operator: a cream robot operator against an orange sun disc and crescent
moon, inside a stitched circular patch with bold arc lettering
("NIGHT SHIFT" / "OPERATOR") in a hand-drawn stroke font, mid-century
navy / cream / orange palette.

`main.py` renders at 2x supersample, box-downsamples to 1024x1024 and
writes `entry.png` (hand-rolled PNG encoder via `struct` + `zlib`, no
third-party libraries) to `$MAKEFUN_OUTPUT_DIR` or `/output`.
Deterministic: same bytes every run.

```sh
python3 -P -s main.py
```
