#!/bin/bash
# stage_pdf.sh OUTDIR NAME : vector PDF, one page per slide
D="$(cd "$1" && pwd)"; N=$2; C="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"; [ -x "$C" ] || C="$(command -v google-chrome || command -v google-chrome-stable || command -v chromium || command -v chromium-browser)"; [ -n "$C" ] || { echo "Chrome not found (set CHROME=...)" >&2; exit 1; }; U=$(mktemp -d); rm -f "$D/$N.pdf"
"$C" --headless=new --no-first-run --user-data-dir="$U" --no-pdf-header-footer --virtual-time-budget=5000 --print-to-pdf="$D/$N.pdf" "file://$D/$N-print.html" >/dev/null 2>&1 & p=$!; for i in $(seq 100); do sleep .5; [ -s "$D/$N.pdf" ] && break; done; sleep 1; kill $p 2>/dev/null; wait $p 2>/dev/null; rm -rf "$U"; pdfinfo "$D/$N.pdf" | grep Pages
