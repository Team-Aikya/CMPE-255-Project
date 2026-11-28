"""Lightweight IoU/centroid fish tracker."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from core.schemas import Box, FishTrack
from p2 import config
from p2.detector import Detection


def _iou(a: Detection, b: Detection) -> float:
    ix1, iy1 = max(a.x1, b.x1), max(a.y1, b.y1)
    ix2, iy2 = min(a.x2, b.x2), min(a.y2, b.y2)
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    aa = max(0.0, a.x2 - a.x1) * max(0.0, a.y2 - a.y1)
    ab = max(0.0, b.x2 - b.x1) * max(0.0, b.y2 - b.y1)
    union = aa + ab - inter
    return inter / union if union > 0 else 0.0


def _center(d: Detection) -> tuple[float, float]:
    return ((d.x1 + d.x2) / 2, (d.y1 + d.y2) / 2)


@dataclass
class _State:
    track_id: int
    boxes: list[Box] = field(default_factory=list)
    last: Detection | None = None
    last_frame: int = -1
    last_t: float = 0.0
    velocity: tuple[float, float] = (0.0, 0.0)
    missed: int = 0
    closed: bool = False


class FishTracker:
    def __init__(self, max_gap: int = config.MAX_GAP, min_track_len: int = config.MIN_TRACK_LEN) -> None:
        self.max_gap = max(0, int(max_gap))
        self.min_track_len = max(1, int(min_track_len))
        self._states: list[_State] = []
        self._next_id = 1
        self._step: int | None = None

    def update(self, detections: list[Detection], frame_idx: int, t: float) -> None:
        try:
            dets = list(detections or [])
            frame_idx = int(frame_idx)
            t = float(t)
            if self._step is None:
                self._step = max(1, frame_idx) if frame_idx > 0 else 1
            elif frame_idx > 0:
                self._step = min(self._step, max(1, frame_idx - max((s.last_frame for s in self._states), default=0)))

            active = [s for s in self._states if not s.closed]
            costs: list[list[float]] = []
            for si, state in enumerate(active):
                if state.last is None:
                    costs.append([1e6] * len(dets))
                    continue
                gap = max(1, frame_idx - state.last_frame)
                px, py = _center(state.last)
                pred = Detection(state.last.x1 + state.velocity[0] * gap,
                                 state.last.y1 + state.velocity[1] * gap,
                                 state.last.x2 + state.velocity[0] * gap,
                                 state.last.y2 + state.velocity[1] * gap,
                                 state.last.conf)
                row: list[float] = []
                for det in dets:
                    dx, dy = _center(det)
                    dc = math.hypot(dx - (px + state.velocity[0] * gap), dy - (py + state.velocity[1] * gap))
                    iou = _iou(pred, det)
                    if iou >= config.MIN_ASSOC_IOU or dc <= config.MAX_ASSOC_DISTANCE:
                        row.append((1.0 - iou) + dc)
                    else:
                        row.append(1e6)
                costs.append(row)
            used_states: set[int] = set()
            used_dets: set[int] = set()
            assignments: list[tuple[int, int]] = []
            if active and dets:
                try:
                    import numpy as np
                    from scipy.optimize import linear_sum_assignment
                    matrix = np.asarray(costs, dtype=float)
                    state_ids, det_ids = linear_sum_assignment(matrix)
                    assignments = [(int(si), int(di)) for si, di in zip(state_ids, det_ids)
                                   if matrix[si, di] < 1e6]
                except Exception:
                    # Keep P2 usable in minimal installations without SciPy.
                    candidates = sorted((costs[si][di], si, di)
                                        for si in range(len(active)) for di in range(len(dets))
                                        if costs[si][di] < 1e6)
                    for _, si, di in candidates:
                        if si not in used_states and di not in used_dets:
                            assignments.append((si, di))
                            used_states.add(si)
                            used_dets.add(di)
            for si, di in assignments:
                state, det = active[si], dets[di]
                self._append(state, det, frame_idx, t)
                used_states.add(si)
                used_dets.add(di)

            for si, state in enumerate(active):
                if si not in used_states:
                    state.missed += max(1, frame_idx - state.last_frame) if state.last_frame >= 0 else 1
                    if state.missed > self.max_gap:
                        state.closed = True

            for di, det in enumerate(dets):
                if di not in used_dets:
                    state = _State(self._next_id)
                    self._next_id += 1
                    self._states.append(state)
                    self._append(state, det, frame_idx, t)
        except Exception:
            return

    @staticmethod
    def _append(state: _State, det: Detection, frame_idx: int, t: float) -> None:
        if state.last is not None and frame_idx > state.last_frame:
            frame_gap = max(1, frame_idx - state.last_frame)
            old_x, old_y = _center(state.last)
            new_x, new_y = _center(det)
            # Store velocity in normalized units per original video frame;
            # update() multiplies it by a frame gap when predicting.
            state.velocity = ((new_x - old_x) / frame_gap, (new_y - old_y) / frame_gap)
        state.boxes.append(Box(frame_idx, t, det.x1, det.y1, det.x2, det.y2, det.conf))
        state.last, state.last_frame, state.last_t, state.missed = det, frame_idx, t, 0

    def finish(self) -> list[FishTrack]:
        out: list[FishTrack] = []
        for state in self._states:
            if len(state.boxes) < self.min_track_len:
                continue
            boxes = self._interpolate(state.boxes)
            out.append(FishTrack(state.track_id, boxes, {"detector": "classical"}))
        return out

    def _interpolate(self, boxes: list[Box]) -> list[Box]:
        if len(boxes) < 2:
            return list(boxes)
        result: list[Box] = []
        for a, b in zip(boxes, boxes[1:]):
            result.append(a)
            gap = b.frame_idx - a.frame_idx
            if gap > 1 and gap <= self.max_gap:
                for j in range(1, gap):
                    u = j / gap
                    result.append(Box(
                        frame_idx=a.frame_idx + j,
                        t=a.t + u * (b.t - a.t),
                        x1=a.x1 + u * (b.x1 - a.x1), y1=a.y1 + u * (b.y1 - a.y1),
                        x2=a.x2 + u * (b.x2 - a.x2), y2=a.y2 + u * (b.y2 - a.y2),
                        conf=min(a.conf, b.conf)))
        result.append(boxes[-1])
        return result

