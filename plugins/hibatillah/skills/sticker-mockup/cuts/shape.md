# Cut: standard shape

Circle, square, rounded rectangle, oval or another plain geometric shape. The art is laid out inside the shape with an even margin; the cut is the shape's own edge.

## Pick it when

The request names a shape: circle, round, square, rectangle, oval, badge, label, seal. Also the right choice for text-heavy designs.

## Template

`templates/shape.svg`

| Value | Set to |
|---|---|
| `__ROTATE__` | `-5` to `5`. A circle can be 0 |
| `__MARGIN_X2__` | twice the white margin. `28` gives a 14px margin; `0` for a full-bleed sticker |
| `__BORDER__`, `__BORDER_OPACITY__` | from the finish file |

The silhouette is the shape itself. Common ones, all centred:

```svg
<circle r="240"/>                                         <!-- circle -->
<rect x="-230" y="-230" width="460" height="460" rx="56"/> <!-- rounded square -->
<rect x="-250" y="-170" width="500" height="340" rx="48"/> <!-- rounded rectangle -->
<ellipse rx="260" ry="180"/>                              <!-- oval -->
```

Use the same element twice: once in each `SLOT:SILHOUETTE`.

## Layout rules

- Keep every word and line at least 18px inside the inner edge.
- Ring text on a circle: see SKILL.md, "Ring text".
- A circle or oval peels from a corner direction (`tl`, `tr`, `bl`, `br`; `tl` reads best), never an edge (`r`, `l`, `t`, `b`): an edge peel cuts a flat side into a round sticker. Use size 0.15 so the curl stays clear of the lettering. A square peels from a corner.

## Print note

A plain shape is the cheapest print. The clean PNG still has no cut path or bleed.
