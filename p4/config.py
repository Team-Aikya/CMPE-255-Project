"""P4 configuration: all visual disease classifier thresholds in one place.

Owner: P4. Every threshold is documented here so tuning and reproducibility stay central.
"""
from __future__ import annotations

# ----------------------------------------------------------------------------- Pipeline sampling & aggregation (P4-01 / P4-05)
MAX_CROPS_PER_TRACK: int = 10      # Max evenly-spaced crops evaluated per fish track
MIN_FRAC_POSITIVE: float = 0.4     # Min fraction of crops scoring >= CROP_POSITIVE_THRESH to emit a Finding
MIN_CROP_PX: int = 16              # Skip crops whose height or width is smaller than this many pixels
FINDING_MIN_CONF: float = 0.5      # Min mean probability across positive crops to emit a Finding
CROP_POSITIVE_THRESH: float = 0.5  # Per-crop probability threshold counting a crop as positive
CROP_PAD: float = 0.1              # Padding fraction passed to core.video.crop_box
MAX_TRACKS_PER_CLIP: int = 20      # Cap total tracks analyzed per clip (keep the longest tracks)

# ----------------------------------------------------------------------------- Paths (gitignored runtime outputs)
SNAPSHOT_DIR: str = "data/snapshots"
WEIGHTS_DIR: str = "p4/weights"

# ----------------------------------------------------------------------------- Offline baseline classifier thresholds (P4-03)
BASELINE_MIN_DIM: int = 4                 # Crops smaller than 4x4 return all-zero probabilities
BASELINE_MIN_STD: float = 2.0             # Near-constant / all-black crops return all-zero probabilities
BASELINE_BG_DIST_THRESH: float = 35.0     # Euclidean BGR distance from vertical border background ramp
BASELINE_MIN_FG_FRAC: float = 0.03        # Below this foreground fraction, fall back to central ellipse mask
BASELINE_MAX_FG_FRAC: float = 0.92        # Above this foreground fraction (tight crop), fall back to ellipse mask

# Bright low-saturation pixel thresholds in OpenCV HSV (S in 0..255, V in 0..255)
BASELINE_BRIGHT_MAX_SAT: int = 55         # Low saturation threshold for white spots / cottony fungus
BASELINE_BRIGHT_MIN_VAL: int = 200        # High brightness threshold for white spots / cottony fungus

# Morphological opening splits solid bright patches (fungus_patch) from small speckles (white_spots)
BASELINE_PATCH_KERNEL: int = 5            # Elliptical kernel size for morphological opening to isolate solid patches
BASELINE_SPECKLE_COUNT_NORM: float = 5.0  # Speckle count that saturates the count sub-score to 1.0
BASELINE_SPECKLE_DENS_NORM: float = 0.08  # Speckle area/body area that saturates the density sub-score to 1.0

BASELINE_FUNGUS_MIN_RATIO: float = 0.04   # Largest solid bright blob/body ratio where fungus prob starts rising
BASELINE_FUNGUS_SPAN: float = 0.12        # Ratio span over which fungus prob ramps from 0.0 to 1.0

# Tail-region mass vs body mass for fin_damage
BASELINE_TAIL_BAND_FRAC: float = 0.18     # Fraction of crop width on left/right ends inspected for tail mass
BASELINE_TAIL_HIGH_RATIO: float = 0.15    # Tail/body ratio at or above which fin_damage prob reaches 0.0
BASELINE_TAIL_SPAN: float = 0.12          # Ratio drop over which fin_damage prob ramps from 0.0 to 1.0
