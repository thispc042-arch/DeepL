from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
import base64
from ultralytics import YOLO
import io
from PIL import Image

# Import your custom modules
import sys
import os

# Add the project root to sys.path to allow direct imports of modules in the root
# This assumes the uvicorn server is run from the project root directory
sys.path.append(os.getcwd())

from segment_footpath import SidewalkSegmenter
from data_validation import collision_check

app = FastAPI(title="SentinAI Backend")

# Allow React (localhost:3000) to talk to Python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For dev only. In prod, specify "http://localhost:3000"
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables to hold models
models = {}

@app.on_event("startup")
def load_models():
    print("⏳ Loading AI Models...")
    models["yolo"] = YOLO('yolov8n.pt')
    models["segmenter"] = SidewalkSegmenter()
    print("✅ Models Loaded & Ready!")

@app.post("/analyze")
async def analyze_image(file: UploadFile = File(...)):
    # 1. Read Image File
    contents = await file.read()
    
    # Convert bytes to PIL Image for segmentation and YOLO (as used in main_pipeline)
    img_pil = Image.open(io.BytesIO(contents)).convert("RGB")
    # Convert PIL Image to OpenCV format for drawing
    img_cv = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
    
    # 2. Run Vehicle Detection
    # Using img_pil for YOLO as in main_pipeline.py
    vehicle_results = models["yolo"](img_pil, verbose=False)[0]
    
    # Filter for 'car', 'bus', 'truck', 'motorcycle' (class IDs 2, 5, 7, 3 in COCO)
    vehicle_class_ids = [2, 3, 5, 7]
    vehicle_boxes = [
        box for box in vehicle_results.boxes
        if box.cls.item() in vehicle_class_ids
    ]
    
    violations = []
    
    # 3. Run Sidewalk Segmentation
    # SidewalkSegmenter.segment expects a PIL Image
    sidewalk_mask_tensor = models["segmenter"].segment(img_pil)
    sidewalk_mask_np = sidewalk_mask_tensor.numpy().astype(np.uint8) # Convert to numpy for collision check and overlay
    
    # Create a colored overlay for the sidewalk (Green tint)
    output_image = img_cv.copy()
    sidewalk_overlay = np.zeros_like(output_image, dtype=np.uint8)
    sidewalk_overlay[sidewalk_mask_np == 1] = (0, 255, 0)  # Green for sidewalk
    # Blend the overlay with the original image (using 0.4 alpha as in main_pipeline.py)
    output_image = cv2.addWeighted(output_image, 1.0, sidewalk_overlay, 0.4, 0)

    # 4. Process Detections and Check Collisions
    for box in vehicle_boxes:
        bbox_coords = box.xyxy[0].tolist()
        
        # Check Collision using the existing collision_check function
        is_violation, overlap_pixels = collision_check(bbox_coords, sidewalk_mask_np, return_overlap=True)
        
        x1, y1, x2, y2 = map(int, bbox_coords)
        vehicle_type = vehicle_results.names[int(box.cls.item())]
        
        if is_violation:
            violations.append({
                "type": vehicle_type,
                "confidence": round(box.conf.item(), 2),
                "bbox": [x1, y1, x2, y2], # Use int coordinates for bbox in report
                "overlap": int(overlap_pixels)
            })
            # Draw RED box for violation
            color = (0, 0, 255) # Red
            label = f"{vehicle_type} VIOLATION {box.conf.item():.2f}"
            cv2.rectangle(output_image, (x1, y1), (x2, y2), color, 3) # Thicker red box for violation
            cv2.putText(output_image, label, (x1, y1 - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        else:
            # Draw BLUE box for safe (consistent with main_pipeline.py)
            color = (255, 0, 0) # Blue
            label = f"{vehicle_type} {box.conf.item():.2f}"
            cv2.rectangle(output_image, (x1, y1), (x2, y2), color, 2)
            cv2.putText(output_image, label, (x1, y1 - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

    # 5. Encode Image to Base64 (for sending to React)
    _, buffer = cv2.imencode('.jpg', output_image)
    img_str = base64.b64encode(buffer).decode('utf-8')

    return {
        "status": "success",
        "violation_count": len(violations),
        "violations": violations,
        "image_base64": img_str
    }

@app.get("/")
def health_check():
    return {"status": "SentinAI System Online 🟢"}