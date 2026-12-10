# Deploying the AquaWatch demo to Google Cloud Run

This folder holds everything needed to put the Streamlit demo (`p1/app.py`) on a public URL.

| file | what it does |
|---|---|
| `deploy.sh` | One command: enables the APIs, stages the build context, builds on Cloud Build, deploys to Cloud Run |
| `Dockerfile` | Python 3.11 slim image (plus ffmpeg) that serves the app on `$PORT` (8080) via `serve.py` |
| `cloudbuild.yaml` | Cloud Build steps: build the image, run `smoke_test.py` inside it, push to Artifact Registry |
| `smoke_test.py` | Fails the build if the app can't import, clips are missing, or the annotated video has no frames or isn't H.264 |
| `serve.py` | Container entrypoint: installs the H.264 shim, then runs `streamlit run p1/app.py` |
| `h264_patch.py` | Temporary shim: the Linux OpenCV wheel can't write H.264, so annotated videos are re-encoded with ffmpeg (browsers don't play `mp4v`). Remove once `p1/render.py` handles this |

## Deploy

Prerequisites: `gcloud` signed in (`gcloud auth login`), a project with billing enabled, and the demo clips unzipped into `resources/videos/` (see `docs/demo.md`). Local Docker is **not** needed.

```sh
deploy/deploy.sh                      # uses the current gcloud project, region us-central1
PROJECT=my-proj REGION=us-west1 deploy/deploy.sh   # override
```

The script prints the service URL at the end. Re-run it to ship a new version; each run gets a timestamped image tag.

## What goes into the image

The repo `.gitignore` excludes the demo videos and model weights, so `deploy.sh` copies a clean build context instead of uploading the repo root:
`core/`, `p1/`–`p4/`, `requirements.txt`, `tests/fixtures/` (seed clips), `resources/benchmark/`, `resources/videos/*/clips/` (~36 MB) and `docs/metrics/figures/` (images for the "Model & metrics" tab).
Optional weights are included if present locally: `p2/weights/fish_world.onnx` (see `p2/MODEL.md`) and `p4/weights/model.joblib` (see `p4/weights.md`). Without them those stages use their built-in fallbacks, same as a fresh local clone.

## Service settings

Public (`--allow-unauthenticated`), 2 vCPU / 4 GiB, 60-minute request timeout, session affinity (Streamlit uses a websocket per browser session), scale to zero when idle, at most 3 instances.

## Known limits

- **Uploads over 32 MB fail.** Cloud Run caps HTTP/1 request bodies at 32 MB. The built-in clips are well under this; for larger videos, trim them first.
- **Results are not kept.** Each analysis writes to the container's temp disk (in memory on Cloud Run) and disappears when the instance stops.
- **Cold start.** The first visit after an idle period takes a few seconds while an instance starts.

## Tear down

```sh
gcloud run services delete aquawatch --region us-central1
gcloud artifacts repositories delete aquawatch --location us-central1
```
