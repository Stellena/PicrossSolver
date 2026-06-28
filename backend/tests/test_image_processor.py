import pytest
from unittest.mock import patch
import numpy as np
import cv2
from image_processor import extract_hints_from_image

@pytest.fixture(autouse=True)
def reset_tesseract_cache():
    import image_processor
    image_processor._tesseract_version = None
    image_processor._tesseract_error = None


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

def create_grid_image_with_subcontours(num_subcontours):
    # Create a 300x300 white image
    img = np.ones((300, 300, 3), dtype=np.uint8) * 255
    # Draw outer grid boundary (from 50, 50 to 250, 250)
    cv2.rectangle(img, (50, 50), (250, 250), (0, 0, 0), thickness=2)
    
    # We want to place cells. Let's arrange them in a grid.
    # We can space them dynamically so they fit inside 55 to 245.
    # Max cols can be 20.
    cols = 20
    for i in range(num_subcontours):
        row = i // cols
        col = i % cols
        x = 55 + col * 9
        y = 55 + row * 9
        # Draw a small nested black filled rectangle
        cv2.rectangle(img, (x, y), (x + 6, y + 6), (0, 0, 0), thickness=-1)
    return img

@pytest.mark.parametrize("num_subcontours,expected_size", [
    (25, 5),    # 5x5
    (100, 10),  # 10x10
    (225, 15),  # 15x15
    (400, 20),  # 20x20
])
def test_extract_hints_dynamic_grid_size(num_subcontours, expected_size):
    img = create_grid_image_with_subcontours(num_subcontours)
    _, img_bytes = cv2.imencode(".png", img)
    img_bytes = img_bytes.tobytes()
    
    with patch("pytesseract.get_tesseract_version") as mock_version, \
         patch("pytesseract.image_to_string") as mock_ocr:
        mock_version.return_value = "4.0.0"
        mock_ocr.return_value = ""
        
        result = extract_hints_from_image(img_bytes)
        
    assert "error" not in result
    assert result["width"] == expected_size
    assert result["height"] == expected_size
    assert len(result["rows"]) == expected_size
    assert len(result["cols"]) == expected_size

def test_extract_hints_tesseract_exception():
    # Generate a valid image with a grid contour
    img = np.ones((300, 300, 3), dtype=np.uint8) * 255
    cv2.rectangle(img, (50, 50), (250, 250), (0, 0, 0), thickness=2)
    _, img_bytes = cv2.imencode(".png", img)
    img_bytes = img_bytes.tobytes()
    
    with patch("pytesseract.get_tesseract_version") as mock_version, \
         patch("pytesseract.image_to_string") as mock_ocr:
        mock_version.return_value = "4.0.0"
        # Mock OCR to raise an exception
        mock_ocr.side_effect = Exception("Tesseract crashed or timed out")
        
        # Should catch exception for each cell and return []
        result = extract_hints_from_image(img_bytes)
        
    assert "error" not in result
    assert result["width"] == 10
    assert result["height"] == 10
    assert all(row == [] for row in result["rows"])
    assert all(col == [] for col in result["cols"])

def test_extract_hints_tesseract_version_cached():
    img = np.ones((300, 300, 3), dtype=np.uint8) * 255
    cv2.rectangle(img, (50, 50), (250, 250), (0, 0, 0), thickness=2)
    _, img_bytes = cv2.imencode(".png", img)
    img_bytes = img_bytes.tobytes()
    
    with patch("pytesseract.get_tesseract_version") as mock_version, \
         patch("pytesseract.image_to_string") as mock_ocr:
        mock_version.return_value = "4.0.0"
        mock_ocr.return_value = ""
        
        # Call first time
        result1 = extract_hints_from_image(img_bytes)
        # Call second time
        result2 = extract_hints_from_image(img_bytes)
        
        # Verify get_tesseract_version was only called once
        mock_version.assert_called_once()


def test_extract_hints_projection_segmentation():
    # Create a 300x300 white image
    img = np.ones((300, 300, 3), dtype=np.uint8) * 255
    # Outer grid boundary (from 50, 50 to 250, 250)
    cv2.rectangle(img, (50, 50), (250, 250), (0, 0, 0), thickness=2)
    
    # Draw two black boxes in the first row's hint area (x: 0 to 50, y: 50 to 70)
    # Box 1: x in [10, 20], y in [55, 65]
    # Box 2: x in [30, 40], y in [55, 65]
    cv2.rectangle(img, (10, 55), (20, 65), (0, 0, 0), thickness=-1)
    cv2.rectangle(img, (30, 55), (40, 65), (0, 0, 0), thickness=-1)
    
    _, img_bytes = cv2.imencode(".png", img)
    img_bytes = img_bytes.tobytes()
    
    with patch("pytesseract.get_tesseract_version") as mock_version, \
         patch("pytesseract.image_to_string") as mock_ocr:
        mock_version.return_value = "4.0.0"
        
        # We expect mock_ocr to be called for the segmented boxes.
        # Set side_effect to return "1" and "2" for the segments, then default to ""
        mock_ocr.side_effect = ["1", "2", ""] + [""] * 100
        
        result = extract_hints_from_image(img_bytes)
        
    assert "error" not in result
    # The first row should have parsed the two segments as [1, 2]
    assert result["rows"][0] == [1, 2]


def test_real_image_ocr():
    import os
    import image_processor
    
    # Path to the real example image
    image_path = "/home/stellena/projects/gemcross/backend/tests/resources/picross_screenshot_example.png"
    assert os.path.exists(image_path), f"Example image not found at {image_path}"
    
    with open(image_path, "rb") as f:
        image_bytes = f.read()

    # Check if Tesseract is available in the current environment
    tesseract_available = True
    try:
        image_processor._get_tesseract_version_cached()
    except Exception:
        tesseract_available = False

    result = extract_hints_from_image(image_bytes)

    if tesseract_available:
        assert "error" not in result or "Tesseract" not in result["error"]
        
        # Grid size should be correctly parsed (15x15)
        assert result["width"] == 15
        assert result["height"] == 15
        
        # Verify row and column hints are correctly populated
        assert len(result["rows"]) == 15
        assert len(result["cols"]) == 15
        
        # Check that they contain lists of ints and no empty-crash occurred
        for row in result["rows"]:
            assert isinstance(row, list)
            for val in row:
                assert isinstance(val, int)
                
        for col in result["cols"]:
            assert isinstance(col, list)
            for val in col:
                assert isinstance(val, int)
                
        # Print the parsed values to verify correct segmentation
        print("Parsed row hints:", result["rows"])
        print("Parsed col hints:", result["cols"])
    else:
        # Gracefully handle the fallback result when Tesseract is missing
        assert "error" in result
        assert "Tesseract" in result["error"]
        assert result["width"] == 10
        assert result["height"] == 10
        assert len(result["rows"]) == 10
        assert len(result["cols"]) == 10
        assert all(row == [] for row in result["rows"])
        assert all(col == [] for col in result["cols"])



