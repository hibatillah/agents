# Cut: kiss-cut

The blade cuts through the vinyl only. The sticker sits on a larger piece of backing paper that keeps a simple rounded outline, and you peel the sticker off it.

## Pick it when

The request says kiss-cut, "on backing", "peel off the backing", or the art has small or separate parts that would be lost in a die-cut. Also the cut for every sticker on a sheet.

## Template

`templates/kiss-cut.svg`

| Value | Set to |
|---|---|
| `__ROTATE__` | `-4` to `4` |
| `__BORDER__`, `__BORDER_OPACITY__` | from the finish file |

The template draws two layers:

| Layer | What it is |
|---|---|
| `#backing` | the silhouette grown 54px, in paper white `#f4f4f1` |
| `#sticker` | the art with a thinner 10px border and a faint grey blade line |

The art is scaled to `0.78` so the backing fits the canvas.

## Silhouette rules

- Separate parts are fine: the backing joins them. Each part still gets its own 10px border.
- Small gaps (under about 20px) still fill in.

## Render and mockup

`render.js` sees `id="backing"` and writes three files: `<name>.png`, `<name>.backing.png` and `<name>.sticker.png`. `finish.py` uses the pair, so a `--peel` lifts only the sticker and the backing shows underneath. Peel a sharp corner of the sticker, not of the backing.

## Print note

A printer needs two cut paths: a kiss-cut line for the sticker and a through-cut for the backing. The clean PNG has neither.
