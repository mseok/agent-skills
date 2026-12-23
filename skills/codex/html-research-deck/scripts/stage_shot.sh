#!/bin/bash
# stage_shot.sh OUTDIR NAME [stops...] : PNG of each slide from the live page into OUTDIR/out, two at a time. A stop like 1.5 is the middle of the move from slide 1 to 2.
D="$(cd "$1" && pwd)"; N=$2; shift 2; mkdir -p "$D/out"; C="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"; [ -x "$C" ] || C="$(command -v google-chrome || command -v google-chrome-stable || command -v chromium || command -v chromium-browser)"; [ -n "$C" ] || { echo "Chrome not found (set CHROME=...)" >&2; exit 1; }
[ $# -eq 0 ] && set -- $(/bin/ls "$D/slides" | sed -n "s/^$N-\([0-9]*\)\.svg$/\1/p" | sort -n); export D N C
one(){ U=$(mktemp -d); O="$D/out/$N-$1.png"; rm -f "$O"; case $1 in *.*) Q="?mid=$1";; *) Q="?still#$1";; esac; "$C" --headless=new --hide-scrollbars --no-first-run --user-data-dir="$U" --window-size=1920,1080 --virtual-time-budget=3000 --screenshot="$O" "file://$D/$N.html$Q" >/dev/null 2>&1 & p=$!; for i in $(seq 60); do sleep .5; [ -s "$O" ] && break; done; sleep .4; kill $p 2>/dev/null; wait $p 2>/dev/null; rm -rf "$U"; [ -s "$O" ] && echo "$O" || echo "no render: $1"; }
export -f one; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one {}'
