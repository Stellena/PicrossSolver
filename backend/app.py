from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List
from solver import solve_picross
from image_processor import extract_hints_from_image

app = FastAPI(title="GemCross Backend API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SolveRequest(BaseModel):
    width: int = Field(..., ge=5, le=20)
    height: int = Field(..., ge=5, le=20)
    rows: List[List[int]]
    cols: List[List[int]]

@app.get("/api/ping")
def ping():
    return {"status": "ok"}

@app.post("/api/recognize")
async def recognize(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        result = extract_hints_from_image(contents)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image upload recognition failed: {str(e)}")

@app.post("/api/solve")
def solve(payload: SolveRequest):
    if len(payload.rows) != payload.height or len(payload.cols) != payload.width:
        raise HTTPException(status_code=400, detail="Row or Column count does not match puzzle dimensions.")
    
    result = solve_picross(payload.width, payload.height, payload.rows, payload.cols)
    if result["status"] == "unsolved":
        raise HTTPException(status_code=422, detail=result.get("error", "Puzzle could not be solved."))
    return result
