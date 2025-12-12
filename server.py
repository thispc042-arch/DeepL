from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import uvicorn
import io
import datetime as dt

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
    timestamp_utc: str

# 1. Initialize the FastAPI App
app = FastAPI(
    title="Footpath Violation Detection API",
    description="This API uses YOLOv8 for vehicle detection and SegFormer for sidewalk segmentation to identify vehicles on footpaths.",
    version="1.0.0"
)

# Add CORS middleware to allow your React app to communicate with this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this to your frontend's domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
        timestamp_utc=dt.datetime.utcnow().isoformat()
    )

# --- API ENDPOINT: Process Image and Get Annotated Visual ---
@app.post("/detect_violations/visual")
async def analyze_image_visual(file: UploadFile = File(...)):
    """
    Accepts an image file, performs detection, and returns the annotated
    image as a JPEG stream. This is useful for displaying the result directly.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File provided is not an image.")

    image_bytes = await file.read()

    _, annotated_image_bytes = process_frame_for_api(
        image_bytes,
        models["vehicle_detector"],
        models["sidewalk_segmenter"]
    )

    return StreamingResponse(io.BytesIO(annotated_image_bytes), media_type="image/jpeg")

# --- API ENDPOINT: Health Check ---
@app.get("/", include_in_schema=False)
def health_check():
    """A simple health check endpoint."""
    return {"status": "SentinAI System Online 🟢"}