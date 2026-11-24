from p2.detector import Detection
from p2.tracker import FishTracker


def test_tracker_keeps_id_and_interpolates_short_gap():
    tracker = FishTracker(max_gap=2, min_track_len=2)
    tracker.update([Detection(.1, .1, .2, .2, .9)], 0, 0.0)
    tracker.update([], 1, 0.2)
    tracker.update([Detection(.12, .1, .22, .2, .8)], 2, 0.4)
    tracks = tracker.finish()
    assert len(tracks) == 1
    assert tracks[0].track_id == 1
    assert [b.frame_idx for b in tracks[0].boxes] == [0, 1, 2]


def test_tracker_drops_short_tracks():
    tracker = FishTracker(max_gap=1, min_track_len=3)
    tracker.update([Detection(.1, .1, .2, .2, .9)], 0, 0.0)
    tracker.update([], 1, 0.2)
    assert tracker.finish() == []

