"""
Post-processes the pptxgenjs deck:
  1. embeds the three typefaces (EOT/.fntdata) so the deck renders correctly on machines without them
  2. adds slide transitions
  3. adds entrance animations (fade / wipe) driven by presentation/animations.json

Usage: python presentation/postprocess.py <deck.pptx> <animations.json> <fonts_dir> [--no-fonts]
animations.json = {"<slide number>": {"transition": "fade|push", "steps": [{"trigger": "click|after|with",
                   "effect": "fade|wipe", "names": ["objectName", ...]}]}}
"""
from __future__ import annotations

import json
import re
import shutil
import struct
import sys
import tempfile
import zipfile
from pathlib import Path

from fontTools.ttLib import TTFont

# ------------------------------------------------------------------ EOT (Embedded OpenType) wrapper


def to_eot(ttf_path: Path) -> bytes:
    data = ttf_path.read_bytes()
    f = TTFont(ttf_path)
    os2, head, name = f["OS/2"], f["head"], f["name"]

    def nm(i):
        return (name.getDebugName(i) or "").encode("utf-16-le")

    panose = os2.panose
    pan = bytes([panose.bFamilyType, panose.bSerifStyle, panose.bWeight, panose.bProportion, panose.bContrast,
                 panose.bStrokeVariation, panose.bArmStyle, panose.bLetterForm, panose.bMidline, panose.bXHeight])
    italic = 1 if (os2.fsSelection & 1) else 0
    body = struct.pack("<LLL", len(data), 0x00020001, 0)  # FontDataSize, Version 2.1, Flags (uncompressed)
    body += pan + struct.pack("<BBLHH", 1, italic, os2.usWeightClass, os2.fsType, 0x504C)
    body += struct.pack("<LLLL", os2.ulUnicodeRange1, os2.ulUnicodeRange2, os2.ulUnicodeRange3, os2.ulUnicodeRange4)
    body += struct.pack("<LL", getattr(os2, "ulCodePageRange1", 1), getattr(os2, "ulCodePageRange2", 0))
    body += struct.pack("<LLLLL", head.checkSumAdjustment, 0, 0, 0, 0)
    for i, s in enumerate([nm(1), nm(2), nm(5), nm(4)]):
        body += struct.pack("<HH", 0, len(s)) + s
    body += struct.pack("<HH", 0, 0)  # Padding5, RootStringSize
    total = 4 + len(body) + len(data)
    return struct.pack("<L", total) + body + data


EMBED = {  # typeface -> {style: file}
    "Instrument Serif": {"regular": "InstrumentSerif-Regular.ttf", "italic": "InstrumentSerif-Italic.ttf"},
    "Atkinson Hyperlegible": {"regular": "AtkinsonHyperlegible-Regular.ttf", "bold": "AtkinsonHyperlegible-Bold.ttf",
                              "italic": "AtkinsonHyperlegible-Italic.ttf"},
    "IBM Plex Mono": {"regular": "IBMPlexMono-Regular.ttf"},
}
PITCH = {"Instrument Serif": "18", "Atkinson Hyperlegible": "34", "IBM Plex Mono": "49"}

# ------------------------------------------------------------------ animation XML


class Ids:
    def __init__(self):
        self.n = 2

    def __call__(self):
        self.n += 1
        return self.n


def effect_xml(ids, spid, effect, node_type, grp):
    if effect == "wipe":
        preset, sub, flt, dur = 22, 8, "wipe(left)", 600
    else:
        preset, sub, flt, dur = 10, 0, "fade", 500
    a, b, c = ids(), ids(), ids()
    return (f'<p:par><p:cTn id="{a}" presetID="{preset}" presetClass="entr" presetSubtype="{sub}" fill="hold" grpId="{grp}" nodeType="{node_type}">'
            f'<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
            f'<p:set><p:cBhvr><p:cTn id="{b}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:to><p:strVal val="visible"/></p:to></p:set>'
            f'<p:animEffect transition="in" filter="{flt}"><p:cBhvr><p:cTn id="{c}" dur="{dur}"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
            f'</p:childTnLst></p:cTn></p:par>'), dur


def timing_xml(steps, name_to_id, sp_ids):
    ids = Ids()
    groups = []          # each group = list of (delay, [(spid, effect, nodeType)])
    for st in steps:
        spids = [name_to_id[n] for n in st["names"] if n in name_to_id]
        if not spids:
            continue
        trig = st.get("trigger", "after")
        node = {"click": "clickEffect", "after": "afterEffect", "with": "withEffect"}[trig]
        if trig == "click" or not groups:
            groups.append({"start": "click" if trig == "click" else "auto", "subs": []})
        g = groups[-1]
        if trig == "with" and g["subs"]:
            g["subs"][-1]["items"] += [(s, st.get("effect", "fade"), node) for s in spids]
        else:
            g["subs"].append({"items": [(s, st.get("effect", "fade"), node if i == 0 else "withEffect") for i, s in enumerate(spids)]})
    if not groups:
        return ""
    xml = []
    for g in groups:
        outer = ids()
        cond = '<p:cond delay="indefinite"/>' if g["start"] == "click" else '<p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>'
        inner, t = [], 0
        for sub in g["subs"]:
            pid = ids()
            effs, longest = [], 0
            for spid, eff, node in sub["items"]:
                x, d = effect_xml(ids, spid, eff, node, 0)
                effs.append(x); longest = max(longest, d)
            inner.append(f'<p:par><p:cTn id="{pid}" fill="hold"><p:stCondLst><p:cond delay="{t}"/></p:stCondLst>'
                         f'<p:childTnLst>{"".join(effs)}</p:childTnLst></p:cTn></p:par>')
            t += longest - 200 if longest > 200 else longest
        xml.append(f'<p:par><p:cTn id="{outer}" fill="hold"><p:stCondLst>{cond}</p:stCondLst>'
                   f'<p:childTnLst>{"".join(inner)}</p:childTnLst></p:cTn></p:par>')
    animated = sorted({spid for g in groups for sub in g["subs"] for spid, _, _ in sub["items"]})
    bld = "".join(f'<p:bldP spid="{s}" grpId="0"/>' for s in animated if s in sp_ids)
    return ('<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
            + "".join(xml) +
            '</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
            '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
            '</p:childTnLst></p:cTn></p:par></p:tnLst>' + (f'<p:bldLst>{bld}</p:bldLst>' if bld else "") + '</p:timing>')


