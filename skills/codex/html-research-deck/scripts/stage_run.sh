#!/bin/bash
# stage_run.sh SCRIPT.py [args] : runs a drawing or build script of this folder with the drawing tools; isolated (-I), because it may read downloaded structures
D="$(cd "$(dirname "$0")/.." && pwd)"; S="$1"; shift; cd "$D" && exec uv run --no-project --with moderngl,scipy,scikit-image,gemmi,shapely,pillow,numpy python -I -c "import sys,runpy; sys.path[:0]=['$D/src','$D/kit']; sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0],run_name='__main__')" "$S" "$@"
