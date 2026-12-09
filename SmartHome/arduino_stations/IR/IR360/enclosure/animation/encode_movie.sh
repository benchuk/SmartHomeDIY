#!/bin/bash
set -euo pipefail
animation_dir="$(cd "$(dirname "$0")" && pwd)"
font='/System/Library/Fonts/Supplemental/Arial.ttf'
filter="drawbox=x=0:y=ih-88:w=iw:h=88:color=white@0.97:t=fill,drawtext=fontfile=$font:text='IR360  |  CAD assembly':x=40:y=28:fontsize=26:fontcolor=0x243447,drawtext=fontfile=$font:text='1. Lower the PCB onto the mounting posts':x=40:y=h-58:fontsize=27:fontcolor=0x243447:enable='lt(t,6)',drawtext=fontfile=$font:text='2. Position the lid':x=40:y=h-58:fontsize=27:fontcolor=0x243447:enable='gte(t,6)*lt(t,9)',drawtext=fontfile=$font:text='3. Close the lid':x=40:y=h-58:fontsize=27:fontcolor=0x243447:enable='gte(t,9)*lt(t,12.3)',drawtext=fontfile=$font:text='Assembly complete':x=40:y=h-58:fontsize=27:fontcolor=0x243447:enable='gte(t,12.3)'"
ffmpeg -hide_banner -loglevel warning -y -framerate 24 -i "$animation_dir/frames/frame-%04d.png" -vf "$filter" -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -movflags +faststart "$animation_dir/ir360-assembly.mp4"
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,nb_frames,r_frame_rate -of json "$animation_dir/ir360-assembly.mp4" > "$animation_dir/video-validation.json"
python3 - "$animation_dir" <<'PY'
import sys,json,shutil,hashlib
from pathlib import Path
folder=Path(sys.argv[1]);v=json.loads((folder/'video-validation.json').read_text())
assert len(v['streams'])==1 and v['streams'][0]['codec_name']=='h264'
assert int(v['streams'][0]['nb_frames'])==336 and abs(float(v['format']['duration'])-14)<.05
source=folder/'ir360-assembly.mp4';target=Path.home()/'Desktop/ir360-assembly.mp4'
if target.exists() and target.read_bytes()!=source.read_bytes():raise RuntimeError('A different Desktop movie already exists')
shutil.copy2(source,target)
(folder/'desktop-movie.json').write_text(json.dumps({'path':str(target),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),**v},indent=2)+'\n')
print('14-second assembly movie saved to Desktop.')
PY
