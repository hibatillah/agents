# Cut: die-cut (default)

The sticker is cut through the vinyl and the backing paper along the outline of the art, plus an even white border. What you hold is exactly the shape.

## Pick it when

The request names no cut, or says die-cut, custom shape, "cut to the shape", or names an object the sticker should look like.

## Template

`templates/die-cut.svg`

| Value | Set to |
|---|---|
| `__ROTATE__` | `-6` to `6`. Vary it across a set; a whole set at 0 looks like icons |
| `__BORDER__`, `__BORDER_OPACITY__` | from the finish file |

The filter grows the silhouette by 18px, softens it and thresholds it back, so every shape gets a smooth border with round corners.

## Silhouette rules

- One piece. Parts closer than about 36px merge into one cut; parts further apart float as separate stickers. Bridge them with a bar, a ring or a plate.
- Holes narrower than about 36px fill in with border. Keep open space either bigger than 60px or closed on purpose.
- Strokes count as area: a stroked path in the silhouette is part of the sticker.
- Keep the silhouette inside a 520px box (−260…260), or the border clips at the canvas edge.

## Mockup and peel

- Hug shadow on every mockup.
- Peel only when asked, or about a third of a set. Any corner or edge can curl. On a round outline (a vinyl, a coin) use a corner direction, not an edge, and size 0.15. `--peel name:br`, `--peel name:r:0.3`.

## Print note

The border is drawn, not a cut path. A printer needs a vector cut line (usually a separate path or spot colour) and bleed; the clean PNG has neither.
