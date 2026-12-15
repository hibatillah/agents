# Finish: matte

Soft, flat colour with no shine and a faint paper grain, on a warm off-white border. Calm and print-like.

## Pick it when

The request says matte, paper, soft, muted, pastel, kraft-like or "no shine".

## Values

| Template value | Set to |
|---|---|
| `__BORDER__` | `#f7f5ef` |
| `__BORDER_OPACITY__` | `1` |
| Ink | `#2a2724` |
| Background | one muted colour, flat |
| Fills | two or three muted colours, flat |

Default palette:

| Role | Colour |
|---|---|
| Background | `#e8b4a0` clay · `#a8c3b1` sage · `#b9c6e0` mist · `#f1d49b` sand |
| Fills | `#f6efe3` `#d98b6c` `#6f8f7c` `#4f5d75` |
| Ink | `#2a2724` |

## Slots

```svg FINISH_DEFS
<filter id="paper" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="3" seed="11"/>
  <feColorMatrix type="saturate" values="0"/>
  <feComponentTransfer><feFuncA type="linear" slope="0" intercept="0.5"/></feComponentTransfer>
</filter>
```

```svg SURFACE
<rect x="-320" y="-320" width="640" height="640" fill="#a8c3b1"/>
```

Replace `#a8c3b1` with the chosen background.

```svg FINISH_TOP
<rect x="-320" y="-320" width="640" height="640" filter="url(#paper)" style="mix-blend-mode:multiply" opacity=".22"/>
```

## What goes wrong

| Looks like | Fix |
|---|---|
| Looks glossy | Remove any white highlight or sheen; matte has none |
| Looks dirty | Grain opacity over `.3` |
| Looks dull and flat | Raise the contrast between background and fills, not the saturation |

## Print note

Matte vinyl or paper stock prints this well. The clean PNG has no cut path or bleed.
