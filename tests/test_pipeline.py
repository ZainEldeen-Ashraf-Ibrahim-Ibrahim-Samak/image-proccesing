import numpy as np
import pytest

from enhancement.metrics import entropy, measure
from enhancement.pipeline import METHODS, enhance


@pytest.fixture
def gray():
    rng = np.random.default_rng(3)
    return rng.integers(90, 150, size=(64, 80)).astype(np.uint8)


# Requirement: every method returns an 8-bit image of the same shape.
@pytest.mark.parametrize("method", METHODS)
def test_methods_keep_shape_and_type(gray, method):
    result = enhance(gray, method)
    assert result.shape == gray.shape and result.dtype == np.uint8


# Requirement: colour images are supported.
@pytest.mark.parametrize("method", METHODS)
def test_methods_accept_colour(gray, method):
    colour = np.dstack([gray, gray, gray])
    assert enhance(colour, method).shape == colour.shape


# Requirement: the input image is never modified.
@pytest.mark.parametrize("method", METHODS)
def test_input_is_not_modified(gray, method):
    before = gray.copy()
    enhance(gray, method)
    assert np.array_equal(gray, before)


# Exception: unknown method name.
def test_unknown_method_is_rejected(gray):
    with pytest.raises(ValueError, match="unknown method"):
        enhance(gray, "Magic")


# Boundary values of entropy: one gray level and all 256 levels.
@pytest.mark.parametrize("image, expected", [
    (np.zeros((16, 16), dtype=np.uint8), 0.0),
    (np.arange(256, dtype=np.uint8).reshape(16, 16), 8.0),
])
def test_entropy_limits(image, expected):
    assert entropy(image) == pytest.approx(expected)


def test_psnr_only_with_ground_truth(gray):
    assert "psnr" not in measure(gray, gray)
    assert "psnr" in measure(enhance(gray, "CLAHE"), gray, gray)


# Regression: CLAHE with 8x8 tiles darkened small images (tiles of only 13x13 pixels).
def test_small_image_keeps_its_brightness():
    rng = np.random.default_rng(4)
    small = np.clip(rng.normal(150, 8, size=(102, 102)), 0, 255).astype(np.uint8)
    result = enhance(small, "CLAHE")
    assert abs(float(result.mean()) - float(small.mean())) < 30
