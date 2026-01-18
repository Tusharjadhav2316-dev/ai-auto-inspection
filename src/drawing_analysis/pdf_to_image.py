"""
PDF to Image Conversion Module
Convert PDF drawings to images for processing
"""

import logging
from pathlib import Path
from typing import List, Optional
import numpy as np

try:
    from pdf2image import convert_from_path
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False
    logging.warning("pdf2image not available. Install with: pip install pdf2image")

logger = logging.getLogger(__name__)


def pdf_to_images(pdf_path: str, dpi: int = 300, 
                 output_folder: Optional[str] = None) -> List[np.ndarray]:
    """
    Convert PDF pages to images
    
    Args:
        pdf_path: Path to PDF file
        dpi: Resolution in DPI
        output_folder: Optional folder to save images
        
    Returns:
        List of images as numpy arrays
    """
    if not PDF2IMAGE_AVAILABLE:
        logger.error("pdf2image not available")
        return []
    
    if not Path(pdf_path).exists():
        logger.error(f"PDF not found: {pdf_path}")
        return []
    
    try:
        # Convert PDF to images
        images = convert_from_path(pdf_path, dpi=dpi)
        
        # Convert PIL images to numpy arrays
        image_arrays = []
        for img in images:
            img_array = np.array(img)
            image_arrays.append(img_array)
        
        # Save if output folder specified
        if output_folder:
            output_path = Path(output_folder)
            output_path.mkdir(parents=True, exist_ok=True)
            
            pdf_name = Path(pdf_path).stem
            for i, img in enumerate(images):
                save_path = output_path / f"{pdf_name}_page_{i+1}.png"
                img.save(save_path)
                logger.info(f"Saved: {save_path}")
        
        logger.info(f"Converted {len(images)} pages from PDF")
        return image_arrays
        
    except Exception as e:
        logger.error(f"Error converting PDF: {e}")
        return []


def pdf_first_page_to_image(pdf_path: str, dpi: int = 300) -> Optional[np.ndarray]:
    """
    Convert first page of PDF to image
    
    Args:
        pdf_path: Path to PDF file
        dpi: Resolution in DPI
        
    Returns:
        Image as numpy array
    """
    images = pdf_to_images(pdf_path, dpi=dpi)
    return images[0] if images else None


def get_pdf_page_count(pdf_path: str) -> int:
    """
    Get number of pages in PDF
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        Number of pages
    """
    try:
        import PyPDF2
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            return len(pdf_reader.pages)
    except Exception as e:
        logger.error(f"Error reading PDF: {e}")
        return 0


def convert_pdf_page_range(pdf_path: str, start_page: int, end_page: int,
                          dpi: int = 300) -> List[np.ndarray]:
    """
    Convert specific page range from PDF
    
    Args:
        pdf_path: Path to PDF file
        start_page: Starting page number (1-indexed)
        end_page: Ending page number (1-indexed)
        dpi: Resolution in DPI
        
    Returns:
        List of images
    """
    if not PDF2IMAGE_AVAILABLE:
        return []
    
    try:
        images = convert_from_path(
            pdf_path,
            dpi=dpi,
            first_page=start_page,
            last_page=end_page
        )
        
        return [np.array(img) for img in images]
        
    except Exception as e:
        logger.error(f"Error converting PDF pages: {e}")
        return []


if __name__ == "__main__":
    # Test PDF conversion
    print("PDF to Image Conversion Module Test")
    print(f"pdf2image available: {PDF2IMAGE_AVAILABLE}")
    
    if PDF2IMAGE_AVAILABLE:
        print("✓ Ready to convert PDFs to images")
    else:
        print("✗ Install pdf2image: pip install pdf2image")
        print("  Also requires poppler-utils")