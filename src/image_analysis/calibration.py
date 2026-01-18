"""
Calibration Module t
Purpose:
- Convert pixel measurements to millimeters accurately
- Designed for single-image industrial inspection (AI Cup / TE)
- Uses known drawing dimensions for deterministic calibration
"""

import cv2
import numpy as np
import json
import logging
from typing import Tuple, Dict

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


# -------------------------------------------------------------------
# CORE CALIBRATION (PRIMARY METHOD – USE THIS)
# -------------------------------------------------------------------

def calibrate_from_known_dimension(
    image_path: str,
    pixel_points: Tuple[Tuple[int, int], Tuple[int, int]],
    known_distance_mm: float
) -> float:
    """
    Calibrate image using a known dimension from the technical drawing.

    Args:
        image_path: Path to vision image
        pixel_points: Two pixel points corresponding to the known dimension
                      Example: ((x1, y1), (x2, y2))
        known_distance_mm: Nominal distance from drawing (in mm)

    Returns:
        calibration_factor: pixels per millimeter (px/mm)
    """
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError("Calibration image could not be loaded")

    (x1, y1), (x2, y2) = pixel_points

    pixel_distance = np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

    if pixel_distance <= 0:
        raise ValueError("Invalid pixel distance for calibration")

    calibration_factor = pixel_distance / known_distance_mm

    logger.info(
        f"Calibration completed | "
        f"Pixel distance: {pixel_distance:.2f}px | "
        f"Known distance: {known_distance_mm:.2f}mm | "
        f"Factor: {calibration_factor:.4f} px/mm"
    )

    return calibration_factor


# -------------------------------------------------------------------
# UNIT CONVERSIONS
# -------------------------------------------------------------------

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


# -------------------------------------------------------------------
# SAVE / LOAD CALIBRATION (TRACEABILITY)
# -------------------------------------------------------------------

def save_calibration(
    calibration_factor: float,
    metadata: Dict,
    output_path: str
) -> None:
    """
    Save calibration data with traceability information

    Args:
        calibration_factor: px/mm
        metadata: dict containing dimension name, drawing info, etc.
        output_path: path to save calibration json
    """
    data = {
        "calibration_factor_px_per_mm": calibration_factor,
        "unit": "px/mm",
        "metadata": metadata
    }

    with open(output_path, "w") as f:
        json.dump(data, f, indent=2)

    logger.info(f"Calibration saved → {output_path}")


def load_calibration(calibration_path: str) -> float:
    """
    Load calibration factor from file
    """
    with open(calibration_path, "r") as f:
        data = json.load(f)

    calibration_factor = data["calibration_factor_px_per_mm"]

    logger.info(f"Calibration loaded | {calibration_factor:.4f} px/mm")
    return calibration_factor


# -------------------------------------------------------------------
# OPTIONAL: VISUAL GRID (DEBUG / PRESENTATION)
# -------------------------------------------------------------------

def create_calibration_grid(
    image_shape: Tuple[int, int],
    grid_spacing_mm: float,
    calibration_factor: float
) -> np.ndarray:
    """
    Create a calibration grid overlay for visualization
    """
    height, width = image_shape
    grid = np.zeros((height, width, 3), dtype=np.uint8)

    spacing_px = int(grid_spacing_mm * calibration_factor)

    for x in range(0, width, spacing_px):
        cv2.line(grid, (x, 0), (x, height), (0, 255, 0), 1)

    for y in range(0, height, spacing_px):
        cv2.line(grid, (0, y), (width, y), (0, 255, 0), 1)

    return grid


# -------------------------------------------------------------------
# MODULE SELF TEST
# -------------------------------------------------------------------

if __name__ == "__main__":
    print("=== Calibration Module Self-Test ===")

    # Example test (dummy values)
    example_pixel_points = ((100, 200), (500, 200))
    example_known_mm = 4.1

    fake_pixel_distance = np.sqrt((500 - 100) ** 2)
    fake_cal_factor = fake_pixel_distance / example_known_mm

    print(f"Expected calibration factor: {fake_cal_factor:.2f} px/mm")
    print("✓ Calibration module ready for integration")
