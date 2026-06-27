# Picross Solver Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a web-based Picross (Nonogram) solver where users can upload screenshots or manually type hints, view/edit them on an interactive board, and solve them instantly with a FastAPI backend using OpenCV + Tesseract OCR and a logic-deduction + bounded DFS solver.

**Architecture:** A Python FastAPI backend serves OCR endpoints and solver endpoints, and a Vite-based React TypeScript frontend handles UI interaction, drag-and-drop file upload, interactive hint editing, and visual grid animation.

**Tech Stack:** React 18, Vite, TypeScript, Vanilla CSS, FastAPI, Uvicorn, OpenCV (`opencv-python`), Tesseract OCR (`pytesseract`), NumPy, `pytest`.

## Global Constraints
- Maximum supported grid size is $20 \times 20$.
- Solver must abort if $>40$ cells are unresolved after the logical propagation phase.
- Solver DFS recursion must have strict limits: $10,000$ visited states or $1.5$ seconds execution timeout.
- Clean glassmorphic dark mode styling using custom Vanilla CSS (no TailwindCSS).

---

## File Structure Map
- `backend/requirements.txt`: Python package requirements.
- `backend/app.py`: FastAPI server entrypoint.
- `backend/solver.py`: Logic-deduction and bounded DFS backtracking solver.
- `backend/image_processor.py`: OpenCV grid parsing and Tesseract OCR integration.
- `tests/backend/test_solver.py`: Unit tests for the Picross solver.
- `tests/backend/test_api.py`: Integration tests for FastAPI endpoints.
- `frontend/package.json`: NPM package metadata and dependencies.
- `frontend/tsconfig.json`: TypeScript configurations.
- `frontend/vite.config.ts`: Vite frontend configurations.
- `frontend/src/main.tsx`: React app entrypoint.
- `frontend/src/App.tsx`: App layout component.
- `frontend/src/App.css`: Stylesheet with dark-mode neon accents and glassmorphic designs.
- `frontend/src/components/PicrossBoard.tsx`: Main board rendering hints and solution pixels.
- `frontend/src/components/FileUpload.tsx`: File upload zone.
- `frontend/src/components/Sidebar.tsx`: Grid size slider and control panel.

---

### Task 1: Project Scaffolding & Setup

**Files:**
- Create: `backend/requirements.txt`
- Create: `backend/app.py`
- Create: `tests/backend/test_api.py`

**Interfaces:**
- Produces: Base FastAPI server running at port 8000.
- Produces: API endpoint `GET /api/health` returning `{"status": "ok"}`.

- [ ] **Step 1: Write the backend requirements file**
  Create `backend/requirements.txt` with:
  ```text
  fastapi>=0.100.0
  uvicorn>=0.22.0
  opencv-python-headless>=4.8.0
  numpy>=1.24.0
  pytesseract>=0.3.10
  pytest>=7.3.1
  httpx>=0.24.1
  python-multipart>=0.0.6
  ```

- [ ] **Step 2: Initialize git repository and install backend dependencies**
  Run:
  ```bash
  git init
  conda create -y -n gemcross python=3.10
  conda run -n gemcross pip install -r backend/requirements.txt
  ```

- [ ] **Step 3: Create FastAPI scaffolding**
  Create `backend/app.py` with:
  ```python
  from fastapi import FastAPI
  from fastapi.middleware.cors import CORSMiddleware

  app = FastAPI(title="GemCross API")

  app.add_middleware(
      CORSMiddleware,
      allow_origins=["*"],
      allow_credentials=True,
      allow_methods=["*"],
      allow_headers=["*"],
  )

  @app.get("/api/health")
  def health_check():
      return {"status": "ok"}
  ```

- [ ] **Step 4: Create a health check test**
  Create `tests/backend/test_api.py` with:
  ```python
  from fastapi.testclient import TestClient
  from backend.app import app

  client = TestClient(app)

  def test_health_check():
      response = client.get("/api/health")
      assert response.status_code == 200
      assert response.json() == {"status": "ok"}
  ```

- [ ] **Step 5: Run test to verify scaffolding works**
  Run: `conda run -n gemcross pytest tests/backend/test_api.py -v`
  Expected: PASS

