"""
Edge Detection Module (Phase 2 – FINAL)
Mentor-aligned, rule-based, deterministic
"""

import cv2
import numpy as np
import logging

logger = logging.getLogger(__name__)


def detect_edges(
    image: np.ndarray,
    blur_kernel=(5, 5),
    canny_low=50,
    canny_high=150
) -> np.ndarray:

    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()

    blurred = cv2.GaussianBlur(gray, blur_kernel, 0)
    edges = cv2.Canny(blurred, canny_low, canny_high)

    kernel = np.ones((3, 3), np.uint8)
    edges_closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel, iterations=2)

    _, binary_edges = cv2.threshold(edges_closed, 1, 255, cv2.THRESH_BINARY)

    logger.info("Edge detection completed (binary output)")
    return binary_edges
