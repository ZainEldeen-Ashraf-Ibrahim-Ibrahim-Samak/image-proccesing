"""Reading and writing image files."""
import cv2


def load_image(path):
    """Return an 8-bit grayscale or BGR image."""
    image = cv2.imread(str(path), cv2.IMREAD_ANYCOLOR)
    if image is None:
        raise ValueError(f"cannot read an image from: {path}")
    return image


def save_image(path, image):
    if not cv2.imwrite(str(path), image):
        raise ValueError(f"cannot write the image to: {path}")
