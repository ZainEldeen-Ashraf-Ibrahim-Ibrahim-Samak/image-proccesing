"""Reading and writing image files.

cv2.imread / cv2.imwrite cannot handle non-ASCII paths on Windows, so the bytes
are moved with NumPy and only encoded or decoded by OpenCV.
"""
from pathlib import Path

import cv2
import numpy as np


def load_image(path):
    """Return an 8-bit grayscale or BGR image."""
    try:
        data = np.fromfile(path, dtype=np.uint8)
    except OSError:
        data = np.empty(0, dtype=np.uint8)
    image = cv2.imdecode(data, cv2.IMREAD_ANYCOLOR) if data.size else None
    if image is None:
        raise ValueError(f"cannot read an image from: {path}")
    return image


def save_image(path, image):
    try:
        ok, data = cv2.imencode(Path(path).suffix, image)
        if ok:
            data.tofile(path)
    except (cv2.error, OSError):
        ok = False
    if not ok:
        raise ValueError(f"cannot write the image to: {path}")
