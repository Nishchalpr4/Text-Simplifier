import os
import re
import platform
import pytesseract
from PIL import Image
from fastapi import HTTPException

# Auto-detect Tesseract path based on platform
if platform.system() == "Windows":
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
# On Linux/Docker, tesseract is on PATH — no explicit path needed


def extract_text(image_path: str) -> str:
    """
    Extract text from an image using Tesseract OCR.
    Returns the extracted text string.
    """
    try:
        # Open the image
        image = Image.open(image_path)

        # Run OCR
        text = pytesseract.image_to_string(image)

        # Strip whitespace and collapse newlines into single spaces
        text = text.strip()
        text = re.sub(r'\s+', ' ', text)

        # Check if any text was found
        if not text:
            raise HTTPException(
                status_code=400,
                detail="No text found in the image. Please upload an image that contains readable text."
            )

        return text

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise

    except pytesseract.pytesseract.TesseractNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Tesseract OCR is not installed or not found. Please install Tesseract and verify the path."
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"OCR processing failed: {str(e)}"
        )
