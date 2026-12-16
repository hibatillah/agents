# Finish: gold foil

Metallic gold lines and lettering stamped on a deep solid colour, opaque white border. Premium and quiet.

## Pick it when

The request says gold, foil, metallic, gilded, premium, luxury or seal. For silver or chrome, use the silver stops below.

## Values

| Template value | Set to |
|---|---|
| `__BORDER__` | `#fbfaf6` |
| `__BORDER_OPACITY__` | `1` |
| Ink | `url(#gold)` for every line, letter and dot |
| Background | one deep colour: `#14213d` navy · `#0f3d2e` forest · `#3d0f1f` wine · `#111114` black |
| Fills | none besides the background. Gold only |

## Slots

```svg FINISH_DEFS
<linearGradient id="gold" gradientUnits="userSpaceOnUse" x1="-220" y1="-220" x2="60" y2="60" spreadMethod="reflect">
  <stop offset="0" stop-color="#7a5718"/><stop offset=".25" stop-color="#c9973a"/>
  <stop offset=".45" stop-color="#f7e3a3"/><stop offset=".55" stop-color="#fff8dc"/>
  <stop offset=".75" stop-color="#d4a645"/><stop offset="1" stop-color="#6e4f14"/>
</linearGradient>
<filter id="grain" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.95" numOctaves="2" seed="5"/>
  <feColorMatrix type="saturate" values="0"/>
  <feComponentTransfer><feFuncA type="linear" slope="0" intercept="0.5"/></feComponentTransfer>
</filter>
```

Silver instead of gold: same gradient with stops `#5d6168` `#a9aeb6` `#eef1f5` `#ffffff` `#b6bcc5` `#55595f`.

```svg SURFACE
<rect x="-320" y="-320" width="640" height="640" fill="#14213d"/>
```

Replace `#14213d` with the chosen deep colour.

```svg FINISH_TOP
<rect x="-320" y="-320" width="640" height="640" filter="url(#grain)" style="mix-blend-mode:overlay" opacity=".35"/>
```

## Art rules for this finish

- Set `stroke="url(#gold)"` and `fill="url(#gold)"` on the art group; no other colours.
- Lines 5–8px; thinner gold lines lose the shine.
- A thin gold inner ring 20px inside the edge makes it read as a seal.

## What goes wrong

| Looks like | Fix |
|---|---|
| Looks like yellow, not gold | The gradient was replaced by one flat colour; keep the light-dark-light stops |
| Gold looks brown | Background too warm; use navy, forest, wine or black |

## Print note

Real foil is a separate layer pressed on by the printer. The clean PNG only shows the look.
