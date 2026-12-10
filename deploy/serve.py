"""Container entrypoint: install the H.264 shim, then run `streamlit run p1/app.py` in this process.

Usage: python deploy/serve.py [streamlit flags...]
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import h264_patch  # noqa: E402

print("H.264 transcoding:", "on" if h264_patch.install() else "off (ffmpeg not found)", flush=True)

from streamlit.web import cli  # noqa: E402

sys.argv = ["streamlit", "run", os.path.join(ROOT, "p1", "app.py"), *sys.argv[1:]]
sys.exit(cli.main())
