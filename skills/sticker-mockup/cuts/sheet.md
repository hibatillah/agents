# Cut: sheet

Several kiss-cut stickers on one backing page, each peeled off on its own.

## Pick it when

The request says sheet, sticker sheet, pack, page or set "on one page", or asks for many small stickers together.

## How to build it

1. Make each sticker with the **kiss-cut** template (`cuts/kiss-cut.md`). Use one finish across the sheet unless asked otherwise.
2. Render them with `render.js`. Each one gives a `<name>.sticker.png` layer without its backing: that is the input. (Clean die-cut PNGs work too.)
3. Lay them out; the page itself is the backing:

```bash
python3 SKILL_DIR/scripts/sheet.py out render/a.sticker.png render/b.sticker.png ... --name sheet --size a6
```

| `--size` | Pixels (at 3x) | Use |
|---|---|---|
| `a6` | 1240 × 1748 | 3–8 stickers, the default |
| `a5` | 1748 × 2480 | 8–16 stickers |
| `square` | 1600 × 1600 | social posts |

The script packs the stickers in rows and shrinks them all by one shared scale until they fit, so the sizes you drew stay in proportion. It draws a pale backing page and a faint cut line around each, and writes `clean/<name>.png` and `mockup/<name>.png` (with a hug shadow under the page).

## Rules

- 4–9 stickers reads best. More than 12 at A6 gets too small to read.
- Mix sizes: one or two hero stickers and smaller fillers. Size them in the SVGs: draw a filler smaller on its 600×600 canvas, and the sheet keeps that difference.
- Do not peel stickers on a sheet; the whole sheet gets the shadow.

## Print note

A real sheet needs a kiss-cut path per sticker and a through-cut for the page. The PNG has none.
