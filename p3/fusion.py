"""Alert-fusion stage skeleton owned by P3."""
from __future__ import annotations

from core import interfaces as I
from core.schemas import Clip, Finding, Report, TrackSet


class AlertFusion(I.AlertFusion):
    """Placeholder fusion stage that currently creates no alerts."""

    def run(self, clip: Clip, tracks: TrackSet, findings: list[Finding]) -> Report:
        """Return a valid empty-alert report without mutating the inputs."""
        try:
            clip_id = getattr(clip, "clip_id", "")
            track_list = getattr(tracks, "tracks", []) or []
            raw_findings = list(findings) if isinstance(findings, list) else []
            return Report(
                clip_id=clip_id,
                alerts=[],
                findings=raw_findings,
                n_tracks=len(track_list),
            )
        except Exception:
            # Return the empty-but-valid result required for malformed input.
            return Report(clip_id=getattr(clip, "clip_id", ""))
