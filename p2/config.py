"""Configuration for the P2 perception stage.

All perception thresholds live here so detector/tracker calibration does not
require changing pipeline code.
"""

TARGET_FPS = 5.0
MAX_SIDE = 640

# Minimum number of processed detections required to keep a track.
MIN_TRACK_LEN = 15
# Maximum number of processed-frame steps a track may be missed.
MAX_GAP = 5

# Detector thresholds.  The synthetic fixtures use orange fish on a blue tank
# background; the saliency branch is intentionally conservative for real clips.
MIN_CONTOUR_AREA = 18
MIN_FISH_MAJOR_PX = 18  # at MAX_SIDE; reject persistent tiny tub marks
MIN_FISH_BOX_AREA = 100
MAX_CONTOUR_AREA_FRAC = 0.18
MIN_ASPECT = 0.35
MAX_ASPECT = 8.0
MIN_SATURATION = 55
MIN_VALUE = 45
MAX_DARK_VALUE = 165
MIN_DARK_CONTRAST = 25
MORPH_KERNEL = 3

# Association thresholds in normalized image coordinates.
MAX_ASSOC_DISTANCE = 0.20
MIN_ASSOC_IOU = 0.03
ASSOC_IOU_WEIGHT = 2.0  # favor box overlap when nearby fish cross

