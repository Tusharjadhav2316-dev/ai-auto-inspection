"""
Parse Dimensions Module
Extract dimension information from technical drawings
"""

import re
from typing import List, Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


def parse_dimensions(text: str) -> List[Dict]:
    """
    Parse dimensions from drawing text
    
    Args:
        text: Text extracted from PDF
        
    Returns:
        List of dimension dictionaries
    """
    dimensions = []
    
    # Pattern 1: Standard tolerance (e.g., "6.3 ± 0.1")
    pattern1 = r'(\d+\.?\d*)\s*±\s*(\d+\.?\d*)'
    matches = re.finditer(pattern1, text)
    for match in matches:
        dim = {
            'value': float(match.group(1)),
            'tolerance_upper': float(match.group(2)),
            'tolerance_lower': float(match.group(2)),
            'format': 'symmetric'
        }
        dimensions.append(dim)
    
    # Pattern 2: Asymmetric tolerance (e.g., "12.5 +0.2 -0.1")
    pattern2 = r'(\d+\.?\d*)\s*\+\s*(\d+\.?\d*)\s*-\s*(\d+\.?\d*)'
    matches = re.finditer(pattern2, text)
    for match in matches:
        dim = {
            'value': float(match.group(1)),
            'tolerance_upper': float(match.group(2)),
            'tolerance_lower': float(match.group(3)),
            'format': 'asymmetric'
        }
        dimensions.append(dim)
    
    # Pattern 3: Diameter (e.g., "Ø 4.2")
    pattern3 = r'Ø\s*(\d+\.?\d*)'
    matches = re.finditer(pattern3, text)
    for match in matches:
        dim = {
            'value': float(match.group(1)),
            'tolerance_upper': 0.0,
            'tolerance_lower': 0.0,
            'format': 'diameter'
        }
        dimensions.append(dim)
    
    # Pattern 4: Radius (e.g., "R 2.5")
    pattern4 = r'R\s*(\d+\.?\d*)'
    matches = re.finditer(pattern4, text)
    for match in matches:
        dim = {
            'value': float(match.group(1)),
            'tolerance_upper': 0.0,
            'tolerance_lower': 0.0,
            'format': 'radius'
        }
        dimensions.append(dim)
    
    logger.info(f"Parsed {len(dimensions)} dimensions")
    return dimensions


def extract_tolerance(dimension_str: str) -> Tuple[Optional[float], Optional[float]]:
    """
    Extract tolerance values from dimension string
    
    Args:
        dimension_str: String containing dimension with tolerance
        
    Returns:
        Tuple of (upper_tolerance, lower_tolerance)
    """
    # Try symmetric tolerance
    match = re.search(r'±\s*(\d+\.?\d*)', dimension_str)
    if match:
        tol = float(match.group(1))
        return (tol, tol)
    
    # Try asymmetric tolerance
    match = re.search(r'\+\s*(\d+\.?\d*)\s*-\s*(\d+\.?\d*)', dimension_str)
    if match:
        upper = float(match.group(1))
        lower = float(match.group(2))
        return (upper, lower)
    
    return (None, None)


def classify_dimension(text: str) -> str:
    """
    Classify the type of dimension
    
    Args:
        text: Dimension text
        
    Returns:
        Dimension type: 'linear', 'diameter', 'radius', 'angular'
    """
    if 'Ø' in text or 'DIA' in text.upper():
        return 'diameter'
    elif 'R' in text and re.search(r'R\s*\d', text):
        return 'radius'
    elif '°' in text or 'DEG' in text.upper():
        return 'angular'
    else:
        return 'linear'


def extract_dimension_value(text: str) -> Optional[float]:
    """
    Extract numerical value from dimension text
    
    Args:
        text: Text containing dimension
        
    Returns:
        Dimension value as float
    """
    # Find first number in text
    match = re.search(r'(\d+\.?\d*)', text)
    if match:
        return float(match.group(1))
    return None


if __name__ == "__main__":
    # Test the parsing functions
    test_text = """
    Dimension A: 6.3 ± 0.1 mm
    Dimension B: 12.5 +0.2 -0.1 mm
    Diameter: Ø 4.2 mm
    Radius: R 2.5 mm
    """
    
    dimensions = parse_dimensions(test_text)
    print(f"Found {len(dimensions)} dimensions:")
    for i, dim in enumerate(dimensions, 1):
        print(f"{i}. {dim}")