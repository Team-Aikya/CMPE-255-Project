"""Evaluation + scorecard (owner: P1; P1-07 extends it). Run: make eval  [REAL=perception,behavior ...]
Compares the SET OF ALERT LABELS per clip with the seed ground truth (track ids are not compared, because a real
tracker invents its own ids). Writes data/scorecard.md and data/scorecard.json.
"""
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from core import fixtures, labels  # noqa: E402
from core.orchestrator import Pipeline  # noqa: E402
from core.registry import Registry  # noqa: E402


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 1.0
    r = tp / (tp + fn) if tp + fn else 1.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return round(p, 3), round(r, 3), round(f, 3)


def main():
    reg = Registry()
    pipe = Pipeline(reg)
    counts = {l: [0, 0, 0] for l in labels.ALL_LABELS}  # tp, fp, fn
    rows, false_alarm_clips, normal_clips, errors = [], 0, 0, 0
    for clip in fixtures.seed_clips():
        t0 = time.perf_counter()
        rep = pipe.analyze(clip)
        dt_s = time.perf_counter() - t0
        got = {a.label for a in rep.alerts}
        exp = set(clip.meta["expected"]["alert_labels"])
        for l in labels.ALL_LABELS:
            counts[l][0] += l in got and l in exp
            counts[l][1] += l in got and l not in exp
            counts[l][2] += l not in got and l in exp
        if clip.meta["expected"]["normal"]:
            normal_clips += 1
            false_alarm_clips += bool(got)
        errors += len(rep.errors)
        rows.append((clip.clip_id, sorted(exp), sorted(got), round(dt_s, 2), len(rep.errors)))
    # Real clips: alerts are always listed; they are only SCORED when a human labeled the clip.
    real_rows, real_counts = [], [0, 0, 0]
    for clip in fixtures.real_clips():
        t0 = time.perf_counter()
        rep = pipe.analyze(clip)
        dt_s = time.perf_counter() - t0
        got = {a.label for a in rep.alerts}
        exp = clip.meta.get("expected")
        if clip.meta.get("labeled") and exp:
            e = set(exp["alert_labels"])
            real_counts[0] += len(got & e)
            real_counts[1] += len(got - e)
            real_counts[2] += len(e - got)
        errors += len(rep.errors)
        real_rows.append((clip.clip_id, "unlabeled" if not clip.meta.get("labeled") else sorted(exp["alert_labels"]),
                          sorted(got), round(dt_s, 1), round(clip.duration / dt_s, 2) if dt_s else 0, len(rep.errors)))
    tp, fp, fn = (sum(c[i] for c in counts.values()) for i in range(3))
    micro = prf(tp, fp, fn)
    per_label = {l: prf(*c) for l, c in counts.items()}
    result = {"modes": reg.modes(), "micro_precision_recall_f1": micro, "per_label_prf": per_label,
              "false_alarm_rate_on_normal_clips": (false_alarm_clips / normal_clips) if normal_clips else None,
              "real_clips": [dict(zip(("clip", "expected", "got", "seconds", "video_s_per_wall_s", "errors"), r)) for r in real_rows],
              "real_micro_precision_recall_f1": prf(*real_counts) if any(real_counts) else None,
              "stage_errors": errors, "clips": [dict(zip(("clip", "expected", "got", "seconds", "errors"), r)) for r in rows]}
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    json.dump(result, open(os.path.join(ROOT, "data", "scorecard.json"), "w"), indent=1)
    md = [f"# Scorecard\n\nmodes: `{reg.modes()}`\n",
          f"**micro P/R/F1:** {micro}  |  **false-alarm rate (normal clips):** {result['false_alarm_rate_on_normal_clips']}  |  **stage errors:** {errors}\n",
          "| label | P | R | F1 |", "|---|---|---|---|"]
    md += [f"| {l} | {p} | {r} | {f} |" for l, (p, r, f) in per_label.items()]
    md += ["", "| clip | expected | got | sec | errors |", "|---|---|---|---|---|"]
    md += [f"| {c} | {', '.join(e) or '-'} | {', '.join(g) or '-'} | {s} | {er} |" for c, e, g, s, er in rows]
    if real_rows:
        md += ["", "## Real clips (unlabeled clips are listed, never scored)",
               f"scored micro P/R/F1 on labeled real clips: {result['real_micro_precision_recall_f1']}", "",
               "| clip | expected | got | sec | video s / wall s | errors |", "|---|---|---|---|---|---|"]
        md += [f"| {c} | {e if isinstance(e, str) else (', '.join(e) or '-')} | {', '.join(g) or '-'} | {s} | {sp} | {er} |"
               for c, e, g, s, sp, er in real_rows]
    open(os.path.join(ROOT, "data", "scorecard.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"\nwrote data/scorecard.md and data/scorecard.json")


if __name__ == "__main__":
    main()
