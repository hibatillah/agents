# Finish: glitter

A colour gradient full of tiny sparkles, with bold ink art on top and an opaque white border. Loud and playful.

## Pick it when

The request says glitter, sparkle, sparkly, glam or party.

## Values

| Template value | Set to |
|---|---|
| `__BORDER__` | `#ffffff` |
| `__BORDER_OPACITY__` | `1` |
| Ink | `#141416`, or `#ffffff` on the darkest colours |
| Background | a two-colour gradient: `#7b2ff7`→`#f107a3` · `#ff6a00`→`#ee0979` · `#00c6ff`→`#0072ff` |
| Fills | none besides ink plates; the glitter is the decoration |

## Slots

```svg FINISH_DEFS
<linearGradient id="glitterBase" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#7b2ff7"/><stop offset="1" stop-color="#f107a3"/>
</linearGradient>
<filter id="sparkle" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.6" numOctaves="1" seed="9"/>
  <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  14 0 0 0 -9.4"/>
</filter>
<filter id="sparkleBig" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.18" numOctaves="1" seed="21"/>
  <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 .95  0 0 0 0 .8  18 0 0 0 -13.2"/>
  <feGaussianBlur stdDeviation=".6"/>
</filter>
```

```svg SURFACE
<rect x="-320" y="-320" width="640" height="640" fill="url(#glitterBase)"/>
<rect x="-320" y="-320" width="640" height="640" filter="url(#sparkle)" opacity=".9"/>
<rect x="-320" y="-320" width="640" height="640" filter="url(#sparkleBig)" opacity=".95"/>
```

Change the two `glitterBase` stops to the chosen gradient.

```svg FINISH_TOP
```

## Art rules for this finish

- Glitter fights thin lines. Ink strokes 7–9px, lettering heavy (Anton), small text on an ink plate.

## What goes wrong

| Looks like | Fix |
|---|---|
| Looks like snow or noise | Too many sparkles: raise the last matrix value (−9.4 → −10) |
| No sparkle | Lower it (−9.4 → −9) |
| Text unreadable | Put it on an ink plate with white letters |

## Print note

Glitter is a printing material (glitter vinyl or laminate). The clean PNG only shows the look.
