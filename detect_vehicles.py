from ultralytics import YOLO
import cv2

# Load a pre-trained YOLOv8 model (yolov8n.pt is a small, fast model)
model = YOLO('yolov8n.pt')

# Define the path to the input image
source_image_path = '../../data/raw/bus.jpg'

# Load the image using OpenCV
img = cv2.imread(source_image_path)

# Run the YOLOv8 model on the image
# The model returns a list of Results objects
results = model(img)

# The plot() method draws the bounding boxes and labels on the image
# results[0].plot() returns a NumPy array in BGR format
annotated_frame = results[0].plot()

# Define the path for the output image
output_image_path = '../../data/processed/bus_detected.jpg'

# Save the image with the detections
cv2.imwrite(output_image_path, annotated_frame)

print(f"Vehicle detection complete. Annotated image saved to '{output_image_path}'")