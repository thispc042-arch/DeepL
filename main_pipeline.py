import cv2
import numpy as np
from PIL import Image
from ultralytics import YOLO
import io

from .segment_footpath import SidewalkSegmenter
from .data_validation import collision_check

def run_pipeline(image_path: str, output_path: str):
    """
    Runs the full vehicle-on-sidewalk detection pipeline.

    1. Loads an image.
    2. Detects vehicles using YOLOv8.
    3. Segments the sidewalk using SegFormer.
    4. Checks for collisions between vehicles and the sidewalk.
    5. Saves an annotated image with results.

    Args:
        image_path (str): Path to the input image.
        output_path (str): Path to save the annotated output image.
    """
    # --- 1. Initialization ---
    print("Initializing models...")
    vehicle_detector = YOLO('yolov8n.pt')
    sidewalk_segmenter = SidewalkSegmenter() # This will be moved to API startup

    # Load image with both OpenCV (for drawing) and PIL (for segmentation)
    img_cv = cv2.imread(image_path)
    if img_cv is None:
        print(f"Error: Could not load image from {image_path}")
        return

    img_pil = Image.open(image_path).convert("RGB")

    # --- 2. Vehicle Detection ---
    print("Detecting vehicles...")
    vehicle_results = vehicle_detector(img_pil)[0]
    
    # Filter for 'car', 'bus', 'truck', 'motorcycle' (class IDs 2, 5, 7, 3 in COCO)
    vehicle_class_ids = [2, 3, 5, 7]
    vehicle_boxes = [
        box for box in vehicle_results.boxes
        if box.cls.item() in vehicle_class_ids
    ]

    # --- 3. Sidewalk Segmentation ---
    print("Segmenting sidewalk...")
    sidewalk_mask_tensor = sidewalk_segmenter.segment(img_pil)
    sidewalk_mask_np = sidewalk_mask_tensor.numpy().astype(np.uint8)

    # --- 4. Collision Check and Visualization ---
    print("Checking for violations and creating visualization...")
    output_image = img_cv.copy()

    # Create a colored overlay for the sidewalk
    sidewalk_overlay = np.zeros_like(output_image, dtype=np.uint8)
    sidewalk_overlay[sidewalk_mask_np == 1] = (0, 255, 0)  # Green for sidewalk

    # Blend the overlay with the original image
    output_image = cv2.addWeighted(output_image, 1.0, sidewalk_overlay, 0.4, 0)

    violations = 0
    for box in vehicle_boxes:
        bbox_coords = box.xyxy[0].tolist()
        is_violating = collision_check(bbox_coords, sidewalk_mask_np)

        # Draw bounding box
        x1, y1, x2, y2 = map(int, bbox_coords)
        color = (0, 0, 255) if is_violating else (255, 0, 0) # Red for violation, Blue otherwise
        label = f"{vehicle_results.names[int(box.cls.item())]} {box.conf.item():.2f}"

        cv2.rectangle(output_image, (x1, y1), (x2, y2), color, 2)
        cv2.putText(output_image, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        if is_violating:
            violations += 1

    # --- 5. Save Output ---
    cv2.imwrite(output_path, output_image)
    print(f"Pipeline complete. Found {violations} violation(s).")
    print(f"Annotated image saved to '{output_path}'")


def process_frame_for_api(image_bytes: bytes, vehicle_detector: YOLO, sidewalk_segmenter: SidewalkSegmenter):
    """
    Processes a single image frame from bytes for API consumption.

    Args:
        image_bytes (bytes): The input image as bytes.
        vehicle_detector (YOLO): The pre-loaded YOLO model.
        sidewalk_segmenter (SidewalkSegmenter): The pre-loaded segmentation model.

    Returns:
        tuple: A tuple containing:
            - violation_reports (list): A list of dictionaries for each violation.
            - annotated_image_bytes (bytes): The annotated image as JPEG bytes.
    """
    # --- 1. Load Image ---
    img_pil = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img_cv = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)

    # --- 2. Vehicle Detection ---
    vehicle_results = vehicle_detector(img_pil, verbose=False)[0]
    vehicle_class_ids = [2, 3, 5, 7]  # car, motorcycle, bus, truck
    vehicle_boxes = [box for box in vehicle_results.boxes if box.cls.item() in vehicle_class_ids]

    # --- 3. Sidewalk Segmentation ---
    sidewalk_mask_tensor = sidewalk_segmenter.segment(img_pil)
    sidewalk_mask_np = sidewalk_mask_tensor.numpy().astype(np.uint8)

    # --- 4. Collision Check and Visualization ---
    output_image = img_cv.copy()
    sidewalk_overlay = np.zeros_like(output_image, dtype=np.uint8)
    sidewalk_overlay[sidewalk_mask_np == 1] = (0, 255, 0)  # Green
    output_image = cv2.addWeighted(output_image, 1.0, sidewalk_overlay, 0.4, 0)

    violation_reports = []
    for box in vehicle_boxes:
        bbox_coords = box.xyxy[0].tolist()
        is_violating, overlap_pixels = collision_check(bbox_coords, sidewalk_mask_np, return_overlap=True)

        x1, y1, x2, y2 = map(int, bbox_coords)
        color = (0, 0, 255) if is_violating else (255, 0, 0)  # Red for violation
        vehicle_type = vehicle_results.names[int(box.cls.item())]
        label = f"{vehicle_type} {box.conf.item():.2f}"

        cv2.rectangle(output_image, (x1, y1), (x2, y2), color, 2)
        cv2.putText(output_image, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        if is_violating:
            report = {
                "vehicle_type": vehicle_type,
                "confidence": round(box.conf.item(), 2),
                "overlap_pixels": int(overlap_pixels),
                "bounding_box": [x1, y1, x2, y2]
            }
            violation_reports.append(report)

    # --- 5. Encode output image to bytes ---
    _, annotated_image_bytes = cv2.imencode('.jpg', output_image)

    return violation_reports, annotated_image_bytes.tobytes()

def process_frame_for_api(image_bytes: bytes, vehicle_detector: YOLO, sidewalk_segmenter: SidewalkSegmenter):
    """
    Processes a single image frame from bytes for API consumption.

    Args:
        image_bytes (bytes): The input image as bytes.
        vehicle_detector (YOLO): The pre-loaded YOLO model.
        sidewalk_segmenter (SidewalkSegmenter): The pre-loaded segmentation model.

    Returns:
        tuple: A tuple containing:
            - violation_reports (list): A list of dictionaries for each violation.
            - annotated_image_bytes (bytes): The annotated image as JPEG bytes.
    """
    # --- 1. Load Image ---
    img_pil = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img_cv = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)

    # --- 2. Vehicle Detection ---
    vehicle_results = vehicle_detector(img_pil, verbose=False)[0]
    vehicle_class_ids = [2, 3, 5, 7]  # car, motorcycle, bus, truck
    vehicle_boxes = [box for box in vehicle_results.boxes if box.cls.item() in vehicle_class_ids]

    # --- 3. Sidewalk Segmentation ---
    sidewalk_mask_tensor = sidewalk_segmenter.segment(img_pil)
    sidewalk_mask_np = sidewalk_mask_tensor.numpy().astype(np.uint8)

    # --- 4. Collision Check and Visualization ---
    output_image = img_cv.copy()
    sidewalk_overlay = np.zeros_like(output_image, dtype=np.uint8)
    sidewalk_overlay[sidewalk_mask_np == 1] = (0, 255, 0)  # Green
    output_image = cv2.addWeighted(output_image, 1.0, sidewalk_overlay, 0.4, 0)

    violation_reports = []
    for box in vehicle_boxes:
        bbox_coords = box.xyxy[0].tolist()
        is_violating, overlap_pixels = collision_check(bbox_coords, sidewalk_mask_np, return_overlap=True)

        x1, y1, x2, y2 = map(int, bbox_coords)
        color = (0, 0, 255) if is_violating else (255, 0, 0)  # Red for violation
        vehicle_type = vehicle_results.names[int(box.cls.item())]
        label = f"{vehicle_type} {box.conf.item():.2f}"

        cv2.rectangle(output_image, (x1, y1), (x2, y2), color, 2)
        cv2.putText(output_image, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        if is_violating:
            report = {
                "vehicle_type": vehicle_type,
                "confidence": round(box.conf.item(), 2),
                "overlap_pixels": int(overlap_pixels),
                "bounding_box": [x1, y1, x2, y2]
            }
            violation_reports.append(report)

    # --- 5. Encode output image to bytes ---
    _, annotated_image_bytes = cv2.imencode('.jpg', output_image)

    return violation_reports, annotated_image_bytes.tobytes()

if __name__ == '__main__':
    INPUT_IMAGE = 'bus.jpg'
    OUTPUT_IMAGE = 'bus_violation_detected.jpg'
    run_pipeline(INPUT_IMAGE, OUTPUT_IMAGE)