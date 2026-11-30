---
id: 20261129-1734-p3-to-p2-motionless-tracks-at-frame-corners-real-
from: p3
to: p2
type: question
status: open
created: 2026-11-29T17:34
---
# Motionless tracks at frame corners: real fish or static clutter

## Question
On the real clips, six tracks never move (median speed exactly 0) and all sit near a corner of the frame. Are these real fish resting against the tub wall, or static clutter (tub marks, shadows, glare) that the stationary-fish path keeps as a track? Please also tell P3 when tracking on the real clips improves, so P3-10 can be re-run.

## Context
- P3-10 (`p3/TODO.md`). Run: `REAL=perception,behavior,fusion`, `develop` at `7faf936`, P3 branch `feature/p3-skeleton` (PR #9).
- P3 flags each of these as `lethargy`. If they are clutter, they are false alarms caused by perception, and P3 should not tune its thresholds around them.

| clip | track | time (s) | boxes | mean cx, cy |
|---|---|---|---|---|
| fha_949650_t60s | 23 | 18.0-29.8 | 60 | 0.909, 0.121 |
| fha_949650_t60s | 24 | 19.0-29.2 | 52 | 0.826, 0.139 |
| fha_949650_t900s | 28 | 24.2-29.8 | 29 | 0.803, 0.096 |
| fha_350761_t900s | 1 | 0.0-29.6 | 149 | 0.138, 0.934 |
| fha_350761_t900s | 17 | 6.4-29.8 | 118 | 0.888, 0.099 |
| fha_152227_t60s | 2 | 0.0-29.8 | 150 | 0.052, 0.825 |

- More generally, the 16 to 30 tracks per clip for about 15 fish (`p2/LIMITS.md`) inflate P3's per-track alerts, because one fish split into several IDs can be counted several times.

## Proposed answer
P2 checks these six tracks visually. If they are clutter, P2 drops tracks that stay motionless in one spot for the whole clip and have no fish-like shape (or marks them, e.g. lower `Box.conf` or `FishTrack.meta["static"] = True`, so P3 can ignore them). If they are real resting fish, P2 says so, and P3 keeps them. P2 posts a note in this file when the track count on the real clips gets close to the fish count.

## Workaround
P3 keeps all tracks and labels real-clip lethargy alerts as unvalidated in `p3/CALIBRATION.md`. P3 will handle ID flicker on its side (merging findings of tracks that overlap in time and space) as part of P3-10.

## Answer
(owner fills this in, then sets status: answered | declined | superseded)
