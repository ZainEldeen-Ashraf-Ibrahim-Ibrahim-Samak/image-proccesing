"""Quality measures for enhanced 8-bit grayscale images."""
import cv2
import numpy as np
from skimage.metrics import peak_signal_noise_ratio, structural_similarity


def entropy(image):
    """Information content of the histogram in bits (0..8)."""
    p = np.bincount(image.ravel(), minlength=256) / image.size
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())


def _local_std(image, window):
    x = image.astype(np.float64)
    mean = cv2.blur(x, (window, window))
    return np.sqrt(np.maximum(cv2.blur(x * x, (window, window)) - mean * mean, 0))


def local_contrast(image, window=16):
    """Average standard deviation inside local windows."""
    return float(_local_std(image, window).mean())


def flat_region_noise(image, original, window=8):
    """Local standard deviation where the original image is flattest (lowest 10 %)."""
    reference = _local_std(original, window)
    mask = reference <= np.percentile(reference, 10)
    return float(_local_std(image, window)[mask].mean())


def measure(image, original, ground_truth=None):
    """All metrics of one result; PSNR/SSIM only when a ground truth exists."""
    row = {
        "entropy": entropy(image),
        "contrast": float(image.std()),
        "local_contrast": local_contrast(image),
        "flat_noise": flat_region_noise(image, original),
        "brightness_error": float(abs(image.mean() - original.mean())),
    }
    if ground_truth is not None:
        row["psnr"] = float(peak_signal_noise_ratio(ground_truth, image, data_range=255))
        row["ssim"] = float(structural_similarity(ground_truth, image, data_range=255))
    return row