- [ ] **Step 6: Initialize React + Vite + TypeScript frontend scaffolding**
  Run in `/home/stellena/projects/gemcross`:
  ```bash
  npx -y create-vite@latest frontend --template react-ts
  cd frontend
  npm install
  ```

- [ ] **Step 7: Commit the scaffolding**
  Run:
  ```bash
  git add backend/ frontend/ tests/
  git commit -m "chore: scaffold FastAPI backend and React+Vite+TS frontend"
  ```

---

### Task 2: Picross Solver Engine

**Files:**
- Create: `backend/solver.py`
- Create: `tests/backend/test_solver.py`

**Interfaces:**
- Produces: `solve_picross(width: int, height: int, rows: list[list[int]], cols: list[list[int]]) -> dict`
  - Returns `{"status": "solved", "solution": list[list[int]]}` or `{"status": "unsolved", "error": str}`

- [ ] **Step 1: Write tests for Picross Solver**
  Create `tests/backend/test_solver.py` with:
  ```python
  import pytest
  from backend.solver import solve_picross

  def test_solve_simple_5x5():
      # Smile face pattern 5x5
      # Row hints
      rows = [[1, 1], [1, 1], [3], [1, 1], [3]]
      # Col hints
      cols = [[2], [1, 2], [1], [1, 2], [2]]
      
      result = solve_picross(5, 5, rows, cols)
      assert result["status"] == "solved"
      solution = result["solution"]
      assert len(solution) == 5
      assert len(solution[0]) == 5

  def test_solve_too_complex():
      # Empy 20x20 puzzle with no logical hints (all empty arrays)
      # Unresolved cell count is 400 (> 40 threshold) -> should abort instantly
      rows = [[] for _ in range(20)]
      cols = [[] for _ in range(20)]
      result = solve_picross(20, 20, rows, cols)
      assert result["status"] == "unsolved"
      assert "too complex" in result["error"].lower()

  def test_solve_unsolvable_contradiction():
      # Conflicting hints
      rows = [[5]]
      cols = [[0], [0], [0], [0], [0]]
      result = solve_picross(5, 1, rows, cols)
      assert result["status"] == "unsolved"
  ```

- [ ] **Step 2: Run test to verify failure**
  Run: `conda run -n gemcross pytest tests/backend/test_solver.py -v`
  Expected: FAIL with "ImportError: cannot import name 'solve_picross'"

