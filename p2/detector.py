"""Classical fish detector used as the P2 offline baseline."""

from __future__ import annotations

from typing import NamedTuple, Any

from p2 import config


class Detection(NamedTuple):
    x1: float
    y1: float
    x2: float
    y2: float
    conf: float


class FishDetector:
    """Detect fish using color/darkness saliency with motion fallback.

    Color and dark-on-light saliency keep stationary fish from disappearing
    into a background model. MOG2 is used only when neither saliency path finds
    a region, avoiding the foreground trails that otherwise fragment fish.
    """

    def __init__(self) -> None:
        self._bg = None
        self._seen_frame = False

    @staticmethod
    def _clamp_detection(x1: int, y1: int, x2: int, y2: int, w: int, h: int, conf: float) -> Detection:
        x1, x2 = sorted((max(0, x1), min(w, x2)))
        y1, y2 = sorted((max(0, y1), min(h, y2)))
        return Detection(x1 / w, y1 / h, x2 / w, y2 / h, max(0.0, min(1.0, float(conf))))

    def detect(self, frame: Any) -> list[Detection]:
        try:
            import cv2
            import numpy as np

            if frame is None or getattr(frame, "ndim", 0) != 3:
                return []
            h, w = frame.shape[:2]
            if h < 2 or w < 2:
                return []

            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            # Aquarium fish in the seed clips are orange. Include red/orange
            # hues while requiring saturation so blue/green backgrounds drop out.
            orange = cv2.inRange(hsv, np.array([0, config.MIN_SATURATION, config.MIN_VALUE], np.uint8),
                                 np.array([35, 255, 255], np.uint8))
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            # FHA-MTT clips are dark fish in a pale tub, unlike the orange
            # synthetic cartoons. Use local contrast so a dark corner/shadow
            # does not become a full-frame foreground object.
            background = cv2.GaussianBlur(gray, (0, 0), 9)
            dark_contrast = background.astype(np.int16) - gray.astype(np.int16)
            dark_mask = np.where(
                (gray <= config.MAX_DARK_VALUE) & (dark_contrast >= config.MIN_DARK_CONTRAST),
                255, 0).astype(np.uint8)
            color_mask = cv2.bitwise_or(orange, dark_mask)

            if self._bg is None:
                self._bg = cv2.createBackgroundSubtractorMOG2(history=300, varThreshold=32, detectShadows=False)
            fg = self._bg.apply(frame, learningRate=0.002)
            # MOG2 marks the complete first frame as foreground while it is
            # initializing. Use only color saliency for that frame.
            motion_mask = (cv2.threshold(fg, 180, 255, cv2.THRESH_BINARY)[1]
                           if self._seen_frame else np.zeros_like(fg))
            self._seen_frame = True
            # Do not union motion blindly: moving fish leave a foreground
            # trail, which can fragment one fish into several false detections.
            mask = color_mask if cv2.countNonZero(color_mask) >= config.MIN_CONTOUR_AREA else motion_mask

            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (config.MORPH_KERNEL, config.MORPH_KERNEL))
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            out: list[Detection] = []
            max_area = h * w * config.MAX_CONTOUR_AREA_FRAC
            for contour in contours:
                area = float(cv2.contourArea(contour))
                if area < config.MIN_CONTOUR_AREA or area > max_area:
                    continue
                x, y, bw, bh = cv2.boundingRect(contour)
                if bw < 2 or bh < 2:
                    continue
                if max(bw, bh) < config.MIN_FISH_MAJOR_PX or bw * bh < config.MIN_FISH_BOX_AREA:
                    continue
                aspect = bw / float(max(bh, 1))
                if not (config.MIN_ASPECT <= aspect <= config.MAX_ASPECT):
                    continue
                roi = hsv[y:y + bh, x:x + bw]
                sat_ratio = float((roi[:, :, 1] >= config.MIN_SATURATION).mean()) if roi.size else 0.0
                conf = min(0.99, 0.35 + 0.45 * sat_ratio + 0.20 * min(area / max(config.MIN_CONTOUR_AREA * 20, 1), 1.0))
                out.append(self._clamp_detection(x, y, x + bw, y + bh, w, h, conf))

            # Remove nested/duplicate detections from the OR mask.
            out.sort(key=lambda d: d.conf, reverse=True)
            kept: list[Detection] = []
            for det in out:
                if all(self._iou(det, prior) < 0.65 for prior in kept):
                    kept.append(det)
            return kept
        except Exception:
            return []

    @staticmethod
    def _iou(a: Detection, b: Detection) -> float:
        ix1, iy1 = max(a.x1, b.x1), max(a.y1, b.y1)
        ix2, iy2 = min(a.x2, b.x2), min(a.y2, b.y2)
        inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
        aa = max(0.0, a.x2 - a.x1) * max(0.0, a.y2 - a.y1)
        ab = max(0.0, b.x2 - b.x1) * max(0.0, b.y2 - b.y1)
        return inter / (aa + ab - inter) if aa + ab - inter > 0 else 0.0

