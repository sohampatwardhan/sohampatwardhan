# Design system

Colors, fonts and templates I use across projects: slides, diagrams, documents and web pages. One source, many outputs.

**[`tokens.json`](tokens.json) is the source of truth.** Everything else is generated from it or follows it. Change a token once, run `python3 build.py`, and every place that uses the system can pick up the change.

## Tokens

| Name | Hex | Use |
| --- | --- | --- |
| `navy` | `#0B1F4B` | Dark backgrounds, text on light backgrounds, title bars |
| `navylight` | `#16316E` | Box fills and panels on navy |
| `paper` | `#F7F8FB` | Content slide background |
| `tint` | `#E8EEF8` | Pale blue tint for light surfaces |
| `gold` | `#FFB400` | Stripes, outlines, subtitles on navy |
| `orange` | `#FF7A1A` | Bullets, alerts, the attacker or warning element |

| Font | Use |
| --- | --- |
| Space Grotesk | Titles and heavy text. Not for running body text. |
| Inter | Body text. |

Both fonts are open fonts under the SIL Open Font License. Files and licenses are in [`fonts/`](fonts/).

## What is here

| Path | What it is | Generated? |
| --- | --- | --- |
| [`tokens.json`](tokens.json) | Colors and fonts | Source |
| [`dist/tokens.css`](dist/tokens.css) | CSS custom properties for web pages | Yes |
| [`dist/sohampatwardhan-beamer.sty`](dist/sohampatwardhan-beamer.sty) | Beamer slides: colors, fonts, title bar, navy title slide | Yes |
| [`diagrams/mermaid-config.json`](diagrams/mermaid-config.json) | Mermaid theme for the light gray diagram panel (`-b "#E4E7ED"`) | Yes |
| [`diagrams/mermaid-config-dark.json`](diagrams/mermaid-config-dark.json) | Mermaid theme for navy panels | Yes |
| [`powerpoint/`](powerpoint/) | PowerPoint template (`.potx`), sample deck, and `layouts.js` for building your own decks on the same layouts | Colors and fonts read from `tokens.json` |
| [`fonts/`](fonts/) | Font files | Source |
| [`build.py`](build.py) | Regenerates the files marked Yes | |

## Using it from any project

Pin to a commit so a later change to the design system does not alter an old project by surprise. Replace `<commit>` with the commit you want, and bump it on purpose when you want the update.

**Get the files** (works in any repo, locally or in CI):

```bash
git clone --depth 1 https://github.com/sohampatwardhan/sohampatwardhan.git .tmp-ds
git -C .tmp-ds fetch --depth 1 origin <commit> && git -C .tmp-ds checkout <commit>
```

Then use `.tmp-ds/design-system/`, and keep it out of Git (add it to `.gitignore`).

**Web page.** Link the variables and use them:

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/sohampatwardhan/sohampatwardhan@<commit>/design-system/dist/tokens.css">
```

```css
body { font-family: var(--font-body); background: var(--color-paper); color: var(--color-navy); }
h1, h2 { font-family: var(--font-heading); }
```

The fonts themselves still need loading: from Google Fonts, or `@font-face` rules pointing at `fonts/`.

**Beamer slides** (build with `xelatex`):

```latex
\documentclass[aspectratio=169,11pt]{beamer}
\def\DSroot{.tmp-ds/design-system/}
\usepackage{\DSroot dist/sohampatwardhan-beamer}
```

Call `\DStitleframe` for the navy title slide. The colors (`navy`, `gold`, ...) are available for TikZ and anything else.

**Mermaid diagrams:**

```bash
mmdc -b "#E4E7ED" -c .tmp-ds/design-system/diagrams/mermaid-config.json -i diagram.mmd -o diagram.pdf
```

The navy background is baked in so a diagram looks right on a light or a dark slide.

**PowerPoint.** Open [`powerpoint/sohampatwardhan-template.potx`](powerpoint/sohampatwardhan-template.potx) and install the fonts first. To generate a deck from code on the same layouts, use `powerpoint/layouts.js` and `powerpoint/postprocess.py` (see [`powerpoint/README.md`](powerpoint/README.md)).

## Changing the system

1. Edit `tokens.json`.
2. `python3 build.py`, then commit the generated files with it.
3. Rebuild the PowerPoint template (`powerpoint/build-template.js`, see [`powerpoint/README.md`](powerpoint/README.md)). It reads the same `tokens.json`.
4. Projects pick up the change when they bump their pinned commit.

## Known gaps

- The personal website ([sohampatwardhan.github.io](https://sohampatwardhan.github.io)) shares the Space Grotesk typeface but not the palette: it is a near-black space theme with indigo glows. Decide whether the site adopts these tokens or the tokens grow a "space" theme.
