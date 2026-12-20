#!/usr/bin/env python3
"""Merge the per-part notes (work/notes_parts/cN_pK.md) into one notes file per video.

  python3 scripts/assemble_notes.py          # -> notes/01_Snapchat-869955217.md ... notes/05_...

Each part holds 5-second blocks (one row per second), a montage-candidates table and an
"Overall" line. The header of each video's notes comes from notes/_headers/cN.md (written by
hand after reading the parts), so the summary is a real summary, not an automatic one.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = ROOT / "work" / "notes_parts"
OUT = ROOT / "notes"

CLIPS = {
    1: ("Snapchat-869955217", 97.4),
    2: ("Snapchat-459960062", 120.0),
    3: ("Snapchat-1019821053", 120.0),
    4: ("Snapchat-1773086020", 88.1),
    5: ("Snapchat-1092111766", 183.7),
}


def split_part(text):
    """-> (blocks markdown, candidate rows, overall line)"""
    text = re.sub(r"^<!--.*?-->\s*", "", text.strip(), flags=re.S)
    m = re.search(r"^##\s*Montage candidates.*$", text, flags=re.M)
    blocks = text[: m.start()].strip() if m else text
    rest = text[m.end():] if m else ""
    rows = [ln for ln in rest.splitlines() if ln.startswith("|") and not re.match(r"^\|\s*#\s*\|", ln)
            and not re.match(r"^\|[\s\-|:]+\|$", ln)]
    ov = re.search(r"^\*\*Overall.*$", rest, flags=re.M)
    return blocks, rows, (ov.group(0) if ov else "")


def score_of(row):
    cells = [c.strip() for c in row.strip("|").split("|")]
    for c in cells[::-1]:
        m = re.match(r"^(\d+(?:\.\d+)?)\s*(?:/\s*10)?$", c)
        if m:
            return float(m.group(1))
    return 0.0


def main():
    OUT.mkdir(exist_ok=True)
    for n, (name, dur) in CLIPS.items():
        parts = sorted(PARTS.glob(f"c{n}_p*.md"))
        if not parts:
            print(f"c{n}: no parts yet")
            continue
        blocks, cands, overall = [], [], []
        for p in parts:
            b, rows, ov = split_part(p.read_text())
            blocks.append(b)
            cands += rows
            if ov:
                overall.append(ov)
        header_file = OUT / "_headers" / f"c{n}.md"
        header = header_file.read_text().strip() if header_file.exists() else f"# Video {n}: {name}.mp4"
        cands.sort(key=score_of, reverse=True)
        out = [header, "",
               "## Second-by-second notes",
               "Each section is 5 seconds; each row is 1 second. Times are m:ss from the start of the video.",
               "",
               "\n\n".join(blocks), "",
               "## Best moments for the montage",
               "Sorted by score. Source times are seconds into this video.", "",
               "| # | Source time (s) | What happens | Why it's good | Score /10 | Flags |",
               "|---|---|---|---|---|---|"]
        for i, r in enumerate(cands, 1):
            cells = [c.strip() for c in r.strip().strip("|").split("|")]
            if len(cells) >= 6:
                cells[0] = str(i)
            out.append("| " + " | ".join(cells) + " |")
        out += ["", "## Overall", ""] + [o for o in overall] + [""]
        dest = OUT / f"{n:02d}_{name}.md"
        dest.write_text("\n".join(out))
        print(f"c{n}: {len(parts)} parts, {len(cands)} candidates -> {dest.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
