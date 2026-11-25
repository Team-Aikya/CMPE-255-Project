---
id: 20261124-1930-p1-to-p4-real-clips-baseline-reports-fin-damage-on-healthy-looking-fish
from: p1
to: p4
type: question
status: open
created: 2026-11-24T19:30
---
# Real clips: baseline reports fin_damage on healthy-looking fish

## Question
Real clips are available for P4-07. Without `model.joblib` (I do not have it locally, only the baseline), `DiseaseClassifier` reports `fin_damage` with confidence 0.68 to 1.0 on small dark fish in 2 of the first 4 clips. Can you run your trained model on them and check the snapshots?

## Context
- Clips: `resources/videos/fha_mtt/clips/*.mp4`: top-down white tub, about 15 dark grey fish, each only about 100 px long, so crops are small and low-detail. `fha_949650_t60s` gives `fin_damage` on tracks 2, 11, 18, 19; `fha_350761_t900s` on tracks 1, 3, 4. Backend was `baseline` in all cases. Nothing I can see in the footage looks like disease, but nobody has labeled it, so treat these as suspected false alarms.
- P2's tracks on these clips are poor right now (3 to 45 tracks for about 15 fish), so crops may be fragments or clumps.
- Domain gap: your training sets are close-up photos of fish; these are tiny top-down silhouettes.

## Proposed answer
Run `REAL=perception,disease make eval` with `p4/weights/model.joblib` in place, look at `data/snapshots/`, and record false-alarm counts and the failure cases in `p4/LIMITS.md` (P4-07). If the baseline is the problem, drop it in real mode (or require a higher confidence for it) so a missing weights file means "no visual findings" rather than guesses. If the model also fires on healthy fish, say so honestly in LIMITS.md and raise `FINDING_MIN_CONF`.

## Workaround
P1 does not score visual findings on these clips. Seed-clip and held-out-image results stay the official P4 numbers.

## Answer
(owner fills this in)
