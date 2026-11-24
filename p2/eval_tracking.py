"""Offline P2 tracking evaluation on the deterministic seed benchmark."""

from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core import fixtures
from core.mocks import MockPerception
from p2.perception import Perception


def iou(a, b):
    ix1, iy1 = max(a.x1, b.x1), max(a.y1, b.y1)
    ix2, iy2 = min(a.x2, b.x2), min(a.y2, b.y2)
    inter = max(0, ix2 - ix1) * max(0, iy2 - iy1)
    union = a.w * a.h + b.w * b.h - inter
    return inter / union if union else 0.0


def score_clip(pred, truth):
    gt = [b for tr in truth.tracks for b in tr.boxes]
    pr = [b for tr in pred.tracks for b in tr.boxes]
    matches = sum(any(iou(p, g) >= 0.3 for g in gt if g.frame_idx == p.frame_idx) for p in pr)
    possible = sum(any(iou(p, g) >= 0.3 for p in pr if p.frame_idx == g.frame_idx) for g in gt)
    return matches, len(pr), possible, len(gt)


def main():
    stage = Perception()
    mock = MockPerception()
    totals = [0, 0, 0, 0]
    rows = []
    for clip in fixtures.seed_clips():
        pred = stage.run(clip)
        truth = mock.run(clip)
        scores = score_clip(pred, truth)
        totals = [a + b for a, b in zip(totals, scores)]
        rows.append((clip.clip_id, len(pred.tracks), len(truth.tracks), *scores))
    matches, predicted, possible, gt = totals
    precision = matches / predicted if predicted else 1.0
    recall = possible / gt if gt else 1.0
    os.makedirs(os.path.join(ROOT, "data", "p2"), exist_ok=True)
    path = os.path.join(ROOT, "data", "p2", "tracking.md")
    lines = ["# P2 tracking evaluation", "", f"- Detection precision: {precision:.3f}", f"- Detection recall: {recall:.3f}", "", "| clip | predicted tracks | GT tracks |", "|---|---:|---:|"]
    lines += [f"| {r[0]} | {r[1]} | {r[2]} |" for r in rows]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

