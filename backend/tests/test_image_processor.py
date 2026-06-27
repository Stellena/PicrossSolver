import pytest
from unittest.mock import patch
import numpy as np
import cv2
from image_processor import extract_hints_from_image

def test_extract_hints_fallback():
    # Passing bad bytes to check graceful exception fallback
    bad_bytes = b"not_an_image"
    result = extract_hints_from_image(bad_bytes)
    assert "error" in result
    assert result["width"] == 10
    assert result["height"] == 10
    assert len(result["rows"]) == 10
    assert len(result["cols"]) == 10

def test_extract_hints_no_grid_contour():
    # Create a simple white image and encode to bytes
    img = np.ones((100, 100, 3), dtype=np.uint8) * 255
    _, img_bytes = cv2.imencode(".png", img)
    img_bytes = img_bytes.tobytes()

    # Mock get_tesseract_version to simulate that tesseract is installed
    with patch("pytesseract.get_tesseract_version") as mock_version:
        mock_version.return_value = "4.0.0"
        result = extract_hints_from_image(img_bytes)
        
    assert "error" in result
    assert "Could not locate Picross grid contour" in result["error"]
    assert result["width"] == 10
    assert result["height"] == 10

def test_extract_hints_successful_mocked():
    # Create a 300x300 white image with a 200x200 black square (contour) in the center
    # Grid area will be 200 * 200 = 40000
    img = np.ones((300, 300, 3), dtype=np.uint8) * 255
    cv2.rectangle(img, (50, 50), (250, 250), (0, 0, 0), thickness=2)
    
    _, img_bytes = cv2.imencode(".png", img)
    img_bytes = img_bytes.tobytes()

    with patch("pytesseract.get_tesseract_version") as mock_version, \
         patch("pytesseract.image_to_string") as mock_ocr:
        mock_version.return_value = "4.0.0"
        # Mock OCR output: return "5" for every cell crop
        mock_ocr.return_value = "5"
        
        result = extract_hints_from_image(img_bytes)
        
    assert "error" not in result
    assert result["width"] == 10
    assert result["height"] == 10
    assert len(result["rows"]) == 10
    assert len(result["cols"]) == 10
    assert result["rows"][0] == [5]
    assert result["cols"][0] == [5]
