# AquaWatch Streamlit demo image for Cloud Run.
# Build context is a staged copy of the repo made by deploy/deploy.sh (not the raw repo root),
# so the gitignored demo clips and any local model weights are included and .venv/data are not.
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
    STREAMLIT_SERVER_HEADLESS=true \
    PORT=8080

# libglib2.0-0: needed by opencv-python-headless at import time.
# ffmpeg (with libx264): re-encodes annotated videos to browser-playable H.264 (deploy/h264_patch.py).
RUN apt-get update \
    && apt-get install -y --no-install-recommends libglib2.0-0 ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Dependencies first, so code-only changes reuse this layer.
COPY requirements.txt ./requirements.txt
COPY p1/requirements.txt ./p1/requirements.txt
COPY p2/requirements.txt ./p2/requirements.txt
COPY p3/requirements.txt ./p3/requirements.txt
COPY p4/requirements.txt ./p4/requirements.txt
RUN pip install -r requirements.txt -r p1/requirements.txt -r p2/requirements.txt \
                -r p3/requirements.txt -r p4/requirements.txt

COPY . .
RUN useradd --create-home --uid 1000 app \
    && mkdir -p /app/data && chown -R app:app /app/data
USER app

EXPOSE 8080
CMD ["sh", "-c", "exec python deploy/serve.py --server.port=${PORT} --server.address=0.0.0.0"]
