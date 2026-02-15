"""
Edge Measurement Module
Measure inner opening height from ROI
AI Cup 2026 – Mentor Aligned
"""

import cv2
import numpy as np
from typing import Dict
import logging

from src.image_analysis.roi_detection import detect_roi

logger = logging.getLogger(__name__)


def measure_inner_opening_height(
    image: np.ndarray,
    calibration_factor: float
) -> Dict:
    """
    Measure inner opening height using:
    1. ROI detection
    2. Vertical scan between inner edges
    """

    # Detect ROI
    x, y, w_box, h_box = detect_roi(image)

    roi = image[y:y+h_box, x:x+w_box]

    if roi.size == 0:
        logger.warning("ROI empty.")
        return _safe_result()

    # Convert to grayscale
    if len(roi.shape) == 3:
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    else:
        gray = roi.copy()

    edges = cv2.Canny(gray, 50, 150)

    # Horizontal scan at middle
    scan_y = h_box // 2
    row = edges[scan_y]

    xs = np.where(row > 0)[0]

    if len(xs) < 2:
        logger.warning("Inner edges not detected.")
        return _safe_result()

    measure_x_local = int((xs[0] + xs[-1]) / 2)

    # Vertical scan
    column = edges[:, measure_x_local]
    ys = np.where(column > 0)[0]

    if len(ys) < 2:
        logger.warning("Not enough vertical edge points.")
        return _safe_result()

    top_local = ys.min()
    bottom_local = ys.max()

    pixel_height = bottom_local - top_local

    measured_mm = pixel_height / calibration_factor

    logger.info(f"Pixel height measured: {pixel_height}px")

    return {
        "pixel_value": int(pixel_height),
        "measured_mm": float(measured_mm),
        "top_edge_y": int(top_local + y),
        "bottom_edge_y": int(bottom_local + y),
        "measure_x": int(measure_x_local + x)
    }


def _safe_result() -> Dict:
    return {
        "pixel_value": 0,
        "measured_mm": 0.0,
        "top_edge_y": None,
        "bottom_edge_y": None,
        "measure_x": None
    }
