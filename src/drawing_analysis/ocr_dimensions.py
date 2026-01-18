"""
OCR Dimensions Module
Extract dimensions using OCR from drawing images
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
import logging

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    logging.warning("pytesseract not available. OCR functionality disabled.")

logger = logging.getLogger(__name__)


def extract_dimensions_ocr(image_path: str, config: Optional[Dict] = None) -> List[Dict]:
    """
    Extract dimensions from drawing image using OCR
    
    Args:
        image_path: Path to drawing image
        config: OCR configuration
        
    Returns:
        List of extracted dimensions
    """
    if not TESSERACT_AVAILABLE:
        logger.error("Tesseract not available")
        return []
    
    # Load image
    image = cv2.imread(image_path)
    if image is None:
        logger.error(f"Failed to load image: {image_path}")
        return []
    
    # Preprocess image for OCR
    preprocessed = preprocess_for_ocr(image)
    
    # Extract text using OCR
    text = pytesseract.image_to_string(preprocessed)
    
    # Parse dimensions from text
    from .parse_dimensions import parse_dimensions
    dimensions = parse_dimensions(text)
    
    logger.info(f"Extracted {len(dimensions)} dimensions via OCR")
    return dimensions


def preprocess_for_ocr(image: np.ndarray) -> np.ndarray:
    """
    Preprocess image for better OCR results
    
    Args:
        image: Input image
        
    Returns:
        Preprocessed image
    """
    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Apply thresholding
    _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    
    # Denoise
    denoised = cv2.fastNlMeansDenoising(binary, None, 10, 7, 21)
    
    return denoised


def extract_text_with_locations(image_path: str) -> List[Dict]:
    """
    Extract text with bounding box locations
    
    Args:
        image_path: Path to image
        
    Returns:
        List of text elements with locations
    """
    if not TESSERACT_AVAILABLE:
        return []
    
    image = cv2.imread(image_path)
    if image is None:
        return []
    
    # Preprocess
    preprocessed = preprocess_for_ocr(image)
    
    # Get detailed OCR data
    data = pytesseract.image_to_data(preprocessed, output_type=pytesseract.Output.DICT)
    
    text_elements = []
    n_boxes = len(data['text'])
    
    for i in range(n_boxes):
        if int(data['conf'][i]) > 60:  # Confidence threshold
            text = data['text'][i].strip()
            if text:
                element = {
                    'text': text,
                    'x': data['left'][i],
                    'y': data['top'][i],
                    'width': data['width'][i],
                    'height': data['height'][i],
                    'confidence': data['conf'][i]
                }
                text_elements.append(element)
    
    return text_elements


def find_dimensions_near_point(image_path: str, point: Tuple[int, int], 
                               radius: int = 50) -> List[str]:
    """
    Find dimension text near a specific point
    
    Args:
        image_path: Path to image
        point: (x, y) coordinates
        radius: Search radius in pixels
        
    Returns:
        List of dimension texts near the point
    """
    text_elements = extract_text_with_locations(image_path)
    
    nearby_texts = []
    px, py = point
    
    for element in text_elements:
        # Calculate center of text box
        cx = element['x'] + element['width'] / 2
        cy = element['y'] + element['height'] / 2
        
        # Calculate distance
        distance = np.sqrt((cx - px)**2 + (cy - py)**2)
        
        if distance <= radius:
            nearby_texts.append(element['text'])
    
    return nearby_texts


def enhance_dimension_region(image: np.ndarray, bbox: Tuple[int, int, int, int]) -> np.ndarray:
    """
    Enhance a specific region for better OCR
    
    Args:
        image: Input image
        bbox: Bounding box (x, y, w, h)
        
    Returns:
        Enhanced region
    """
    x, y, w, h = bbox
    region = image[y:y+h, x:x+w]
    
    # Convert to grayscale
    gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
    
    # Increase contrast
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    
    # Sharpen
    kernel = np.array([[-1, -1, -1],
                       [-1,  9, -1],
                       [-1, -1, -1]])
    sharpened = cv2.filter2D(enhanced, -1, kernel)
    
    return sharpened


if __name__ == "__main__":
    # Test OCR functionality
    print("OCR Dimensions Module Test")
    print(f"Tesseract available: {TESSERACT_AVAILABLE}")
    
    if TESSERACT_AVAILABLE:
        print("✓ Ready to extract dimensions from images")
    else:
        print("✗ Install pytesseract to use OCR features")