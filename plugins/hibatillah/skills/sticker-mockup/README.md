<div align="center">

<img src="assets/banner.png" alt="Three stickers made by the skill: a glossy cassette tape and a gold foil concert ticket, both with a peeled corner, around a holographic takeaway coffee cup">

# Sticker Mockup

**An agent skill that designs stickers from a short description and renders them as transparent PNG mockups.**

Six finishes, four cuts, soft shadows and a curled peel, drawn with code, so every result is a clean, editable SVG underneath.

[Examples](#examples) · [Install](#install) · [Usage](#usage) · [Options](#options) · [Requirements](#requirements) · [How it works](#how-it-works)

</div>

## Examples

Every image below was made by this skill and checked by hand. Most come from one set for a made-up music brand, ECHO: one short name, a different object on each sticker.

### Finishes

| Glossy | Holographic | Matte |
| :---: | :---: | :---: |
| <img src="references/finishes/glossy/cassette-tape.png" alt="Glossy cassette tape sticker" width="260"> | <img src="references/finishes/holographic/vinyl-record.png" alt="Holographic vinyl record sticker" width="240"> | <img src="references/finishes/matte/guitar-pick.png" alt="Matte guitar pick sticker" width="220"> |
| Flat full colour, white border, gloss highlight | Rainbow foil on pearly silver, black line art | Muted colour, paper grain, no shine |

| Clear | Gold foil | Glitter |
| :---: | :---: | :---: |
| <img src="references/finishes/clear/headphones.png" alt="Clear headphones sticker" width="240"> | <img src="references/finishes/gold-foil/concert-ticket.png" alt="Gold foil concert ticket sticker" width="280"> | <img src="references/finishes/glitter/microphone.png" alt="Glitter microphone sticker" width="130"> |
| Art on transparent film, no white border | Gold lines and lettering on a deep colour | Colour gradient full of sparkles, bold ink |

### Cuts

| Die-cut, peeled | Kiss-cut | Shape (circle) |
| :---: | :---: | :---: |
| <img src="references/cuts/die-cut/cassette-tape-peeled.png" alt="Die-cut cassette tape sticker with a peeled corner" width="260"> | <img src="references/cuts/kiss-cut/boombox.png" alt="Kiss-cut boombox sticker on its backing" width="260"> | <img src="references/cuts/shape/equaliser-badge-circle.png" alt="Round badge sticker with equaliser bars" width="230"> |
| Follows the art plus an even border | Sticker on a larger rounded backing | Circle, square, rounded rectangle or oval |

### A sheet, and another brand

| Sheet | Holographic, not round |
| :---: | :---: |
| <img src="references/cuts/sheet/music-set.png" alt="Sheet of five music stickers" width="280"> | <img src="references/finishes/holographic/takeaway-coffee-cup.png" alt="Holographic takeaway coffee cup sticker" width="200"> |
| Several kiss-cut stickers on one page | DAWN, a made-up coffee roaster |

## Install

Install this skill alone with the [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add hibatillah/agents --skill sticker-mockup
```

## Usage

Ask for a sticker in plain words, or call the skill with options in any order:

```text
/sticker-mockup a cassette tape that says ECHO, glossy, die-cut, peel
/sticker-mockup a round badge for a coffee shop called DAWN, gold-foil, shape
/sticker-mockup five music stickers, sheet
```

The agent fills in a short brief, draws the SVG, renders it, looks at the result on a dark and a light background, fixes what it finds, and then hands you two PNGs per sticker:

- **mockup**: soft shadow, and a peeled corner if you asked for one
- **clean**: cropped to the cut, with no shadow and no peel

For a set, it shows you one sticker first and builds the rest once you approve the look.

> [!TIP]
> Stickers read best with one object and up to three words. For a set, keep one short name and put it on a different object each time, like the ECHO set above.

> [!NOTE]
> The skill draws with code. It suits icons, badges, lettering, simple objects and line art. It cannot draw detailed illustrations, portraits or painted scenes, and it does not use real brand logos or characters: it draws a generic object instead.

## Options

| Option | Values | Default |
| --- | --- | --- |
| Finish | `glossy`, `holographic`, `matte`, `clear`, `gold-foil`, `glitter` | `glossy` |
| Cut | `die-cut`, `kiss-cut`, `shape`, `sheet` | `die-cut` |
| Shadow | `shadow`, `no-shadow` | `shadow` |
| Peel | `peel`, `peel:<where>`, `peel:<where>:<size>`, `no-peel` | `no-peel` for one sticker; about a third of a set |
| Peel where | corner `br` `bl` `tr` `tl`, or edge `r` `l` `t` `b` | `br` |
| Peel size | share of the sticker's shorter side, `0.1` to `0.4` | `0.22` |

For example, `peel:tl:0.3` curls the top-left corner a little further than the default. On round stickers, `0.15` keeps the curl clear of the lettering.

## Requirements

| Needed | Why |
| --- | --- |
| Node with the [Playwright](https://playwright.dev) package | renders the SVG to PNG |
| Chrome or Edge, or Playwright's Chromium | the browser Playwright drives; an installed Chrome or Edge is used first |
| Python 3 with Pillow and numpy | crops, shadow, peel and sheet layout |
| Network access | fonts load from Google Fonts |

> [!IMPORTANT]
> Before the first render, the agent checks what is installed and **asks before installing anything**, listing each missing item, the command and its download size. If you say no, you still get the SVG files, which open in any browser.

One sticker takes 2 to 3 seconds to render (kiss-cut 12 to 13 seconds) and needs about 1 GB of memory at its peak, so a machine with 4 GB of RAM is enough. A set of 14 stickers took about 85 seconds on a 6-core laptop.

## How it works

```text
sticker-mockup/
├── SKILL.md      the steps the agent follows: brief, draw, render, check, deliver
├── finishes/     one file per finish: its SVG layers, ink colours and common mistakes
├── cuts/         one file per cut: border, margin and peel rules
├── templates/    SVG skeletons with slots for the shape, surface, art and top layer
├── scripts/      render.js (SVG to PNG), finish.py (crop, shadow, peel), sheet.py, preview.py
├── references/   the approved examples shown above
└── assets/       the banner at the top of this README
```

1. **Brief.** One subject, up to three words, a finish and a cut.
2. **Draw.** The agent fills a template with the silhouette, the finish's surface layers, and line art and lettering.
3. **Render.** `render.js` renders each SVG at 3× on a transparent background.
4. **Finish.** `finish.py` writes the clean and mockup PNGs, adding the shadow and the curl peel. `sheet.py` lays out sheets.
5. **Check.** The agent looks at every mockup on dark and light backgrounds and fixes loose parts, collisions and wrong directions before showing you anything.
