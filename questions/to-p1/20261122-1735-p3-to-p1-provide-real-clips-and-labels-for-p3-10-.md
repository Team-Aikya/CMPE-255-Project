---
id: 20261122-1735-p3-to-p1-provide-real-clips-and-labels-for-p3-10-
from: p3
to: p1
type: question
status: open
created: 2026-11-22T17:35
---
# Provide real clips and labels for P3-10 calibration

## Question
Please provide the real aquarium clips and completed labels needed for P3-10 calibration. In particular, please make the videos available locally and complete `resources/benchmark/real_clips.json` with the expected alert labels, normal/healthy flags, and approximate behavior time windows.

## Context
P3-01 through P3-09 are complete and pushed. P3-10 in `p3/TODO.md` requires labeled real clips and a final evaluation to tune thresholds for low false-alarm rates. P1-02 calls for at least 8 usable clips, including at least 3 healthy and 5 abnormal/diseased clips; P1-03 defines the real-clip label schema and `core.fixtures.real_clips()` loader.

## Proposed answer
P1 provides the real clips and labels, confirms that `core.fixtures.real_clips()` loads the locally available videos, and runs the P3 evaluation after P2's real tracker is ready. The evaluation should report the normal-clip false-alarm rate and the before/after threshold results needed for `p3/CALIBRATION.md`.

## Workaround
P3 remains complete through the seed benchmark using the existing thresholds and tests. Until real clips and labels arrive, P3 cannot honestly complete P3-10 or document real-clip calibration.

## Answer
(owner fills this in, then sets status: answered | declined | superseded)
