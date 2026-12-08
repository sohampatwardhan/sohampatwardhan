#!/usr/bin/env python3
"""Finish a deck built with layouts.js (pptxgenjs cannot write these itself).

    python3 postprocess.py deck.pptx              # patch deck.pptx in place
    python3 postprocess.py deck.pptx --potx t.potx  # also write a .potx template

What it does, all from ../tokens.json:
  - writes the theme colors and name into the deck's theme
  - gives body placeholders in "Title and Body" and "Two Columns" orange bullets
    and gives bullets on slides the same orange
  - puts the design in the slide master: paper background, title bar with gold stripe,
    title and body text styles (theme fonts, orange bullets); layouts inherit from it,
    dark layouts (Title, Section, Closing) use a navy background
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

SLIDE_W, SLIDE_H = 12191695, 6858000
DARK_LAYOUTS = {"Title", "Section", "Closing"}
BAR_H, STRIPE_H = 1188720, 64008


def _rect(sid: int, name: str, y: int, cy: int, clr: str, x: int = 0) -> str:
    return (
        f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{name}"/><p:cNvSpPr/><p:nvPr userDrawn="1"/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{SLIDE_W - x}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:schemeClr val="{clr}"/></a:solidFill><a:ln><a:noFill/></a:ln></p:spPr>'
        '<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp>'
    )


def _ph(sid: int, name: str, ph: str, x: int, y: int, cx: int, cy: int, anchor: str, prompt: str) -> str:
    return (
        f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{name}"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr>{ph}</p:nvPr></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
        f'<p:txBody><a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" anchor="{anchor}"><a:normAutofit/></a:bodyPr><a:lstStyle/>'
        f'<a:p><a:r><a:rPr lang="en-US"/><a:t>{prompt}</a:t></a:r></a:p></p:txBody></p:sp>'
    )


MASTER_SHAPES = (
    _rect(100, "Title bar", 0, BAR_H, "tx1")
    + _rect(101, "Title stripe", BAR_H - 1, STRIPE_H, "accent1", x=640080)  # starts at the text margin
    + _rect(104, "Footer stripe", 6812280, 45720, "accent1")  # thin gold line along the bottom edge
    + _ph(102, "Title Placeholder", '<p:ph type="title"/>', 640080, 182880, 10911535, 822960, "ctr", "Click to edit title")
    + _ph(103, "Text Placeholder", '<p:ph type="body" idx="1"/>', 640080, 1691640, 10911535, 4480560, "t", "Click to edit text")
)

TITLE_STYLE = (
    '<p:titleStyle><a:lvl1pPr algn="l" defTabSz="914400" rtl="0" eaLnBrk="1" latinLnBrk="0" hangingPunct="1">'
    '<a:spcBef><a:spcPct val="0"/></a:spcBef><a:buNone/>'
    '<a:defRPr sz="3600" b="1" kern="1200"><a:solidFill><a:schemeClr val="bg1"/></a:solidFill>'
    '<a:latin typeface="+mj-lt"/><a:ea typeface="+mj-ea"/><a:cs typeface="+mj-cs"/></a:defRPr></a:lvl1pPr></p:titleStyle>'
)
BODY_SIZES = {1: 2000, 2: 1800, 3: 1600, 4: 1400, 5: 1400, 6: 1400, 7: 1400, 8: 1400, 9: 1400}


def patch_master(xml: str) -> str:
    # background: paper (bg1) on every slide that does not override it
    xml = xml.replace(
        "<p:cSld><p:spTree>",
        '<p:cSld><p:bg><p:bgPr><a:solidFill><a:schemeClr val="bg1"/></a:solidFill><a:effectLst/></p:bgPr></p:bg><p:spTree>',
        1,
    )
    # shared shapes sit right after the group properties, below the slide number
    xml = xml.replace("</p:grpSpPr>", "</p:grpSpPr>" + MASTER_SHAPES, 1)
    xml = re.sub(r"<p:titleStyle>.*?</p:titleStyle>", TITLE_STYLE, xml, count=1, flags=re.S)

    def body(m: re.Match) -> str:
        b = m.group(0)
        for lvl, size in BODY_SIZES.items():
            b = re.sub(
                rf"(<a:lvl{lvl}pPr[^>]*>.*?)(<a:buFont)(.*?<a:defRPr )sz=\"\d+\"",
                rf'\g<1><a:buClr><a:schemeClr val="accent2"/></a:buClr>\g<2>\g<3>sz="{size}"',
                b, count=1, flags=re.S,
            )
        return b

    return re.sub(r"<p:bodyStyle>.*?</p:bodyStyle>", body, xml, count=1, flags=re.S)


def _drop_shape(xml: str, cy: int) -> str:
    """Remove the full-width <p:sp> whose height is cy (layout copies of the master shapes)."""
    pat = re.compile(r'<p:sp>(?:(?!</p:sp>).)*?<a:ext cx="%d" cy="%d"/>(?:(?!</p:sp>).)*?</p:sp>' % (SLIDE_W, cy), re.S)
    return pat.sub("", xml, count=1)


def patch_layout_master(xml: str) -> str:
    """Make layouts inherit the master: content layouts lose their own title bar, dark ones use a background."""
    m = re.search(r'<p:cSld name="([^"]*)"', xml)
    name = m.group(1) if m else ""
    if name in DARK_LAYOUTS:
        xml = _drop_shape(xml, SLIDE_H)
        xml = xml.replace(
            f'<p:cSld name="{name}">',
            f'<p:cSld name="{name}"><p:bg><p:bgPr><a:solidFill><a:schemeClr val="tx1"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>',
            1,
        )
        xml = re.sub(r"<p:sldLayout ", '<p:sldLayout showMasterSp="0" ', xml, count=1)
    elif name in {"Title Only", "Title and Body", "Two Columns", "Diagram"}:
        xml = _drop_shape(xml, BAR_H)
        xml = _drop_shape(xml, STRIPE_H)
    return xml



def patch_slide(xml: str) -> str:
    return xml.replace(
        '<a:buSzPct val="100000"/>',
        '<a:buClr><a:schemeClr val="accent2"/></a:buClr><a:buSzPct val="100000"/>',
    )


def fix(name: str, data: bytes) -> bytes:
    if re.fullmatch(r"ppt/theme/theme\d+\.xml", name):
        return patch_theme(data.decode("utf-8")).encode("utf-8")
    if re.fullmatch(r"ppt/slideLayouts/slideLayout\d+\.xml", name):
        return patch_layout_master(patch_layout(data.decode("utf-8"))).encode("utf-8")
    if name == "ppt/slideMasters/slideMaster1.xml":
        return patch_master(data.decode("utf-8")).encode("utf-8")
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
