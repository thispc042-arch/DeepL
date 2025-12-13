from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
import base64
from ultralytics import YOLO

# --- IMPORTS FROM YOUR SRC FOLDER ---
from src.segmentation.sidewalk_detector import SidewalkDetector
from src.utils.geometry import check_violation

app = FastAPI(title="SentinAI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
models = {}

@app.on_event("startup")
def load_models():
    print("⏳ Loading AI Models...")
    # Load YOLO (Vehicle Detection)
    models["yolo"] = YOLO('yolov8n.pt') 
    # Load SegFormer (Sidewalk Detection)
    models["segmenter"] = SidewalkDetector()
    print("✅ Models Loaded & Ready!")

@app.post("/analyze")
async def analyze_image(file: UploadFile = File(...)):
    # 1. Read Image
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    # 2. Get Sidewalk Mask
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    sidewalk_mask = models["segmenter"].detect_sidewalk(image_rgb)
    
    # 3. Get Vehicle Detections
    results = models["yolo"](image)
    detections = results[0].boxes.data.cpu().numpy()
    
    violations = []
    
    # 4. Check for Violations
    for det in detections:
        x1, y1, x2, y2, conf, cls_id = det
        bbox = [x1, y1, x2, y2]
        
        # Logic: Does car box overlap with sidewalk mask?
        is_violation, overlap = check_violation(bbox, sidewalk_mask)
        
        if is_violation:
            violations.append({
                "type": models["yolo"].names[int(cls_id)],
                "confidence": float(conf),
                "bbox": [float(x) for x in bbox],
                "overlap": float(overlap)
            })
            # Draw RED box
            cv2.rectangle(image, (int(x1), int(y1)), (int(x2), int(y2)), (0, 0, 255), 3)
        else:
            # Draw GREEN box
            cv2.rectangle(image, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)

    # 5. Add Visual Overlay
    green_overlay = np.zeros_like(image)
    green_overlay[sidewalk_mask == 1] = [0, 255, 0]
    final_image = cv2.addWeighted(image, 1.0, green_overlay, 0.3, 0)

    # 6. Return Result
    _, buffer = cv2.imencode('.jpg', final_image)
    img_str = base64.b64encode(buffer).decode('utf-8')

    return {
        "status": "success",
        "violation_count": len(violations),
        "violations": violations,
        "image_base64": img_str
    }

@app.get("/")
def health_check():
    return {"status": "Online"}
