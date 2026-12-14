"""The compared methods, usable on grayscale and colour images."""
import cv2

from .core import clahe, histogram_equalization, median_filter

METHODS = ("Histogram Equalization", "AHE (no clipping)", "CLAHE", "Median + CLAHE")


MIN_TILE_SIDE = 32  # smaller tiles have too few pixels for a meaningful histogram


def fit_tiles(shape, tiles):
    """Reduce the tile grid so that every tile stays at least MIN_TILE_SIDE wide."""
    return tuple(max(1, min(count, side // MIN_TILE_SIDE)) for count, side in zip(tiles, shape))


def _apply(gray, method, clip_limit, tiles, median_size):
    tiles = fit_tiles(gray.shape, tiles)
    if method == "Histogram Equalization":
        return histogram_equalization(gray)
    if method == "AHE (no clipping)":
        return clahe(gray, None, tiles)
    if method == "CLAHE":
        return clahe(gray, clip_limit, tiles)
    if method == "Median + CLAHE":
        return clahe(median_filter(gray, median_size), clip_limit, tiles)
    raise ValueError(f"unknown method: {method}")


def enhance(image, method, clip_limit=2.0, tiles=(8, 8), median_size=3):
    """Enhance a grayscale or BGR image. Colour images are changed in lightness only."""
    if image.ndim == 3:
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        lab[:, :, 0] = _apply(lab[:, :, 0].copy(), method, clip_limit, tiles, median_size)
        return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    return _apply(image, method, clip_limit, tiles, median_size)
