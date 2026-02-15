import cv2
import os
from src.image_analysis.edge_detection import detect_edges


def save_visual_outputs(
    image_path: str,
    pixel_measurement: int,
    measured_mm: float,
    result: str,
    top_edge_y: int = None,
    bottom_edge_y: int = None,
    measure_x: int = None,
    output_dir: str = "outputs/visuals"
):
    os.makedirs(output_dir, exist_ok=True)

    raw = cv2.imread(image_path)
    cv2.imwrite(f"{output_dir}/1_raw.png", raw)

    gray = cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY)
    cv2.imwrite(f"{output_dir}/2_gray.png", gray)

    edges = detect_edges(raw)
    cv2.imwrite(f"{output_dir}/3_edges.png", edges)

    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contour_img = raw.copy()
    cv2.drawContours(contour_img, contours, -1, (0, 255, 0), 1)
    cv2.imwrite(f"{output_dir}/4_contours.png", contour_img)

    result_img = raw.copy()

    if top_edge_y is not None and bottom_edge_y is not None and measure_x is not None:
        cv2.line(result_img, (measure_x, top_edge_y),
                 (measure_x, bottom_edge_y), (0, 0, 255), 2)

        cv2.line(result_img, (measure_x - 10, top_edge_y),
                 (measure_x + 10, top_edge_y), (0, 255, 0), 2)

        cv2.line(result_img, (measure_x - 10, bottom_edge_y),
                 (measure_x + 10, bottom_edge_y), (0, 255, 0), 2)

    cv2.putText(
        result_img,
        f"Measured: {measured_mm:.2f} mm",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 0, 0),
        2
    )

    cv2.putText(
        result_img,
        f"RESULT: {result}",
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (0, 255, 0) if result == "PASS" else (0, 0, 255),
        2
    )

    cv2.imwrite(f"{output_dir}/5_result.png", result_img)
