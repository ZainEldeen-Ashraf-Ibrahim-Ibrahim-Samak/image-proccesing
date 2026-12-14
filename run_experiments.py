"""Run every method on every test image and write tables and figures to results/."""
import csv
from pathlib import Path

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from enhancement.metrics import measure
from enhancement.pipeline import METHODS, enhance
from enhancement.samples import controlled_images, sample_images

RESULTS = Path(__file__).parent / "results"


def write_csv(path, rows):
    fields = []
    for row in rows:
        fields += [key for key in row if key not in fields]
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows({k: round(v, 3) if isinstance(v, float) else v for k, v in row.items()}
                         for row in rows)


def comparison_figure(name, outputs):
    """Images in the first row, their histograms in the second."""
    fig, axes = plt.subplots(2, len(outputs), figsize=(3.2 * len(outputs), 5.6))
    for column, (title, image) in enumerate(outputs.items()):
        axes[0, column].imshow(image, cmap="gray", vmin=0, vmax=255)
        axes[0, column].set_title(title, fontsize=10)
        axes[0, column].axis("off")
        axes[1, column].hist(image.ravel(), bins=256, range=(0, 256), color="#335c81")
        axes[1, column].set_yticks([])
    fig.tight_layout()
    fig.savefig(RESULTS / f"{name}_comparison.png", dpi=130)
    plt.close(fig)


def run_methods(name, original, ground_truth=None):
    outputs = {"Original": original}
    outputs.update({method: enhance(original, method) for method in METHODS})
    for method, image in outputs.items():
        slug = method.split(" (")[0].lower().replace(" + ", "_").replace(" ", "_")
        cv2.imwrite(str(RESULTS / "images" / f"{name}_{slug}.png"), image)
    comparison_figure(name, outputs)
    return [{"image": name, "method": method, **measure(image, original, ground_truth)}
            for method, image in outputs.items()]


def parameter_study():
    clean, noisy = controlled_images()["camera"]
    rows = []
    for clip in (1.0, 2.0, 3.0, 4.0, 8.0):
        result = enhance(noisy, "CLAHE", clip_limit=clip)
        rows.append({"parameter": "clip_limit", "value": clip, **measure(result, noisy, clean)})
    for grid in (2, 4, 8, 16):
        result = enhance(noisy, "CLAHE", tiles=(grid, grid))
        rows.append({"parameter": "tiles", "value": grid, **measure(result, noisy, clean)})
    for size in (1, 3, 5, 7):
        result = enhance(noisy, "Median + CLAHE", median_size=size)
        rows.append({"parameter": "median_size", "value": size, **measure(result, noisy, clean)})
    write_csv(RESULTS / "parameter_study.csv", rows)

    fig, axes = plt.subplots(2, 3, figsize=(11, 6))
    for column, parameter in enumerate(("clip_limit", "tiles", "median_size")):
        part = [r for r in rows if r["parameter"] == parameter]
        for row, key in enumerate(("local_contrast", "flat_noise")):
            axes[row, column].plot([r["value"] for r in part], [r[key] for r in part], "o-")
            axes[row, column].set(xlabel=parameter, ylabel=key)
    fig.tight_layout()
    fig.savefig(RESULTS / "parameter_study.png", dpi=130)
    plt.close(fig)


def main():
    (RESULTS / "images").mkdir(parents=True, exist_ok=True)
    rows = []
    for name, image in sample_images().items():
        rows += run_methods(name, image)
    for name, (clean, noisy) in controlled_images().items():
        rows += run_methods(f"controlled_{name}", noisy, clean)
    write_csv(RESULTS / "metrics.csv", rows)
    parameter_study()
    print(f"Wrote {len(rows)} metric rows to {RESULTS}")


if __name__ == "__main__":
    main()