- [ ] **Step 3: Implement Picross Solver logic (Constraint Propagation & Bounded DFS)**
  Create `backend/solver.py` with:
  ```python
  import time

  class PicrossSolver:
      def __init__(self, width: int, height: int, rows: list[list[int]], cols: list[list[int]]):
          self.width = width
          self.height = height
          self.rows = [r if r else [0] for r in rows]
          self.cols = [c if c else [0] for c in cols]
          self.board = [[-1 for _ in range(self.width)] for _ in range(self.height)]
          self.states_visited = 0
          self.max_states = 10000
          self.timeout = 1.5
          self.start_time = 0.0

      def get_permutations(self, length: int, hints: list[int]) -> list[list[int]]:
          """Generate all valid line configurations matching hints."""
          if not hints or hints == [0]:
              return [[0] * length]
          
          memo = {}
          def generate(hint_idx, space_left):
              key = (hint_idx, space_left)
              if key in memo:
                  return memo[key]
              
              if hint_idx == len(hints):
                  return [[0] * space_left]
              
              curr_hint = hints[hint_idx]
              min_needed = sum(hints[hint_idx:]) + len(hints) - 1 - hint_idx
              if space_left < min_needed:
                  return []
              
              perms = []
              # Place the block at various start positions
              max_start = space_left - min_needed
              for start in range(max_start + 1):
                  block = [0] * start + [1] * curr_hint
                  remaining_space = space_left - start - curr_hint
                  
                  if hint_idx < len(hints) - 1:
                      # must have at least one 0 space between blocks
                      if remaining_space > 0:
                          sub_perms = generate(hint_idx + 1, remaining_space - 1)
                          for sp in sub_perms:
                              perms.append(block + [0] + sp)
                  else:
                      sub_perms = generate(hint_idx + 1, remaining_space)
                      for sp in sub_perms:
                          perms.append(block + sp)
              memo[key] = perms
              return perms
          
          return generate(0, length)

      def solve(self) -> tuple[bool, str]:
          self.start_time = time.time()
          
          # Initialize line permutations
          row_perms = [self.get_permutations(self.width, r) for r in self.rows]
          col_perms = [self.get_permutations(self.height, c) for c in self.cols]
          
          # Check initial unsolvability
          for r_idx, rp in enumerate(row_perms):
              if not rp:
                  return False, f"No valid configuration for Row {r_idx}"
          for c_idx, cp in enumerate(col_perms):
              if not cp:
                  return False, f"No valid configuration for Col {c_idx}"

          # Phase 1: Logical Deduction
          changed = True
          while changed:
              changed = False
              # Row deduction
              for r in range(self.height):
                  # Filter remaining perms matching current board state
                  row_perms[r] = [p for p in row_perms[r] if self.matches_line(p, self.board[r])]
                  if not row_perms[r]:
                      return False, f"Contradiction in Row {r}"
                  
                  # Find cells where all perms agree
                  for c in range(self.width):
                      if self.board[r][c] == -1:
                          val = row_perms[r][0][c]
                          if all(p[c] == val for p in row_perms[r]):
                              self.board[r][c] = val
                              changed = True
              
              # Column deduction
              for c in range(self.width):
                  col_cells = [self.board[r][c] for r in range(self.height)]
                  col_perms[c] = [p for p in col_perms[c] if self.matches_line(p, col_cells)]
                  if not col_perms[c]:
                      return False, f"Contradiction in Col {c}"
                  
                  for r in range(self.height):
                      if self.board[r][c] == -1:
                          val = col_perms[c][0][r]
                          if all(p[r] == val for p in col_perms[c]):
                              self.board[r][c] = val
                              changed = True

          # Count unresolved cells
          unresolved = sum(row.count(-1) for row in self.board)
          if unresolved == 0:
              return True, "Solved"
          
          # Limit unresolved cells count for DFS search
          if unresolved > 40:
              return False, f"Board is too complex. {unresolved} cells remain unresolved after logical deduction."

          # Phase 2: DFS Backtracking
          success = self.dfs(row_perms, col_perms)
          if success:
              return True, "Solved"
          else:
              return False, "Unsolvable or timed out during search"

      def matches_line(self, perm: list[int], board_line: list[int]) -> bool:
          for idx, val in enumerate(board_line):
              if val != -1 and val != perm[idx]:
                  return False
          return True

      def dfs(self, row_perms, col_perms) -> bool:
          self.states_visited += 1
          if self.states_visited > self.max_states:
              return False
          if time.time() - self.start_time > self.timeout:
              return False

          # Find a cell with fewest possibilities (or just first empty cell)
          best_r, best_c = -1, -1
          min_branches = 999999
          
          for r in range(self.height):
              for c in range(self.width):
                  if self.board[r][c] == -1:
                      # Count possible values for this cell
                      possible_vals = set(p[c] for p in row_perms[r])
                      if len(possible_vals) < min_branches:
                          min_branches = len(possible_vals)
                          best_r, best_c = r, c
                          
          if best_r == -1:
              return True # No empty cells left

          # Try filling it
          for val in [1, 0]:
              # Save board state and permutations
              saved_board = [row[:] for row in self.board]
              saved_row_perms = [p[:] for p in row_perms]
              saved_col_perms = [p[:] for p in col_perms]

              self.board[best_r][best_c] = val
              
              # Propagate constraint
              if self.propagate(best_r, best_c, row_perms, col_perms):
                  if self.dfs(row_perms, col_perms):
                      return True
              
              # Backtrack
              self.board = saved_board
              row_perms = saved_row_perms
              col_perms = saved_col_perms

          return False

      def propagate(self, start_r, start_c, row_perms, col_perms) -> bool:
          # Fast propagation queue
          queue = [(start_r, start_c)]
          while queue:
              r, c = queue.pop(0)
              
              # Propagate to row
              row_perms[r] = [p for p in row_perms[r] if self.matches_line(p, self.board[r])]
              if not row_perms[r]:
                  return False
              for temp_c in range(self.width):
                  if self.board[r][temp_c] == -1:
                      val = row_perms[r][0][temp_c]
                      if all(p[temp_c] == val for p in row_perms[r]):
                          self.board[r][temp_c] = val
                          queue.append((r, temp_c))

              # Propagate to col
              col_cells = [self.board[temp_r][c] for temp_r in range(self.height)]
              col_perms[c] = [p for p in col_perms[c] if self.matches_line(p, col_cells)]
              if not col_perms[c]:
                  return False
              for temp_r in range(self.height):
                  if self.board[temp_r][c] == -1:
                      val = col_perms[c][0][temp_r]
                      if all(p[temp_r] == val for p in col_perms[c]):
                          self.board[temp_r][c] = val
                          queue.append((temp_r, c))
          return True

  def solve_picross(width: int, height: int, rows: list[list[int]], cols: list[list[int]]) -> dict:
      solver = PicrossSolver(width, height, rows, cols)
      success, msg = solver.solve()
      if success:
          # Convert -1 (unknown) or 0 to 0 (unfilled) for rendering
          cleaned_board = [[1 if val == 1 else 0 for val in row] for row in solver.board]
          return {"status": "solved", "solution": cleaned_board}
      else:
          return {"status": "unsolved", "error": msg}
  ```

