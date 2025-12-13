import numpy as np

def check_violation(bbox, sidewalk_mask, threshold=0.20):
    x1, y1, x2, y2 = map(int, bbox)
    h, w = sidewalk_mask.shape
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(w, x2), min(h, y2)

    car_region = sidewalk_mask[y1:y2, x1:x2]
    
    if car_region.size == 0:
        return False, 0.0

    sidewalk_pixels = np.sum(car_region == 1)
    total_pixels = car_region.size
    overlap_score = sidewalk_pixels / total_pixels

    is_violation = overlap_score > threshold
    return is_violation, overlap_score
