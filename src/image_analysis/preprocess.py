"""
Image Preprocessing Module
Prepare images for measurement and analysis
"""

import cv2
import numpy as np
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)


def preprocess_image(image: np.ndarray, 
                    method: str = 'standard') -> np.ndarray:
    """
    Preprocess image for analysis
    
    Args:
        image: Input image
        method: Preprocessing method
        
    Returns:
        Preprocessed image
    """
    if method == 'standard':
        return standard_preprocess(image)
    elif method == 'enhanced':
        return enhanced_preprocess(image)
    elif method == 'edges':
        return edge_preprocess(image)
    else:
        return standard_preprocess(image)


def standard_preprocess(image: np.ndarray) -> np.ndarray:
    """
    Standard preprocessing pipeline
    
    Args:
        image: Input image
        
    Returns:
        Preprocessed image
    """
    # Convert to grayscale
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    # Gaussian blur
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    
    return blurred


def enhanced_preprocess(image: np.ndarray) -> np.ndarray:
    """
    Enhanced preprocessing with contrast adjustment
    
    Args:
        image: Input image
        
    Returns:
        Preprocessed image
    """
    # Convert to grayscale
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    # CLAHE (Contrast Limited Adaptive Histogram Equalization)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    
    # Gaussian blur
    blurred = cv2.GaussianBlur(enhanced, (5, 5), 0)
    
    # Sharpen
    kernel = np.array([[-1, -1, -1],
                       [-1,  9, -1],
                       [-1, -1, -1]])
    sharpened = cv2.filter2D(blurred, -1, kernel)
    
    return sharpened


def edge_preprocess(image: np.ndarray) -> np.ndarray:
    """
    Preprocessing focused on edge detection
    
    Args:
        image: Input image
        
    Returns:
        Edge image
    """
    # Standard preprocess
    preprocessed = standard_preprocess(image)
    
    # Canny edge detection
    edges = cv2.Canny(preprocessed, 50, 150)
    
    return edges


def remove_noise(image: np.ndarray, method: str = 'gaussian') -> np.ndarray:
    """
    Remove noise from image
    
    Args:
        image: Input image
        method: Denoising method
        
    Returns:
        Denoised image
    """
    if method == 'gaussian':
        return cv2.GaussianBlur(image, (5, 5), 0)
    elif method == 'median':
        return cv2.medianBlur(image, 5)
    elif method == 'bilateral':
        return cv2.bilateralFilter(image, 9, 75, 75)
    elif method == 'nlm':
        # Non-local means denoising
        if len(image.shape) == 3:
            return cv2.fastNlMeansDenoisingColored(image, None, 10, 10, 7, 21)
        else:
            return cv2.fastNlMeansDenoising(image, None, 10, 7, 21)
    else:
        return image


def adjust_brightness_contrast(image: np.ndarray, 
                               brightness: int = 0,
                               contrast: int = 0) -> np.ndarray:
    """
    Adjust brightness and contrast
    
    Args:
        image: Input image
        brightness: Brightness adjustment (-100 to 100)
        contrast: Contrast adjustment (-100 to 100)
        
    Returns:
        Adjusted image
    """
    if brightness != 0:
        if brightness > 0:
            shadow = brightness
            highlight = 255
        else:
            shadow = 0
            highlight = 255 + brightness
        alpha_b = (highlight - shadow) / 255
        gamma_b = shadow
        image = cv2.addWeighted(image, alpha_b, image, 0, gamma_b)
    
    if contrast != 0:
        alpha_c = float(131 * (contrast + 127)) / (127 * (131 - contrast))
        gamma_c = 127 * (1 - alpha_c)
        image = cv2.addWeighted(image, alpha_c, image, 0, gamma_c)
    
    return image


def correct_perspective(image: np.ndarray, 
                       corners: Tuple[Tuple[int, int], ...]) -> np.ndarray:
    """
    Correct perspective distortion
    
    Args:
        image: Input image
        corners: Four corner points
        
    Returns:
        Perspective-corrected image
    """
    # TODO: Implement perspective correction
    logger.warning("Perspective correction not yet implemented")
    return image


def threshold_image(image: np.ndarray, 
                   method: str = 'otsu') -> np.ndarray:
    """
    Apply thresholding to image
    
    Args:
        image: Input image (grayscale)
        method: Thresholding method
        
    Returns:
        Binary image
    """
    if method == 'otsu':
        _, binary = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    elif method == 'adaptive':
        binary = cv2.adaptiveThreshold(image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                      cv2.THRESH_BINARY, 11, 2)
    else:
        _, binary = cv2.threshold(image, 127, 255, cv2.THRESH_BINARY)
    
    return binary


def resize_image(image: np.ndarray, 
                width: Optional[int] = None,
                height: Optional[int] = None,
                scale: Optional[float] = None) -> np.ndarray:
    """
    Resize image
    
    Args:
        image: Input image
        width: Target width
        height: Target height
        scale: Scale factor
        
    Returns:
        Resized image
    """
    if scale is not None:
        width = int(image.shape[1] * scale)
        height = int(image.shape[0] * scale)
    elif width is not None and height is None:
        aspect_ratio = image.shape[0] / image.shape[1]
        height = int(width * aspect_ratio)
    elif height is not None and width is None:
        aspect_ratio = image.shape[1] / image.shape[0]
        width = int(height * aspect_ratio)
    
    if width and height:
        return cv2.resize(image, (width, height), interpolation=cv2.INTER_LINEAR)
    
    return image


def rotate_image(image: np.ndarray, angle: float) -> np.ndarray:
    """
    Rotate image
    
    Args:
        image: Input image
        angle: Rotation angle in degrees
        
    Returns:
        Rotated image
    """
    h, w = image.shape[:2]
    center = (w // 2, h // 2)
    
    # Get rotation matrix
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    
    # Perform rotation
    rotated = cv2.warpAffine(image, M, (w, h))
    
    return rotated


if __name__ == "__main__":
    # Test preprocessing
    print("Image Preprocessing Module Test")
    
    # Create test image
    test_img = np.zeros((500, 500, 3), dtype=np.uint8)
    test_img[:] = (200, 200, 200)
    cv2.rectangle(test_img, (100, 100), (400, 400), (50, 50, 50), -1)
    
    # Test preprocessing
    preprocessed = preprocess_image(test_img, method='standard')
    print(f"✓ Standard preprocess: {preprocessed.shape}")
    
    enhanced = preprocess_image(test_img, method='enhanced')
    print(f"✓ Enhanced preprocess: {enhanced.shape}")
    
    edges = preprocess_image(test_img, method='edges')
    print(f"✓ Edge preprocess: {edges.shape}")
    
    print("\n✓ Preprocessing module ready")