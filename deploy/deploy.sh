#!/usr/bin/env bash
# Build and deploy the AquaWatch Streamlit demo to Google Cloud Run.
# Usage (from anywhere):  deploy/deploy.sh
# Override defaults with env vars, e.g.  PROJECT=my-proj REGION=europe-west1 deploy/deploy.sh
set -euo pipefail

PROJECT="${PROJECT:-$(gcloud config get-value project 2>/dev/null)}"
REGION="${REGION:-us-central1}"
SERVICE="${SERVICE:-aquawatch}"
REPO="${REPO:-aquawatch}"
TAG="${TAG:-$(date +%Y%m%d-%H%M%S)}"
IMAGE="${REGION}-docker.pkg.dev/${PROJECT}/${REPO}/${SERVICE}:${TAG}"

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
[ -n "$PROJECT" ] || { echo "No GCP project set: run 'gcloud config set project <id>' or pass PROJECT=..." >&2; exit 1; }
echo "Project: $PROJECT  Region: $REGION  Service: $SERVICE"
echo "Image:   $IMAGE"

# 1. APIs and the image repository (idempotent).
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com \
  --project "$PROJECT"
if ! gcloud artifacts repositories describe "$REPO" --location "$REGION" --project "$PROJECT" >/dev/null 2>&1; then
  gcloud artifacts repositories create "$REPO" --repository-format docker --location "$REGION" \
    --project "$PROJECT" --description "AquaWatch demo images"
fi

# 2. Stage a clean build context. The repo .gitignore excludes the demo clips and weights,
#    so we copy exactly what the app needs instead of uploading the repo root.
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
cd "$ROOT"
rsync -a --exclude '__pycache__' --exclude '*.pyc' --exclude '.pytest_cache' \
  core p1 p2 p3 p4 requirements.txt "$STAGE/"
mkdir -p "$STAGE/tests" "$STAGE/resources" "$STAGE/deploy"
rsync -a tests/fixtures "$STAGE/tests/"
rsync -a resources/benchmark "$STAGE/resources/"
mkdir -p "$STAGE/docs/metrics"
rsync -a docs/metrics/figures "$STAGE/docs/metrics/"   # images for the UI's "Model & metrics" tab
for d in resources/videos/*/clips; do   # only the short demo clips, not raw downloads
  [ -d "$d" ] && mkdir -p "$STAGE/$(dirname "$d")" && rsync -a "$d" "$STAGE/$(dirname "$d")/"
done
cp deploy/Dockerfile "$STAGE/Dockerfile"
cp deploy/smoke_test.py deploy/h264_patch.py deploy/serve.py "$STAGE/deploy/"
for w in p2/weights p4/weights; do
  if [ -d "$w" ]; then echo "Including model weights: $w"; else echo "No $w (stage falls back to its built-in default)"; fi
done
echo "Build context: $(du -sh "$STAGE" | cut -f1)"

# 3. Build, smoke-test and push on Cloud Build (no local Docker needed).
gcloud builds submit "$STAGE" --project "$PROJECT" --region "$REGION" \
  --config "$ROOT/deploy/cloudbuild.yaml" --substitutions "_IMAGE=$IMAGE"

# 4. Deploy. Public URL; scales to zero when idle; capped at 3 instances to bound cost.
gcloud run deploy "$SERVICE" --project "$PROJECT" --region "$REGION" \
  --image "$IMAGE" --platform managed --allow-unauthenticated \
  --port 8080 --cpu 2 --memory 4Gi --timeout 3600 \
  --concurrency 10 --min-instances 0 --max-instances 3 \
  --session-affinity --cpu-boost

echo
echo "Deployed: $(gcloud run services describe "$SERVICE" --project "$PROJECT" --region "$REGION" --format 'value(status.url)')"
