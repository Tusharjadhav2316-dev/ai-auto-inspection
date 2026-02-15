"""
Calibration Module (FIXED – Mentor Strict Mode)

Mentor Rule:
1 pixel = 7.3 µm
= 0.0073 mm

Therefore:
1 mm = 1000 / 7.3 = 136.9863 pixels
"""

import json
import logging
from typing import Dict

logger = logging.getLogger(__name__)

# ---------------------------------------------------------
# FIXED CALIBRATION FACTOR
# ---------------------------------------------------------

FIXED_CALIBRATION_PX_PER_MM = 136.9863


def get_fixed_calibration() -> float:
    """
    Return fixed calibration factor (px/mm)
    """
    logger.info(
        f"Using fixed calibration factor: {FIXED_CALIBRATION_PX_PER_MM:.4f} px/mm"
    )
    return FIXED_CALIBRATION_PX_PER_MM


def pixels_to_mm(pixels: float, calibration_factor: float) -> float:
    """
    Convert pixels to millimeters
    """
    return pixels / calibration_factor


def mm_to_pixels(mm: float, calibration_factor: float) -> float:
    """
    Convert millimeters to pixels
    """
    return mm * calibration_factor


def save_calibration(
    calibration_factor: float,
    metadata: Dict,
    output_path: str
) -> None:
    """
    Save calibration info (traceability)
    """
    data = {
        "calibration_factor_px_per_mm": calibration_factor,
        "unit": "px/mm",
        "mode": "fixed_pdf_calibration",
        "metadata": metadata
    }

    with open(output_path, "w") as f:
        json.dump(data, f, indent=2)

    logger.info(f"Calibration saved → {output_path}")
