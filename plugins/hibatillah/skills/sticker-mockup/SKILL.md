---
name: sticker-mockup
description: Designs a sticker from a short description and renders it as transparent PNG mockups. Use when the user asks for a sticker or sticker mockup, in any finish (glossy, holographic, matte, clear, gold foil, glitter) or cut (die-cut, kiss-cut, round or square shape, sheet).
argument-hint: "[what the sticker shows] [glossy|holographic|matte|clear|gold-foil|glitter] [die-cut|kiss-cut|shape|sheet] [shadow|no-shadow] [peel[:br|bl|tr|tl|r|l|t|b][:size]|no-peel]"
license: MIT
compatibility: Needs Node with Playwright, Chrome or Edge (or Playwright's Chromium), Python 3 with Pillow and numpy, and network access for Google Fonts.
metadata:
  author: hibatillah
  repository: https://github.com/hibatillah/agents
  version: "1.0.0"
---

# Sticker mockup

Turns a short description into sticker mockups: an SVG built from simple shapes, line art and lettering, rendered to transparent PNGs. Every sticker ships twice: a **mockup** (soft shadow, peeled corner if asked) and a **clean** version (no shadow, no peel).

## Arguments

Read the request or the arguments (`$ARGUMENTS`) for these options, in any order. Anything else is the description of what the sticker shows.

| Option | Values | Default |
|---|---|---|
| Finish | `glossy`, `holographic`, `matte`, `clear`, `gold-foil`, `glitter` | `glossy` |
| Cut | `die-cut`, `kiss-cut`, `shape`, `sheet` | `die-cut` |
| Shadow | `shadow`, `no-shadow` | `shadow` |
| Peel | `peel`, `peel:<where>`, `peel:<where>:<size>`, `no-peel` | `no-peel` for one sticker; about a third of a set |
| Peel where | corner `br` `bl` `tr` `tl`, or edge `r` `l` `t` `b` | `br` |
| Peel size | how far the curl reaches in, as a share of the sticker's shorter side, `0.1`–`0.4` | `0.22` |

State the defaults you used in one line, so the user can change them.

This skill draws with code. It suits icons, badges, lettering, simple objects and line art. It cannot draw a detailed illustration, a portrait or a painted scene: say so before starting and offer a simpler, iconic version instead.

## Files

| Read | When |
|---|---|
| `finishes/<finish>.md` | always, for the chosen finish only |
| `cuts/<cut>.md` | always, for the chosen cut only |
| `templates/<cut>.svg` | the skeleton to fill (sheet uses `kiss-cut.svg`) |
| `references/finishes/<finish>/`, `references/cuts/<cut>/` | look at any images there before drawing, and match them |
| `scripts/` | render, post-process and preview; do not rewrite them per sticker |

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

Work in a folder of your own, never inside this skill's folder (an installed skill may be a read-only copy). Below, `SKILL_DIR` is the folder this file is in and `work/` is your folder. Copy `templates/<cut>.svg` to `work/svg/<name>.svg` and fill its slots. The canvas is 600×600 with the origin in the centre (`viewBox="-300 -300 600 600"`).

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

Needs Node with Playwright, a Chromium-based browser, and Python 3 with Pillow and numpy. `render.js` uses Playwright's own Chromium if it is installed, and otherwise an installed Chrome or Edge, so `npx playwright install chromium` is only needed when neither browser is on the machine. Fonts come from Google Fonts, so rendering needs network access.

### Check before rendering, and ask before installing

Before the first render, check what is there. Run each check and install nothing:

| Needed | Check |
|---|---|
| Node | `node --version` |
| Playwright package | `render.js` finds it next to itself, in the folder you run it from, or on `NODE_PATH`; it reports "Playwright not found" otherwise. To install it, run `npm install playwright` (or `bun add playwright`) in `work/`, after a yes |
| Chrome, Edge or Playwright's Chromium | `render.js` reports "No browser found" if none works |
| Python 3 | `python3 --version` (on Windows also `python --version` or `py --version`) |
| Pillow and numpy | `python3 -c "import PIL, numpy"`. If `uv` is installed, `uv run --with pillow --with numpy python` runs the scripts with both and changes nothing on the machine |

If anything is missing, stop and ask the user before installing it. In one message, list each missing item, the command you would run, and its rough download size (Playwright package about 60 MB, Playwright's Chromium about 300 MB). Then wait for a yes.

- Never install anything without a yes: no runtime, package, browser or package manager, through any tool (`pip`, `npm`, `npx`, `bun`, `uv`, `winget`, `brew`, `apt` or another). A yes for one item does not cover the others.
- Prefer what the machine already has: an installed Chrome or Edge over Playwright's Chromium, and the user's own package manager over a new one.
- If the user says no, or a check fails and cannot be fixed, give them the SVG files from step 2. They open in any browser and show the finished design and finish, without the PNG export, shadow and peel that the scripts add. The SVGs name their fonts but do not load them, so before handing them over add `<style>@import url('<the FONTS address in render.js>');</style>` as the first child of each `<svg>`; then a browser that is online shows the right fonts.

### Resources

Measured on one laptop (6 cores, 16 GB RAM), per sticker. Slower machines take longer but need about the same memory.

| Step | Time | Peak memory |
|---|---|---|
| `render.js`, die-cut or shape | 2–3 s | about 450 MB with Playwright's Chromium, about 1.1 GB with installed Chrome or Edge |
| `render.js`, kiss-cut | 12–13 s (three renders and a wide backing filter) | about 450 MB |
| `finish.py` | about 1 s | 550–650 MB |
| `sheet.py`, 5 stickers | about 2 s | about 100 MB |

- The steps run one after another, so the most memory in use at once is about 1 GB. A machine with 4 GB of RAM is enough.
- A set of 14 stickers took about 85 s to render. Tell the user before rendering a large set, especially of kiss-cut or sheet stickers.
- Disk: the Playwright package is about 60 MB and always needed. Playwright's Chromium adds about 300 MB, and is not needed when Chrome or Edge is installed.

Run from `work/`:

```bash
node SKILL_DIR/scripts/render.js svg/ render/
python3 SKILL_DIR/scripts/finish.py render/ out/ --peel name-a name-b:bl name-c:r:0.3
python3 SKILL_DIR/scripts/finish.py render/ out/ --no-shadow
```

Use whichever Python command worked in the check (`python3`, `python`, `py`, or `uv run --with pillow --with numpy python`).

- `render.js` renders each SVG at 3× on a transparent background.
- `finish.py` writes `out/clean/<name>.png` (cropped to the cut, no shadow) and `out/mockup/<name>.png` (hug shadow unless `--no-shadow`, peel where asked).
- A peel is a curl: the lifted part rolls back into a silver tube with a soft shadow under it. `--peel NAME:WHERE:SIZE` sets the corner or edge and the size for one sticker; `--peel-size` changes the default (0.22) for all.
- Peel only when asked; in a set without instructions, peel about a third, never all.
- For a sheet, run `SKILL_DIR/scripts/sheet.py` after rendering (see `cuts/sheet.md`).
- For a set, zip `out/` for the user.

## 4. Check

Look at every mockup before showing it. Put them on a dark (`#1e1e22`) and a light (`#ececef`) background, side by side, then open the image and check:

```bash
python3 SKILL_DIR/scripts/preview.py preview.png out/mockup/*.png
```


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
