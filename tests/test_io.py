import numpy as np
import pytest

from enhancement.io_utils import load_image, save_image


# Environment: Windows users often have Arabic folder or file names.
@pytest.mark.parametrize("name", ["plain.png", "صورة أشعة.png"])
def test_save_and_load_round_trip(tmp_path, name):
    image = np.arange(64, dtype=np.uint8).reshape(8, 8)
    save_image(tmp_path / name, image)
    assert (tmp_path / name).exists()
    assert np.array_equal(load_image(tmp_path / name), image)


@pytest.mark.parametrize("content", [b"", b"this is not an image"])
def test_load_rejects_non_images(tmp_path, content):
    path = tmp_path / "bad.png"
    path.write_bytes(content)
    with pytest.raises(ValueError, match="cannot read"):
        load_image(path)


def test_load_rejects_missing_file(tmp_path):
    with pytest.raises(ValueError, match="cannot read"):
        load_image(tmp_path / "missing.png")


def test_save_rejects_unknown_extension(tmp_path):
    with pytest.raises(ValueError, match="cannot write"):
        save_image(tmp_path / "image.xyz", np.zeros((4, 4), dtype=np.uint8))
