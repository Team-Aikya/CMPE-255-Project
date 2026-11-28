# P2 handoff: fish detection and tracking

## Status

P2 code is merged into `develop` through PR #5. It provides the real perception stage used by the shared pipeline. P3 and P4 can integrate against it now. This document describes the current handoff; `p2/TODO.md` defines P2 scope, and `p2/LIMITS.md` records observed failures.

## What P2 provides

- Registry entry: `REAL=perception` (or `REAL=p2`) loads `p2.perception.Perception`. `REAL=all` loads all real stages.
- Entry point: `Perception().run(clip: core.schemas.Clip) -> core.schemas.TrackSet`. The constructor takes no arguments. The pipeline calls this stage before P3 behavior and P4 disease analysis.
- `TrackSet.clip_id` matches the input clip. Each `FishTrack` has a unique integer `track_id` and boxes sorted by strictly increasing `frame_idx`. Box coordinates and confidence are in `[0, 1]`; time `t` is in seconds, and `frame_idx` refers to the original video. `TrackSet.meta` includes `detector`, `stride`, and `n_frames_processed`.
- Fish are detected from color or local dark contrast, including stationary fish. A motion fallback helps when color/contrast does not. The tracker associates detections across sampled frames and interpolates short gaps on that sampled frame grid. It does not fill long gaps or guarantee a permanent ID through crowding or occlusion.
- Invalid or missing clips return a valid empty `TrackSet`; a caught stage error is recorded in `TrackSet.meta["error"]`.

## How to use it

From the repository root after pulling `develop`:

```sh
make setup
STRICT=1 make test-p2
make test-integration MEMBER=p2
REAL=perception make eval
```

For the real FHA-MTT footage, put the ten `.mp4` files in `resources/videos/fha_mtt/clips/` using the filenames listed in `resources/benchmark/real_clips.json`. The videos are gitignored and are **not** in the repository. `core.fixtures.real_clips()` silently omits missing files, so check that it returns ten clips before treating a real-video evaluation as complete.

```sh
.venv/bin/python -c 'from core import fixtures; print(len(fixtures.real_clips()))'
.venv/bin/python -m p2.eval_tracking
REAL=all make eval
```

`p2.eval_tracking` writes a per-clip summary to `data/p2/tracking.md` and serialized `TrackSet` files to `data/p2/<clip_id>.json`. These generated files are local and gitignored; teammates should regenerate them with the clips. The team-wide scorecard belongs to P1 and is produced by `make eval`.

## What P3, P4, and P1 can rely on

- **P3:** Pass the returned `TrackSet` to `BehaviorAnalyzer.run(clip, tracks)`. Stationary fish remain detectable on the seed benchmark, and boxes have second-based timestamps. Tracks may contain short interpolated gaps or end and restart with a new ID after occlusion. The top-down real clips cannot establish surface or bottom behavior, so do not use their apparent vertical image position as water depth.
- **P4:** Pass the same `TrackSet` to `DiseaseClassifier.run(clip, tracks)`. Use normalized boxes and `Box.conf`; `core.video.crop_box` handles cropping. Overlapping fish can be inside one box, and missed body parts can make a crop weak evidence. Inspect snapshots before interpreting real visual findings.
- **P1:** The registry and pipeline already consume P2 without a direct import from another member package. P1 can render boxes and run `REAL=all make eval`. Real clip alerts are listed but cannot be scored against disease or behavior truth because the footage is unlabeled.

## Validation and limits

At the P2 merge, `STRICT=1 make test-p2` passed 13 tests, P2 integration passed 11, and `make test-all` passed 96. `REAL=perception make eval` and `REAL=all make eval` processed all ten local real clips with zero stage errors. On ten labeled synthetic seed clips, P2 measured 0.960 precision, 0.834 recall, 16 ID switches total (1.6 per clip), and track counts within one of ground truth on nine clips. The 60-second synthetic speed check processed 300 sampled frames in 1.30 seconds on the measured machine.

The real clips have about 15 visible fish each but produce 21–30 track IDs per clip. This is ID fragmentation, **not** an estimate of fish count. Real clips lack fish-level labels, so real detection recall, ID accuracy, and downstream alert accuracy are unknown. See `p2/LIMITS.md` for the three visually checked frames and specific failures. P2 does not own behavior rules, disease classification, alert fusion, or the scorecard.
