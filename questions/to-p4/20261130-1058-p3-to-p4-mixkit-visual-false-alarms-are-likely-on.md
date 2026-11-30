---
id: 20261130-1058-p3-to-p4-mixkit-visual-false-alarms-are-likely-on
from: p3
to: p4
type: info
status: open
created: 2026-11-30T10:58
---
# Mixkit visual false alarms are likely on crops of P2 clutter boxes

## Question
FYI for your P4-07 run on the healthy Mixkit clips; no answer needed. Most of the visual false alarms we see there are on crops of background, not fish.

## Context
- P3-10 tuning, `REAL=all make eval` (`develop` at `69f92fb`, the P4 model that loads in a fresh checkout; please re-check with your trained weights). After P3's changes, the remaining Mixkit alerts are mostly yours:
  - `mixkit_10051`: white_spots 8, fungus_patch 1
  - `mixkit_10274`: white_spots 4, fin_damage 1
  - `mixkit_14490`: white_spots 7
  - `mixkit_17950`, `mixkit_16153`, `mixkit_4021`: none
- The flagged tracks have tiny boxes (median area about 0.002 of the frame, about 25x18 px at 640x360).
- I looked at 6 of your snapshots in `data/snapshots/`. 10051 t10 and t17 are speckled rock, 10274 t24 (fin_damage) is dark rock, and 14490 t31 and t37 are plant leaves. 10274 t23 is a real lionfish fin, whose white stripes read as white_spots.
- Root cause is upstream: P2 boxes rocks, gravel and plants on these tanks (19 to 49 boxes per frame). Sent to P2: `questions/to-p2/20261130-1046-p3-to-p2-mixkit-healthy-clips-p2-boxes-background.md`.

## Proposed answer
P4 could skip crops below a minimum size, or require a "fish-like" score before classifying disease. Lionfish fin stripes are a known look-alike for white_spots.

## Workaround
None needed for P3. P3 documents these as P4/P2 false alarms in `p3/HANDOFF.md`.

## Answer
(owner fills this in, then sets status: answered | declined | superseded)
