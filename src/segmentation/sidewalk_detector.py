import torch
from transformers import SegformerImageProcessor, SegformerForSemanticSegmentation
from PIL import Image
import numpy as np

class SidewalkDetector:
    def __init__(self):
        print("⏳ Loading SegFormer Sidewalk Detector...")
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model_name = "nvidia/segformer-b0-finetuned-cityscapes-1024-1024"
        self.processor = SegformerImageProcessor.from_pretrained(self.model_name)
        self.model = SegformerForSemanticSegmentation.from_pretrained(self.model_name)
        self.model.to(self.device)
        print(f"✅ Sidewalk Detector loaded on {self.device.upper()}")

    def detect_sidewalk(self, image_path_or_array):
        # Handle Input
        if isinstance(image_path_or_array, str):
            image = Image.open(image_path_or_array).convert("RGB")
        elif isinstance(image_path_or_array, np.ndarray):
            image = Image.fromarray(image_path_or_array).convert("RGB")
        else:
            image = image_path_or_array

        # Run Inference
        inputs = self.processor(images=image, return_tensors="pt").to(self.device)
        with torch.no_grad():
            outputs = self.model(**inputs)
            
        # Post-process
        logits = outputs.logits
        upsampled_logits = torch.nn.functional.interpolate(
            logits,
            size=image.size[::-1], 
            mode="bilinear",
            align_corners=False,
        )

        pred_seg = upsampled_logits.argmax(dim=1)[0].cpu().numpy()
        # Class 1 is Sidewalk in Cityscapes
        sidewalk_mask = (pred_seg == 1).astype(np.uint8)

        return sidewalk_mask
