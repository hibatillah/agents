# Finish: holographic

Rainbow foil on a pearly silver base, black ink on top, opaque white border. The foil does the decorating, so the art stays as black line art.

## Pick it when

The request says holographic, holo, iridescent, rainbow foil, prismatic or "shiny rainbow". Never pick it by default.

## Values

| Template value | Set to |
|---|---|
| `__BORDER__` | `#fbfbf9` |
| `__BORDER_OPACITY__` | `1` |
| Ink | `#0b0b0e` only. Reverse text on an ink plate: `#f4f1ff` |
| Colour fills in the art | none. Ink lines, ink plates and ink dots only |

## Slots

```svg FINISH_DEFS
<filter id="liquid" x="-10%" y="-10%" width="120%" height="120%">
  <feTurbulence type="fractalNoise" baseFrequency="0.0035 0.008" numOctaves="2" seed="3" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="190" xChannelSelector="R" yChannelSelector="G"/>
  <feColorMatrix type="saturate" values="1.5"/>
</filter>
<filter id="grain" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.95" numOctaves="2" seed="7"/>
  <feColorMatrix type="saturate" values="0"/>
  <feComponentTransfer><feFuncA type="linear" slope="0" intercept="0.55"/></feComponentTransfer>
</filter>
<linearGradient id="holo" gradientUnits="userSpaceOnUse" x1="-200" y1="-150" x2="0" y2="60" spreadMethod="reflect">
  <stop offset="0" stop-color="#ff8fd6"/><stop offset=".16" stop-color="#ffb48a"/>
  <stop offset=".30" stop-color="#fff38f"/><stop offset=".45" stop-color="#9dffc0"/>
  <stop offset=".60" stop-color="#68e8ff"/><stop offset=".76" stop-color="#7d9bff"/>
  <stop offset=".90" stop-color="#c08cff"/><stop offset="1" stop-color="#ff8fd6"/>
</linearGradient>
<linearGradient id="holo2" href="#holo" x1="-200" y1="140" x2="120" y2="-140"/>
<linearGradient id="sheen" x1="0" y1="0" x2="1" y2=".35">
  <stop offset=".30" stop-color="#fff" stop-opacity="0"/><stop offset=".42" stop-color="#fff" stop-opacity=".75"/>
  <stop offset=".47" stop-color="#fff" stop-opacity=".15"/><stop offset=".53" stop-color="#fff" stop-opacity=".45"/>
  <stop offset=".62" stop-color="#fff" stop-opacity="0"/>
</linearGradient>
```

```svg SURFACE
<rect x="-320" y="-320" width="640" height="640" fill="#e7eaf0"/>
<g filter="url(#liquid)">
  <rect x="-420" y="-420" width="840" height="840" fill="url(#holo)"/>
  <rect x="-420" y="-420" width="840" height="840" fill="url(#holo2)" opacity=".45" style="mix-blend-mode:hue"/>
</g>
<rect x="-320" y="-320" width="640" height="640" fill="url(#sheen)" opacity=".6" style="mix-blend-mode:screen"/>
<rect x="-320" y="-320" width="640" height="640" filter="url(#grain)" opacity=".6" style="mix-blend-mode:overlay"/>
```

```svg FINISH_TOP
```

The sheen and grain sit under the art on purpose: on top they turn the black ink grey.

## What goes wrong

| Looks like | Fix |
|---|---|
| A blue gradient, "not holographic enough" | Keep the silver base and all eight stops. A two- or three-colour gradient never reads as foil |
| Flat stripes | The `liquid` filter is missing or its `scale` is too low (keep 150–220) |
| Too few colour bands | Shorten the `holo` vector (x1,y1 → x2,y2) |
| Washed out | Raise `saturate` to 1.7, or drop the sheen to `.45` |
| Grey ink | Something with a blend mode was put in `FINISH_TOP` |

## Print note

Holographic foil is a material, not a colour. The clean PNG only shows how it looks; a printer needs the art on holographic stock or a foil layer they set up.
