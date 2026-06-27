from fastapi.testclient import TestClient
import pytest
from unittest.mock import patch
import numpy as np
import cv2
from app import app

client = TestClient(app)

def test_solve_endpoint_valid():
    # Heart shape, 5x5
    payload = {
        "width": 5,
        "height": 5,
        "rows": [[1, 1], [4], [4], [2], [1]],
        "cols": [[2], [4], [4], [3], [0]]
    }
    response = client.post("/api/solve", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "solved"
    assert "solution" in data
    # 5x5 heart shape output verification
    expected = [
        [0, 1, 0, 1, 0],
        [1, 1, 1, 1, 0],
        [1, 1, 1, 1, 0],
        [0, 1, 1, 0, 0],
        [0, 0, 1, 0, 0]
    ]
    assert data["solution"] == expected

def test_solve_endpoint_invalid_dimensions():
    # Width exceeds limit (25)
    payload = {
        "width": 25,
        "height": 5,
        "rows": [[1]] * 5,
        "cols": [[1]] * 25
    }
    response = client.post("/api/solve", json=payload)
    assert response.status_code == 422 # Pydantic schema validation error is 422

    # Height below limit (4)
    payload = {
        "width": 5,
        "height": 4,
        "rows": [[1]] * 4,
        "cols": [[1]] * 5
    }
    response = client.post("/api/solve", json=payload)
    assert response.status_code == 422

def test_solve_endpoint_dimension_mismatch():
    # Row size doesn't match height (e.g. height=5, rows list length = 4)
    payload = {
        "width": 5,
        "height": 5,
        "rows": [[1]] * 4,
        "cols": [[1]] * 5
    }
    response = client.post("/api/solve", json=payload)
    assert response.status_code == 400
    assert "Row or Column count does not match puzzle dimensions." in response.json()["detail"]

def test_solve_endpoint_unsolved():
    # Contradictory clues
    payload = {
        "width": 5,
        "height": 5,
        "rows": [[5], [0], [0], [0], [0]],
        "cols": [[0], [0], [0], [0], [5]]
    }
    response = client.post("/api/solve", json=payload)
    assert response.status_code == 422
    assert "contradiction" in response.json()["detail"].lower() or "no valid solutions" in response.json()["detail"].lower()

def test_recognize_endpoint_success():
    # Create a 300x300 white image with a 200x200 black square (contour) in the center
    img = np.ones((300, 300, 3), dtype=np.uint8) * 255
    cv2.rectangle(img, (50, 50), (250, 250), (0, 0, 0), thickness=2)
    _, img_bytes = cv2.imencode(".png", img)
    img_bytes = img_bytes.tobytes()

    with patch("pytesseract.get_tesseract_version") as mock_version, \
         patch("pytesseract.image_to_string") as mock_ocr:
        mock_version.return_value = "4.0.0"
        mock_ocr.return_value = "5"
        
        response = client.post(
            "/api/recognize",
            files={"file": ("test.png", img_bytes, "image/png")}
        )
    
    assert response.status_code == 200
    data = response.json()
    assert "error" not in data
    assert data["width"] == 10
    assert data["height"] == 10
    assert len(data["rows"]) == 10
    assert len(data["cols"]) == 10

def test_recognize_endpoint_fail():
    # Pass bad bytes
    bad_bytes = b"not_an_image"
    response = client.post(
        "/api/recognize",
        files={"file": ("test.png", bad_bytes, "image/png")}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "error" in data
    assert "Failed to decode image bytes." in data["error"]
