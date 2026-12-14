"""Desktop GUI:  python app.py"""
import ctypes
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import cv2
import numpy as np
from PIL import Image, ImageTk

from enhancement.io_utils import load_image, save_image
from enhancement.metrics import measure
from enhancement.pipeline import DEFAULT_CLIP_LIMIT, METHODS, enhance
from enhancement.samples import controlled_images, sample_images

VIEW = 430  # side of each picture box in pixels
COLUMNS = (("method", "Method", 190), ("entropy", "Entropy", 80), ("contrast", "Contrast", 80),
           ("local_contrast", "Local contrast", 100), ("flat_noise", "Flat-area noise", 110),
           ("brightness_error", "Brightness shift", 110))
FILE_TYPES = [("Images", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff"), ("All files", "*.*")]


def gray_of(image):
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if image.ndim == 3 else image


class App(ttk.Frame):
    def __init__(self, root):
        super().__init__(root, padding=10)
        self.grid(sticky="nsew")
        self.original = self.result = None
        self.samples = sample_images()
        self.samples.update({f"{name} (low contrast + noise)": noisy
                             for name, (_, noisy) in controlled_images().items()})
        self.method = tk.StringVar(value="Median + CLAHE")
        self.clip = tk.DoubleVar(value=DEFAULT_CLIP_LIMIT)
        self.tiles = tk.IntVar(value=8)
        self.median = tk.IntVar(value=3)
        self.status = tk.StringVar()
        self._build_controls()
        self._build_views()
        self.load_sample("moon")

    def _build_controls(self):
        panel = ttk.Frame(self)
        panel.grid(row=0, column=0, rowspan=2, sticky="n", padx=(0, 10))

        def heading(text):
            ttk.Label(panel, text=text).pack(anchor="w", pady=(10, 2))

        ttk.Button(panel, text="Open image...", command=self.open_file).pack(fill="x")
        heading("Sample images")
        self.sample_box = ttk.Combobox(panel, values=list(self.samples), state="readonly", width=30)
        self.sample_box.pack(fill="x")
        self.sample_box.bind("<<ComboboxSelected>>",
                             lambda _: self.load_sample(self.sample_box.get()))
        heading("Method")
        for method in METHODS:
            ttk.Radiobutton(panel, text=method, value=method, variable=self.method,
                            command=self.apply).pack(anchor="w")
        for text, variable, low, high, step in (
                ("CLAHE clip limit", self.clip, 0.5, 8.0, 0.5),
                ("Tiles per side", self.tiles, 2, 16, 1),
                ("Median window", self.median, 1, 9, 2)):
            heading(text)
            tk.Scale(panel, variable=variable, from_=low, to=high, resolution=step,
                     orient="horizontal", command=lambda _: self.schedule()).pack(fill="x")
        ttk.Button(panel, text="Compare all methods", command=self.compare_all).pack(fill="x", pady=(14, 0))
        ttk.Button(panel, text="Save result...", command=self.save_file).pack(fill="x", pady=(6, 0))

    def _build_views(self):
        views = ttk.Frame(self)
        views.grid(row=0, column=1)
        self.pictures, self.histograms = [], []
        for column, title in enumerate(("Original", "Enhanced")):
            ttk.Label(views, text=title, font=("Segoe UI", 11, "bold")).grid(row=0, column=column)
            picture = tk.Canvas(views, width=VIEW, height=VIEW, bg="#111", highlightthickness=0)
            picture.grid(row=1, column=column, padx=4)
            histogram = tk.Canvas(views, width=VIEW, height=90, bg="white", highlightthickness=0)
            histogram.grid(row=2, column=column, padx=4, pady=4)
            self.pictures.append(picture)
            self.histograms.append(histogram)
        self.table = ttk.Treeview(self, columns=[c[0] for c in COLUMNS], show="headings", height=5)
        for key, title, width in COLUMNS:
            self.table.heading(key, text=title)
            self.table.column(key, width=width, anchor="w" if key == "method" else "center")
        self.table.grid(row=1, column=1, sticky="ew", pady=(6, 0))
        ttk.Label(self, textvariable=self.status).grid(row=2, column=0, columnspan=2, sticky="w")

    def load_sample(self, name):
        self.sample_box.set(name)
        self.set_image(self.samples[name], name)

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=FILE_TYPES)
        if path:
            self.open_path(path)

    def open_path(self, path):
        try:
            image = load_image(path)
        except ValueError as error:
            messagebox.showerror("Cannot open image", str(error))
            return
        self.sample_box.set("")
        self.set_image(image, Path(path).name)

    def set_image(self, image, name):
        self.original, self.name = image, name
        self._show(0, image)
        self.apply()

    def schedule(self):
        """Wait until the slider stops moving before recomputing."""
        if getattr(self, "_job", None):
            self.after_cancel(self._job)
        self._job = self.after(250, self.apply)

    def apply(self):
        if self.original is None:
            return
        self.result = enhance(self.original, self.method.get(), self.clip.get(),
                              (self.tiles.get(),) * 2, self.median.get())
        self._show(1, self.result)
        before = gray_of(self.original)
        self.table.delete(*self.table.get_children())
        for name, image in (("Original", before), (self.method.get(), gray_of(self.result))):
            self._add_row(name, measure(image, before))
        self.status.set(f"{self.name}  |  {before.shape[1]} x {before.shape[0]} pixels")

    def compare_all(self):
        """Fill the table with every method, using the current parameters."""
        before = gray_of(self.original)
        self.table.delete(*self.table.get_children())
        self._add_row("Original", measure(before, before))
        for method in METHODS:
            result = enhance(self.original, method, self.clip.get(),
                             (self.tiles.get(),) * 2, self.median.get())
            self._add_row(method, measure(gray_of(result), before))

    def _add_row(self, name, row):
        self.table.insert("", "end", values=[name] + [f"{row[key]:.2f}" for key, *_ in COLUMNS[1:]])

    def _show(self, side, image):
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB if image.ndim == 3 else cv2.COLOR_GRAY2RGB)
        picture = Image.fromarray(rgb)
        scale = VIEW / max(picture.size)
        size = (max(1, round(picture.width * scale)), max(1, round(picture.height * scale)))
        photo = ImageTk.PhotoImage(picture.resize(size, Image.NEAREST if scale > 1 else Image.LANCZOS))
        canvas = self.pictures[side]
        canvas.delete("all")
        canvas.create_image(VIEW / 2, VIEW / 2, image=photo)
        canvas.photo = photo  # keep a reference, otherwise Tk drops the image

        counts = np.bincount(gray_of(image).ravel(), minlength=256)
        counts = counts / max(1, np.percentile(counts, 99))
        histogram = self.histograms[side]
        histogram.delete("all")
        for level, value in enumerate(counts):
            x = level * VIEW / 256
            histogram.create_line(x, 90, x, 90 - min(value, 1) * 86, fill="#335c81")

    def save_file(self):
        if self.result is None:
            return
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=FILE_TYPES)
        if not path:
            return
        try:
            save_image(path, self.result)
        except ValueError as error:
            messagebox.showerror("Cannot save image", str(error))
            return
        self.status.set(f"Saved: {path}")


def create_window():
    if sys.platform == "win32":
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # sharp text on scaled displays
    root = tk.Tk()
    root.title("Image Enhancement - Adaptive Histogram Equalization")
    root.resizable(False, False)
    return root, App(root)


if __name__ == "__main__":
    create_window()[0].mainloop()
