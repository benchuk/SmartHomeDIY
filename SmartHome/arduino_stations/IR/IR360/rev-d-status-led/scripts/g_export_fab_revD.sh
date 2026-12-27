#!/bin/bash
# Step G: regenerate fabrication + assembly outputs for the Rev D KiCad project (run on the Mac).
set -u
export KICAD_DOCUMENTS_HOME=/tmp/ir360kc/docs   # avoids kicad-cli hanging on ~/Documents permission
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
cd "$1"
mkdir -p gerbers assembly bom docs
q(){ timeout 200 "$K" "$@" 2>&1 | grep -v -i fontconfig | tail -2; }
q pcb export gerbers ir360.kicad_pcb --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,F.Paste,B.Paste,Edge.Cuts --subtract-soldermask -o gerbers/
q pcb export drill ir360.kicad_pcb --format excellon --excellon-separate-th --generate-map --map-format svg --generate-report -o gerbers/
q pcb export pos ir360.kicad_pcb --format csv --units mm --smd-only --exclude-dnp -o assembly/smd-placement.csv
q pcb export pos ir360.kicad_pcb --format csv --units mm --exclude-dnp -o assembly/cpl-all-parts.csv
q pcb export svg ir360.kicad_pcb --layers F.Fab,F.Silkscreen,Edge.Cuts --page-size-mode 2 --mode-single -o assembly/assembly-top.svg
q sch export bom ir360.kicad_sch --fields 'Reference,Value,Footprint,MPN,LCSC,${QUANTITY}' --labels 'Designators,Value,Footprint,MPN,LCSC,Qty' --group-by 'Value,Footprint,MPN,LCSC' --sort-field Reference --exclude-dnp -o bom/ir360-revD-bom.csv
q sch export pdf ir360.kicad_sch -o docs/ir360-revD-schematic.pdf
q pcb export pdf ir360.kicad_pcb --layers F.Cu,B.Cu,F.Silkscreen,Edge.Cuts --mode-single -o docs/ir360-revD-board.pdf
python3 - <<'PY'
import zipfile, pathlib
g=pathlib.Path('gerbers')
with zipfile.ZipFile('ir360-revD-fabrication.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(g.iterdir()):
        if f.suffix.lower() in ('.gtl','.gbl','.gtp','.gbp','.gto','.gbo','.gts','.gbs','.gm1','.drl','.gbrjob'): z.write(f,f.name)
print('zip ok', len(zipfile.ZipFile('ir360-revD-fabrication.zip').namelist()), 'files')
PY
