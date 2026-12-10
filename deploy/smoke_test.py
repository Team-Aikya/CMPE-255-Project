"""Smoke test run inside the built image by Cloud Build (deploy/cloudbuild.yaml).

Checks that the app imports, the demo clips are present, and an annotated video can be
rendered end to end with mock stages, as H.264 (browsers will not play the "mp4v" fallback).
"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cv2  # noqa: E402

import h264_patch  # noqa: E402

shim = h264_patch.install()  # same as deploy/serve.py, before p1.runner is imported
from p1 import runner  # noqa: E402

print("opencv", cv2.__version__, "| H.264 shim:", "on" if shim else "off")
clips = runner.available_clips()
print(f"{len(clips)} clips available:", ", ".join(sorted(clips)))
real = [s for s in clips.values() if s.startswith("real:")]
if not real:
    sys.exit("FAIL: no real clips found in the image (resources/videos/*/clips missing?)")

from p1 import model_info  # noqa: E402

figs = [n for n in model_info.CLASSIFIER_FIGURES if model_info.figure_path(n)]
print(f"{len(figs)}/{len(model_info.CLASSIFIER_FIGURES)} model figures found")
if not figs:
    sys.exit("FAIL: no figures for the Model & metrics tab (docs/metrics/figures missing?)")

clip = runner.resolve_clip("seed:mixed_sick_fish")
report, tracks = runner.analyze(clip, set())
out = tempfile.mkdtemp()
paths = runner.write_outputs(clip, tracks, report, out)
video = paths.get("video")
if not video or not os.path.isfile(video):
    sys.exit("FAIL: annotated video was not written")

cap = cv2.VideoCapture(video)
fourcc = int(cap.get(cv2.CAP_PROP_FOURCC))
codec = "".join(chr((fourcc >> 8 * i) & 0xFF) for i in range(4))
frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
cap.release()
print(f"annotated video: {os.path.getsize(video)} bytes, {frames} frames, codec {codec!r}")
if frames <= 0:
    sys.exit("FAIL: annotated video has no frames")
if codec.lower() not in ("avc1", "h264"):
    sys.exit("FAIL: annotated video is not H.264; browsers will not play it in the UI")
print("OK")