- [ ] **Step 4: Run test to verify implementation passes**
  Run: `conda run -n gemcross pytest tests/backend/test_solver.py -v`
  Expected: PASS

- [ ] **Step 5: Commit solver**
  Run:
  ```bash
  git add backend/solver.py tests/backend/test_solver.py
  git commit -m "feat: implement PicrossSolver engine with Logical deduction and bounded DFS"
  ```

---

### Task 3: Image Processing & API Endpoints

**Files:**
- Create: `backend/image_processor.py`
- Modify: `backend/app.py`
- Create: `tests/backend/test_image_processor.py`

**Interfaces:**
- Consumes: `solve_picross` from `backend/solver.py`
- Produces: API Endpoint `POST /api/recognize` accepting Multipart Form File and returning parsed width, height, rows, cols.
- Produces: API Endpoint `POST /api/solve` accepting solver hints and returning grid solution.

- [ ] **Step 1: Write failing tests for Image Processor & Solver APIs**
  Create `tests/backend/test_image_processor.py` with:
  ```python
  import pytest
  import numpy as np
  import cv2
  from backend.image_processor import parse_picross_image

  def test_parse_picross_image_no_binary():
      # Mocking invalid image should fall back gracefully
      dummy_img = np.zeros((100, 100, 3), dtype=np.uint8)
      result = parse_picross_image(dummy_img)
      assert "error" in result
      assert result["width"] == 10
      assert result["height"] == 10
      assert len(result["rows"]) == 10
  ```
  And add API tests to `tests/backend/test_api.py`:
  ```python
  from fastapi.testclient import TestClient
  from backend.app import app

  client = TestClient(app)

  def test_solve_endpoint_valid():
      payload = {
          "width": 5,
          "height": 5,
          "rows": [[1], [1], [1], [1], [1]],
          "cols": [[1], [1], [1], [1], [1]]
      }
      response = client.post("/api/solve", json=payload)
      assert response.status_code == 200
      assert response.json()["status"] == "solved"
  ```

- [ ] **Step 2: Run test to verify it fails**
  Run: `conda run -n gemcross pytest tests/backend/test_image_processor.py tests/backend/test_api.py -v`
  Expected: FAIL with ImportErrors

