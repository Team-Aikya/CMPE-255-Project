# P2 perception limitations

The current detector is an offline classical baseline. It combines HSV color
saliency with a constrained slow-learning MOG2 fallback and a contour filter.
It is not a trained fish detector and should not be treated as production-grade.

Known risks to check on real clips:

- Fish whose color is close to the water/background can be missed.
- Strong reflections, glare, bubbles, plants, or decorations can create false
  detections.
- Fish that overlap can be merged into one contour and may receive one ID.
- Very small, distant, or heavily occluded fish may be filtered by area.
- Abrupt camera motion or lighting changes can temporarily disturb MOG2.
- Long occlusions can end a track and cause a new ID after the gap limit.
- The seed cartoons are much cleaner than real aquarium footage; seed scores do
  not represent real-world accuracy.
- FHA-MTT top-down clips have been checked. On `fha_949650_t60s` at 0 s, the
  upper-right cluster is one box around multiple fish; the fish near the left
  center and right edge lack boxes. Screenshot: `data/p2/fha_949650_t60s_checked.jpg`.
- On `fha_949650_t900s` at 0 s, the upper-right cluster merges several fish
  and several fish along both tub walls lack boxes. Screenshot:
  `data/p2/fha_949650_t900s_checked.jpg`.
- On `fha_350761_t60s` at 0 s, several crowded fish at lower left get
  overlapping boxes and one at upper right is missed. Screenshot:
  `data/p2/fha_350761_t60s_checked.jpg`.
- Full-clip track counts range from 21 to 30 for roughly 15 visible fish;
  these include ID fragmentation and cannot be interpreted as fish counts.
- The seed benchmark records 16 ID switches across 10 clips (mean 1.6),
  within the P2-04 target of at most 2 per clip. Nine of ten seed clips
  have a track count within one of ground truth.
- The real clips are unlabeled. We measured robustness and visual examples,
  not real-video detection recall or disease/behavior accuracy.

P3 and P4 can consume the `TrackSet` through `REAL=perception` and the shared
pipeline. Per-clip outputs are generated in `data/p2/<clip_id>.json` by
`python -m p2.eval_tracking`; those files and screenshots are gitignored and
must be regenerated locally. P3 should not evaluate surface or bottom
behavior in this top-down view. P4 should treat merged/partial boxes as weak
crops and inspect snapshots before interpreting visual findings.

