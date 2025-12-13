from transformers import SegformerFeatureExtractor, SegformerForSemanticSegmentation
from PIL import Image
import torch.nn as nn
import torch

class SidewalkSegmenter:
    """
    A class to handle sidewalk segmentation using a pre-trained SegFormer model.
    It loads the model once and can be used for inference on multiple images.
    """
    def __init__(self, model_name="nvidia/segformer-b5-finetuned-cityscapes-1024-1024"):
        """Initializes the feature extractor and the segmentation model."""
        self.extractor = SegformerFeatureExtractor.from_pretrained(model_name)
        self.model = SegformerForSemanticSegmentation.from_pretrained(model_name)
        # Cityscapes label ID for "sidewalk" is 1
        self.sidewalk_label_id = 1

    def segment(self, image: Image.Image) -> torch.Tensor:
        """
        Performs semantic segmentation on a PIL image to identify sidewalks.

        Args:
            image (PIL.Image.Image): The input image.

        Returns:
            torch.Tensor: A binary mask where sidewalk pixels are 1 and others are 0.
        """
        inputs = self.extractor(images=image, return_tensors="pt")

        outputs = self.model(**inputs)
        logits = outputs.logits  # shape (batch_size, num_labels, height, width)

        # Resize logits to match original image size
        upsampled_logits = nn.functional.interpolate(logits, size=image.size[::-1], mode='bilinear', align_corners=False)

        # Get the predicted class for each pixel
        pred_seg = upsampled_logits.argmax(dim=1)[0]

        # Create a binary mask for the sidewalk
        sidewalk_mask = (pred_seg == self.sidewalk_label_id).int()
        return sidewalk_mask