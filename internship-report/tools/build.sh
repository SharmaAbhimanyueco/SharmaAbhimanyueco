#!/bin/bash
# Build the formatted report from the original .docx.
#
# usage: tools/build.sh <original.docx> <content_dir> <workdir>
#
# Runs fix_report.py, renders the result with LibreOffice, reads the page of every contents
# entry and caption back from the PDF (toc_pages.py) and rebuilds until two passes give the
# same page numbers. Writes <workdir>/report.docx, report.pdf and report.pages.json.
#
# Needs python3 with lxml, LibreOffice (soffice) and poppler-utils (pdftotext, pdfinfo).
# DOCX_SKILL, if set, points at the docx skill directory: its merge_runs.py, validate.py and
# soffice.py are then used (run merging is what the published build used).
set -euo pipefail
ORIG=$1; CONTENT=$2; W=$3
TOOLS=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$W"
W=$(cd "$W" && pwd)

# unpack with Python, not unzip (a .docx from elsewhere is untrusted: no symlinks, no absolute paths)
rm -rf "$W/source"
python3 -I -c 'import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' "$ORIG" "$W/source"
if [ -n "${DOCX_SKILL:-}" ]; then
  python3 "$DOCX_SKILL/scripts/merge_runs.py" "$W/source" >/dev/null
fi

one_pass() {   # $1 = pass name, $2 = pages.json or empty
  python3 -I "$TOOLS/fix_report.py" "$W/source" "$W/unpacked" "$CONTENT" ${2:-}
  (cd "$W/unpacked" && rm -f "../$1.docx" && zip -XrDqy "../$1.docx" .)
  zip -d "$W/$1.docx" '*/' >/dev/null 2>&1 || true
  if [ -n "${DOCX_SKILL:-}" ]; then
    python3 "$DOCX_SKILL/scripts/office/validate.py" "$W/$1.docx" --original "$ORIG" | tail -1
    (cd "$W" && timeout 300 python3 "$DOCX_SKILL/scripts/office/soffice.py" --headless --convert-to pdf "$1.docx" >/dev/null 2>&1)
  else
    timeout 300 soffice --headless --convert-to pdf --outdir "$W" "$W/$1.docx" >/dev/null 2>&1
  fi
  python3 -I "$TOOLS/toc_pages.py" "$W/$1.pdf" "$W/toc_targets.json" "$W/$1.pages.json"
}

one_pass pass1 ""
prev=pass1
for n in 2 3 4 5; do
  one_pass pass$n "$W/$prev.pages.json"
  if python3 -I -c 'import sys, json
a, b = (json.load(open(f)) for f in sys.argv[1:3])
sys.exit(0 if all(a[k] == b[k] for k in ("toc", "fig", "tab")) else 1)' "$W/$prev.pages.json" "$W/pass$n.pages.json"; then
    for ext in docx pdf pages.json; do cp "$W/pass$n.$ext" "$W/report.$ext"; done
    echo "page numbers stable after pass $n: $W/report.docx, $W/report.pdf"
    exit 0
  fi
  prev=pass$n
done
echo "page numbers did not settle after 5 passes" >&2
exit 1
