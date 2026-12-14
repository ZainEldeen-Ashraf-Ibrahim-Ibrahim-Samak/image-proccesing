# Image Enhancement Using Adaptive Histogram Equalization

Improves local contrast in low-contrast and medical images with Histogram
Equalization, CLAHE and Median Filtering, **without amplifying noise**.
HE, CLAHE and the median filter are implemented from scratch with NumPy and
checked against OpenCV in the tests.

![GUI](results/gui.png)

## Run it (Windows PowerShell)

```powershell
py -m venv .venv
```
```powershell
.venv\Scripts\python -m pip install -r requirements.txt
```
```powershell
.venv\Scripts\python app.py
```
```powershell
.venv\Scripts\python run_experiments.py
```
```powershell
.venv\Scripts\python -m pytest -v
```
```powershell
.venv\Scripts\python make_report.py
```

## Project layout

| Path | Content |
|---|---|
| `enhancement/` | algorithms, pipeline, metrics, file input/output, sample images |
| `app.py` | Tkinter GUI |
| `run_experiments.py` | creates everything in `results/` |
| `tests/` | PyTest suite |
| `docs/` | maintenance log, Git workflow, test plan |
| `report/Final_Report.docx` | final report |

## Results in short

Controlled test (known clean image, then contrast reduced and noise added):

| Method | coins SSIM | coins noise | camera SSIM | camera noise |
|---|---|---|---|---|
| Histogram Equalization | 0.51 | 14.0 | 0.41 | 14.5 |
| AHE (no clipping) | 0.39 | 37.9 | 0.22 | 54.0 |
| CLAHE | 0.59 | 7.8 | 0.47 | 7.7 |
| **Median + CLAHE** | **0.72** | **3.6** | **0.63** | **3.3** |

## Arabic guide

[دليل شرح المشروع والكود وطريقة التشغيل](docs/Project_Guide_AR.pdf)
