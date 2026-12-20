# Finish: glossy vinyl (default)

The everyday sticker: flat full-colour art, a dark outline, an opaque white border and a soft gloss highlight across the top.

## Pick it when

The request names no finish, or says glossy, vinyl, shiny, colourful, full colour or "normal sticker".

## Values

| Template value | Set to |
|---|---|
| `__BORDER__` | `#ffffff` |
| `__BORDER_OPACITY__` | `1` |
| Ink (outlines, text) | `#1b1b1f` |
| Background | one saturated colour from the palette, flat |
| Fills | two or three more palette colours, flat, no gradients |

Default palette, use it unless the request gives colours:

| Role | Colour |
|---|---|
| Background | `#2f6bff` blue · `#ff5a4e` coral · `#12b886` green · `#ffc53d` yellow |
| Fills | `#ffd84d` `#ff8a3d` `#ff7eb6` `#7ce0ff` `#ffffff` |
| Ink | `#1b1b1f` |

Pick one background, then fills that differ from it in lightness, not hue alone.

## Slots

```svg FINISH_DEFS
<linearGradient id="gloss" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#fff" stop-opacity=".0"/>
  <stop offset=".22" stop-color="#fff" stop-opacity=".0"/>
  <stop offset=".30" stop-color="#fff" stop-opacity=".55"/>
  <stop offset=".37" stop-color="#fff" stop-opacity=".08"/>
  <stop offset=".43" stop-color="#fff" stop-opacity=".22"/>
  <stop offset=".48" stop-color="#fff" stop-opacity="0"/>
</linearGradient>
```

```svg SURFACE
<rect x="-320" y="-320" width="640" height="640" fill="#2f6bff"/>
```

Replace `#2f6bff` with the chosen background.

```svg FINISH_TOP
<rect x="-320" y="-320" width="640" height="640" fill="url(#gloss)" style="mix-blend-mode:screen" opacity=".75"/>
```

## Art rules for this finish

- Every filled shape gets the ink outline (stroke 6) so colours don't bleed into each other.
- Light text (`#ffffff`) on dark fills, ink text on light fills.
- No gradients inside the art; the gloss is the only gradient.

## What goes wrong

| Looks like | Fix |
|---|---|
| Looks like a flat icon, not a sticker | The gloss is missing, or its opacity is under `.6` |
| Colours look muddy | Too many fills. Keep background + 2–3 fills + ink |
| Text disappears on the background | Wrong ink for the fill: swap to white or put it on a fill plate |

## Print note

Glossy vinyl is the most printable finish. The clean PNG still has no cut path or bleed.
