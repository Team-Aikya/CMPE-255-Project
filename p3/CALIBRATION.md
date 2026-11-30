# P3 calibration notes

All thresholds live in `p3/thresholds.py`. This file records why they changed and
what `make eval` reported before and after each change.

## Seed benchmark (P3-06)

Thresholds marked "seed-calibrated" in `p3/thresholds.py` (`SLOW`, `LETHARGY_REL`,
`ISO_DIST`) were set so every seed clip yields its expected behavior labels and
`normal_baseline` yields none. The seed clips are synthetic; this proves the
plumbing, not real accuracy.

## 2026-11-29: top-down view (real FHA-MTT clips)

**Why.** The 10 FHA-MTT clips (`resources/videos/fha_mtt/clips/`, `clip.meta["view"] ==
"top_down"`) film the tub from above. Image y is not water depth, so the top and
bottom image bands are tub walls, not the surface or floor
(`questions/to-p3/20261124-1930-p1-to-p3-top-down-...`).

**Change.**
- New `DEPTHLESS_VIEWS = ("top_down",)` and `DEPTH_ZONE_LABELS = ("surface_gasping",
  "bottom_sitting")` in `p3/thresholds.py`. `BehaviorAnalyzer` never emits the depth-zone
  labels for a depthless view. Clips without a `view` key (all seed clips) are side view
  and behave exactly as before.
- `lethargy` normally excludes fish that are surface-gasping or bottom-sitting (the more
  specific label wins). In a depthless view those zones mean nothing, so a slow fish is
  judged the same wherever it is in the frame. Without this, whether a slow fish was
  flagged depended only on its distance from the image edge.
- No numeric threshold changed.
- Tests: `p3/tests/test_view.py`.

**Results** (`REAL=perception,behavior,fusion make eval`, P4 disease mocked, P2 perception
from `develop` at `7faf936`).

Seed benchmark, before and after: micro P/R/F1 (1.0, 1.0, 1.0), false-alarm rate on
normal clips 0.0, stage errors 0. Unchanged.

Real clips: behavior findings per label, summed over all 10 clips (clips with at least
one alert in brackets). Each finding became exactly one alert.

| label | before | after |
|---|---|---|
| surface_gasping | 26 (7/10) | 0 (0/10) |
| bottom_sitting | 35 (9/10) | 0 (0/10) |
| lethargy | 22 (7/10) | 59 (10/10) |
| erratic_swimming | 0 (0/10) | 0 (0/10) |
| isolation | 5 (4/10) | 5 (4/10) |
| **total** | **88** | **64** |

Per clip, after (tracks / lethargy / isolation): `fha_949650_t60s` 26/9/1,
`fha_949650_t900s` 29/8/0, `fha_350761_t60s` 27/2/1, `fha_350761_t900s` 25/10/0,
`fha_751958_t60s` 26/6/0, `fha_751958_t900s` 23/8/0, `fha_152227_t60s` 21/5/0,
`fha_152227_t900s` 19/7/0, `fha_552263_t60s` 23/3/1, `fha_552263_t900s` 16/1/2.
Stage errors 0 on every clip.

**The lethargy rise.** 37 of the 59 lethargy findings are fish that the old rule excluded
only because they sat in an image-edge band. They are mostly long tracks (median 16.6 s,
range 3.4 to 29.8 s) with median speed about 0.010 against a group median of about 0.028
normalized units/s; 58 of 59 hit the absolute threshold `LETHARGY_ABS = 0.015`.

**Visual check (2026-11-29).** Six lethargy tracks have median speed exactly 0, all near a
frame corner (`fha_949650_t60s` tracks 23 and 24, `fha_949650_t900s` 28, `fha_350761_t900s` 1
and 17, `fha_152227_t60s` 2). Frames from the middle of each track show **real fish resting
along the tub wall**, not clutter. Track 23 boxes two fish together and track 28 covers only
part of a fish, both known P2 limits (`p2/LIMITS.md`). So at least some of these lethargy alerts are
probably healthy carp resting, which points to the current `LETHARGY_ABS` being too
sensitive for this footage. That is the reason to tune once healthy labels exist.

**Status: unvalidated.** The clips are unlabeled (`resources/benchmark/real_clips.json`),
and P2 still reports 16 to 30 tracks for about 15 fish (`p2/LIMITS.md`), so we cannot tell
real lethargy from resting fish, tracker fragments, or static false detections.
`lethargy`, `erratic_swimming` and `isolation` alerts on these clips are not counted as
right or wrong.

## Still open for P3-10

- Tune `LETHARGY_ABS` / `LETHARGY_REL` and `ISO_DIST` for false alarms once P1 labels a
  few real clips and P2 tracking stabilizes.
- Tolerate ID flicker: merge findings of tracks that overlap in time and space. P2 notes that
  tracks can end and restart with a new ID after occlusion (`p2/HANDOFF.md`).
- Use `Box.conf`: P2 gives interpolated (not directly detected) boxes reduced confidence, but
  P3 features currently treat every box the same.
