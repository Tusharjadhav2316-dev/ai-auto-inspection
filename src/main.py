"""
AI Auto Inspection - FINAL VERSION
AI Cup 2026 – Strict Mentor Calibration Mode

Pipeline:
Image → ROI → Edge Measurement → Fixed Calibration → Tolerance → PASS / FAIL
"""

import os
import json
import logging
from typing import Dict, Optional

import cv2

from src.image_analysis.edge_measurement import measure_inner_opening_height
from src.image_analysis.calibration import (
    get_fixed_calibration,
    pixels_to_mm,
    save_calibration
)
from src.image_analysis.visual_output import save_visual_outputs
from src.decision_engine.tolerance_check import check_tolerance

# --------------------------------------------------
# LOGGING
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# --------------------------------------------------
# MAIN CLASS
# --------------------------------------------------

class AutoInspection:

    def __init__(self):
        self.image_path: Optional[str] = None
        self.calibration_factor: float = get_fixed_calibration()

        # for visualization
        self.top_edge_y = None
        self.bottom_edge_y = None
        self.measure_x = None

        logger.info("AutoInspection system initialized")

    # --------------------------------------------------
    # IMAGE LOADING
    # --------------------------------------------------

    def load_image(self, image_path: str) -> None:
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")

        self.image_path = image_path
        logger.info(f"Image loaded: {image_path}")

    # --------------------------------------------------
    # DRAWING DATA (PDF STRICT)
    # --------------------------------------------------

    def analyze_drawing(self) -> Dict:
        return {
            "dimension_name": "inner_opening_height",
            "nominal_mm": 4.10,
            "tolerance_plus": 0.05,
            "tolerance_minus": 0.05
        }

    # --------------------------------------------------
    # INSPECTION PIPELINE
    # --------------------------------------------------

    def inspect(self) -> Dict:

        drawing_data = self.analyze_drawing()

        # Save calibration traceability
        save_calibration(
            self.calibration_factor,
            metadata={"source": "mentor_pdf_fixed"},
            output_path="outputs/calibration.json"
        )

        image = cv2.imread(self.image_path)

        measurement = measure_inner_opening_height(
            image=image,
            calibration_factor=self.calibration_factor
        )

        px = measurement["pixel_value"]
        mm = measurement["measured_mm"]

        self.top_edge_y = measurement["top_edge_y"]
        self.bottom_edge_y = measurement["bottom_edge_y"]
        self.measure_x = measurement["measure_x"]

        # Tolerance check
        tol = check_tolerance(
            expected=drawing_data["nominal_mm"],
            measured=mm,
            tolerance_upper=drawing_data["tolerance_plus"],
            tolerance_lower=drawing_data["tolerance_minus"],
            dimension_id=0
        )

        result = {
            "dimension": drawing_data["dimension_name"],
            "mode": "fixed_calibration",

            "nominal_mm": drawing_data["nominal_mm"],
            "tolerance_plus": drawing_data["tolerance_plus"],
            "tolerance_minus": drawing_data["tolerance_minus"],

            "measured_mm": round(mm, 3),
            "pixel_value": px,
            "calibration_px_per_mm": round(self.calibration_factor, 4),

            "deviation_mm": round(tol.deviation, 3),
            "deviation_percent": round(tol.deviation_percentage, 2),

            "result": "PASS" if tol.passed else "FAIL"
        }

        # Save visual output
        save_visual_outputs(
            image_path=self.image_path,
            pixel_measurement=px,
            measured_mm=mm,
            result=result["result"],
            top_edge_y=self.top_edge_y,
            bottom_edge_y=self.bottom_edge_y,
            measure_x=self.measure_x
        )

        return result

    # --------------------------------------------------
    # SAVE RESULTS
    # --------------------------------------------------

    def save_results(self, results: Dict, path: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)

        with open(path, "w") as f:
            json.dump(results, f, indent=2)

        logger.info(f"Results saved → {path}")


# --------------------------------------------------
# CLI ENTRY
# --------------------------------------------------

def main():
    import argparse

    parser = argparse.ArgumentParser(description="AI Auto Inspection System")
    parser.add_argument("--image", required=True)
    parser.add_argument("--output", default="outputs/results.json")

    args = parser.parse_args()

    ai = AutoInspection()
    ai.load_image(args.image)

    results = ai.inspect()
    ai.save_results(results, args.output)

    print("\n=== FINAL INSPECTION RESULT ===")
    for k, v in results.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
