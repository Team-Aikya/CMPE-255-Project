---
id: 20261129-1734-p3-to-p1-label-a-few-healthy-real-clips-so-p3-10-
from: p3
to: p1
type: question
status: open
created: 2026-11-29T17:34
---
# Label a few healthy real clips so P3-10 can measure false alarms

## Question
Can you mark at least 2 to 3 real clips as healthy (`labeled: true`, `expected.normal: true`, `alert_labels: []`) in `resources/benchmark/real_clips.json`? P3-10 tunes thresholds to cut false alarms on healthy clips, and right now there is no healthy real clip to measure against.

## Context
- P3-10 (`p3/TODO.md`): "tune thresholds to reduce false alarms on healthy clips". The earlier P3 question (`questions/to-p1/20261122-1735-p3-to-p1-provide-real-clips-and-labels-for-p3-10-.md`) got the clips, but all 10 are `labeled: false`.
- `resources/SOURCES.md` says FHA-MTT has no per-file healthy/diseased labels, so the P1-03 plan of taking the split from the dataset does not work.
- P3 now skips `surface_gasping` and `bottom_sitting` on `view: top_down` clips (PR #9). With real P2 perception, the remaining behaviors give `lethargy` on 10/10 clips (59 findings) and `isolation` on 4/10 (5 findings). Numbers are in `p3/CALIBRATION.md`. Without a healthy reference, we cannot say whether these are false alarms.
- A visual check of the six motionless lethargy tracks found real fish resting against the tub wall. Resting is likely normal for these carp, so many lethargy alerts may be false alarms. Healthy labels would confirm it.

## Proposed answer
Either or both:
1. Watch the 10 FHA-MTT clips once and mark the 2 to 3 where every fish looks clearly active and normal as `normal: true`. Skip any clip you are unsure about.
2. Add 2 to 3 Mixkit healthy-tank clips (COMMON.md section 5 lists them for "false-alarm check on healthy tanks") as `normal: true`. They are side view, so P3 can also test `surface_gasping` and `bottom_sitting` false alarms on real footage.

P3 does not need diseased labels for this step; healthy clips alone let P3 tune toward zero false alarms.

## Workaround
P3 keeps the seed-calibrated thresholds (seed F1 1.0, 0 false alarms on `normal_baseline`) and treats every real-clip behavior alert as unvalidated in `p3/CALIBRATION.md`. P3-10 stays unticked.

## Answer
(owner fills this in, then sets status: answered | declined | superseded)
