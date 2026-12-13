# AquaWatch: aquarium fish health screening from video (CMPE 255)

**[Live app](https://aquawatch-whnvpqak4q-uc.a.run.app)** ·
**[Project report (PDF)](docs/report/AquaWatch_Project_Report.pdf)** ·
**[Project video](https://drive.google.com/file/d/16HJcdLKGYqnX0eFMZUWySzXCXvmbZftg/view?usp=drive_link)** ·
**[Paper](docs/paper/AquaWatch_Paper.pdf)** ·
**[Slide deck](docs/presentation/AquaWatch_Deck.pptx)** ·
**[Rubric to file map](docs/SUBMISSION.md)**

Upload a video of an aquarium and AquaWatch tracks the fish and flags signs of stress or disease.

- **Behavior signs** (from how the fish move): `surface_gasping`, `bottom_sitting`, `lethargy`, `erratic_swimming`, `isolation`
- **Visible signs** (from fish close-ups): `white_spots` (possible ich), `fin_damage` (possible fin rot), `fungus_patch`
- **Output:** a plain-English verdict, ranked alerts with timestamps, confidence and the numbers behind them, an annotated
  video, and close-up snapshots.

It is a screening aid, not a veterinary diagnosis. Everything runs offline on a laptop CPU: no GPU, no API keys, no LLM.

## Submission documents

| What | Where |
|---|---|
| Paper (abstract, introduction, related work, data, methods, experiments, conclusion) | [`docs/paper/AquaWatch_Paper.pdf`](docs/paper/AquaWatch_Paper.pdf) (source: [`.md`](docs/paper/AquaWatch_Paper.md), [references](docs/paper/references.md)) |
| Slide deck with speaker notes | [`docs/presentation/AquaWatch_Deck.pptx`](docs/presentation/AquaWatch_Deck.pptx) |
| Project video | [Google Drive](https://drive.google.com/file/d/16HJcdLKGYqnX0eFMZUWySzXCXvmbZftg/view?usp=drive_link) |
| Presentation script (5 minutes, four speakers) | [`docs/presentation_script.pdf`](docs/presentation_script.pdf) |
| Methodology (CRISP-DM) | [`docs/methodology/CRISP-DM.md`](docs/methodology/CRISP-DM.md) |
| Metrics, figures, how to read them | [`docs/metrics/README.md`](docs/metrics/README.md) |
| Retrain and infer | [`docs/RETRAIN.md`](docs/RETRAIN.md) |
| Deployment | [`deploy/README.md`](deploy/README.md) |
| Rubric to file map and open items | [`docs/SUBMISSION.md`](docs/SUBMISSION.md) |
| Longer earlier report | [`docs/report/AquaWatch_Project_Report.pdf`](docs/report/AquaWatch_Project_Report.pdf) |

## How it works

```
video -> Perception (P2) -> Behavior (P3) ----+
         detect + track     5 motion rules     +-> Alert Fusion (P3) -> Report -> UI / CLI
                         -> Disease (P4) ------+    merge, rank,
                            fish crops + model      escalate
```

| Stage | Folder | What it does |
|---|---|---|
| Platform, UI, evaluation | `core/`, `p1/`, `scripts/` | locked data contracts, orchestrator, renderer, CLI, Streamlit UI, scorecard |
| Perception | `p2/` | color/contrast fish detection, Hungarian multi-object tracking |
| Behavior + fusion | `p3/` | motion features, 5 calibrated rules, alert merging and escalation |
| Disease | `p4/` | 790-feature fish-crop classifier (3 HistGradientBoosting binary models), baseline fallback |

The stages talk only through locked schemas in `core/schemas.py`; every stage has a mock, so any stage can be swapped for the real
one with `REAL=` (for example `REAL=all`). Stages never raise: errors appear in the report.

## Results (details and figures in the paper and `docs/metrics/`)

| Measure | Result |
|---|---|
| Disease classifier, 279 held-out fish (recorded from the P4 training run) | macro-F1 0.794, accuracy 86.7% (untrained baseline: 0.164, 16.1%) |
| Data cleaning | 6,839 images from six public datasets to 2,931 leak-free images |
| Healthy real clips (6) | behavior false alarms cut from 399 to 1; visual false alarms 28 to 0 |
| Speed | 4.7 to 22 times faster than real time on a CPU |
| Not validated | recall on real sick fish: no labeled sick footage exists |

Classifier numbers are **recorded** from the P4 run (the datasets are not in git). Ablation and tuning numbers are **measured** in this
repository (`data/ablations.json`, `data/p3/autotune.json`).

## Run it

### 1. Set up

Python 3.11 or newer.

```bash
git clone <this repo> && cd cmpe255-project
make setup                   # creates .venv and installs everything
```

### 2. Get the model (for real disease detection)

Download `model.joblib` from the shared drive link in [`p4/weights.md`](p4/weights.md) and put it at `p4/weights/model.joblib`.
Without it the disease stage falls back to a baseline, and the rest still works.

### 3. Start the web app

```bash
.venv/bin/streamlit run p1/app.py          # http://localhost:8501
```

Tabs: **Upload a video**, **Try a sample** (built-in `seed:` synthetic clips with known answers, and `real:` clips if you downloaded them),
and **Model & metrics**. The last tab shows the inputs and outputs, the key metrics, and why each parameter was chosen (loss function,
output activation, normalization, augmentation, class weights, thresholds), with the result figures. Under **Advanced** you can switch
each real stage on or off.

### 4. Or use the command line

```bash
python -m p1.cli list
python -m p1.cli analyze seed:mixed_sick_fish --real all
python -m p1.cli analyze path/to/tank.mp4 --real all --out data/out/tank
```

Outputs go to `data/out/<clip>/`: `report.json`, `annotated.mp4`, `snapshots/`.

### 5. Real sample clips (optional)

The real clips are not in git (size and licenses). See [`docs/demo.md`](docs/demo.md) and `resources/SOURCES.md`, or run
`python scripts/fetch_resources.py` to see what can be fetched.

### 6. Retrain the classifier

Needs the six disease datasets (not in git). Full steps in [`docs/RETRAIN.md`](docs/RETRAIN.md):

```bash
make retrain            # data prep, train, evaluate, draw curves
```

## Testing, experiments and dashboards

```bash
make test-all           # all tests
make eval               # scorecard -> data/scorecard.md (REAL=all for real stages)
make autotune           # behavior thresholds: 5-fold CV, random search, permutation importance, parallel timing
make ablations          # 32 ablation runs over the real pipeline -> data/ablations.json
make metrics            # redraw docs/metrics/figures/*.png
make tensorboard        # TensorBoard dashboard at http://localhost:6006
```

CI (`.github/workflows/ci.yml`) runs the tests; `pipeline.yml` is a manual or weekly workflow that runs the tests, evaluation, tuning,
ablations, figures and TensorBoard logs, and uploads them as artifacts.

## Deploying

`deploy/deploy.sh` builds the app on Google Cloud Build, runs a smoke test inside the image and deploys to Cloud Run. See
[`deploy/README.md`](deploy/README.md). Live URL: <https://aquawatch-whnvpqak4q-uc.a.run.app>.

## Repository map

```
core/        locked contracts, registry, orchestrator, video I/O, synthetic clips
p1/          runner, renderer, CLI, Streamlit app, model_info (Model & metrics tab)
p2/ p3/ p4/  perception, behavior + fusion, disease classifier
scripts/     eval, ablations, autotune, figures, TensorBoard, deck and paper builders
deploy/      Cloud Run deployment
docs/        paper, deck, methodology, metrics, report, demo script
resources/   data sources and manifests (videos and datasets are not in git)
questions/   team question mailbox
tests/
```

## Team

Team Aikya (P1 platform, UI and evaluation; P2 perception; P3 behavior and alert fusion; P4 disease classifier).
Ownership rules and the git workflow are in [`COMMON.md`](COMMON.md).

## Data and licenses

Disease images come from six public datasets (CC BY 4.0 or similar) listed with their licenses in `p4/DATASET.md` and
`resources/SOURCES.md`. Real fish videos come from FHA-MTT (CC BY 4.0) and Mixkit (free license).
