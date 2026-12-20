"""Lay mockups side by side on a dark and a light background, for the check step.

Usage:
  python3 preview.py <out-file.png> MOCKUP.png [MOCKUP.png ...]

Writes one image: the mockups on dark (#1e1e22) above the same mockups on
light (#ececef). Needs Pillow.
"""
import sys

from PIL import Image

CELL = 420
COLUMNS = 4
BACKGROUNDS = ((30, 30, 34, 255), (236, 236, 239, 255))


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    out_file, paths = sys.argv[1], sys.argv[2:]
    columns = min(COLUMNS, len(paths))
    rows = (len(paths) + columns - 1) // columns
    band_height = CELL * rows
    preview = Image.new("RGBA", (CELL * columns, band_height * len(BACKGROUNDS)))
    for band, colour in enumerate(BACKGROUNDS):
        preview.paste(Image.new("RGBA", (CELL * columns, band_height), colour), (0, band * band_height))
        for index, path in enumerate(paths):
            image = Image.open(path).convert("RGBA")
            image.thumbnail((CELL - 20, CELL - 20))
            x = (index % columns) * CELL + (CELL - image.width) // 2
            y = band * band_height + (index // columns) * CELL + (CELL - image.height) // 2
            preview.alpha_composite(image, (x, y))
    preview.convert("RGB").save(out_file)
    print("preview", out_file)


if __name__ == "__main__":
    main()
