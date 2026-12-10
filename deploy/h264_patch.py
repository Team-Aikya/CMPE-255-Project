"""Make annotated videos browser-playable inside the Cloud Run image.

On Linux the pip OpenCV wheel cannot encode H.264, so p1/render.py falls back to "mp4v"
(MPEG-4 Part 2), which browsers will not play in st.video. This wraps
p1.render.render_annotated so its output is re-encoded to H.264 with the system ffmpeg.
It must be installed before p1.runner is imported (runner binds the function at import).
Deployment-only shim; the proper fix belongs in p1/render.py (see questions/to-p1).
"""
import os
import shutil
import subprocess


def _to_h264(path: str) -> None:
    tmp = path + ".h264.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-an", "-c:v", "libx264",
           "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp]
    if subprocess.run(cmd).returncode == 0 and os.path.getsize(tmp) > 0:
        os.replace(tmp, path)
    elif os.path.exists(tmp):
        os.remove(tmp)  # keep the original file if transcoding fails


def install() -> bool:
    """Patch the renderer; returns False (no-op) when ffmpeg is not installed."""
    if not shutil.which("ffmpeg"):
        return False
    from p1 import render

    if getattr(render.render_annotated, "_h264", False):
        return True
    original = render.render_annotated

    def render_annotated(clip, tracks, report, out_path):
        path = original(clip, tracks, report, out_path)
        if path and os.path.isfile(path):
            _to_h264(path)
        return path

    render_annotated._h264 = True
    render.render_annotated = render_annotated
    return True