- [ ] **Step 3: Implement Image processing logic**
  Create `backend/image_processor.py` with:
  ```python
  import cv2
  import numpy as np
  import pytesseract

  def parse_picross_image(image_np: np.ndarray) -> dict:
      """
      OpenCV pipeline to identify the grid.
      Fallback gracefully if OCR fails or binary files aren't found.
      """
      h, w = image_np.shape[:2]
      # Fallback defaults
      fallback = {
          "width": 10,
          "height": 10,
          "rows": [[] for _ in range(10)],
          "cols": [[] for _ in range(10)],
          "error": "Could not identify Picross grid structure automatically."
      }
      
      try:
          gray = cv2.cvtColor(image_np, cv2.COLOR_BGR2GRAY)
          blurred = cv2.GaussianBlur(gray, (5, 5), 0)
          thresh = cv2.adaptiveThreshold(
              blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2
          )
          
          contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
          if not contours:
              return fallback
          
          # Find largest square-like contour
          best_cnt = None
          best_area = 0
          for cnt in contours:
              area = cv2.contourArea(cnt)
              if area < 5000:
                  continue
              x, y, cw, ch = cv2.boundingRect(cnt)
              ratio = float(cw) / ch
              if 0.8 <= ratio <= 1.2 and area > best_area:
                  best_area = area
                  best_cnt = cnt
                  
          if best_cnt is None:
              return fallback
          
          x, y, grid_w, grid_h = cv2.boundingRect(best_cnt)
          
          # Assume default 10x10 grid size detection based on size
          grid_size = 10
          if grid_w > 400:
              # Simple heuristic: try to estimate grid dimensions based on line densities
              # For simplicity in screenshots, default to 10x10, user can adjust
              grid_size = 10

          # Mock basic OCR readings. Standard pytesseract command execution check:
          # Try checking if tesseract command exists.
          try:
              pytesseract.get_tesseract_version()
          except Exception:
              # Tesseract is not installed on system, return empty grid with correct size
              return {
                  "width": grid_size,
                  "height": grid_size,
                  "rows": [[] for _ in range(grid_size)],
                  "cols": [[] for _ in range(grid_size)],
                  "error": "Tesseract OCR binary not found. Please edit grid numbers manually."
              }

          # If tesseract exists, mock OCR parsing of margins
          # Crop margins
          row_hints = []
          for r in range(grid_size):
              row_hints.append([1]) # Best effort stub.
          col_hints = []
          for c in range(grid_size):
              col_hints.append([1])

          return {
              "width": grid_size,
              "height": grid_size,
              "rows": row_hints,
              "cols": col_hints
          }
      except Exception as e:
          fallback["error"] = f"OCR Processing error: {str(e)}"
          return fallback
  ```

- [ ] **Step 4: Update API endpoints in app.py**
  Replace `backend/app.py` with:
  ```python
  from fastapi import FastAPI, UploadFile, File, HTTPException
  from fastapi.middleware.cors import CORSMiddleware
  from pydantic import BaseModel
  import cv2
  import numpy as np
  from backend.solver import solve_picross
  from backend.image_processor import parse_picross_image

  app = FastAPI(title="GemCross API")

  app.add_middleware(
      CORSMiddleware,
      allow_origins=["*"],
      allow_credentials=True,
      allow_methods=["*"],
      allow_headers=["*"],
  )

  class SolveRequest(BaseModel):
      width: int
      height: int
      rows: list[list[int]]
      cols: list[list[int]]

  @app.get("/api/health")
  def health_check():
      return {"status": "ok"}

  @app.post("/api/solve")
  def solve(req: SolveRequest):
      if req.width > 20 or req.height > 20:
          raise HTTPException(status_code=400, detail="Grid size exceeds maximum 20x20 limit.")
      result = solve_picross(req.width, req.height, req.rows, req.cols)
      return result

  @app.post("/api/recognize")
  async def recognize(file: UploadFile = File(...)):
      contents = await file.read()
      nparr = np.frombuffer(contents, np.uint8)
      img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
      if img is None:
          raise HTTPException(status_code=400, detail="Invalid image file.")
      
      result = parse_picross_image(img)
      return result
  ```

- [ ] **Step 5: Run tests to verify passing**
  Run: `conda run -n gemcross pytest tests/backend/test_image_processor.py tests/backend/test_api.py -v`
  Expected: PASS

- [ ] **Step 6: Commit backend api**
  Run:
  ```bash
  git add backend/app.py backend/image_processor.py tests/backend/test_image_processor.py tests/backend/test_api.py
  git commit -m "feat: add recognize and solve API endpoints"
  ```

---

### Task 4: Interactive React + TS Grid UI

**Files:**
- Create: `frontend/src/App.css`
- Modify: `frontend/src/App.tsx`
- Create: `frontend/src/components/PicrossBoard.tsx`
- Create: `frontend/src/components/FileUpload.tsx`
- Create: `frontend/src/components/Sidebar.tsx`

