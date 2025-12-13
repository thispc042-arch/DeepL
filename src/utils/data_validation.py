import numpy as np

def collision_check(vehicle_bbox, sidewalk_mask, overlap_threshold=50, return_overlap=False):
    """
    Checks for significant overlap between a vehicle's bounding box and a sidewalk mask.

    Args:
        vehicle_bbox (tuple): A tuple containing the bounding box coordinates (x1, y1, x2, y2).
        sidewalk_mask (np.ndarray): A 2D NumPy array representing the sidewalk mask,
                                    where sidewalk pixels are 1 and others are 0.
        overlap_threshold (int): The minimum number of overlapping pixels to flag a violation.
        return_overlap (bool): If True, returns the overlap pixel count along with the boolean.

    Returns:
        bool or tuple: If return_overlap is False, returns a boolean.
                       If True, returns (bool, int) for violation status and overlap pixels.
    """
    # Ensure bounding box coordinates are integers for slicing
    x1, y1, x2, y2 = map(int, vehicle_bbox)

    # Crop the sidewalk mask to the area of the vehicle's bounding box
    cropped_mask = sidewalk_mask[y1:y2, x1:x2]

    # Calculate the number of sidewalk pixels within the bounding box
    overlap_pixels = np.sum(cropped_mask)

    is_violation = overlap_pixels > overlap_threshold

    # If the number of overlapping pixels exceeds the threshold, it's a violation
    if return_overlap:
        return is_violation, overlap_pixels
    return is_violation