"""Centralized P3 thresholds.

All behavior and alert thresholds belong in this module so calibration changes
remain easy to audit. Values are initial starting points for later P3 tasks.
"""

# Minimum duration for a sustained surface-gasping episode, in seconds.
MIN_DURATION_S = 2.0
# Minimum number of boxes required for motion features.
MIN_BOXES = 3
# Width of the centered moving-median speed smoother.
SPEED_MEDIAN_WINDOW = 3
# Upper normalized y-coordinate for the surface zone.
ZONE_TOP = 0.20
# Lower normalized y-coordinate for the bottom zone.
ZONE_BOTTOM = 0.80
# Maximum median speed for bottom-sitting, in normalized units per second.
SLOW = 0.02
# Absolute median-speed threshold for lethargy.
LETHARGY_ABS = 0.015
# Relative median-speed threshold for lethargy versus the group.
LETHARGY_REL = 0.50
# Minimum 90th-percentile speed for erratic swimming.
FAST = 0.30
# Minimum heading-change rate for erratic swimming, in radians per second.
TURNY = 1.00
# Minimum mean nearest-neighbor distance for isolation.
ISO_DIST = 0.25
# Minimum confidence required for an alert to be shown.
ALERT_MIN_CONF = 0.35
