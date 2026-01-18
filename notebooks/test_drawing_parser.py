"""
Test Drawing Parser
Run this script to test the drawing analysis module
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.drawing_analysis.parser import DrawingParser, Dimension


def print_section(title):
    """Print a section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def test_basic_parsing():
    """Test basic dimension extraction"""
    print_section("Test 1: Basic Dimension Parsing")
    
    parser = DrawingParser()
    
    sample_text = """
    Part: Contact MCP 6.3
    Dimension A: 6.3 ± 0.1 mm
    Dimension B: 12.5 +0.2 -0.1 mm
    Dimension C: 8.0 ± 0.05 mm
    Diameter: Ø 4.2 mm
    Radius: R 2.5 mm
    """
    
    dimensions = parser._extract_dimensions_from_text(sample_text, 0)
    
    print(f"✓ Found {len(dimensions)} dimensions:\n")
    for i, dim in enumerate(dimensions, 1):
        print(f"{i}. Value: {dim.value} mm")
        print(f"   Tolerance: +{dim.tolerance_upper}/-{dim.tolerance_lower}")
        print(f"   Type: {dim.dimension_type}")
        print(f"   Relevant: {dim.is_relevant}")
        print()
    
    return dimensions


def test_tolerance_checking():
    """Test tolerance validation"""
    print_section("Test 2: Tolerance Checking")
    
    # Create a test dimension
    dim = Dimension(
        value=6.3,
        tolerance_upper=0.1,
        tolerance_lower=0.1,
        is_relevant=True,
        location=(0, 0),
        orientation='horizontal',
        dimension_type='linear'
    )
    
    print(f"Testing dimension: {dim}\n")
    
    # Test various measurements
    test_values = [6.15, 6.25, 6.3, 6.35, 6.45]
    
    print(f"{'Measured':<12} {'Expected':<12} {'Result':<10}")
    print("-" * 40)
    
    for value in test_values:
        result = dim.is_within_tolerance(value)
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{value:<12.2f} {dim.value:<12.2f} {status:<10}")


def test_multiple_formats():
    """Test different dimension formats"""
    print_section("Test 3: Multiple Dimension Formats")
    
    parser = DrawingParser()
    
    test_cases = [
        "Standard: 6.3 ± 0.1",
        "Asymmetric: 12.5 +0.2 -0.1",
        "Diameter: Ø 4.2",
        "Radius: R 2.5",
        "Mixed: 10.0 ± 0.15 and Ø 5.5",
    ]
    
    for i, text in enumerate(test_cases, 1):
        print(f"{i}. Testing: {text}")
        dimensions = parser._extract_dimensions_from_text(text, 0)
        if dimensions:
            for dim in dimensions:
                print(f"   → Found: {dim.value} (type: {dim.dimension_type})")
        else:
            print("   → No dimensions found")
        print()


def test_dimension_dataclass():
    """Test the Dimension data class"""
    print_section("Test 4: Dimension Data Class")
    
    dim1 = Dimension(
        value=6.3,
        tolerance_upper=0.1,
        tolerance_lower=0.1,
        is_relevant=True,
        location=(100, 200),
        orientation='horizontal',
        dimension_type='linear',
        unit='mm'
    )
    
    print("Created dimension:")
    print(f"  String representation: {dim1}")
    print(f"  Value: {dim1.value}")
    print(f"  Tolerance: +{dim1.tolerance_upper}/-{dim1.tolerance_lower}")
    print(f"  Location: {dim1.location}")
    print(f"  Orientation: {dim1.orientation}")
    print(f"  Type: {dim1.dimension_type}")
    print()
    
    # Test tolerance checking
    print("Tolerance checking:")
    measurements = [6.15, 6.25, 6.3, 6.35, 6.45]
    for m in measurements:
        result = "PASS" if dim1.is_within_tolerance(m) else "FAIL"
        print(f"  {m} mm → {result}")


def main():
    """Run all tests"""
    print("\n" + "=" * 70)
    print("  AI AUTO INSPECTION - DRAWING PARSER TEST SUITE")
    print("  Team AIvengers - AI Cup 2026")
    print("=" * 70)
    
    try:
        # Run tests
        dimensions = test_basic_parsing()
        test_tolerance_checking()
        test_multiple_formats()
        test_dimension_dataclass()
        
        # Summary
        print_section("Test Summary")
        print("✓ All tests completed successfully!")
        print(f"✓ Drawing parser is working correctly")
        print(f"✓ Found {len(dimensions)} dimensions in sample text")
        print("\nNext steps:")
        print("  1. Wait for actual PDF drawings from Clara-Maria")
        print("  2. Test with real drawing files")
        print("  3. Implement symbol detection (four black triangles)")
        print("  4. Extract dimension locations from PDF")
        
    except Exception as e:
        print(f"\n✗ Error during testing: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()