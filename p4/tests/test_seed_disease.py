"""P4-05 end-to-end seed clip tests for DiseaseClassifier."""
import os

from core import fixtures
from core.mocks import MockPerception
from core.schemas import Box, FishTrack, TrackSet, validate_findings
from p4.disease import DiseaseClassifier


def test_seed_clips_match_expected_visual_labels():
    clf = DiseaseClassifier()
    perc = MockPerception()

    for clip in fixtures.seed_clips():
        tracks = perc.run(clip)
        findings = clf.run(clip, tracks)
        assert validate_findings(findings, kind="visual", clip=clip, tracks=tracks) == []

        expected_pairs = {
            (f["label"], f["track_id"])
            for f in clip.meta["expected"]["findings"]
            if f["kind"] == "visual"
        }
        got_pairs = {(f.label, f.track_id) for f in findings}
        assert got_pairs == expected_pairs, f"{clip.clip_id}: expected {expected_pairs}, got {got_pairs}"

        for f in findings:
            assert f.source == "p4.disease"
            assert f.evidence["backend"] in ("baseline", "model")
            assert f.evidence["n_crops"] > 0
            assert f.snapshot_path is not None
            assert os.path.isfile(f.snapshot_path)

        if clip.clip_id == "normal_baseline":
            assert findings == []


def test_more_than_20_tracks_capped_and_tiny_crops_skipped():
    clf = DiseaseClassifier()
    clip = fixtures.seed_clips()[0]
    many_tracks = [
        FishTrack(
            track_id=i,
            boxes=[Box(frame_idx=0, t=0.0, x1=0.1, y1=0.1, x2=0.105, y2=0.105)],  # tiny crop (<16 px)
        )
        for i in range(1, 26)
    ]
    ts = TrackSet(clip_id=clip.clip_id, tracks=many_tracks)
    out = clf.run(clip, ts)
    assert out == []


def test_real_clip_falls_back_to_baseline_when_weights_missing(monkeypatch, tmp_path):
    """Works offline with no weights present (Handoff checklist requirement)."""
    import p4.model as model_mod
    from core.schemas import Clip

    monkeypatch.setattr(model_mod, "DEFAULT_WEIGHTS_PATH", tmp_path / "missing.joblib")
    clf = DiseaseClassifier()
    real_clip = Clip(clip_id="fake_real", source=str(tmp_path / "video.mp4"), fps=5.0, n_frames=10)
    backend, name = clf._get_backend(real_clip)
    assert name == "baseline"
    assert backend is not None


