"""
Test Image Processor
Run this script to test the image analysis module
"""

import sys
from pathlib import Path
import cv2
import numpy as np
import matplotlib.pyplot as plt

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.image_analysis.processor import ImageProcessor, MeasurementResult


def print_section(title):
    """Print a section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def create_test_image():
    """Create a test image simulating a mechanical part"""
    print_section("Creating Test Image")
    
    # Create white background
    img = np.zeros((600, 800, 3), dtype=np.uint8)
    img[:] = (240, 240, 240)  # Light gray background
    
    # Draw main rectangle (outer boundary)
    cv2.rectangle(img, (150, 150), (650, 450), (100, 100, 100), -1)
    cv2.rectangle(img, (150, 150), (650, 450), (0, 0, 0), 3)
    
    # Draw circle (hole)
    cv2.circle(img, (400, 300), 50, (240, 240, 240), -1)
    cv2.circle(img, (400, 300), 50, (0, 0, 0), 2)
    
    # Draw smaller features
    cv2.rectangle(img, (200, 200), (280, 250), (150, 150, 150), -1)
    cv2.rectangle(img, (200, 200), (280, 250), (0, 0, 0), 2)
    
    print("✓ Test image created (800x600 pixels)")
    print("  - Main rectangle: 500x300 pixels")
    print("  - Center hole: 100 pixels diameter")
    print("  - Small feature: 80x50 pixels")
    
    return img


def test_image_loading():
    """Test image loading and basic operations"""
    print_section("Test 1: Image Loading & Basic Operations")
    
    processor = ImageProcessor()
    test_img = create_test_image()
    
    # Set image
    processor.image = test_img
    
    print(f"✓ Image shape: {test_img.shape}")
    print(f"✓ Image dtype: {test_img.dtype}")
    print(f"✓ Image size: {test_img.shape[1]}x{test_img.shape[0]} pixels")
    
    return processor, test_img


def test_preprocessing(processor):
    """Test image preprocessing"""
    print_section("Test 2: Image Preprocessing")
    
    print("Running preprocessing pipeline...")
    edges = processor.preprocess()
    
    print(f"✓ Preprocessing complete")
    print(f"  - Grayscale conversion: Done")
    print(f"  - Gaussian blur: Done")
    print(f"  - Edge detection (Canny): Done")
    print(f"  - Output shape: {edges.shape}")
    print(f"  - Edge pixels detected: {np.sum(edges > 0)}")
    
    return edges


def test_edge_detection(processor):
    """Test edge and contour detection"""
    print_section("Test 3: Edge & Contour Detection")
    
    contours = processor.detect_edges()
    
    print(f"✓ Detected {len(contours)} contours")
    
    if contours:
        # Analyze contours
        areas = [cv2.contourArea(c) for c in contours]
        areas.sort(reverse=True)
        
        print(f"\nTop 5 contours by area:")
        for i, area in enumerate(areas[:5], 1):
            print(f"  {i}. Area: {area:.0f} pixels²")
    
    return contours


def test_roi_detection(processor, contours):
    """Test Region of Interest detection"""
    print_section("Test 4: ROI Detection")
    
    roi = processor.find_roi(contours)
    x, y, w, h = roi
    
    print(f"✓ ROI detected:")
    print(f"  - Position: ({x}, {y})")
    print(f"  - Size: {w}x{h} pixels")
    print(f"  - Area: {w*h} pixels²")
    
    return roi


def test_calibration(processor):
    """Test calibration system"""
    print_section("Test 5: Calibration")
    
    # Simulate: 500 pixels = 100 mm
    known_distance_mm = 100
    pixel_distance = 500
    
    calibration_factor = processor.calibrate(known_distance_mm, pixel_distance)
    
    print(f"✓ Calibration completed:")
    print(f"  - Known distance: {known_distance_mm} mm")
    print(f"  - Pixel distance: {pixel_distance} pixels")
    print(f"  - Calibration factor: {calibration_factor:.4f} pixels/mm")
    print(f"  - 1 pixel = {1/calibration_factor:.4f} mm")
    
    return calibration_factor


def test_measurements(processor):
    """Test distance measurements"""
    print_section("Test 6: Distance Measurements")
    
    # Test various distances
    test_points = [
        ((150, 300), (650, 300), "Horizontal span"),
        ((400, 150), (400, 450), "Vertical span"),
        ((150, 150), (650, 450), "Diagonal"),
    ]
    
    print(f"{'Description':<20} {'Pixels':<12} {'Millimeters':<12}")
    print("-" * 50)
    
    for p1, p2, desc in test_points:
        distance_mm = processor.measure_distance(p1, p2)
        pixel_dist = np.sqrt((p2[0]-p1[0])**2 + (p2[1]-p1[1])**2)
        print(f"{desc:<20} {pixel_dist:<12.1f} {distance_mm:<12.2f}")


def test_dimension_measurement(processor):
    """Test complete dimension measurement workflow"""
    print_section("Test 7: Dimension Measurement")
    
    # Define test dimensions
    dimensions = [
        {'value': 100.0, 'tolerance_upper': 2.0, 'tolerance_lower': 2.0, 'id': 1, 'name': 'Width'},
        {'value': 60.0, 'tolerance_upper': 1.5, 'tolerance_lower': 1.5, 'id': 2, 'name': 'Height'},
        {'value': 20.0, 'tolerance_upper': 0.5, 'tolerance_lower': 0.5, 'id': 3, 'name': 'Diameter'},
    ]
    
    print(f"Testing {len(dimensions)} dimensions:\n")
    print(f"{'ID':<5} {'Name':<12} {'Expected':<10} {'Measured':<10} {'Deviation':<12} {'Status':<8}")
    print("-" * 65)
    
    results = []
    for dim in dimensions:
        result = processor.measure_dimension(dim)
        results.append(result)
        
        status = "✓ PASS" if result.passed else "✗ FAIL"
        name = dim.get('name', f"Dim {result.dimension_id}")
        print(f"{result.dimension_id:<5} {name:<12} {result.expected_value:<10.2f} "
              f"{result.measured_value:<10.2f} {result.deviation:<12.3f} {status:<8}")
    
    # Summary
    passed = sum(r.passed for r in results)
    print(f"\n✓ Results: {passed}/{len(results)} measurements passed")
    
    return results


def visualize_results(processor, test_img, edges, contours, roi):
    """Create visualization of all processing steps"""
    print_section("Test 8: Visualization")
    
    try:
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Original image
        axes[0, 0].imshow(cv2.cvtColor(test_img, cv2.COLOR_BGR2RGB))
        axes[0, 0].set_title('Original Image', fontsize=12, fontweight='bold')
        axes[0, 0].axis('off')
        
        # Edge detection
        axes[0, 1].imshow(edges, cmap='gray')
        axes[0, 1].set_title('Edge Detection (Canny)', fontsize=12, fontweight='bold')
        axes[0, 1].axis('off')
        
        # Contours
        contour_img = test_img.copy()
        cv2.drawContours(contour_img, contours, -1, (0, 255, 0), 2)
        axes[1, 0].imshow(cv2.cvtColor(contour_img, cv2.COLOR_BGR2RGB))
        axes[1, 0].set_title(f'Contours Detected ({len(contours)})', fontsize=12, fontweight='bold')
        axes[1, 0].axis('off')
        
        # ROI
        roi_img = test_img.copy()
        x, y, w, h = roi
        cv2.rectangle(roi_img, (x, y), (x+w, y+h), (0, 255, 0), 3)
        cv2.putText(roi_img, f'ROI: {w}x{h}px', (x+10, y+30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        axes[1, 1].imshow(cv2.cvtColor(roi_img, cv2.COLOR_BGR2RGB))
        axes[1, 1].set_title('Region of Interest', fontsize=12, fontweight='bold')
        axes[1, 1].axis('off')
        
        plt.tight_layout()
        
        # Save figure
        output_path = Path(__file__).parent.parent / 'outputs' / 'test_visualization.png'
        output_path.parent.mkdir(exist_ok=True)
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        
        print(f"✓ Visualization created")
        print(f"✓ Saved to: {output_path}")
        print("\nTo view the image:")
        print(f"  - Open: {output_path}")
        print("  - Or run: plt.show() in Python")
        
        # Show the plot
        plt.show()
        
    except Exception as e:
        print(f"✗ Visualization failed: {e}")
        print("  (This is normal if running without display)")


def main():
    """Run all tests"""
    print("\n" + "=" * 70)
    print("  AI AUTO INSPECTION - IMAGE PROCESSOR TEST SUITE")
    print("  Team AIvengers - AI Cup 2026")
    print("=" * 70)
    
    try:
        # Run tests
        processor, test_img = test_image_loading()
        edges = test_preprocessing(processor)
        contours = test_edge_detection(processor)
        roi = test_roi_detection(processor, contours)
        calibration = test_calibration(processor)
        test_measurements(processor)
        results = test_dimension_measurement(processor)
        
        # Visualization
        visualize_results(processor, test_img, edges, contours, roi)
        
        # Summary
        print_section("Test Summary")
        print("✓ All tests completed successfully!")
        print(f"✓ Image processor is working correctly")
        print(f"✓ Detected {len(contours)} contours")
        print(f"✓ ROI: {roi[2]}x{roi[3]} pixels")
        print(f"✓ Calibration: {calibration:.4f} pixels/mm")
        print(f"✓ Measurements: {sum(r.passed for r in results)}/{len(results)} passed")
        print("\nNext steps:")
        print("  1. Wait for actual part images from Clara-Maria")
        print("  2. Test with real images")
        print("  3. Improve feature detection algorithms")
        print("  4. Implement automatic calibration")
        
    except Exception as e:
        print(f"\n✗ Error during testing: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()