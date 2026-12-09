#!/bin/bash
set -euo pipefail
hardware_dir="$(cd "$(dirname "$0")/.." && pwd)"
cd "$hardware_dir"
kicad_cli="/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
kicad_python="/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
export PYTHONDONTWRITEBYTECODE=1
out="$hardware_dir/manufacturing"
evidence="$hardware_dir/../docs/evidence"
mkdir -p "$out/gerbers" "$out/assembly" "$evidence"
for format in kicad_pcb kicad_sch; do
  if [ "$format" = kicad_pcb ]; then name=ir360.raw; else name=ir360; fi
  bun node_modules/tscircuit/cli.mjs export dist/src/main/circuit.json -f "$format" -o "$out/$name.$format"
done
"$kicad_python" scripts/finish_kicad.py
"$kicad_python" scripts/verify_export.py
"$kicad_cli" pcb drc "$out/ir360.kicad_pcb" --format json --exit-code-violations -o "$evidence/kicad-drc-final.json"
"$kicad_cli" pcb export gerbers "$out/ir360.kicad_pcb" --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,F.Paste,B.Paste,Edge.Cuts --subtract-soldermask -o "$out/gerbers/"
"$kicad_cli" pcb export drill "$out/ir360.kicad_pcb" --format excellon --excellon-separate-th --generate-map --map-format svg --generate-report -o "$out/gerbers/"
"$kicad_cli" pcb export pos "$out/ir360.kicad_pcb" --format csv --units mm --smd-only --exclude-dnp -o "$out/assembly/smd-placement.csv"
"$kicad_cli" pcb export svg "$out/ir360.kicad_pcb" --layers F.Fab,F.Silkscreen,Edge.Cuts --page-size-mode 2 --mode-single -o "$out/assembly/assembly-top.svg"
"$kicad_cli" pcb render "$out/ir360.kicad_pcb" -o "$out/ir360-3d.png" --width 1600 --height 1200 --rotate '35,0,25' --zoom 0.8 --background opaque --quality high
cp build.log "$evidence/tscircuit-build.log"
python3 - <<'PY'
from pathlib import Path
import hashlib,json,zipfile
folder=Path('manufacturing/gerbers')
with zipfile.ZipFile('manufacturing/ir360-revA-fabrication.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(folder.iterdir()):
        if f.suffix.lower() in ('.gbr','.gtl','.gbl','.gtp','.gbp','.gto','.gbo','.gts','.gbs','.gm1','.drl','.gbrjob'): z.write(f,f.name)
files=[Path('manufacturing/ir360.kicad_pcb'),Path('manufacturing/ir360.kicad_sch'),Path('manufacturing/ir360-revA-fabrication.zip')]
Path('../docs/evidence/sha256.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2)+'\n')
PY