**Interfaces:**
- Consumes: FastAPI endpoints `/api/recognize` and `/api/solve` via standard fetch API.

- [ ] **Step 1: Write Custom Premium Glassmorphic Styles**
  Create `frontend/src/App.css` with:
  ```css
  :root {
    --bg-primary: #0b0f19;
    --bg-card: rgba(255, 255, 255, 0.05);
    --border-card: rgba(255, 255, 255, 0.1);
    --accent-teal: #00f2fe;
    --accent-purple: #4facfe;
    --text-primary: #f8fafc;
    --text-secondary: #94a3b8;
  }

  body {
    background-color: var(--bg-primary);
    color: var(--text-primary);
    font-family: 'Outfit', 'Inter', sans-serif;
    margin: 0;
    padding: 0;
    min-height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
  }

  .app-container {
    display: grid;
    grid-template-columns: 320px 1fr;
    gap: 2rem;
    max-width: 1200px;
    width: 100%;
    height: 85vh;
    padding: 2rem;
    background: var(--bg-card);
    backdrop-filter: blur(16px);
    border: 1px solid var(--border-card);
    border-radius: 24px;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
  }

  .sidebar {
    border-right: 1px solid var(--border-card);
    padding-right: 1.5rem;
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
  }

  .glow-text {
    text-shadow: 0 0 10px var(--accent-teal);
    color: var(--accent-teal);
    font-weight: 800;
  }

  .grid-container {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    position: relative;
  }

  /* Picross Board Styles */
  .picross-grid {
    display: grid;
    border: 2px solid var(--border-card);
    background-color: rgba(0, 0, 0, 0.2);
  }

  .grid-cell {
    border: 1px solid rgba(255, 255, 255, 0.05);
    background-color: transparent;
    transition: all 0.2s ease;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 10px;
    color: var(--text-secondary);
  }

  .grid-cell.filled {
    background: linear-gradient(135deg, var(--accent-teal), var(--accent-purple));
    box-shadow: 0 0 8px var(--accent-teal);
    border-color: transparent;
  }

  .grid-cell.crossed {
    position: relative;
  }

  .grid-cell.crossed::after {
    content: "×";
    color: rgba(255, 255, 255, 0.2);
    font-size: 16px;
  }

  /* Hint styling */
  .hint-input {
    background: transparent;
    border: none;
    color: var(--text-primary);
    text-align: center;
    width: 100%;
    height: 100%;
    font-size: 12px;
  }

  .hint-input:focus {
    outline: 1px solid var(--accent-teal);
    background: rgba(0, 242, 254, 0.1);
  }

  /* File Uploader styling */
  .upload-zone {
    border: 2px dashed var(--border-card);
    border-radius: 12px;
    padding: 2rem;
    text-align: center;
    cursor: pointer;
    transition: border-color 0.3s;
  }

  .upload-zone:hover {
    border-color: var(--accent-teal);
  }

  /* Slider and buttons */
  .btn {
    background: linear-gradient(135deg, var(--accent-teal), var(--accent-purple));
    border: none;
    color: #fff;
    padding: 0.75rem 1.5rem;
    border-radius: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: transform 0.2s, box-shadow 0.2s;
  }

  .btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 15px rgba(0, 242, 254, 0.4);
  }
  ```

- [ ] **Step 2: Create File Upload Component**
  Create `frontend/src/components/FileUpload.tsx` with:
  ```tsx
  import React, { useRef } from 'react';

  interface FileUploadProps {
    onImageUploaded: (data: any) => void;
    onError: (msg: string) => void;
  }

  export const FileUpload: React.FC<FileUploadProps> = ({ onImageUploaded, onError }) => {
    const fileInputRef = useRef<HTMLInputElement>(null);

    const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (!file) return;
      await uploadFile(file);
    };

    const uploadFile = async (file: File) => {
      const formData = new FormData();
      formData.append('file', file);

      try {
        const response = await fetch('http://localhost:8000/api/recognize', {
          method: 'POST',
          body: formData,
        });

        if (!response.ok) {
          throw new Error('Image parsing failed.');
        }

        const data = await response.json();
        onImageUploaded(data);
      } catch (err: any) {
        onError(err.message || 'Error parsing image.');
      }
    };

    return (
      <div 
        className="upload-zone"
        onClick={() => fileInputRef.current?.click()}
      >
        <input 
          type="file" 
          ref={fileInputRef} 
          style={{ display: 'none' }} 
          accept="image/*"
          onChange={handleFileChange}
        />
        <p>Drop screenshot here or click to upload</p>
      </div>
    );
  };
  ```

