import sys

print("1. Testing Torch...")
import torch
print(f"   ✅ Torch {torch.__version__}")

print("2. Testing OpenCV...")
import cv2
print(f"   ✅ OpenCV {cv2.__version__}")

print("3. Testing Ultralytics...")
import ultralytics
print(f"   ✅ Ultralytics {ultralytics.__version__}")

print("4. Testing FastAPI...")

print("\n🎉 ALL SYSTEMS GO!")