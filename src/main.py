"""
AI Auto Inspection - Main Entry Point (FINAL VERSION)
Team AIvengers - AI Cup 2026

Mode:
- Image-only inspection (drawing optional)
- Deterministic calibration
- Vision-based measurement
- Advanced tolerance evaluation
"""

import os
import logging
import json
from typing import Dict, Optional
from src.image_analysis.visual_output import save_visual_outputs
import cv2

# Project imports
from src.image_analysis.calibration import (
    calibrate_from_known_dimension,
    pixels_to_mm,
    save_calibration
)

from src.decision_engine.tolerance_check import check_tolerance


# ------------------------------------------------------------------
# LOGGING
# ------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# ------------------------------------------------------------------
# MAIN SYSTEM CLASS
# ------------------------------------------------------------------

class AutoInspection:
    """
    AI Auto Inspection System
    Vision → Calibration → Measurement → Tolerance → PASS / FAIL
    """

    def __init__(self):
        self.image_path: Optional[str] = None
        self.calibration_factor: Optional[float] = None
        logger.info("AutoInspection system initialized")

    # --------------------------------------------------------------
    # INPUT LOADING
    # --------------------------------------------------------------

    def load_image(self, image_path: str) -> None:
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        self.image_path = image_path
        logger.info(f"Image loaded: {image_path}")

    # --------------------------------------------------------------
    # DRAWING DATA (EMBEDDED – IMAGE ONLY MODE)
    # --------------------------------------------------------------

    def analyze_drawing(self) -> Dict:
        """
        Embedded nominal and tolerance values
        (Used when drawing PDF is not available)
        """
        logger.info("Using embedded nominal & tolerance values")

        return {
            "dimension_name": "top_width",
            "nominal_mm": 4.10,
            "tolerance_plus": 0.05,
            "tolerance_minus": 0.05
        }

    # --------------------------------------------------------------
    # CALIBRATION
    # --------------------------------------------------------------

    def calibrate(self, drawing_data: Dict) -> float:
        logger.info("Starting calibration")

        # IMPORTANT: adjust these once for your image
        pixel_points = ((120, 340), (560, 340))  # example values

        calibration_factor = calibrate_from_known_dimension(
            image_path=self.image_path,
            pixel_points=pixel_points,
            known_distance_mm=drawing_data["nominal_mm"]
        )

        save_calibration(
            calibration_factor,
            metadata={
                "dimension": drawing_data["dimension_name"],
                "nominal_mm": drawing_data["nominal_mm"],
                "pixel_points": pixel_points
            },
            output_path="outputs/calibration.json"
        )

        self.calibration_factor = calibration_factor
        return calibration_factor

    # --------------------------------------------------------------
    # IMAGE MEASUREMENT
    # --------------------------------------------------------------

    def measure_image(self) -> float:
        logger.info("Measuring image")

        image = cv2.imread(self.image_path, cv2.IMREAD_GRAYSCALE)
        if image is None:
            raise ValueError("Failed to load image")

        edges = cv2.Canny(image, 50, 150)

        contours, _ = cv2.findContours(
            edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        if not contours:
            raise ValueError("No contours detected")

        largest_contour = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest_contour)

        logger.info(f"Measured pixel width: {w}px")
        return w

    # --------------------------------------------------------------
    # FULL INSPECTION PIPELINE
    # --------------------------------------------------------------

    def inspect(self) -> Dict:
        logger.info("Starting inspection pipeline")

        drawing_data = self.analyze_drawing()
        calibration_factor = self.calibrate(drawing_data)

        pixel_value = self.measure_image()
        measured_mm = pixels_to_mm(pixel_value, calibration_factor)

        tolerance_result = check_tolerance(
            expected=drawing_data["nominal_mm"],
            measured=measured_mm,
            tolerance_upper=drawing_data["tolerance_plus"],
            tolerance_lower=drawing_data["tolerance_minus"],
            dimension_id=0
        )

        result = {
            "dimension": drawing_data["dimension_name"],
            "nominal_mm": drawing_data["nominal_mm"],
            "measured_mm": round(measured_mm, 3),
            "tolerance": f"+{drawing_data['tolerance_plus']} / -{drawing_data['tolerance_minus']}",
            "deviation_mm": round(tolerance_result.deviation, 3),
            "deviation_percent": round(tolerance_result.deviation_percentage, 2),
            "calibration_px_per_mm": round(calibration_factor, 4),
            "result": "PASS" if tolerance_result.passed else "FAIL"
        }

        logger.info(f"Inspection result: {result['result']}")
        save_visual_outputs(
    image_path=self.image_path,
    pixel_measurement=pixel_value,
    measured_mm=measured_mm,
    result=result["result"]
)

        return result

    # --------------------------------------------------------------
    # SAVE RESULTS
    # --------------------------------------------------------------

    def save_results(self, results: Dict, output_path: str) -> None:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(results, f, indent=2)
        logger.info(f"Results saved → {output_path}")


# ------------------------------------------------------------------
# CLI ENTRY POINT
# ------------------------------------------------------------------

def main():
    import argparse

    parser = argparse.ArgumentParser(description="AI Auto Inspection System")
    parser.add_argument("--image", required=True, help="Path to vision image")
    parser.add_argument("--output", default="outputs/results.json", help="Output JSON")

    args = parser.parse_args()

    inspector = AutoInspection()
    inspector.load_image(args.image)

    results = inspector.inspect()
    inspector.save_results(results, args.output)

    print("\n=== FINAL INSPECTION RESULT ===")
    for k, v in results.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