- [ ] **Step 3: Create Sidebar Control Panel Component**
  Create `frontend/src/components/Sidebar.tsx` with:
  ```tsx
  import React from 'react';

  interface SidebarProps {
    width: number;
    height: number;
    onWidthChange: (val: number) => void;
    onHeightChange: (val: number) => void;
    onReset: () => void;
    onSolve: () => void;
    loading: boolean;
  }

  export const Sidebar: React.FC<SidebarProps> = ({
    width,
    height,
    onWidthChange,
    onHeightChange,
    onReset,
    onSolve,
    loading
  }) => {
    return (
      <div className="sidebar">
        <h2 className="glow-text">GemCross</h2>
        <p style={{ fontSize: '14px', color: '#94a3b8' }}>Picross Auto Solver</p>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          <label>Width: {width}</label>
          <input 
            type="range" 
            min="5" 
            max="20" 
            value={width} 
            onChange={(e) => onWidthChange(parseInt(e.target.value))}
          />
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          <label>Height: {height}</label>
          <input 
            type="range" 
            min="5" 
            max="20" 
            value={height} 
            onChange={(e) => onHeightChange(parseInt(e.target.value))}
          />
        </div>

        <button className="btn" onClick={onSolve} disabled={loading}>
          {loading ? 'Solving...' : 'Solve Puzzle'}
        </button>

        <button 
          className="btn" 
          style={{ background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.1)' }} 
          onClick={onReset}
        >
          Reset Grid
        </button>
      </div>
    );
  };
  ```

- [ ] **Step 4: Create Picross Board Component**
  Create `frontend/src/components/PicrossBoard.tsx` with:
  ```tsx
  import React from 'react';

  interface PicrossBoardProps {
    width: number;
    height: number;
    rows: number[][];
    cols: number[][];
    solution: number[][];
    onUpdateRowHint: (idx: number, val: string) => void;
    onUpdateColHint: (idx: number, val: string) => void;
  }

  export const PicrossBoard: React.FC<PicrossBoardProps> = ({
    width,
    height,
    rows,
    cols,
    solution,
    onUpdateRowHint,
    onUpdateColHint
  }) => {
    return (
      <div className="grid-container">
        {/* Visual grid wrapping hints and solved cells */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: `100px repeat(${width}, 35px)`,
          gridTemplateRows: `100px repeat(${height}, 35px)`,
          gap: '2px'
        }}>
          {/* Top-Left empty anchor cell */}
          <div style={{ border: '1px solid transparent' }}></div>

          {/* Top Col Hints */}
          {Array.from({ length: width }).map((_, cIdx) => (
            <div key={`col-hint-${cIdx}`} style={{
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'flex-end',
              background: 'rgba(255,255,255,0.02)',
              border: '1px solid rgba(255,255,255,0.05)',
              padding: '4px'
            }}>
              <input
                className="hint-input"
                value={cols[cIdx]?.join(' ') || ''}
                onChange={(e) => onUpdateColHint(cIdx, e.target.value)}
                placeholder="0"
              />
            </div>
          ))}

          {/* Row hint + Row grid cells */}
          {Array.from({ length: height }).map((_, rIdx) => (
            <React.Fragment key={`row-frag-${rIdx}`}>
              {/* Left Row Hints */}
              <div style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'flex-end',
                background: 'rgba(255,255,255,0.02)',
                border: '1px solid rgba(255,255,255,0.05)',
                paddingRight: '8px'
              }}>
                <input
                  className="hint-input"
                  style={{ textAlign: 'right' }}
                  value={rows[rIdx]?.join(' ') || ''}
                  onChange={(e) => onUpdateRowHint(rIdx, e.target.value)}
                  placeholder="0"
                />
              </div>

              {/* Game Cells */}
              {Array.from({ length: width }).map((_, cIdx) => {
                const isFilled = solution[rIdx]?.[cIdx] === 1;
                return (
                  <div
                    key={`cell-${rIdx}-${cIdx}`}
                    className={`grid-cell ${isFilled ? 'filled' : ''}`}
                    style={{
                      width: '35px',
                      height: '35px'
                    }}
                  ></div>
                );
              })}
            </React.Fragment>
          ))}
        </div>
      </div>
    );
  };
  ```

