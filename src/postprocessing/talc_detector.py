import cv2
import numpy as np

def detect_talc_in_matrix(image, background_mask):
    matrix = image.copy()
    matrix[background_mask == 0] = 0
    lab = cv2.cvtColor(matrix, cv2.COLOR_RGB2LAB)
    L, A, B = cv2.split(lab)
    talc_mask = (L < 50) & (A > 120) & (B < 130)
    return talc_mask.astype(np.uint8)