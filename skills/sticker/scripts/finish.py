"""Turn rendered stickers into clean and mockup PNGs.

Usage:
  python3 finish.py <render-dir> <out-dir> [--peel NAME[:CORNER] ...]

CORNER is br (default), bl, tr or tl.
Writes <out-dir>/clean/<name>.png (no shadow, no peel, cropped to the cut)
and <out-dir>/mockup/<name>.png (hug shadow, plus a peel where asked).
Kiss-cut renders (<name>.backing.png + <name>.sticker.png) peel the sticker
layer off its backing, so the backing shows under the lifted corner.
Needs Pillow and numpy.
"""
import argparse
import glob
import os

import numpy as np
from PIL import Image, ImageFilter

PAPER_FOLD = np.array([246, 246, 244], np.float32)
PAPER_TIP = np.array([206, 207, 212], np.float32)


def crop(im, threshold=8):
    box = im.getchannel("A").point(lambda v: 255 if v > threshold else 0).getbbox()
    return im.crop(box) if box else im


def peel(im, corner="br", depth=0.13):
    """Fold one corner over a 45-degree line and show the paper back."""
    a = np.array(im.convert("RGBA")).astype(np.float32)
    flip_x, flip_y = corner in ("bl", "tl"), corner in ("tr", "tl")
    if flip_x:
        a = a[:, ::-1]
    if flip_y:
        a = a[::-1]
    h, w = a.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    alpha = a[..., 3] / 255.0
    if not (alpha > 0.5).any():
        return im
    k = depth * (w + h) / 2
    c = (xs + ys)[alpha > 0.5].max() - k  # fold line x + y = c, measured from the real corner
    cut = (xs + ys) > c
    src = cut & (alpha > 0.02)
    out = a.copy()
    out[cut, 3] = 0
    sy, sx = ys[src], xs[src]
    ry, rx = np.round(c - sx).astype(int), np.round(c - sy).astype(int)
    ok = (rx >= 0) & (rx < w) & (ry >= 0) & (ry < h)
    flap = np.zeros((h, w), np.float32)
    flap[ry[ok], rx[ok]] = alpha[sy[ok], sx[ok]]
    flap_img = Image.fromarray((flap * 255).astype(np.uint8))
    flap_img = flap_img.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    flap = np.array(flap_img) / 255.0
    cast = np.array(flap_img.filter(ImageFilter.GaussianBlur(10))) / 255.0
    cast = np.roll(np.roll(cast, 10, 0), 10, 1) * 0.45
    base = out[..., 3] / 255.0
    rgb = out[..., :3] * (1 - cast[..., None] * (base[..., None] > 0))
    t = np.clip((c - (xs + ys)) / max(k, 1), 0, 1)[..., None]
    paper = PAPER_FOLD * (1 - t) + PAPER_TIP * t
    rgb = rgb * (1 - flap[..., None]) + paper * flap[..., None]
    na = np.clip(base + flap * (1 - base), 0, 1)
    crease = (np.abs((xs + ys) - c) < 2.2) & (na > 0.5)
    rgb[crease] *= 0.85
    res = np.dstack([rgb, na * 255])
    if flip_y:
        res = res[::-1]
    if flip_x:
        res = res[:, ::-1]
    return Image.fromarray(res.clip(0, 255).astype(np.uint8), "RGBA")


def hug(im, pad=60):
    """Two soft shadows that stay close to the edge."""
    w, h = im.size
    canvas = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    alpha = im.getchannel("A")
    for blur, dy, strength in ((22, 14, 0.16), (6, 4, 0.30)):
        m = Image.new("L", canvas.size, 0)
        m.paste(alpha, (pad, pad + dy))
        m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v, s=strength: int(v * s))
        layer = Image.new("RGBA", canvas.size, (12, 12, 24, 0))
        layer.putalpha(m)
        canvas = Image.alpha_composite(canvas, layer)
    top = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    top.paste(im, (pad, pad))
    return crop(Image.alpha_composite(canvas, top), 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("render_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--peel", nargs="*", default=[], help="NAME or NAME:CORNER")
    args = ap.parse_args()
    peels = dict((p.split(":") + ["br"])[:2] for p in args.peel)
    for sub in ("clean", "mockup"):
        os.makedirs(os.path.join(args.out_dir, sub), exist_ok=True)
    for path in sorted(glob.glob(os.path.join(args.render_dir, "*.png"))):
        name = os.path.basename(path)[:-4]
        if name.endswith((".backing", ".sticker")):
            continue
        full = Image.open(path).convert("RGBA")
        crop(full).save(os.path.join(args.out_dir, "clean", name + ".png"))
        backing = os.path.join(args.render_dir, name + ".backing.png")
        sticker = os.path.join(args.render_dir, name + ".sticker.png")
        if os.path.exists(backing) and os.path.exists(sticker):
            top = Image.open(sticker).convert("RGBA")
            if name in peels:
                top = peel(top, peels[name])
            mock = Image.alpha_composite(Image.open(backing).convert("RGBA"), top)
        else:
            mock = peel(full, peels[name]) if name in peels else full
        hug(crop(mock)).save(os.path.join(args.out_dir, "mockup", name + ".png"))
        print("finished", name, "(peeled)" if name in peels else "")


if __name__ == "__main__":
    main()
