import numpy as np

def collision_check(vehicle_bbox, sidewalk_mask, overlap_threshold=50):
    """
    Checks for significant overlap between a vehicle's bounding box and a sidewalk mask.

    Args:
        vehicle_bbox (tuple): A tuple containing the bounding box coordinates (x1, y1, x2, y2).
        sidewalk_mask (np.ndarray): A 2D NumPy array representing the sidewalk mask,
                                    where sidewalk pixels are 1 and others are 0.
        overlap_threshold (int): The minimum number of overlapping pixels to flag a violation.

    Returns:
        bool: True if a violation is detected, False otherwise.
    """
    # Ensure bounding box coordinates are integers for slicing
    x1, y1, x2, y2 = map(int, vehicle_bbox)

    # Crop the sidewalk mask to the area of the vehicle's bounding box
    cropped_mask = sidewalk_mask[y1:y2, x1:x2]

    # Calculate the number of sidewalk pixels within the bounding box
    overlap_pixels = np.sum(cropped_mask)

    # If the number of overlapping pixels exceeds the threshold, it's a violation
    return overlap_pixels > overlap_threshold