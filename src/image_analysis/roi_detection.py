"""
ROI Detection Module
Detect main object region automatically
AI Cup 2026 – Stable Version
"""

import cv2
import numpy as np
from typing import Tuple
import logging

logger = logging.getLogger(__name__)


def detect_roi(image: np.ndarray) -> Tuple[int, int, int, int]:
    """
    Detect main object ROI using largest contour.

    Returns:
        x, y, w, h
    """

    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()

    edges = cv2.Canny(gray, 50, 150)

    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    if not contours:
        logger.warning("No contours detected. Using full image as ROI.")
        h, w = gray.shape
        return 0, 0, w, h

    # Largest contour assumed main part
    largest = max(contours, key=cv2.contourArea)

    x, y, w_box, h_box = cv2.boundingRect(largest)

    logger.info(f"ROI detected → x:{x}, y:{y}, w:{w_box}, h:{h_box}")

    return x, y, w_box, h_box
