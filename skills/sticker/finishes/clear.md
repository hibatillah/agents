# Finish: clear

Printed art on transparent film. No white border: the edge is a faint frosted rim, and whatever the sticker sits on shows through the empty parts.

## Pick it when

The request says clear, transparent, see-through, window or glass sticker.

## Values

| Template value | Set to |
|---|---|
| `__BORDER__` | `#ffffff` |
| `__BORDER_OPACITY__` | `0.28` |
| Ink | `#1b1b1f` (or `#ffffff` for a design meant for dark glass) |
| Background | none: the film |
| Fills | full opacity, flat |

## Slots

```svg FINISH_DEFS
<linearGradient id="film" x1="0" y1="0" x2="1" y2="1">
  <stop offset=".25" stop-color="#fff" stop-opacity="0"/>
  <stop offset=".34" stop-color="#fff" stop-opacity=".35"/>
  <stop offset=".40" stop-color="#fff" stop-opacity="0"/>
</linearGradient>
```

```svg SURFACE
<rect x="-320" y="-320" width="640" height="640" fill="#ffffff" fill-opacity=".12"/>
```

```svg FINISH_TOP
<rect x="-320" y="-320" width="640" height="640" fill="url(#film)" style="mix-blend-mode:screen"/>
```

## Art rules for this finish

- The art carries the whole design; there is no background colour to lean on. Use solid shapes and bold lettering, not thin lines alone.
- Keep the outline (silhouette) close to the art: big empty film areas look like a mistake.

## Checking it

A clear sticker is almost invisible on a white page. Judge it on the dark and the light contact sheet, and on a mid colour such as `#7a8aa0`.

## What goes wrong

| Looks like | Fix |
|---|---|
| Looks like a white sticker | `__BORDER_OPACITY__` too high (keep 0.2–0.35) |
| The sticker vanishes | Art too thin or too light; add solid fills |

## Print note

Clear stickers need a white ink layer under the colours or they print see-through. The clean PNG cannot carry that layer; the printer sets it up.
