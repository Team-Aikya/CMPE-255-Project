"""Behavior-analysis stage skeleton owned by P3.

The rule-based behavior implementation will be added in the later P3 tasks.
This stage is intentionally conservative until those rules are available.
"""
from __future__ import annotations

from core import interfaces as I
from core.schemas import Clip, Finding, TrackSet


class BehaviorAnalyzer(I.BehaviorAnalyzer):
    """Placeholder behavior analyzer that emits no findings yet."""

    def run(self, clip: Clip, tracks: TrackSet) -> list[Finding]:
        """Return no findings while keeping the stage safe for odd inputs."""
        try:
            # The inputs are deliberately not inspected or mutated by the skeleton.
            return []
        except Exception:
            # Keep the stage contract: a malformed input must not escape as an error.
            return []
