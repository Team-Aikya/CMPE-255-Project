"""Build the optional fish-only ONNX detector from public YOLO-Worldv2 weights.

Run once with network access: ``.venv/bin/python -m p2.prepare_world_weights``.
Runtime inference uses OpenCV only; the temporary build environment is removed.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from p2 import config


ROOT = Path(__file__).resolve().parents[1]
TARGET = Path(__file__).resolve().parent / "weights" / config.WORLD_MODEL_FILE
BUILD_PACKAGES = (
    "ultralytics==8.4.224",
    "onnx==1.23.2",
    "onnxruntime==1.32.0",
    "onnxslim==0.1.99",
    "git+https://github.com/ultralytics/CLIP.git@7ffa84b3bfa40c42ecc1c77147a855e69cb2dd40",
)


def _run(args: list[str], cwd: Path) -> None:
    subprocess.run(args, cwd=cwd, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="rebuild an existing model")
    args = parser.parse_args()
    if TARGET.is_file() and not args.force:
        print(f"Model already exists: {TARGET}")
        return

    scratch = ROOT / "data" / "p2"
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="world-build-", dir=scratch) as name:
        work = Path(name)
        env_dir = work / "env"
        uv = shutil.which("uv")
        if uv:
            _run([uv, "venv", str(env_dir), "--python", "3.11"], work)
        else:
            if sys.version_info >= (3, 14):
                raise RuntimeError("Install uv or run this builder with Python 3.11–3.13")
            _run([sys.executable, "-m", "venv", str(env_dir)], work)
        python = str(env_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))
        if uv:
            _run([uv, "pip", "install", "--python", python, *BUILD_PACKAGES], work)
        else:
            _run([python, "-m", "pip", "install", *BUILD_PACKAGES], work)

        build_code = (
            "from ultralytics import YOLO\n"
            "model = YOLO('yolov8s-worldv2.pt')\n"
            "model.set_classes(['fish'])\n"
            "model.export(format='onnx', imgsz=640, opset=12, simplify=True)\n"
        )
        _run([python, "-c", build_code], work)
        exported = work / "yolov8s-worldv2.onnx"
        if not exported.is_file():
            raise RuntimeError("YOLO-Worldv2 did not produce an ONNX file")
        import cv2

        cv2.dnn.readNetFromONNX(str(exported))  # validate on the project runtime
        digest = hashlib.sha256(exported.read_bytes()).hexdigest()
        TARGET.parent.mkdir(parents=True, exist_ok=True)
        os.replace(exported, TARGET)
        print(f"Prepared {TARGET} (SHA-256 {digest})")


if __name__ == "__main__":
    main()
