"""robots.ink protocol 02: camouflage shares (extended visual cryptography,
Ateniese, Blundo, De Santis & Stinson, 1996).

Three images in: a secret page and two ordinary "cover" images.
Two prints out. Each print looks like its own cover (a flyer, a texture, a photo).
Stack them and the covers disappear into grey and the secret page appears.

Every pixel becomes a 2x2 block (4 subpixels):
  in each share   white cover pixel -> 2 black subpixels, black cover pixel -> 3
  in the stack    white secret pixel -> 3 black subpixels, black secret pixel -> 4
The order of the 4 subpixels is shuffled per pixel, so a share alone shows its
cover and nothing about the secret.
"""
from __future__ import annotations

import argparse
import secrets
from pathlib import Path

import numpy as np
from PIL import Image

from .split import add_marks, stack, text_page, to_bits, to_image

# ROWS[s, a, b] = (row for share A, row for share B), 4 subpixels each, 1 = black
# s = secret pixel, a = cover A pixel, b = cover B pixel (1 = black)
ROWS = np.zeros((2, 2, 2, 2, 4), dtype=np.uint8)
ROWS[0, 0, 0] = [[1, 1, 0, 0], [1, 0, 1, 0]]   # stack 1110
ROWS[0, 0, 1] = [[1, 1, 0, 0], [1, 1, 1, 0]]   # stack 1110
ROWS[0, 1, 0] = [[1, 1, 1, 0], [1, 1, 0, 0]]   # stack 1110
ROWS[0, 1, 1] = [[1, 1, 1, 0], [1, 1, 1, 0]]   # stack 1110
ROWS[1, 0, 0] = [[1, 1, 0, 0], [0, 0, 1, 1]]   # stack 1111
ROWS[1, 0, 1] = [[1, 1, 0, 0], [0, 1, 1, 1]]   # stack 1111
ROWS[1, 1, 0] = [[1, 1, 1, 0], [0, 0, 1, 1]]   # stack 1111
ROWS[1, 1, 1] = [[1, 1, 1, 0], [0, 1, 1, 1]]   # stack 1111


def cover_bits(img: Image.Image, size: tuple[int, int], dither: bool) -> np.ndarray:
    """Cover image -> 1-bit (1 = black). Photos get dithered, text/line art just thresholded."""
    g = img.convert("L").resize(size, Image.LANCZOS)
    if dither:
        return (np.asarray(g.convert("1")) == 0).astype(np.uint8)
    return to_bits(g)


def split_camo(secret: np.ndarray, ca: np.ndarray, cb: np.ndarray,
               rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    h, w = secret.shape
    rows = ROWS[secret, ca, cb]                               # (h, w, 2, 4)
    perm = np.argsort(rng.random((h, w, 4)), axis=-1)         # same shuffle for both shares
    rows = np.take_along_axis(rows, perm[:, :, None, :], axis=-1)
    a = rows[:, :, 0].reshape(h, w, 2, 2).transpose(0, 2, 1, 3).reshape(2 * h, 2 * w)
    b = rows[:, :, 1].reshape(h, w, 2, 2).transpose(0, 2, 1, 3).reshape(2 * h, 2 * w)
    return a, b


def load(path: str | None, text: str | None, size: tuple[int, int] | None = None) -> Image.Image:
    if path:
        return Image.open(path)
    img = text_page(text.replace("\\n", "\n"), width=size[0] if size else 600)
    if size:
        canvas = Image.new("L", size, 255)
        canvas.paste(img.crop((0, 0, min(img.width, size[0]), min(img.height, size[1]))), (0, 0))
        return canvas
    return img


def main() -> None:
    p = argparse.ArgumentParser(description="Two prints that each look like an ordinary image.")
    p.add_argument("--secret", help="secret page image"); p.add_argument("--secret-text")
    p.add_argument("--cover-a", help="cover image for print A"); p.add_argument("--cover-a-text")
    p.add_argument("--cover-b", help="cover image for print B"); p.add_argument("--cover-b-text")
    p.add_argument("--dither", action="store_true", help="dither the covers (use for photos)")
    p.add_argument("--out", type=Path, default=Path("out"))
    p.add_argument("--seed", type=int, help="fixed seed (only for tests)")
    args = p.parse_args()

    secret_img = load(args.secret, args.secret_text)
    size = secret_img.size
    s = to_bits(secret_img)
    ca = cover_bits(load(args.cover_a, args.cover_a_text, size), size, args.dither)
    cb = cover_bits(load(args.cover_b, args.cover_b_text, size), size, args.dither)
    rng = np.random.default_rng(args.seed if args.seed is not None else secrets.randbits(128))
    a, b = split_camo(s, ca, cb, rng)

    args.out.mkdir(parents=True, exist_ok=True)
    to_image(s).save(args.out / "page.png")
    to_image(a).save(args.out / "share_a.png")
    to_image(b).save(args.out / "share_b.png")
    to_image(stack(a, b)).save(args.out / "stacked.png")
    sheets = [add_marks(to_image(a), "robots.ink · camo share A · print on paper").convert("1"),
              add_marks(to_image(b), "robots.ink · camo share B · print on transparency").convert("1")]
    sheets[0].save(args.out / "print_A_and_B.pdf", save_all=True, append_images=sheets[1:], resolution=150)
    print(f"wrote page, share_a, share_b, stacked and print_A_and_B.pdf to {args.out}/")


if __name__ == "__main__":
    main()
