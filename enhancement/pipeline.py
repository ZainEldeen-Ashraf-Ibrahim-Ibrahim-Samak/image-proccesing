"""The compared methods, usable on grayscale and colour images."""
import cv2

from .core import clahe, histogram_equalization, median_filter

MIN_TILE_SIDE = 32  # smaller tiles have too few pixels for a meaningful histogram
DEFAULT_CLIP_LIMIT = 4.0


def fit_tiles(shape, tiles):
    """Reduce the tile grid so that every tile stays at least MIN_TILE_SIDE wide."""
    return tuple(max(1, min(count, side // MIN_TILE_SIDE)) for count, side in zip(tiles, shape))


# One entry per method. Adding a method here also adds it to the GUI and the experiments.
_METHODS = {
    "Histogram Equalization": lambda gray, clip, tiles, size: histogram_equalization(gray),
    "AHE (no clipping)": lambda gray, clip, tiles, size: clahe(gray, None, tiles),
    "CLAHE": lambda gray, clip, tiles, size: clahe(gray, clip, tiles),
    "Median + CLAHE": lambda gray, clip, tiles, size: clahe(median_filter(gray, size), clip, tiles),
}
METHODS = tuple(_METHODS)


def _apply(gray, method, clip_limit, tiles, median_size):
    if method not in _METHODS:
        raise ValueError(f"unknown method: {method}")
    return _METHODS[method](gray, clip_limit, fit_tiles(gray.shape, tiles), median_size)


def enhance(image, method, clip_limit=DEFAULT_CLIP_LIMIT, tiles=(8, 8), median_size=3):
    """Enhance a grayscale or BGR image. Colour images are changed in lightness only."""
    if image.ndim == 3:
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        lab[:, :, 0] = _apply(lab[:, :, 0].copy(), method, clip_limit, tiles, median_size)
        return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    return _apply(image, method, clip_limit, tiles, median_size)
