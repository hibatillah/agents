---
name: sticker
description: Use when the user describes a sticker they want designed or mocked up: die-cut, kiss-cut, round, square, a sticker sheet, holographic, glossy, matte, clear, gold foil or glitter. Builds the sticker as SVG line art and renders transparent PNG mockups plus clean versions.
---

# Sticker

Turns a short description into sticker mockups: an SVG built from simple shapes, line art and lettering, rendered to transparent PNGs. Every sticker ships twice: a **mockup** (soft shadow, some with a peeled corner) and a **clean** version (no shadow, no peel).

This skill draws with code. It suits icons, badges, lettering, simple objects and line art. It cannot draw a detailed illustration, a portrait or a painted scene: say so before starting and offer a simpler, iconic version instead.

## Files

| Read | When |
|---|---|
| `finishes/<finish>.md` | always, for the chosen finish only |
| `cuts/<cut>.md` | always, for the chosen cut only |
| `templates/<cut>.svg` | the skeleton to fill (sheet uses `kiss-cut.svg`) |
| `references/finishes/<finish>/`, `references/cuts/<cut>/` | look at any images there before drawing, and match them |
| `scripts/` | render and post-process; do not rewrite them per sticker |

## Types

Pick one finish and one cut per sticker. When the request does not name one, use the default and say so in one line.

| Finish | Looks like | Ask words |
|---|---|---|
| `glossy` (default) | flat full colour, white border, gloss highlight | vinyl, shiny, colourful |
| `holographic` | rainbow foil on pearly silver, black line art | holo, iridescent, rainbow foil |
| `matte` | muted flat colour, paper grain, no shine | paper, soft, pastel |
| `clear` | art on transparent film, no white border | transparent, see-through, window |
| `gold-foil` | gold lines and lettering on a deep colour | gold, metallic, premium, seal |
| `glitter` | colour gradient full of sparkles, bold ink | sparkle, glam, party |

| Cut | Shape | Ask words |
|---|---|---|
| `die-cut` (default) | follows the art plus an even border | custom shape, cut to shape |
| `kiss-cut` | sticker on a larger rounded backing | on backing, small separate parts |
| `shape` | circle, square, rounded rectangle, oval | round, square, badge, label |
| `sheet` | several kiss-cut stickers on one page | sheet, pack, set on one page |

## 1. Brief

Fill this in from the request before drawing. Ask only when the subject itself is unclear; decide everything else and state it.

| Slot | Rule |
|---|---|
| Subject | one object or idea per sticker |
| Words | 0–3 words. More than 3 needs a `shape` cut or a banner |
| Text placement | on a plate, on a banner, around a ring, or none |
| Finish, cut | from the tables above |
| Count | one sticker first when the look is new; a set once the look is approved |

Never invent facts to put on a sticker (dates, places, names, numbers the user did not give). Never use brand, app, game or team logos or characters: draw a generic object instead (a generic game controller, not a console logo).

## 2. Draw

Copy `templates/<cut>.svg` and fill its slots. The canvas is 600×600 with the origin in the centre (`viewBox="-300 -300 600 600"`).

| Slot | Contents |
|---|---|
| `SLOT:FINISH_DEFS` | the finish file's defs, as given |
| `SLOT:SILHOUETTE` | the sticker's outline: the union of the shapes that make up the object, filled |
| `SLOT:SURFACE` | the finish file's surface, as given |
| `SLOT:ART` | line art and lettering |
| `SLOT:FINISH_TOP` | the finish file's top layer, as given |
| `__…__` values | from the cut and finish files |

Art rules for every finish:

- **Lines.** Stroke 5–7px, `stroke-linecap="round"`, `stroke-linejoin="round"`, ink colour from the finish file. One line weight per sticker, plus at most one thinner detail weight.
- **Fonts.** Anton (tall headline), Space Grotesk 700 (labels), JetBrains Mono 600 (small technical text), Black Han Sans (Korean). Nothing else: `render.js` loads only these.
- **Fit text.** Give every word that must fit a width `textLength` and `lengthAdjust="spacingAndGlyphs"`. Keep 18px between text and any edge or line.
- **Ring text.** On a ring of radius R with font size F, put the baseline arc at R − F − 6. Top text runs on an arc drawn clockwise (left to right over the top); bottom text on an arc drawn counter-clockwise so it reads upright.
- **One piece.** For die-cut, every part must touch or sit within about 36px of the rest, or it becomes a separate sticker.
- **Direction.** Check anything with a direction after rendering: arrows, play and skip icons, clock hands, text on arcs.
- **Simple.** 3–7 shapes in the art read best at sticker size. Remove detail that disappears at 200px wide.

## 3. Render

Needs Node with Playwright and Chromium, and Python 3 with Pillow and numpy. Fonts come from Google Fonts, so rendering needs network access. Paths are relative to this skill's folder.

```bash
node scripts/render.js svg/ render/
python3 scripts/finish.py render/ out/ --peel name-a name-b:bl
```

- `render.js` renders each SVG at 3× on a transparent background.
- `finish.py` writes `out/clean/<name>.png` (cropped to the cut, no shadow) and `out/mockup/<name>.png` (hug shadow on all, peel where asked).
- Peel about a third of a set, never all, and only a sharp or near-sharp corner: `br` (default), `bl`, `tr`, `tl`.
- For a sheet, run `scripts/sheet.py` after rendering (see `cuts/sheet.md`).
- For a set, zip `out/` for the user.

## 4. Check

Look at every mockup before showing it. Put them on a dark (`#1e1e22`) and a light (`#ececef`) background, side by side, and check:

| Check | Fix |
|---|---|
| A part floats loose, or the border has a notch | move the part within 36px, or bridge it |
| Text collides with a line or runs off | shorten it, set `textLength`, or move it |
| Ink looks grey | something with a blend mode sits above the art |
| An arrow or icon points the wrong way | flip it |
| The finish does not read as that finish | follow the "What goes wrong" table in the finish file |
| Two stickers in a set look the same | change the silhouette, not only the words |

## 5. Deliver

Give the mockup PNGs first, then the clean ones. Always add this alert, once per delivery:

> These are mockups. The clean PNGs have no shadow or peel, but they are images, not print files: they carry no cut path, no bleed and no physical size, and foil, glitter or clear film can't be printed from a PNG. Give a printer the clean PNG as artwork and ask them to set up the cut line and the finish.