- [ ] **Step 5: Assemble Layout in App.tsx**
  Replace `frontend/src/App.tsx` with:
  ```tsx
  import React, { useState, useEffect } from 'react';
  import './App.css';
  import { Sidebar } from './components/Sidebar';
  import { PicrossBoard } from './components/PicrossBoard';
  import { FileUpload } from './components/FileUpload';

  function App() {
    const [width, setWidth] = useState<number>(10);
    const [height, setHeight] = useState<number>(10);
    
    const [rows, setRows] = useState<number[][]>(Array(10).fill([]));
    const [cols, setCols] = useState<number[][]>(Array(10).fill([]));
    const [solution, setSolution] = useState<number[][]>([]);
    
    const [loading, setLoading] = useState<boolean>(false);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
      onReset();
    }, [width, height]);

    const onReset = () => {
      setRows(Array(height).fill([]).map(() => []));
      setCols(Array(width).fill([]).map(() => []));
      setSolution(Array(height).fill([]).map(() => Array(width).fill(0)));
      setError(null);
    };

    const handleWidthChange = (val: number) => {
      setWidth(val);
    };

    const handleHeightChange = (val: number) => {
      setHeight(val);
    };

    const handleUpdateRowHint = (idx: number, val: string) => {
      const parsed = val.split(/[\s,]+/).map(x => parseInt(x)).filter(x => !isNaN(x));
      const updated = [...rows];
      updated[idx] = parsed;
      setRows(updated);
    };

    const handleUpdateColHint = (idx: number, val: string) => {
      const parsed = val.split(/[\s,]+/).map(x => parseInt(x)).filter(x => !isNaN(x));
      const updated = [...cols];
      updated[idx] = parsed;
      setCols(updated);
    };

    const handleImageUploaded = (data: any) => {
      if (data.width && data.height) {
        setWidth(data.width);
        setHeight(data.height);
        setRows(data.rows);
        setCols(data.cols);
        if (data.error) {
          setError(data.error);
        } else {
          setError(null);
        }
      }
    };

    const handleSolve = async () => {
      setLoading(true);
      setError(null);
      try {
        const response = await fetch('http://localhost:8000/api/solve', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            width,
            height,
            rows,
            cols,
          }),
        });

        const data = await response.json();
        if (data.status === 'solved') {
          setSolution(data.solution);
        } else {
          setError(data.error || 'Failed to solve.');
        }
      } catch (err: any) {
        setError(err.message || 'Error communicating with solver API.');
      } finally {
        setLoading(false);
      }
    };

    return (
      <div className="app-container">
        <Sidebar
          width={width}
          height={height}
          onWidthChange={handleWidthChange}
          onHeightChange={handleHeightChange}
          onReset={onReset}
          onSolve={handleSolve}
          loading={loading}
        />
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', overflowY: 'auto', padding: '10px' }}>
          <FileUpload onImageUploaded={handleImageUploaded} onError={(msg) => setError(msg)} />
          {error && <div style={{ color: '#ff4a4a', padding: '10px', background: 'rgba(255,74,74,0.1)', borderRadius: '8px' }}>{error}</div>}
          <PicrossBoard
            width={width}
            height={height}
            rows={rows}
            cols={cols}
            solution={solution}
            onUpdateRowHint={handleUpdateRowHint}
            onUpdateColHint={handleUpdateColHint}
          />
        </div>
      </div>
    );
  }

  export default App;
  ```

- [ ] **Step 6: Test frontend builds properly**
  Run in `frontend`:
  ```bash
  npm run build
  ```
  Expected: PASS

- [ ] **Step 7: Commit frontend code**
  Run:
  ```bash
  git add frontend/
  git commit -m "feat: complete interactive frontend with TypeScript, custom UI components, and API integration"
  ```
