"""Test images shipped with scikit-image, so nothing has to be downloaded."""
import numpy as np
from skimage import data, img_as_ubyte


def degrade(clean, seed=0):
    """Make a low-contrast noisy version: compressed range, Gaussian and impulse noise."""
    rng = np.random.default_rng(seed)
    noisy = clean * 0.35 + 70 + rng.normal(0, 3, clean.shape)
    noisy = np.clip(np.round(noisy), 0, 255).astype(np.uint8)
    impulses = rng.random(clean.shape)
    noisy[impulses < 0.005] = 0
    noisy[impulses > 0.995] = 255
    return noisy


def sample_images():
    """Low-contrast and medical images used in the experiments."""
    return {
        "moon": data.moon(),
        "ct_phantom": img_as_ubyte(data.shepp_logan_phantom()),
        "cells": data.cell(),
        "retina_microaneurysms": data.microaneurysms(),
    }


def controlled_images():
    """(ground truth, degraded) pairs, which allow PSNR and SSIM."""
    return {name: (clean, degrade(clean))
            for name, clean in (("camera", data.camera()), ("coins", data.coins()))}
