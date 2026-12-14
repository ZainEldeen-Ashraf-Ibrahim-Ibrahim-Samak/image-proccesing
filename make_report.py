"""Build report/Final_Report.docx from the files in results/ and docs/."""
import csv
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

ROOT = Path(__file__).parent
RESULTS = ROOT / "results"

doc = Document()
doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(11)


def heading(text, level=1):
    doc.add_heading(text, level)


def text(*paragraphs):
    for paragraph in paragraphs:
        doc.add_paragraph(paragraph)


def bullets(*items, style="List Bullet"):
    for item in items:
        doc.add_paragraph(item, style=style)


def table(rows):
    grid = doc.add_table(rows=len(rows), cols=len(rows[0]), style="Light Grid Accent 1")
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = grid.cell(r, c)
            cell.text = str(value)
            cell.paragraphs[0].runs[0].font.size = Pt(9)
    doc.add_paragraph()


def figure(name, caption, width=6.3):
    doc.add_picture(str(RESULTS / name), width=Inches(width))
    doc.add_paragraph(caption, style="Caption")


def metrics(image, columns):
    with open(RESULTS / "metrics.csv", encoding="utf-8") as handle:
        rows = [r for r in csv.DictReader(handle) if r["image"] == image]
    header = ["Method"] + [c.replace("_", " ") for c in columns]
    return [header] + [[r["method"]] + [r[c] for c in columns] for r in rows]


for line, size in (("Image Enhancement Using Adaptive Histogram Equalization", 22),
                   ("Final Report", 16),
                   ("Software Maintenance and Evolution", 13),
                   ("Prepared by: ZainEldeen Ashraf Ibrahim Ibrahim Samak", 12),
                   ("Teaching Assistant: Amr Medhat", 12)):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run(line).font.size = Pt(size)

heading("1. Objective")
text("Improve local contrast in low-contrast and medical images, and show more local detail "
     "without amplifying noise. Techniques: Histogram Equalization (HE), Contrast Limited "
     "Adaptive Histogram Equalization (CLAHE) and Median Filtering.")

heading("2. Methods")
heading("2.1 Histogram Equalization", 2)
text("Every gray level r is mapped with the cumulative histogram of the whole image: "
     "s = round((cdf(r) - cdf_min) / (N - cdf_min) * 255). It is simple and fast, but one "
     "global mapping can over-enhance bright or dark areas and change the mean brightness.")
heading("2.2 Adaptive Histogram Equalization and CLAHE", 2)
text("The image is divided into tiles (8 x 8 by default) and every tile gets its own mapping. "
     "Without a limit (AHE), flat tiles have a tall narrow histogram, so their noise is stretched "
     "over the whole range. CLAHE clips each histogram at clip_limit x (pixels / 256) and "
     "spreads the excess over all bins, which limits the slope of the mapping. Each pixel is "
     "bilinearly interpolated between the four nearest tile mappings to hide tile borders.")
heading("2.3 Median Filtering", 2)
text("Each pixel is replaced by the median of its 3 x 3 neighbourhood. It removes impulse "
     "noise while keeping edges better than averaging. It is applied before CLAHE so that the "
     "noise is removed before it can be amplified.")

heading("3. Implementation")
text("Language: Python 3. Libraries: NumPy (algorithms), OpenCV (file codecs and reference "
     "implementation), scikit-image (test images, PSNR, SSIM), Matplotlib (figures), Tkinter "
     "and Pillow (GUI), PyTest (tests). HE, CLAHE and the median filter are written from scratch; "
     "the tests show that HE and CLAHE differ from OpenCV by at most one gray level.")
table([["File", "Responsibility"],
       ["enhancement/core.py", "HE, CLAHE, median filter, input validation"],
       ["enhancement/pipeline.py", "table of compared methods, colour handling, tile limit"],
       ["enhancement/metrics.py", "quality measures"],
       ["enhancement/io_utils.py", "image reading and writing"],
       ["app.py", "graphical user interface"],
       ["run_experiments.py", "tables and figures"]])
text("Colour images are converted to LAB and only the lightness channel is enhanced. For small "
     "images the number of tiles is reduced so that each tile is at least 32 pixels wide.")

heading("4. Graphical User Interface")
text("The GUI opens an image or a built-in sample, selects the method, changes the clip limit, "
     "tile grid and median window with sliders, shows both images with their histograms and "
     "metrics, compares all methods and saves the result.")
figure("gui.png", "Figure 1: The application")

heading("5. Results")
text("Test images: a low-contrast moon surface, a CT head phantom, a cell microscopy image and a "
     "retina image with microaneurysms. Because these have no ideal reference, two more tests "
     "are controlled: a clean image is compressed to 35 % of its contrast and Gaussian (sigma 3) "
     "and 1 % impulse noise are added, so PSNR and SSIM can be computed against the clean image.")
