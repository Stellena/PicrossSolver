import cv2
import numpy as np
import pytesseract

# Cache variables for Tesseract availability check
_tesseract_version = None
_tesseract_error = None

def _get_tesseract_version_cached():
    global _tesseract_version, _tesseract_error
    if _tesseract_version is None and _tesseract_error is None:
        try:
            _tesseract_version = pytesseract.get_tesseract_version()
        except Exception as e:
            _tesseract_error = e
            raise e
    elif _tesseract_error is not None:
        raise _tesseract_error
    return _tesseract_version

def extract_hints_from_image(image_bytes: bytes) -> dict:
    # Set default fallback return values
    fallback = {
        "width": 10,
        "height": 10,
        "rows": [[] for _ in range(10)],
        "cols": [[] for _ in range(10)],
        "error": "Failed to parse grid. Defaulted to empty 10x10 board."
    }
    
    try:
        # Check if tesseract binary is available
        try:
            _get_tesseract_version_cached()
        except Exception as e:
            fallback["error"] = f"Tesseract OCR is not installed or not in PATH: {str(e)}"
            return fallback

        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            fallback["error"] = "Failed to decode image bytes."
            return fallback
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                      cv2.THRESH_BINARY_INV, 11, 2)
        
        contours, hierarchy = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        
        # Find the largest rectangular grid contour
        grid_cnt = None
        grid_idx = -1
        max_area = 0
        for idx, cnt in enumerate(contours):
            x, y, w, h = cv2.boundingRect(cnt)
            aspect_ratio = float(w) / h
            area = cv2.contourArea(cnt)
            # picross grids are square-like, check aspect ratio bounds & size limits
            if 0.85 < aspect_ratio < 1.15 and area > 10000:
                if area > max_area:
                    max_area = area
                    grid_cnt = (x, y, w, h)
                    grid_idx = idx
                    
        if not grid_cnt:
            fallback["error"] = "Could not locate Picross grid contour in the image."
            return fallback
            
        gx, gy, gw, gh = grid_cnt
        
        # Predict grid division dynamically
        grid_size = 10  # default
        
        if grid_idx != -1:
            sub_contour_count = 0
            grid_area = gw * gh
            for idx, cnt in enumerate(contours):
                # Count nested contours inside the main bounding grid region
                if hierarchy is not None and hierarchy[0][idx][3] != -1:
                    cx, cy, cw, ch = cv2.boundingRect(cnt)
                    # Check if bounding box is strictly within the grid bounding box
                    if cx >= gx and cy >= gy and (cx + cw) <= (gx + gw) and (cy + ch) <= (gy + gh):
                        cnt_area = cv2.contourArea(cnt)
                        # Exclude the grid itself and tiny noise
                        if 10 < cnt_area < 0.9 * grid_area:
                            sub_contour_count += 1
            
            if sub_contour_count > 0:
                possible_sizes = [5, 10, 15, 20]
                square_sizes = [25, 100, 225, 400]
                closest_idx = np.argmin([abs(sub_contour_count - sq) for sq in square_sizes])
                grid_size = possible_sizes[closest_idx]
                
        cell_w = gw // grid_size
        cell_h = gh // grid_size
        
        parsed_rows = []
        parsed_cols = []
        
        # Custom wrapper to run Tesseract OCR
        def parse_numbers(crop_img):
            try:
                config = "--psm 6 -c tessedit_char_whitelist=0123456789"
                txt = pytesseract.image_to_string(crop_img, config=config)
                nums = [int(s) for s in txt.split() if s.isdigit()]
                return nums if nums else []
            except Exception as e:
                print(f"Error parsing cell crop with Tesseract: {str(e)}")
                return []

        # Crop Hint Areas
        for r in range(grid_size):
            # Slice hint area to the left of row 'r'
            ry = gy + r * cell_h
            row_hint_crop = gray[ry:ry + cell_h, max(0, gx - gw // 2):gx]
            parsed_rows.append(parse_numbers(row_hint_crop))
            
        for c in range(grid_size):
            # Slice hint area above column 'c'
            cx = gx + c * cell_w
            col_hint_crop = gray[max(0, gy - gh // 2):gy, cx:cx + cell_w]
            parsed_cols.append(parse_numbers(col_hint_crop))
            
        return {
            "width": grid_size,
            "height": grid_size,
            "rows": parsed_rows,
            "cols": parsed_cols
        }
        
    except Exception as e:
        fallback["error"] = f"Image processing encountered an error: {str(e)}"
        return fallback
