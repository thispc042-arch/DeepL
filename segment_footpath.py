from transformers import SegformerFeatureExtractor, SegformerForSemanticSegmentation
from PIL import Image
import requests
import torch.nn as nn
import torch

def segment_sidewalk(image_path):
    """
    Performs semantic segmentation on an image to identify sidewalks.

    Args:
        image_path (str): The path to the input image.

    Returns:
        torch.Tensor: A binary mask where sidewalk pixels are 1 and others are 0.
    """
    # Load a SegFormer model fine-tuned on Cityscapes
    extractor = SegformerFeatureExtractor.from_pretrained("nvidia/segformer-b5-finetuned-cityscapes-1024-1024")
    model = SegformerForSemanticSegmentation.from_pretrained("nvidia/segformer-b5-finetuned-cityscapes-1024-1024")

    image = Image.open(image_path)
    inputs = extractor(images=image, return_tensors="pt")

    outputs = model(**inputs)
    logits = outputs.logits  # shape (batch_size, num_labels, height, width)

    # Resize logits to match original image size
    upsampled_logits = nn.functional.interpolate(logits, size=image.size[::-1], mode='bilinear', align_corners=False)

    # Get the predicted class for each pixel
    pred_seg = upsampled_logits.argmax(dim=1)[0]

    # Cityscapes label ID for "sidewalk" is 1
    sidewalk_mask = (pred_seg == 1).int()
    return sidewalk_mask