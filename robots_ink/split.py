"""robots.ink protocol 01: two-share print (visual cryptography, Naor & Shamir 1994).

One black-and-white page in, two prints out.
Each print alone is random noise: every pixel is a 2x2 block with exactly
two black subpixels, in a random direction, so it carries no information.
Stack them (one on transparency, or both against a window) and the page appears:
  white pixel -> both shares use the same block      -> stack is half black (grey)
  black pixel -> shares use complementary blocks     -> stack is fully black
"""
from __future__ import annotations

import argparse
import secrets
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# the 6 ways to put 2 black subpixels in a 2x2 block (1 = black)
BLOCKS = np.array([
    [[1, 1], [0, 0]], [[0, 0], [1, 1]],   # horizontal
    [[1, 0], [1, 0]], [[0, 1], [0, 1]],   # vertical
    [[1, 0], [0, 1]], [[0, 1], [1, 0]],   # diagonal
], dtype=np.uint8)


def to_bits(img: Image.Image, threshold: int = 128) -> np.ndarray:
    """1 = black (ink), 0 = white (paper)."""
    g = np.asarray(img.convert("L"))
    return (g < threshold).astype(np.uint8)


def split(bits: np.ndarray, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    h, w = bits.shape
    pick = rng.integers(0, len(BLOCKS), size=(h, w))
    a = BLOCKS[pick]                       # (h, w, 2, 2)
    b = np.where(bits[..., None, None] == 1, 1 - a, a)
    # (h, w, 2, 2) -> (2h, 2w)
    a = a.transpose(0, 2, 1, 3).reshape(2 * h, 2 * w)
    b = b.transpose(0, 2, 1, 3).reshape(2 * h, 2 * w)
    return a, b


def stack(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """What you see when the two prints are on top of each other: ink OR ink."""
    return a | b


def to_image(bits: np.ndarray) -> Image.Image:
    return Image.fromarray(((1 - bits) * 255).astype(np.uint8), "L")


def add_marks(img: Image.Image, label: str, pad: int = 40) -> Image.Image:
    """Registration crosses in the corners, so two prints can be lined up by hand."""
    w, h = img.size
    out = Image.new("L", (w + 2 * pad, h + 2 * pad + 30), 255)
    out.paste(img, (pad, pad))
    d = ImageDraw.Draw(out)
    for x, y in [(pad // 2, pad // 2), (w + pad + pad // 2, pad // 2),
                 (pad // 2, h + pad + pad // 2), (w + pad + pad // 2, h + pad + pad // 2)]:
        d.line([x - 12, y, x + 12, y], fill=0, width=2)
        d.line([x, y - 12, x, y + 12], fill=0, width=2)
        d.ellipse([x - 6, y - 6, x + 6, y + 6], outline=0, width=2)
    d.text((pad, h + 2 * pad - 5), label, fill=0, font=ImageFont.load_default())
    return out


def text_page(text: str, width: int = 600, size: int = 44) -> Image.Image:
    """Quick black-on-white page from a few lines of text (for demos)."""
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size)
    except OSError:
        font = ImageFont.load_default(size=size)
    lines = text.split("\n")
    line_h = int(size * 1.3)
    img = Image.new("L", (width, line_h * len(lines) + 2 * size), 255)
    d = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        d.text((size // 2, size + i * line_h), line, fill=0, font=font)
    return img


def main() -> None:
    p = argparse.ArgumentParser(description="Split a page into two prints that say nothing alone.")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--image", type=Path, help="black-and-white page (png/jpg)")
    src.add_argument("--text", help="text to put on the page; use \\n for new lines")
    p.add_argument("--out", type=Path, default=Path("out"), help="output folder")
    p.add_argument("--seed", type=int, help="fixed seed (only for tests; leave empty for real use)")
    args = p.parse_args()

    page = Image.open(args.image) if args.image else text_page(args.text.replace("\\n", "\n"))
    bits = to_bits(page)
    rng = np.random.default_rng(args.seed if args.seed is not None else secrets.randbits(128))
    a, b = split(bits, rng)

    args.out.mkdir(parents=True, exist_ok=True)
    to_image(bits).save(args.out / "page.png")
    to_image(a).save(args.out / "share_a.png")
    to_image(b).save(args.out / "share_b.png")
    to_image(stack(a, b)).save(args.out / "stacked.png")
    sheets = [add_marks(to_image(a), "robots.ink · share A · print on paper"),
              add_marks(to_image(b), "robots.ink · share B · print on transparency")]
    sheets = [s.convert("1") for s in sheets]
    sheets[0].save(args.out / "print_A_and_B.pdf", save_all=True, append_images=sheets[1:], resolution=150)
    print(f"wrote page, share_a, share_b, stacked and print_A_and_B.pdf to {args.out}/")


if __name__ == "__main__":
    main()
