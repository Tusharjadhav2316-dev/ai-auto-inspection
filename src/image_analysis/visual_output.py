import cv2
import os


def save_visual_outputs(
    image_path: str,
    pixel_measurement: int,
    measured_mm: float,
    result: str,
    output_dir: str = "outputs/visuals"
):
    os.makedirs(output_dir, exist_ok=True)

    # 1️⃣ RAW IMAGE
    raw = cv2.imread(image_path)
    cv2.imwrite(f"{output_dir}/1_raw.png", raw)

    # 2️⃣ GRAYSCALE
    gray = cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY)
    cv2.imwrite(f"{output_dir}/2_gray.png", gray)

    # 3️⃣ EDGE DETECTION
    edges = cv2.Canny(gray, 50, 150)
    cv2.imwrite(f"{output_dir}/3_edges.png", edges)

    # 4️⃣ CONTOURS
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contour_img = raw.copy()
    cv2.drawContours(contour_img, contours, -1, (0, 255, 0), 1)
    cv2.imwrite(f"{output_dir}/4_contours.png", contour_img)

    # 5️⃣ FINAL RESULT OVERLAY
    largest = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(largest)

    result_img = raw.copy()
    cv2.rectangle(result_img, (x, y), (x + w, y + h), (0, 255, 0), 2)

    cv2.putText(
        result_img,
        f"Measured: {measured_mm:.2f} mm",
        (x, y - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 0, 0),
        2
    )

    cv2.putText(
        result_img,
        f"RESULT: {result}",
        (x, y + h + 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 0) if result == "PASS" else (0, 0, 255),
        2
    )

    cv2.imwrite(f"{output_dir}/5_result.png", result_img)