TRANS = {"fade": '<p:transition spd="med"><p:fade/></p:transition>',
         "push": '<p:transition spd="med"><p:push dir="u"/></p:transition>',
         "wipe": '<p:transition spd="med"><p:wipe dir="r"/></p:transition>'}


def embed_fonts(tmp, fonts_dir):
    (tmp / "ppt/fonts").mkdir(exist_ok=True)
    rels_p = tmp / "ppt/_rels/presentation.xml.rels"
    rels = rels_p.read_text(encoding="utf-8")
    pres_p = tmp / "ppt/presentation.xml"
    pres = pres_p.read_text(encoding="utf-8")
    n, entries = 0, []
    for face, styles in EMBED.items():
        parts = []
        for style, fn in styles.items():
            n += 1
            (tmp / f"ppt/fonts/font{n}.fntdata").write_bytes(to_eot(fonts_dir / fn))
            rid = f"rIdFont{n}"
            rels = rels.replace("</Relationships>", f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/font" Target="fonts/font{n}.fntdata"/></Relationships>')
            parts.append(f'<p:{style} r:id="{rid}"/>')
        order = {"regular": 0, "bold": 1, "italic": 2, "boldItalic": 3}
        parts.sort(key=lambda p: order[re.match(r"<p:(\w+)", p).group(1)])
        entries.append(f'<p:embeddedFont><p:font typeface="{face}" pitchFamily="{PITCH[face]}" charset="0"/>{"".join(parts)}</p:embeddedFont>')
    rels_p.write_text(rels, encoding="utf-8")
    pres = re.sub(r"(<p:notesSz[^>]*/>)", r"\1<p:embeddedFontLst>" + "".join(entries) + "</p:embeddedFontLst>", pres, count=1)
    pres = pres.replace("<p:presentation ", '<p:presentation embedTrueTypeFonts="1" ', 1)
    pres_p.write_text(pres, encoding="utf-8")
    ct_p = tmp / "[Content_Types].xml"
    ct = ct_p.read_text(encoding="utf-8")
    if 'Extension="fntdata"' not in ct:
        ct = ct.replace("<Default ", '<Default Extension="fntdata" ContentType="application/x-fontdata"/><Default ', 1)
    ct_p.write_text(ct, encoding="utf-8")
    return n


def main(deck, spec_path, fonts_dir, embed=True):
    deck, fonts_dir = Path(deck), Path(fonts_dir)
    spec = json.loads(Path(spec_path).read_text())
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(deck) as z:
        z.extractall(tmp)

    # ---- animations + transitions
    for sl in sorted((tmp / "ppt/slides").glob("slide*.xml")):
        num = re.findall(r"\d+", sl.stem)[0]
        x = sl.read_text(encoding="utf-8")
        cfg = spec.get(num, {})
        name_to_id, sp_ids = {}, set()
        for m in re.finditer(r'<p:(sp|pic|graphicFrame|grpSp)>\s*<p:nv\w+Pr>\s*<p:cNvPr id="(\d+)" name="([^"]*)"', x):
            name_to_id.setdefault(m.group(3), m.group(2))
            if m.group(1) == "sp":
                sp_ids.add(m.group(2))
        add = TRANS.get(cfg.get("transition", "fade"), TRANS["fade"])
        add += timing_xml(cfg.get("steps", []), name_to_id, sp_ids)
        missing = [n for st in cfg.get("steps", []) for n in st["names"] if n not in name_to_id]
        if missing:
            print(f"slide {num}: names not found {missing}")
        if "<p:timing" not in x and "<p:transition" not in x:
            x = x.replace("</p:clrMapOvr>", "</p:clrMapOvr>" + add, 1) if "</p:clrMapOvr>" in x else x.replace("</p:sld>", add + "</p:sld>")
        sl.write_text(x, encoding="utf-8")

    # ---- font embedding
    n = 0
    if embed:
        n = embed_fonts(tmp, fonts_dir)

    out = deck.with_suffix(".tmp.pptx")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        ctf = tmp / "[Content_Types].xml"
        z.write(ctf, "[Content_Types].xml")
        for f in sorted(tmp.rglob("*")):
            if f.is_file() and f != ctf:
                z.write(f, f.relative_to(tmp).as_posix())
    shutil.move(out, deck)
    shutil.rmtree(tmp)
    print(f"post-processed {deck.name}: {n} font files embedded, {len(spec)} slides animated")


if __name__ == "__main__":
    main(*sys.argv[1:4], embed="--no-fonts" not in sys.argv)
