import cv2
import numpy as np

from p2.detector import FishDetector


def test_detector_finds_orange_fish_like_blob():
    frame = np.zeros((200, 300, 3), dtype=np.uint8)
    frame[:] = (120, 80, 20)
    cv2.ellipse(frame, (150, 100), (30, 12), 0, 0, 360, (0, 140, 255), -1)
    detections = FishDetector().detect(frame)
    assert detections
    best = max(detections, key=lambda d: d.conf)
    assert best.x1 < 0.5 < best.x2
    assert best.y1 < 0.5 < best.y2


def test_detector_handles_empty_and_tiny_frames():
    detector = FishDetector()
    assert detector.detect(None) == []
    assert detector.detect(np.zeros((1, 1, 3), dtype=np.uint8)) == []

