#!/usr/bin/env python3
"""Finish a deck built with layouts.js (pptxgenjs cannot write these itself).

    python3 postprocess.py deck.pptx              # patch deck.pptx in place
    python3 postprocess.py deck.pptx --potx t.potx  # also write a .potx template

What it does, all from ../tokens.json:
  - writes the theme colors and name into the deck's theme
  - gives body placeholders in "Title and Body" and "Two Columns" orange bullets
    and gives bullets on slides the same orange
  - with --potx, writes a copy marked as a template
"""
import argparse
import json
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "tokens.json").read_text())
PPT = TOKENS["powerpoint"]
BULLET_LAYOUTS = {"Title and Body", "Two Columns"}


def theme_colors() -> dict:
    colors = {}
    for slot, name in PPT["slots"].items():
        colors[slot] = TOKENS["colors"][name]["hex"].lstrip("#").upper()
    for slot, hex_ in PPT["extraColors"].items():
        colors[slot] = hex_.lstrip("#").upper()
    return colors


ORDER = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"]


def patch_theme(xml: str) -> str:
    colors = theme_colors()
    scheme = f'<a:clrScheme name="{PPT["themeName"]}">' + "".join(
        f'<a:{k}><a:srgbClr val="{colors[k]}"/></a:{k}>' for k in ORDER
    ) + "</a:clrScheme>"
    xml = re.sub(r"<a:clrScheme .*?</a:clrScheme>", scheme, xml, count=1, flags=re.S)
    xml = re.sub(r'(<a:theme [^>]*?name=")[^"]*(")', rf"\g<1>{PPT['themeName']}\g<2>", xml, count=1)
    return xml


LSTSTYLE = (
    "<a:lstStyle>"
    '<a:lvl1pPr marL="342900" indent="-342900" algn="l">'
    '<a:buClr><a:schemeClr val="accent2"/></a:buClr><a:buFont typeface="Arial"/><a:buChar char="&#x2022;"/>'
    '<a:defRPr lang="en-US" sz="2000" dirty="0"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill></a:defRPr></a:lvl1pPr>'
    '<a:lvl2pPr marL="685800" indent="-342900" algn="l">'
    '<a:buClr><a:schemeClr val="accent2"/></a:buClr><a:buFont typeface="Arial"/><a:buChar char="&#x2013;"/>'
    '<a:defRPr lang="en-US" sz="1800" dirty="0"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill></a:defRPr></a:lvl2pPr>'
    "</a:lstStyle>"
)
BODY_SP = re.compile(r'(<p:sp>(?:(?!</p:sp>).)*?type="body"(?:(?!</p:sp>).)*?)<a:lstStyle>.*?</a:lstStyle>', re.S)


def patch_layout(xml: str) -> str:
    m = re.search(r'<p:cSld name="([^"]*)"', xml)
    if not m or m.group(1) not in BULLET_LAYOUTS:
        return xml
    return BODY_SP.sub(lambda mm: mm.group(1) + LSTSTYLE, xml)


def patch_slide(xml: str) -> str:
    return xml.replace(
        '<a:buSzPct val="100000"/>',
        '<a:buClr><a:schemeClr val="accent2"/></a:buClr><a:buSzPct val="100000"/>',
    )


def fix(name: str, data: bytes) -> bytes:
    if re.fullmatch(r"ppt/theme/theme\d+\.xml", name):
        return patch_theme(data.decode("utf-8")).encode("utf-8")
    if re.fullmatch(r"ppt/slideLayouts/slideLayout\d+\.xml", name):
        return patch_layout(data.decode("utf-8")).encode("utf-8")
    if re.fullmatch(r"ppt/slides/slide\d+\.xml", name):
        return patch_slide(data.decode("utf-8")).encode("utf-8")
    return data


def as_template(name: str, data: bytes) -> bytes:
    if name == "[Content_Types].xml":
        return data.decode("utf-8").replace(
            "application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml",
            "application/vnd.openxmlformats-officedocument.presentationml.template.main+xml",
        ).encode("utf-8")
    return data


def rewrite(src: Path, dst: Path, fn) -> None:
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
        # content types first; skip folder entries, which some cloud services reject
        names = sorted((n for n in zin.namelist() if not n.endswith("/")), key=lambda n: n != "[Content_Types].xml")
        for n in names:
            zout.writestr(n, fn(n, zin.read(n)))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("deck", type=Path)
    ap.add_argument("--potx", type=Path, help="also write a .potx template here")
    args = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        patched = Path(tmp) / "patched.pptx"
        rewrite(args.deck, patched, fix)
        shutil.copyfile(patched, args.deck)
        print("patched", args.deck)
        if args.potx:
            rewrite(patched, args.potx, as_template)
            print("wrote", args.potx)


if __name__ == "__main__":
    main()