for number, (name, title) in enumerate((("moon", "Low-contrast moon"), ("ct_phantom", "CT phantom"),
                                        ("cells", "Cell microscopy"),
                                        ("retina_microaneurysms", "Retina"),
                                        ("controlled_camera", "Controlled: camera"),
                                        ("controlled_coins", "Controlled: coins")), start=2):
    figure(f"{name}_comparison.png", f"Figure {number}: {title} - images and histograms")

heading("6. Comparison")
text("Entropy, contrast and local contrast describe how much detail is spread out. Flat-area "
     "noise is the local standard deviation in the flattest 10 % of the original (lower is "
     "better). Brightness error is the change of the mean gray level. A high contrast value alone "
     "is not good, because noise also raises it.")
for name, title, columns in (
        ("moon", "Low-contrast moon", ["entropy", "contrast", "local_contrast", "flat_noise", "brightness_error"]),
        ("cells", "Cell microscopy", ["entropy", "contrast", "local_contrast", "flat_noise", "brightness_error"]),
        ("retina_microaneurysms", "Retina", ["entropy", "contrast", "local_contrast", "flat_noise", "brightness_error"]),
        ("controlled_camera", "Controlled: camera", ["psnr", "ssim", "local_contrast", "flat_noise"]),
        ("controlled_coins", "Controlled: coins", ["psnr", "ssim", "local_contrast", "flat_noise"])):
    heading(title, 2)
    table(metrics(name, columns))
heading("Discussion", 2)
bullets("HE gives strong global contrast but raises flat-area noise and shifts brightness. On the "
        "controlled camera image it has the highest PSNR (19.6 dB), because it restores the lost "
        "global range, while its SSIM stays low (0.41).",
        "AHE has the highest entropy and local contrast, but this is mostly amplified noise; it "
        "has the worst SSIM and visibly damages the CT phantom.",
        "CLAHE improves local detail with much less noise and brightness change.",
        "Median + CLAHE has the best SSIM in both controlled tests (0.72 and 0.63) and the lowest "
        "noise of all enhancement methods, so it meets the objective best.",
        "On the clean synthetic CT phantom CLAHE changes very little, and global HE shows the faint "
        "structures more clearly. No method is the best for every image.")

heading("7. Parameter study")
text("Measured on the controlled camera image. A higher clip limit gives more local contrast and "
     "also more noise; 2.0 is a balanced default. More tiles make the enhancement more local. A "
     "3 x 3 median window gives the best SSIM; larger windows remove fine detail.")
figure("parameter_study.png", "Figure 8: Effect of the parameters")

heading("8. Software maintenance and evolution")
table([["Category", "Change", "Verification"],
       ["Corrective", "CLAHE darkened small images; tile grid is now limited",
        "test failed before the fix and passed after it"],
       ["Adaptive", "Arabic file paths did not work on Windows", "round-trip test with an Arabic name"],
       ["Perfective", "added Compare all methods to the GUI", "GUI run and full test suite"],
       ["Preventive", "replaced the if-chain of methods with one table", "parametrized tests of every method"]])
heading("8.1 Version control", 2)
text("Git was used with focused commits and one branch per change (feature/, fix/, refactor/), "
     "merged into main. A merge conflict on the default clip limit was created on purpose, "
     "resolved using the parameter study and tested. A trial change of the median window was "
     "undone with git revert. Details and the commit graph: docs/git_workflow.md.")
heading("8.2 Testing", 2)
text("44 PyTest tests cover normal cases, edge cases and exceptions, with fixtures and "
     "parametrization. A GitHub Actions workflow is included to run them on Ubuntu and Windows "
     "after every push. Not covered: GUI interaction, 16-bit or DICOM files, speed, and "
     "evaluation by a medical specialist. Details: docs/testing.md.")

heading("9. Limitations and future work")
bullets("Only 8-bit images; DICOM support would be needed for clinical data.",
        "Parameters are chosen by hand; they could be selected per image automatically.",
        "The metrics do not replace visual or clinical judgement, and the tool is not for diagnosis.",
        "A non-local-means or bilateral filter could be compared with the median filter.")

heading("10. Conclusion")
text("Adaptive equalization reveals local detail that a global mapping misses, but only the "
     "contrast limit keeps noise under control. A 3 x 3 median filter followed by CLAHE (clip "
     "limit 2.0, 8 x 8 tiles) gave the best balance between detail and noise in the controlled tests.")

heading("References")
bullets("K. Zuiderveld, Contrast Limited Adaptive Histogram Equalization, Graphics Gems IV, 1994.",
        "S. M. Pizer et al., Adaptive histogram equalization and its variations, Computer Vision, "
        "Graphics, and Image Processing, 39(3), 1987.",
        "R. C. Gonzalez and R. E. Woods, Digital Image Processing, Pearson.",
        style="List Number")

(ROOT / "report").mkdir(exist_ok=True)
doc.save(ROOT / "report" / "Final_Report.docx")
print("Saved report/Final_Report.docx")
