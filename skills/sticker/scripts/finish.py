"""Turn rendered stickers into clean and mockup PNGs.

Usage:
  python3 finish.py <render-dir> <out-dir> [--peel NAME[:WHERE[:SIZE]] ...] [--peel-size SIZE]

WHERE is a corner (br default, bl, tr, tl) or an edge (r, l, t, b).
SIZE is how far the curl reaches in, as a share of the sticker's shorter side
(default 0.22). --peel-size changes the default for every peel.
--no-shadow leaves the hug shadow off the mockups.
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



def crop(im, threshold=8):
    box = im.getchannel("A").point(lambda v: 255 if v > threshold else 0).getbbox()
    return im.crop(box) if box else im


DIRECTIONS = {
    "br": (1, 1), "bl": (-1, 1), "tr": (1, -1), "tl": (-1, -1),
    "r": (1, 0), "l": (-1, 0), "t": (0, -1), "b": (0, 1),
}
BACK = np.array([214, 217, 223], np.float32)  # silver-grey back of the vinyl
DEFAULT_PEEL_SIZE = 0.22


def sample(image, x, y):
    """Bilinear RGBA lookup at float coordinates; transparent outside the image."""
    h, w = image.shape[:2]
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    out = np.zeros(x.shape + (4,), np.float32)
    for dx, dy, weight in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        xi, yi = x0 + dx, y0 + dy
        ok = (xi >= 0) & (xi < w) & (yi >= 0) & (yi < h)
        values = np.zeros(x.shape + (4,), np.float32)
        values[ok] = image[yi[ok], xi[ok]]
        out += values * weight
    return out


def over(bottom, top):
    """Alpha-composite two float RGBA arrays (alpha 0-1)."""
    a_top, a_bottom = top[..., 3:4], bottom[..., 3:4]
    a_out = a_top + a_bottom * (1 - a_top)
    rgb = (top[..., :3] * a_top + bottom[..., :3] * a_bottom * (1 - a_top)) / np.maximum(a_out, 1e-6)
    return np.concatenate([rgb, a_out], axis=-1)


def peel(im, direction="br", size=DEFAULT_PEEL_SIZE):
    """Lift one corner or edge into a curl that shows the silver back, with a soft shadow under it.

    size is how far the peel reaches in, as a share of the sticker's shorter side.
    """
    src = np.array(im.convert("RGBA")).astype(np.float32)
    src[..., 3] /= 255.0
    h, w = src.shape[:2]
    solid = src[..., 3] > 0.5
    if not solid.any():
        return im
    nx, ny = DIRECTIONS[direction]
    length = (nx * nx + ny * ny) ** 0.5
    nx, ny = nx / length, ny / length
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    along = xs * nx + ys * ny
    rows, cols = np.nonzero(solid)
    reach = size * min(rows.max() - rows.min(), cols.max() - cols.min())
    fold = along[solid].max() - reach
    radius = float(max(reach * 0.3, 4.0))
    p = along - fold  # distance past the fold line, outward

    def source(distance):
        return sample(src, xs + (distance - p) * nx, ys + (distance - p) * ny)

    base = src.copy()
    base[..., 3] *= np.clip(0.5 - p, 0, 1)

    on_tube = (p > -1) & (p < radius)
    ratio = np.clip(p / radius, -1, 1)
    # front of the curl, rising from the fold: the art, darkening as it turns away
    theta_front = np.arcsin(ratio)
    front = source(radius * theta_front)
    front[..., :3] *= (0.3 + 0.7 * np.cos(theta_front) ** 2)[..., None]
    front[..., 3] *= on_tube
    # back of the curl, rolling over the top: silver with a highlight band
    theta_back = np.pi - np.arcsin(np.clip(ratio, 0, 1))
    back = source(radius * theta_back)
    shine = 0.62 + 0.38 * np.exp(-((theta_back - 0.78 * np.pi) / 0.2) ** 2) - 0.22 * np.exp(-((theta_back - np.pi) / 0.12) ** 2)
    back_alpha = back[..., 3] * (on_tube & (p >= 0))
    back = np.dstack([BACK * shine[..., None], back_alpha])
    # past half a turn the flap lies flat on the sticker, back side up
    flat = source(np.pi * radius - p)
    flat_alpha = flat[..., 3] * (p < 0)
    flat_shade = 0.9 + 0.1 * np.clip(-p / radius, 0, 1)
    flat = np.dstack([BACK * flat_shade[..., None], flat_alpha])

    lifted = np.clip(back[..., 3] + flat[..., 3] + front[..., 3], 0, 1)
    lifted_image = Image.fromarray((lifted * 255).astype(np.uint8))
    blur = float(max(reach * 0.08, 3))
    shadow_alpha = np.array(lifted_image.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255.0
    shift = int(round(blur * 0.8))
    shadow_alpha = np.roll(np.roll(shadow_alpha, int(round(-nx * shift)) + shift // 2, 1), int(round(-ny * shift)) + shift, 0)
    shadow = np.dstack([np.full((h, w, 3), 18, np.float32), shadow_alpha * 0.38])

    result = over(over(over(over(base, shadow), front), back), flat)
    result[..., 3] *= 255
    return Image.fromarray(result.clip(0, 255).astype(np.uint8), "RGBA")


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
    ap.add_argument("--peel", nargs="*", default=[], help="NAME, NAME:WHERE or NAME:WHERE:SIZE")
    ap.add_argument("--no-shadow", action="store_true", help="mockups without the hug shadow")
    ap.add_argument("--peel-size", type=float, default=DEFAULT_PEEL_SIZE, help="default curl size, share of the shorter side")
    args = ap.parse_args()
    peels = {}
    for spec in args.peel:
        parts = spec.split(":")
        name = parts[0]
        where = parts[1] if len(parts) > 1 and parts[1] else "br"
        size = float(parts[2]) if len(parts) > 2 and parts[2] else args.peel_size
        peels[name] = (where, size)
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
                top = peel(top, *peels[name])
            mock = Image.alpha_composite(Image.open(backing).convert("RGBA"), top)
        else:
            mock = peel(full, *peels[name]) if name in peels else full
        (crop(mock) if args.no_shadow else hug(crop(mock))).save(os.path.join(args.out_dir, "mockup", name + ".png"))
        print("finished", name, "(peeled)" if name in peels else "")


if __name__ == "__main__":
    main()
