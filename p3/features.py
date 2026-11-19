"""Feature extraction for individual fish tracks."""
from __future__ import annotations

import math
import statistics
from typing import Any

from core.schemas import Clip, FishTrack
from p3 import thresholds as T


def _moving_median(values: list[float], window: int) -> list[float]:
    """Return a centered moving median, using shorter windows at the edges."""
    if not values:
        return []
    radius = max(int(window), 1) // 2
    return [
        float(statistics.median(values[max(0, i - radius):min(len(values), i + radius + 1)]))
        for i in range(len(values))
    ]


def _p90(values: list[float]) -> float:
    """Return the 90th percentile using the usual linear interpolation rule."""
    if not values:
        return 0.0
    ordered = sorted(values)
    position = 0.90 * (len(ordered) - 1)
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return float(ordered[lower])
    weight = position - lower
    return float(ordered[lower] + weight * (ordered[upper] - ordered[lower]))


def _angle_difference(first: float, second: float) -> float:
    """Return the smallest absolute signed-angle difference in radians."""
    return abs(math.atan2(math.sin(second - first), math.cos(second - first)))


def _too_short() -> dict[str, bool]:
    return {"too_short": True}


def track_features(track: FishTrack, clip: Clip) -> dict[str, Any]:
    """Compute motion and water-zone features for one track.

    Speeds are calculated between consecutive boxes using each pair's actual
    timestamps, then smoothed with the short moving median configured in
    :mod:`p3.thresholds`. Inputs are copied and never mutated.
    """
    del clip  # The box timestamps are the source of truth for track features.
    try:
        boxes = sorted(
            list(getattr(track, "boxes", []) or []),
            key=lambda box: (float(box.t), int(box.frame_idx)),
        )
    except Exception:
        return _too_short()

    if len(boxes) < T.MIN_BOXES:
        return _too_short()

    times = [float(box.t) for box in boxes]
    cxs = [float(box.cx) for box in boxes]
    cys = [float(box.cy) for box in boxes]
    duration_s = max(times[-1] - times[0], 0.0)

    raw_speeds: list[float] = []
    headings: list[float] = []
    for previous, current in zip(boxes, boxes[1:]):
        dt = float(current.t) - float(previous.t)
        if dt <= 0.0 or not math.isfinite(dt):
            continue
        dx = float(current.cx) - float(previous.cx)
        dy = float(current.cy) - float(previous.cy)
        distance = math.hypot(dx, dy)
        raw_speeds.append(distance / dt)
        if distance > 0.0 and math.isfinite(distance):
            headings.append(math.atan2(dy, dx))

    speed_series = _moving_median(raw_speeds, T.SPEED_MEDIAN_WINDOW)
    median_speed = float(statistics.median(speed_series)) if speed_series else 0.0
    p90_speed = _p90(speed_series)

    total_turn = sum(
        _angle_difference(previous, current)
        for previous, current in zip(headings, headings[1:])
    )
    heading_change_rate = total_turn / duration_s if duration_s > 0.0 else 0.0

    weighted_top = 0.0
    weighted_bottom = 0.0
    observed_time = 0.0
    for previous, current in zip(boxes, boxes[1:]):
        dt = float(current.t) - float(previous.t)
        if dt <= 0.0 or not math.isfinite(dt):
            continue
        observed_time += dt
        if float(previous.cy) < T.ZONE_TOP:
            weighted_top += dt
        if float(previous.cy) > T.ZONE_BOTTOM:
            weighted_bottom += dt

    if observed_time > 0.0:
        frac_top = weighted_top / observed_time
        frac_bottom = weighted_bottom / observed_time
    else:
        frac_top = sum(cy < T.ZONE_TOP for cy in cys) / len(cys)
        frac_bottom = sum(cy > T.ZONE_BOTTOM for cy in cys) / len(cys)

    return {
        "duration_s": duration_s,
        "n_boxes": len(boxes),
        "speed_series": speed_series,
        "median_speed": median_speed,
        "p90_speed": p90_speed,
        "frac_top": float(frac_top),
        "frac_bottom": float(frac_bottom),
        "heading_change_rate": float(heading_change_rate),
        "mean_cx": float(statistics.mean(cxs)),
        "mean_cy": float(statistics.mean(cys)),
    }
