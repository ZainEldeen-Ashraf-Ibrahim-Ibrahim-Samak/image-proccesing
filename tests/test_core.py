"""Tests for the enhancement algorithms (Arrange - Act - Assert)."""
import cv2
import numpy as np
import pytest

from enhancement import histogram_equalization, median_filter


@pytest.fixture
def low_contrast():
    """A fresh 64x64 image that only uses gray levels 100..139."""
    rng = np.random.default_rng(0)
    return rng.integers(100, 140, size=(64, 64)).astype(np.uint8)


# Requirement: equalization stretches the image to the full 0..255 range.
def test_he_uses_full_range(low_contrast):
    result = histogram_equalization(low_contrast)
    assert (result.min(), result.max()) == (0, 255)


# Requirement: our equalization agrees with the OpenCV reference.
def test_he_matches_opencv(low_contrast):
    difference = histogram_equalization(low_contrast).astype(int) - cv2.equalizeHist(low_contrast)
    assert np.abs(difference).max() <= 1


# Requirement: the median filter removes isolated salt noise.
def test_median_removes_single_bright_pixel():
    image = np.full((9, 9), 50, dtype=np.uint8)
    image[4, 4] = 255
    assert median_filter(image, 3)[4, 4] == 50


# Edge case: a constant image has no contrast to spread.
def test_he_constant_image_is_unchanged():
    image = np.full((8, 8), 77, dtype=np.uint8)
    assert np.array_equal(histogram_equalization(image), image)


# Edge case: a 1x1 image is still a valid image.
def test_he_single_pixel():
    image = np.array([[9]], dtype=np.uint8)
    assert histogram_equalization(image).shape == (1, 1)


# Exception: wrong data type.
def test_he_rejects_float_image():
    with pytest.raises(TypeError, match="uint8"):
        histogram_equalization(np.zeros((4, 4), dtype=float))


# Exception: invalid window sizes.
@pytest.mark.parametrize("size", [0, -3, 2, 4, 3.0])
def test_median_rejects_invalid_size(low_contrast, size):
    with pytest.raises(ValueError, match="odd"):
        median_filter(low_contrast, size)
