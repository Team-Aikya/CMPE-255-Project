from p2.detector import Detection
from p2.tracker import FishTracker


def test_sampled_gap_uses_only_observed_grid():
    tracker = FishTracker(max_gap=2, min_track_len=2)
    det = Detection(.1, .1, .2, .2, .9)
    tracker.update([det], 0, 0.)
    tracker.update([], 6, .2)
    tracker.update([], 12, .4)
    tracker.update([det], 18, .6)
    tracks = tracker.finish()
    assert len(tracks) == 1
    assert [b.frame_idx for b in tracks[0].boxes] == [0, 6, 12, 18]
    assert [b.t for b in tracks[0].boxes] == [0., .2, .4, .6]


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


def test_tracker_handles_multiple_fish_with_global_assignment():
    tracker = FishTracker(max_gap=2, min_track_len=3)
    for frame in range(5):
        tracker.update([
            Detection(.10 + frame * .01, .10, .20 + frame * .01, .20, .9),
            Detection(.70 - frame * .01, .70, .80 - frame * .01, .80, .9),
        ], frame, frame / 5)
    tracks = tracker.finish()
    assert len(tracks) == 2
    assert {track.track_id for track in tracks} == {1, 2}
    assert all(len(track.boxes) == 5 for track in tracks)

