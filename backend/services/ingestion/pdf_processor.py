from pdf2image import convert_from_path
import os
from PIL import Image
from typing import List

from backend.core.config import settings

def get_poppler_path():
    """Finds the poppler bin directory locally if it exists."""
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    poppler_dir = os.path.join(base_dir, "poppler")
    if os.path.exists(poppler_dir):
        for root, dirs, files in os.walk(poppler_dir):
            if "pdftoppm.exe" in files:
                return root
    return None

def process_pdf(pdf_path: str) -> List[Image.Image]:
    """Converts a PDF into a list of PIL Images."""
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF not found at {pdf_path}")
    
    print(f"Converting PDF: {pdf_path} to images with DPI={settings.DPI}...")
    
    try:
        poppler_path = get_poppler_path()
        if poppler_path:
            print(f"Using local poppler from {poppler_path}")
        images = convert_from_path(pdf_path, dpi=settings.DPI, poppler_path=poppler_path)
        print(f"Successfully converted PDF into {len(images)} pages.")
        return images
    except Exception as e:
        print(f"Error converting PDF: {e}")
        print("Note: On Windows, 'poppler' must be installed and available in the system PATH.")
        raise

