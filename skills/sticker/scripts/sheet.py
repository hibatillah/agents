"""Lay several stickers out on one kiss-cut sheet.

Usage:
  python3 sheet.py <out-dir> STICKER.png [STICKER.png ...] [--name sheet] [--size a6|a5|square]

Feed it sticker layers without backing: the <name>.sticker.png files from a
kiss-cut render, or clean die-cut PNGs. Writes <out-dir>/clean/<name>.png and
<out-dir>/mockup/<name>.png (with a hug shadow). Needs Pillow.
"""
import argparse
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from finish import crop, hug

PAGES = {"a6": (1240, 1748), "a5": (1748, 2480), "square": (1600, 1600)}
BACKING = (245, 245, 242, 255)
CUT_LINE = (196, 196, 194, 255)


def cut_line(sticker):
    """Thin grey line just outside the sticker edge, where the blade went."""
    a = sticker.getchannel("A").point(lambda v: 255 if v > 128 else 0)
    ring = ImageChops.subtract(a.filter(ImageFilter.MaxFilter(5)), a)
    line = Image.new("RGBA", sticker.size, CUT_LINE)
    line.putalpha(ring)
    return line


def pack(items, width, gap):
    """Shelf packing: tallest first, left to right, new row when full."""
    rows, row, x = [], [], 0
    for it in sorted(items, key=lambda i: -i.size[1]):
        if row and x + it.size[0] > width:
            rows.append(row)
            row, x = [], 0
        row.append(it)
        x += it.size[0] + gap
    if row:
        rows.append(row)
    return rows


def fit(im, target):
    s = target / max(im.size)
    return im.resize((max(1, int(im.size[0] * s)), max(1, int(im.size[1] * s))), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("stickers", nargs="+")
    ap.add_argument("--name", default="sheet")
    ap.add_argument("--size", default="a6", choices=PAGES)
    args = ap.parse_args()
    pw, ph = PAGES[args.size]
    margin, gap = int(pw * 0.07), int(pw * 0.04)
    inner_w, inner_h = pw - 2 * margin, ph - 2 * margin
    raw = [crop(Image.open(p).convert("RGBA")) for p in args.stickers]
    # try each column count, shrink until every row fits, keep the largest stickers
    best = None
    for cols in range(1, len(raw) + 1):
        target = (inner_w - gap * (cols - 1)) / cols
        while True:
            items = [fit(im, target) for im in raw]
            rows = pack(items, inner_w, gap)
            total_h = sum(max(i.size[1] for i in r) for r in rows) + gap * (len(rows) - 1)
            if total_h <= inner_h or target < 60:
                break
            target *= 0.95
        if best is None or target > best[0]:
            best = (target, rows, total_h)
    _, rows, total_h = best
    page = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    ImageDraw.Draw(page).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=int(pw * 0.03), fill=BACKING)
    y = margin + (inner_h - total_h) // 2
    for r in rows:
        rh = max(i.size[1] for i in r)
        rw = sum(i.size[0] for i in r) + gap * (len(r) - 1)
        x = margin + (inner_w - rw) // 2
        for it in r:
            oy = y + (rh - it.size[1]) // 2
            page.alpha_composite(cut_line(it), (x, oy))
            page.alpha_composite(it, (x, oy))
            x += it.size[0] + gap
        y += rh + gap
    for sub in ("clean", "mockup"):
        os.makedirs(os.path.join(args.out_dir, sub), exist_ok=True)
    page.save(os.path.join(args.out_dir, "clean", args.name + ".png"))
    hug(page).save(os.path.join(args.out_dir, "mockup", args.name + ".png"))
    print("sheet", args.name, len(raw), "stickers")


if __name__ == "__main__":
    main()
