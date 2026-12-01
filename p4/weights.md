# P4 Model Weights (`p4/weights/`)

Trained weights are gitignored (`p4/weights/` stays out of git per `COMMON.md` section 9.10).

## Behavior When Weights Are Missing (No Weights Required for Tests/CI)
`DiseaseClassifier` loads weights **lazily** on real video clips:
- **Synthetic seed clips (`synth:*`):** Always use `p4/baseline.py:BaselineClassifier` (`evidence["backend"] = "baseline"`). Teammates and CI do **not** need `model.joblib` to pass `STRICT=1 make test-p4`, `make test-integration MEMBER=p4`, or `make test-all`.
- **Real video files without `p4/weights/model.joblib`:** `ModelClassifier` raises `FileNotFoundError`, which `DiseaseClassifier` catches and returns **`[]` (no visual findings)** rather than running the classical baseline (`ALLOW_BASELINE_ON_REAL_VIDEO = False` in `p4/config.py`). This prevents noisy false alarms on real aquarium footage because `BaselineClassifier` only scores `0.164` Macro-F1 on real photos (see `p4/LIMITS.md`).
- **Real video files with `p4/weights/model.joblib` present:** `DiseaseClassifier` runs `ModelClassifier` (`evidence["backend"] = "model"`), subject to the real-clip false-alarm guards in `p4/config.py` (`REAL_MIN_CROP_PX = 48`, `SKIP_FIN_DAMAGE_TOP_DOWN = True`, etc.).

## Where to Get the Trained Weights
- **Model file:** `p4/weights/model.joblib` (~2.51 MB, `HistGradientBoostingClassifier` multi-label bundle trained on `data/p4`, test 4-class macro-F1 = `0.794`, 3-visual macro-F1 = `0.757`).
- **Shared team drive link:** [CMPE-255 Shared Drive (`model.joblib`)](https://drive.google.com/drive/folders/0AJCk1IlRQgjxUk9PVA)

## How to Place Them
1. Download `model.joblib` from the shared team drive link above.
2. Place it at:
   ```
   p4/weights/model.joblib
   ```
3. Verify it loads on real clips by running:
   ```bash
   REAL=perception,disease python scripts/eval.py
   ```
   (Synthetic seed clips still report `backend="baseline"`; real video clips use `backend="model"` once `p4/weights/model.joblib` is present.)

## Reproducing Locally
If you have the raw datasets under `resources/disease_images/`:
```bash
python -m p4.data_prep
python -m p4.train
python -m p4.eval_classifier
```
