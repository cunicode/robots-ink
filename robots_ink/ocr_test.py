"""Run tesseract OCR on each share alone and on the stack, and write what it read.

Usage: python -m robots_ink.ocr_test out/
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def ocr(path: Path) -> str:
    r = subprocess.run(["tesseract", str(path), "-", "--psm", "6"], capture_output=True, text=True)
    return " ".join(r.stdout.split())


def blurred(path: Path, tmp: Path) -> Path:
    """Stacked prints read as grey vs black; a little blur turns that into a clean page,
    the same thing a human eye does. We give OCR the same help on the single shares."""
    img = Image.open(path).convert("L").filter(ImageFilter.GaussianBlur(1.2))
    g = np.asarray(img)
    Image.fromarray(np.where(g < 90, 0, 255).astype(np.uint8)).save(tmp)
    return tmp


def main(folder: Path) -> None:
    rows = []
    for name in ["page", "share_a", "share_b", "stacked"]:
        f = folder / f"{name}.png"
        raw = ocr(f)
        helped = ocr(blurred(f, folder / f"_{name}_ocr.png"))
        rows.append((name, raw, helped))
    lines = ["| file | OCR as is | OCR after blur + threshold |", "| --- | --- | --- |"]
    for name, raw, helped in rows:
        lines.append(f"| {name} | {raw or '(nothing)'} | {helped or '(nothing)'} |")
    report = "\n".join(lines)
    (folder / "ocr_report.md").write_text(report + "\n")
    for f in folder.glob("_*_ocr.png"):
        f.unlink()
    print(report)


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "out"))
