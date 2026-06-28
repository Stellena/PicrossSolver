# GemCross - Picross (Nonogram) Solver

GemCross is a modern, responsive web application designed to solve Picross (Nonogram) puzzles up to $20 \times 20$ grid sizes. It supports uploading screenshots of Picross games for automated grid and hint extraction using OpenCV and Tesseract OCR, as well as manual grid creation.

---

## Technical Stack
- **Frontend**: React 18, Vite, TypeScript, Custom Neon Dark Glassmorphism CSS
- **Backend**: FastAPI, Python 3.10, OpenCV, Tesseract OCR, NumPy

---

## Installation & Setup

To run this application, you need to set up the **Tesseract OCR engine** on your system and install the Python dependencies.

### 1. Install Tesseract OCR (System Dependency)
Tesseract is a system-level binary engine that cannot be installed via `pip`. Install it based on your operating system:

- **macOS**:
  ```bash
  brew install tesseract
  ```
- **Ubuntu/Debian (Linux)**:
  ```bash
  sudo apt-get update
  sudo apt-get install tesseract-ocr
  ```
- **Windows**:
  - Download and run the installer from the [official Tesseract documentation](https://github.com/UB-Mannheim/tesseract/wiki).
  - Alternatively, use Chocolatey:
    ```bash
    choco install tesseract
    ```
  - *Note:* Make sure to add the Tesseract installation folder (typically `C:\Program Files\Tesseract-OCR`) to your system's `PATH` environment variable.

---

### 2. Backend Setup & Run
Create your preferred virtual environment (such as Python `venv` or `conda`), activate it, and install Python dependencies:

```bash
# Install Python packages
pip install -r backend/requirements.txt

# Run the FastAPI backend server
cd backend
uvicorn app:app --port 8000 --reload
```

---

### 3. Frontend Setup & Run
Open a new terminal, install frontend packages, and start the development server:

```bash
cd frontend
npm install
npm run dev -- --port 3000
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## How it Works

1. **Screenshot Parsing**:
   - OpenCV localizes the bounding box of the puzzle grid based on square aspect ratios and nested sub-contours.
   - The top and left margin segments are cropped.
   - Tesseract OCR parses digit hints within each cell.
   - *Fallback:* If Tesseract OCR is not installed or has transient issues, the pipeline returns a default empty board for manual clue input and editing, preventing application crashes.
2. **Picross Solving Algorithm**:
   - **Constraint Propagation (Logical Deduction)**: Checks overlapping lines recursively to fill/empty spaces logically.
   - **Bounded DFS**: If unresolved spaces remain (up to 40 cells), DFS backtracking guesses placements with fail-fast heuristics.
   - **Guardrails**: DFS is strictly limited to 10,000 visited states or 1.5 seconds runtime, returning unsolvable/timeout states cleanly.
