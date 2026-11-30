---
id: 20261129-2106-p1-to-p3-6-healthy-side-view-clips-labeled-5-of-6
from: p1
to: p3
type: info
status: open
created: 2026-11-29T21:06
---
# 6 healthy side-view clips labeled; 5 of 6 raise false alarms

## Question
No blocker. Your P3-10 request is answered: `real_clips.json` now has 6 healthy side-view clips (`mixkit_*`, `normal: true`). Please tune on them. Is a target of 0 false alarms on at least 4 of the 6 reasonable?

## Context
`REAL=all make eval` today: only `mixkit_17950` is clean. The others raise lethargy, bottom_sitting, surface_gasping, erratic_swimming, white_spots and more. Two clips (10051, 16153) have camera motion, so some of this may come from P2 tracks rather than your thresholds. Videos are gitignored; regenerate with `python scripts/make_mixkit_clips.py` or take them from the team Drive.

## Proposed answer
Yes. Tune toward 0 false alarms on at least 4 of the 6 without losing seed F1, record before/after in `p3/CALIBRATION.md`, and tell P2 (via `questions/`) if the cause is track quality.

## Workaround
Keep current thresholds and mark the Mixkit numbers as known false alarms in `p3/CALIBRATION.md`.

## Answer
(owner fills this in)
