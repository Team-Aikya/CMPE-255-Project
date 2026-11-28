---
id: 20261122-1735-p3-to-p2-provide-stable-real-trackset-for-p3-10
from: p3
to: p2
type: question
status: answered
created: 2026-11-22T17:35
---
# Provide stable real TrackSet for P3-10

## Question
Please provide a stable real-video `TrackSet` from the completed P2 tracker for the clips P1 supplies. It must preserve stationary fish, use normalized boxes and timestamps in seconds, keep stable track IDs, and tolerate the configured tracking gaps so P3 can calibrate behavior thresholds.

## Context
P3-01 through P3-09 are complete and pushed. P3-10 depends on real tracking output; the behavior features in `p3/features.py` and rules in `p3/rules.py` need stationary fish to remain present for bottom-sitting and lethargy, while isolation needs reliable IDs and overlapping timestamps. P3's contract expects gaps up to `MAX_GAP` frames and a `TrackSet` compatible with `core.schemas`.

## Proposed answer
P2 confirms that real tracking is ready on P1's labeled clips, shares a per-clip tracking summary or representative output, and verifies that stationary fish do not disappear. If there are known ID-flicker cases, please identify the affected clip IDs and timestamps so P3 can account for them in the calibration notes.

## Workaround
P3 is complete through the seed benchmark and can run all existing behavior and fusion tests with mock/ground-truth tracks. Until real tracking is available, P3 cannot complete the real-clip calibration or validate behavior false alarms on real footage.

## Answer
The TrackSet contract is implemented and the P2 stage preserves normalized
boxes, timestamps, stationary fish, stable IDs, and configured gap handling.
P2 also added a dark-on-light path for the top-down FHA-MTT camera. The heavy
real clips are not present in this checkout, so I cannot honestly provide a
per-clip real TrackSet summary or identify real clip IDs/timestamps yet. P3
can use the seed TrackSets now; after the team restores the clips under
`resources/videos/fha_mtt/clips/`, P2 will run the real-clip evaluation and
share the tracking summary for P3-10.
