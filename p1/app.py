"""AquaWatch UI (owner: P1, task P1-06). Run: streamlit run p1/app.py
All logic lives in p1.runner (testable); this file only lays out the page."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # so `core`/`p1` import under streamlit

import streamlit as st  # noqa: E402

from core.registry import STAGES  # noqa: E402
from p1 import runner  # noqa: E402

SEV_ICON = {"critical": "🔴", "warning": "🟠", "info": "🔵"}
STAGE_HELP = {"perception": "P2 detection + tracking", "behavior": "P3 behavior rules",
              "disease": "P4 visual disease classifier", "fusion": "P3 alert fusion"}


def alert_rows(report):
    return [{"": SEV_ICON.get(a.severity, ""), "severity": a.severity, "label": a.label,
             "time": f"{a.t_start:.1f}s to {a.t_end:.1f}s", "confidence": round(a.confidence, 2),
             "fish": ", ".join(map(str, a.track_ids)), "message": a.message} for a in report.alerts]


def main():
    st.set_page_config(page_title="AquaWatch", page_icon="🐟", layout="wide")
    st.title("🐟 AquaWatch")
    st.caption("Analyzes an aquarium video and flags common fish health issues. "
               "A screening aid, not a veterinary diagnosis.")

    avail = runner.real_available()
    with st.sidebar:
        st.header("Pipeline stages")
        real = set()
        for stage in STAGES:
            ok = avail[stage] is None
            use = st.toggle(f"{stage}: real", value=False, disabled=not ok, help=STAGE_HELP[stage])
            if not ok:
                st.caption(f"real {stage} unavailable: {avail[stage]}")
            if use:
                real.add(stage)

    clips = runner.available_clips()
    src = st.radio("Video source", ["Pick a clip", "Upload a video"], horizontal=True)
    spec = None
    if src == "Pick a clip":
        spec = clips[st.selectbox("Clip", list(clips))]
    else:
        up = st.file_uploader("Aquarium video", type=["mp4", "mov", "avi", "mkv"])
        if up is not None:
            tmp = os.path.join(tempfile.mkdtemp(prefix="aquawatch_"), up.name)
            with open(tmp, "wb") as fh:
                fh.write(up.getbuffer())
            spec = tmp

    if st.button("Analyze", type="primary", disabled=spec is None):
        try:
            clip = runner.resolve_clip(spec)
        except ValueError as e:
            st.error(str(e))
            return
        with st.status("Running pipeline...", expanded=False) as status:
            report, tracks = runner.analyze(clip, real)
            status.update(label="Rendering annotated video...")
            out = os.path.join(tempfile.mkdtemp(prefix="aquawatch_out_"), clip.clip_id)
            paths = runner.write_outputs(clip, tracks, report, out)
            status.update(label="Done", state="complete")

        left, right = st.columns([3, 2])
        with left:
            if paths.get("video"):
                st.video(paths["video"])
            else:
                st.warning("No frames could be read from this video.")
        with right:
            st.subheader(f"{len(report.alerts)} alert(s), {report.n_tracks} fish tracked")
            rows = alert_rows(report)
            if rows:
                st.dataframe(rows, hide_index=True, use_container_width=True)
            else:
                st.success("No alerts: nothing abnormal was detected.")
            if report.errors:
                st.error("Stage errors: " + "; ".join(report.errors))
        snaps = [f for f in report.findings if f.snapshot_path]
        if snaps:
            st.subheader("Snapshots")
            cols = st.columns(min(4, len(snaps)))
            for i, f in enumerate(snaps[:8]):
                p = os.path.join(out, f.snapshot_path)
                if os.path.isfile(p):
                    cols[i % len(cols)].image(p, caption=f"{f.label} (fish {f.track_id}, {f.confidence:.2f})")
        with st.expander("Raw findings"):
            st.json([f.to_dict() for f in report.findings])
        with st.expander("Timings and modes"):
            st.json({"modes": report.meta.get("modes"), "timings_s": report.meta.get("timings_s"),
                     "video_seconds": round(clip.duration, 1)})


main()
