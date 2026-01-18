"""
Edge Measurement Module
Measure dimensions from detected edges
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional, Dict
import logging

logger = logging.getLogger(__name__)


def measure_edges(image: np.ndarray, calibration_factor: float = 1.0) -> Dict:
    """
    Measure edges in image
    
    Args:
        image: Input image
        calibration_factor: Pixels per mm
        
    Returns:
        Dictionary of measurements
    """
    # Convert to grayscale
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    # Edge detection
    edges = cv2.Canny(gray, 50, 150)
    
    # Find contours
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    measurements = {
        'edge_count': len(contours),
        'contours': contours,
        'dimensions': []
    }
    
    # Measure each contour
    for i, contour in enumerate(contours):
        rect = cv2.minAreaRect(contour)
        box = cv2.boxPoints(rect)
        
        # Get dimensions
        width_px = rect[1][0]
        height_px = rect[1][1]
        
        # Convert to mm
        width_mm = width_px / calibration_factor
        height_mm = height_px / calibration_factor
        
        measurements['dimensions'].append({
            'id': i,
            'width_px': width_px,
            'height_px': height_px,
            'width_mm': width_mm,
            'height_mm': height_mm,
            'angle': rect[2]
        })
    
    return measurements


def measure_distance_between_points(point1: Tuple[int, int], 
                                   point2: Tuple[int, int],
                                   calibration_factor: float = 1.0) -> float:
    """
    Measure distance between two points
    
    Args:
        point1: First point (x, y)
        point2: Second point (x, y)
        calibration_factor: Pixels per mm
        
    Returns:
        Distance in millimeters
    """
    pixel_distance = np.sqrt((point2[0] - point1[0])**2 + 
                            (point2[1] - point1[1])**2)
    
    mm_distance = pixel_distance / calibration_factor
    return mm_distance


def find_parallel_edges(contour: np.ndarray) -> List[Tuple[np.ndarray, np.ndarray]]:
    """
    Find parallel edges in a contour
    
    Args:
        contour: Input contour
        
    Returns:
        List of parallel edge pairs
    """
    # Approximate contour
    epsilon = 0.02 * cv2.arcLength(contour, True)
    approx = cv2.approxPolyDP(contour, epsilon, True)
    
    # Find edges
    edges = []
    for i in range(len(approx)):
        p1 = approx[i][0]
        p2 = approx[(i + 1) % len(approx)][0]
        edges.append((p1, p2))
    
    # Find parallel pairs (simplified)
    parallel_pairs = []
    # TODO: Implement actual parallel edge detection
    
    return parallel_pairs


def measure_width_at_point(image: np.ndarray, point: Tuple[int, int],
                          direction: str = 'horizontal',
                          calibration_factor: float = 1.0) -> float:
    """
    Measure width at a specific point
    
    Args:
        image: Edge-detected image
        point: Point to measure at
        direction: 'horizontal' or 'vertical'
        calibration_factor: Pixels per mm
        
    Returns:
        Width in millimeters
    """
    x, y = point
    
    if direction == 'horizontal':
        # Search horizontally
        row = image[y, :]
        edges = np.where(row > 0)[0]
    else:
        # Search vertically
        col = image[:, x]
        edges = np.where(col > 0)[0]
    
    if len(edges) < 2:
        return 0.0
    
    # Distance between first and last edge
    width_px = edges[-1] - edges[0]
    width_mm = width_px / calibration_factor
    
    return width_mm


def detect_circles(image: np.ndarray, calibration_factor: float = 1.0) -> List[Dict]:
    """
    Detect and measure circles (holes, diameters)
    
    Args:
        image: Input image
        calibration_factor: Pixels per mm
        
    Returns:
        List of detected circles with measurements
    """
    # Convert to grayscale
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    # Detect circles using Hough transform
    circles = cv2.HoughCircles(
        gray,
        cv2.HOUGH_GRADIENT,
        dp=1,
        minDist=50,
        param1=100,
        param2=30,
        minRadius=10,
        maxRadius=500
    )
    
    detected_circles = []
    
    if circles is not None:
        circles = np.uint16(np.around(circles))
        
        for i, (x, y, r) in enumerate(circles[0, :]):
            diameter_px = 2 * r
            diameter_mm = diameter_px / calibration_factor
            
            detected_circles.append({
                'id': i,
                'center': (int(x), int(y)),
                'radius_px': int(r),
                'diameter_px': diameter_px,
                'diameter_mm': diameter_mm
            })
    
    return detected_circles


def measure_angle(line1: Tuple[Tuple[int, int], Tuple[int, int]],
                 line2: Tuple[Tuple[int, int], Tuple[int, int]]) -> float:
    """
    Measure angle between two lines
    
    Args:
        line1: First line ((x1, y1), (x2, y2))
        line2: Second line ((x1, y1), (x2, y2))
        
    Returns:
        Angle in degrees
    """
    # Calculate vectors
    v1 = np.array([line1[1][0] - line1[0][0], line1[1][1] - line1[0][1]])
    v2 = np.array([line2[1][0] - line2[0][0], line2[1][1] - line2[0][1]])
    
    # Calculate angle
    cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
    angle = np.arccos(np.clip(cos_angle, -1.0, 1.0))
    
    return np.degrees(angle)


def find_perpendicular_distance(point: Tuple[int, int],
                               line: Tuple[Tuple[int, int], Tuple[int, int]],
                               calibration_factor: float = 1.0) -> float:
    """
    Find perpendicular distance from point to line
    
    Args:
        point: Point coordinates
        line: Line defined by two points
        calibration_factor: Pixels per mm
        
    Returns:
        Perpendicular distance in mm
    """
    px, py = point
    (x1, y1), (x2, y2) = line
    
    # Calculate perpendicular distance
    numerator = abs((y2 - y1) * px - (x2 - x1) * py + x2 * y1 - y2 * x1)
    denominator = np.sqrt((y2 - y1)**2 + (x2 - x1)**2)
    
    if denominator == 0:
        return 0.0
    
    distance_px = numerator / denominator
    distance_mm = distance_px / calibration_factor
    
    return distance_mm


if __name__ == "__main__":
    # Test edge measurement functions
    print("Edge Measurement Module Test")
    
    # Create test image
    test_img = np.zeros((500, 500), dtype=np.uint8)
    cv2.rectangle(test_img, (100, 100), (400, 400), 255, 2)
    
    # Test measurements
    cal_factor = 5.0  # 5 pixels per mm
    measurements = measure_edges(test_img, cal_factor)
    
    print(f"✓ Detected {measurements['edge_count']} contours")
    print(f"✓ Edge measurement module ready")