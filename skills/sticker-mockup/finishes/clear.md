# Finish: clear

Printed art on transparent film. No white border: the edge is a faint frosted rim, and whatever the sticker sits on shows through the empty parts.

## Pick it when

The request says clear, transparent, see-through, window or glass sticker.

## Values

| Template value | Set to |
|---|---|
| `__BORDER__` | `#dde3ea` (a cool frost, so the edge still shows on a white page) |
| `__BORDER_OPACITY__` | `0.3` |
| Ink | `#1b1b1f` (or `#ffffff` for a design meant for dark glass) |
| Background | none: the border colour runs under the whole sticker and is the film |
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
<rect x="-320" y="-320" width="640" height="640" fill="url(#film)"/>
```

```svg FINISH_TOP
```

The sheen sits under the art on purpose: on top it turns dark ink grey. Do not add a second fill to the surface: the border already runs under the whole sticker, and a second layer doubles the film into smoked grey plastic.

## Art rules for this finish

- The art carries the whole design; there is no background colour to lean on. Use solid shapes and bold lettering, not thin lines alone.
- Keep the outline (silhouette) close to the art: big empty film areas look like a mistake.

## Checking it

A clear sticker is almost invisible on a white page. Judge it on the dark and the light contact sheet, and on a mid colour such as `#7a8aa0`.

## What goes wrong

| Looks like | Fix |
|---|---|
| Looks like a white sticker | `__BORDER_OPACITY__` too high (keep 0.2–0.35) |
| Looks like grey smoked plastic | A fill was added to the surface on top of the border; remove it |
| Dark ink looks grey in a band | The sheen was moved to `FINISH_TOP`; keep it in the surface |
| The sticker vanishes | Art too thin or too light; add solid fills |

## Print note

Clear stickers need a white ink layer under the colours or they print see-through. The clean PNG cannot carry that layer; the printer sets it up.
