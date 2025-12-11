from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any
import uvicorn
import io
import datetime

# Adjust imports to be relative to the project root if you run uvicorn from there
from main_pipeline import process_frame_for_api
from segment_footpath import SidewalkSegmenter
from ultralytics import YOLO

# --- Pydantic Schemas for structured response ---
class ViolationReport(BaseModel):
    vehicle_type: str
    confidence: float
    overlap_pixels: int
    bounding_box: List[int]

class DetectionResponse(BaseModel):
    violations_detected: int
    reports: List[ViolationReport]
    timestamp: str

# 1. Initialize the FastAPI App
app = FastAPI(
    title="Footpath Violation Detection API",
    description="This API uses YOLOv8 for vehicle detection and SegFormer for sidewalk segmentation to identify vehicles on footpaths.",
    version="1.0.0"
)

# 2. Global Initialization (Load heavy models only once at startup)
models = {}

@app.on_event("startup")
async def startup_event():
    """Load models on startup."""
    print("🚦 API starting up...")
    print("🧠 Loading models...")
    models["vehicle_detector"] = YOLO('yolov8n.pt')
    models["sidewalk_segmenter"] = SidewalkSegmenter()
    print("✅ Models loaded and API ready.")


# --- API ENDPOINT: Process Image and Get Full Report ---
@app.post("/detect_violations", response_model=DetectionResponse)
async def analyze_image_report(file: UploadFile = File(...)):
    """
    Accepts an image file, performs detection, and returns a structured JSON report
    of any violations found.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File provided is not an image.")

    image_bytes = await file.read()

    violation_reports, _ = process_frame_for_api(
        image_bytes,
        models["vehicle_detector"],
        models["sidewalk_segmenter"]
    )

    return DetectionResponse(
        violations_detected=len(violation_reports),
        reports=violation_reports,
        timestamp=datetime.datetime.utcnow().isoformat()
    )