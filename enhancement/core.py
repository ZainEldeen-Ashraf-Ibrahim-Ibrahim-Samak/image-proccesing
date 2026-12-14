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


def _tile_lut(tile, clip_limit):
    """Gray-level mapping of one tile, with optional histogram clipping."""
    hist = np.bincount(tile.ravel(), minlength=256)
    if clip_limit is not None:
        limit = max(1, int(clip_limit * tile.size / 256))
        excess = int(np.maximum(hist - limit, 0).sum())
        hist = np.minimum(hist, limit)
        hist += excess // 256  # give the clipped counts back to every bin
        rest = excess % 256
        if rest:
            hist[np.arange(0, 256, max(1, 256 // rest))[:rest]] += 1
    return np.clip(np.round(np.cumsum(hist) * 255.0 / tile.size), 0, 255)


def _neighbours(length, tile_length, count):
    """For every coordinate: the two nearest tile centres and the blend weight."""
    position = np.arange(length) / tile_length - 0.5
    first = np.floor(position).astype(int)
    weight = position - first
    return np.clip(first, 0, count - 1), np.clip(first + 1, 0, count - 1), weight


def clahe(image, clip_limit=2.0, tiles=(8, 8)):
    """Contrast Limited Adaptive Histogram Equalization.

    clip_limit is relative to a flat histogram; None disables clipping (plain AHE).
    tiles is (rows, columns).
    """
    validate_image(image)
    if clip_limit is not None and clip_limit <= 0:
        raise ValueError("clip_limit must be positive or None")
    rows, cols = tiles
    height, width = image.shape
    if not (1 <= rows <= height and 1 <= cols <= width):
        raise ValueError("tiles must be between 1 and the image size")

    padded = np.pad(image, ((0, -height % rows), (0, -width % cols)), mode="reflect")
    th, tw = padded.shape[0] // rows, padded.shape[1] // cols
    luts = np.array([[_tile_lut(padded[r * th:(r + 1) * th, c * tw:(c + 1) * tw], clip_limit)
                      for c in range(cols)] for r in range(rows)])

    y1, y2, wy = _neighbours(height, th, rows)
    x1, x2, wx = _neighbours(width, tw, cols)
    y1, y2, wy = y1[:, None], y2[:, None], wy[:, None]
    top = luts[y1, x1, image] * (1 - wx) + luts[y1, x2, image] * wx
    bottom = luts[y2, x1, image] * (1 - wx) + luts[y2, x2, image] * wx
    return np.round(top * (1 - wy) + bottom * wy).astype(np.uint8)
