"""Alert fusion stage owned by P3."""
from __future__ import annotations

from dataclasses import dataclass

from core import interfaces as I
from core import labels as L
from core.schemas import Alert, Clip, Finding, Report, TrackSet
from p3 import thresholds as T
from p3.messages import DISCLAIMER, message_for
from p3.policy import severity_for


@dataclass
class _FindingGroup:
    label: str
    track_id: int | None
    findings: list[Finding]

    @property
    def t_start(self) -> float:
        return min(finding.t_start for finding in self.findings)

    @property
    def t_end(self) -> float:
        return max(finding.t_end for finding in self.findings)

    @property
    def confidence(self) -> float:
        return max(finding.confidence for finding in self.findings)

    @property
    def sources(self) -> list[str]:
        return sorted({finding.source or finding.kind for finding in self.findings})

    @property
    def kinds(self) -> set[str]:
        return {finding.kind for finding in self.findings}


def _groups(findings: list[Finding]) -> list[_FindingGroup]:
    grouped: dict[tuple[str, int | None], list[Finding]] = {}
    for finding in findings:
        if not isinstance(finding, Finding) or finding.label not in L.ALL_LABELS:
            continue
        grouped.setdefault((finding.label, finding.track_id), []).append(finding)
    return [
        _FindingGroup(
            label=label,
            track_id=track_id,
            findings=sorted(values, key=lambda finding: (finding.t_start, finding.t_end)),
        )
        for (label, track_id), values in grouped.items()
    ]


def _overlap(first: _FindingGroup, second: _FindingGroup) -> bool:
    return (
        first.track_id is not None
        and first.track_id == second.track_id
        and first.t_start <= second.t_end
        and second.t_start <= first.t_end
    )


def _escalated(group: _FindingGroup, groups: list[_FindingGroup]) -> bool:
    for other in groups:
        if other is group or not _overlap(group, other):
            continue
        if {"behavior", "visual"}.issubset(group.kinds | other.kinds):
            return True
    return False


def _confidence(group: _FindingGroup) -> float:
    confidence = group.confidence
    if len(group.sources) >= T.MIN_AGREEING_SOURCES:
        confidence += T.AGREEMENT_BONUS
    return min(1.0, confidence)


class AlertFusion(I.AlertFusion):
    """Merge findings into policy-driven, ranked alerts."""

    def run(self, clip: Clip, tracks: TrackSet, findings: list[Finding]) -> Report:
        """Create alerts while preserving the raw findings and never raising."""
        try:
            clip_id = getattr(clip, "clip_id", "")
            track_list = list(getattr(tracks, "tracks", []) or [])
            raw_findings = list(findings) if isinstance(findings, list) else []
            groups = _groups(raw_findings)
            eligible_groups = [group for group in groups if _confidence(group) >= T.ALERT_MIN_CONF]
            alerts: list[Alert] = []
            for group in eligible_groups:
                confidence = _confidence(group)
                escalated = _escalated(group, eligible_groups)
                severity = "critical" if escalated else severity_for(group.label)
                track_ids = [] if group.track_id is None else [group.track_id]
                meta = {"disclaimer": DISCLAIMER}
                if escalated:
                    meta["escalated"] = True
                alerts.append(Alert(
                    label=group.label,
                    severity=severity,
                    confidence=confidence,
                    t_start=group.t_start,
                    t_end=group.t_end,
                    track_ids=track_ids,
                    message=message_for(
                        group.label,
                        severity,
                        track_ids,
                        group.t_start,
                        group.t_end,
                        combined=escalated,
                    ),
                    evidence={"n_findings": len(group.findings), "sources": group.sources},
                    meta=meta,
                ))
            alerts.sort(key=lambda alert: (-L.SEVERITY_RANK[alert.severity], -alert.confidence, alert.label))
            return Report(
                clip_id=clip_id,
                alerts=alerts,
                findings=raw_findings,
                n_tracks=len(track_list),
            )
        except Exception:
            return Report(
                clip_id=getattr(clip, "clip_id", ""),
                findings=list(findings) if isinstance(findings, list) else [],
                n_tracks=len(getattr(tracks, "tracks", []) or []),
            )
