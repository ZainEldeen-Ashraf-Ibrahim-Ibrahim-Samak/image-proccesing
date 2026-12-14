"""Enhancement algorithms implemented with NumPy (8-bit grayscale)."""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def validate_image(image):
    """Reject anything that is not a non-empty 2-D uint8 array."""
    if not isinstance(image, np.ndarray):
        raise TypeError("image must be a NumPy array")
    if image.dtype != np.uint8:
        raise TypeError("image must have dtype uint8")
    if image.ndim != 2 or image.size == 0:
        raise ValueError("image must be a non-empty 2-D grayscale array")


def histogram_equalization(image):
    """Global histogram equalization."""
    validate_image(image)
    cdf = np.cumsum(np.bincount(image.ravel(), minlength=256))
    cdf_min = cdf[image.min()]
    if cdf_min == image.size:  # a single gray level: nothing to spread
        return image.copy()
    lut = np.round((cdf - cdf_min) * 255.0 / (image.size - cdf_min))
    return np.clip(lut, 0, 255).astype(np.uint8)[image]


def median_filter(image, size=3):
    """Median filter with a size x size window and replicated borders."""
    validate_image(image)
    if not isinstance(size, int) or size < 1 or size % 2 == 0:
        raise ValueError("size must be a positive odd integer")
    padded = np.pad(image, size // 2, mode="edge")
    windows = sliding_window_view(padded, (size, size))
    return np.median(windows, axis=(-2, -1)).astype(np.uint8)
