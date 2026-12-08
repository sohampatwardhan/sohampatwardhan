#!/usr/bin/env python3
"""Generate the per-tool files from tokens.json, the single source of truth.

    python3 build.py

Writes:
  dist/tokens.css                       CSS custom properties (web)
  dist/sohampatwardhan-beamer.sty       Beamer colors, fonts and title templates (slides)
  diagrams/mermaid-config.json          Mermaid theme (diagrams)

Edit tokens.json, run this, and commit the results. Do not edit the generated
files by hand. The PowerPoint template reads the same colors in
powerpoint/build-template.js (keep that THEME block in step with tokens.json).
"""
import json
from pathlib import Path

ROOT = Path(__file__).parent
tokens = json.loads((ROOT / "tokens.json").read_text())
colors = {name: spec["hex"].lstrip("#").upper() for name, spec in tokens["colors"].items()}
heading = tokens["fonts"]["heading"]
body = tokens["fonts"]["body"]

HEADER = "Generated from tokens.json by build.py. Do not edit by hand."


def write(rel: str, text: str) -> None:
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print("wrote", rel)


# CSS
css = [f"/* {HEADER} */", ":root {"]
for name, hex_ in colors.items():
    css.append(f"  --color-{name}: #{hex_};")
css.append(f'  --font-heading: "{heading["family"]}", {heading["fallback"]};')
css.append(f'  --font-body: "{body["family"]}", {body["fallback"]};')
css.append("}")
write("dist/tokens.css", "\n".join(css) + "\n")

# Beamer style
define = "\n".join(f"\\definecolor{{{name}}}{{HTML}}{{{hex_}}}" for name, hex_ in colors.items())
sty = rf"""% {HEADER}
%
% Usage in a deck (from the folder that holds the .tex file):
%   \def\DSroot{{path/to/design-system/}}   % must end with a slash
%   \usepackage{{\DSroot dist/sohampatwardhan-beamer}}
% Build with xelatex. The deck gets: white title slide on navy via \DStitleframe,
% off-white content slides with a navy title bar and gold stripe, orange bullets.
\NeedsTeXFormat{{LaTeX2e}}
\ProvidesPackage{{sohampatwardhan-beamer}}[2026/12/08 Soham Patwardhan design system]
\providecommand{{\DSroot}}{{design-system/}}
\RequirePackage{{fontspec}}
\RequirePackage{{xcolor}}
\RequirePackage{{graphicx}}
\setsansfont{{{body["family"].replace(" ", "")}}}[Path=\DSroot fonts/,Extension=.otf,UprightFont=*-Regular,BoldFont=*-Bold,ItalicFont=*-Italic,BoldItalicFont=*-BoldItalic]
\newfontfamily\headingfont{{{heading["family"].replace(" ", "")}}}[Path=\DSroot fonts/,Extension=.otf,UprightFont=*-Regular,BoldFont=*-Bold]
\renewcommand{{\familydefault}}{{\sfdefault}}
{define}
\setbeamerfont{{frametitle}}{{family=\headingfont,size=\Large,series=\bfseries}}
\setbeamerfont{{title}}{{family=\headingfont,series=\bfseries}}
\setbeamerfont{{itemize/enumerate body}}{{size=\normalsize}}
\setbeamertemplate{{navigation symbols}}{{}}
\setbeamercolor{{background canvas}}{{bg=paper}}
\setbeamercolor{{normal text}}{{fg=navy,bg=paper}}
\setbeamercolor{{structure}}{{fg=navy}}
\setbeamercolor{{alerted text}}{{fg=orange}}
\setbeamercolor{{title}}{{fg=white,bg=navy}}
\setbeamercolor{{subtitle}}{{fg=gold}}
\setbeamercolor{{frametitle}}{{fg=white,bg=navy}}
\setbeamercolor{{itemize item}}{{fg=orange}}
\setbeamercolor{{itemize subitem}}{{fg=orange}}
\setbeamercolor{{enumerate item}}{{fg=orange}}
\setbeamertemplate{{frametitle}}{{%
  \nointerlineskip
  \begin{{beamercolorbox}}[wd=\paperwidth,ht=1.9em,dp=0.55em,leftskip=1cm]{{frametitle}}
    \usebeamerfont{{frametitle}}\insertframetitle
  \end{{beamercolorbox}}%
  \nointerlineskip
  {{\color{{gold}}\rule{{\paperwidth}}{{3pt}}}}\par
  \vspace{{0.2em}}}}
\setbeamertemplate{{footline}}{{\hfill\scriptsize\color{{navy}}\insertframenumber\hspace{{1em}}\vspace{{0.6em}}}}
% Navy title slide. Fill in \title, \subtitle, \author, \institute and \date first.
\newcommand{{\DStitleframe}}{{%
  {{\setbeamercolor{{background canvas}}{{bg=navy}}%
   \setbeamercolor{{normal text}}{{fg=white,bg=navy}}%
   \setbeamertemplate{{footline}}{{}}%
   \begin{{frame}}[plain]
     \usebeamercolor[fg]{{normal text}}
     \titlepage
   \end{{frame}}}}}}
\endinput
"""
write("dist/sohampatwardhan-beamer.sty", sty)

# Mermaid theme (dark: use with  mmdc -b "<navy>" -c mermaid-config.json)
navy, nl, gold, orange = (f"#{colors[k]}" for k in ("navy", "navylight", "gold", "orange"))
mermaid = {
    "theme": "base",
    "themeVariables": {
        "fontFamily": f'{body["family"]}, sans-serif',
        "background": navy,
        "primaryColor": nl,
        "primaryBorderColor": gold,
        "primaryTextColor": "#FFFFFF",
        "secondaryColor": nl,
        "lineColor": "#FFFFFF",
        "textColor": "#FFFFFF",
        "noteBkgColor": gold,
        "noteBorderColor": orange,
        "noteTextColor": navy,
        "actorBkg": nl,
        "actorBorder": gold,
        "actorTextColor": "#FFFFFF",
        "actorLineColor": "#FFFFFF",
        "signalColor": "#FFFFFF",
        "signalTextColor": "#FFFFFF",
        "labelBoxBkgColor": nl,
        "labelBoxBorderColor": gold,
        "labelTextColor": "#FFFFFF",
        "transitionColor": "#FFFFFF",
        "transitionLabelColor": "#FFFFFF",
        "stateBkg": nl,
        "stateLabelColor": "#FFFFFF",
        "specialStateColor": gold,
        "initialColor": gold,
        "edgeLabelBackground": navy,
    },
}
write("diagrams/mermaid-config.json", json.dumps(mermaid, indent=2) + "\n")
