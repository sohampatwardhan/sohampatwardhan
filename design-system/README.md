# Design system

Colors, fonts and templates I use for slides and diagrams.

## Colors

| Name | Hex | Use |
| --- | --- | --- |
| Navy | `#0B1F4B` | Dark backgrounds, text on light backgrounds, title bars |
| Navy light | `#16316E` | Box fills and panels on navy |
| Paper | `#F7F8FB` | Content slide background |
| Tint | `#E8EEF8` | Pale blue tint for light surfaces |
| Gold | `#FFB400` | Stripes, outlines, subtitles on navy |
| Orange | `#FF7A1A` | Bullets, alerts, the attacker or warning element |

Also in [`tokens.json`](tokens.json).

## Fonts

- **Space Grotesk** for titles and heavy text. It is also the typeface of [sohampatwardhan.github.io](https://sohampatwardhan.github.io). Not for running body text.
- **Inter** for body text.

Both are open fonts under the SIL Open Font License. The files and license texts are in [`fonts/`](fonts/). Install them before using the templates.

## Slides

- The title, section and closing slides are navy with white text and a gold subtitle.
- Content slides are off-white with navy text, a full-width navy title bar with a gold stripe, and orange bullets.
- Diagrams sit on their own opaque navy panel, so they look the same on a light or a dark slide.

## What is here

| Path | What it holds |
| --- | --- |
| [`powerpoint/`](powerpoint/) | PowerPoint template (`.potx`), a sample deck and the scripts that build them |
| [`diagrams/mermaid-config.json`](diagrams/mermaid-config.json) | Mermaid theme in these colors. Render with `mmdc -b "#0B1F4B" -c mermaid-config.json`. |
| [`fonts/`](fonts/) | Space Grotesk and Inter, with their licenses |
| [`tokens.json`](tokens.json) | Colors and fonts in one file |

## Used by

- [heartbeat-guard](https://github.com/sohampatwardhan/heartbeat-guard): Beamer slides. The Beamer palette is defined at the top of `slides/proposal-review.tex`, and the fonts are bundled in `slides/fonts/` so its CI build needs no install.
