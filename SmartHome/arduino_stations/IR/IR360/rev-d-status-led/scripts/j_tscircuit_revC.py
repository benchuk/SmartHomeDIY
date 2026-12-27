
import json,re,os
src='/workspace/ir360-review/rev-b-tsop-move/tscircuit-revB/main.tsx'; dst='/workspace/ir360-review/rev-c-usb-edge/tscircuit-revC/main.tsx'
os.makedirs(os.path.dirname(dst),exist_ok=True)
t=open(src).read()
g=json.load(open('/workspace/ir360-review/rev-c-usb-edge/stages/revC_geometry.json'))
pts=',\n  '.join('{x:%.3f,y:%.3f}'%(x,y) for x,y in g['outline_board'])
t=re.sub(r'// Follow the outer circle.*?\n\]\n','// Rev C outline (from KiCad): r 27.5 circle + module tab at -y (x +-9.7 to y -34.8) + bumps for the moved D6/D7.\nconst boardOutline = [\n  '+pts+',\n]\n',t,count=1,flags=re.S)
t=t.replace('// Top view: USB faces south; antenna faces north.','// Rev C: module moved onto a tab at the south (-y) edge so its USB-C sits at the PCB/case edge. Top view: USB faces south.')
t=t.replace('title="ESP32 IR 360 - Rev A"','title="ESP32 IR 360 - Rev C"')
t=t.replace('<keepout shape="rect" pcbX={0} pcbY={20} width={12.6} height={21} layers={["top","bottom"]}/>','<keepout shape="rect" pcbX={0} pcbY={-14.15} width={10} height={8.7} layers={["top","bottom"]}/>')
t=t.replace('pinLabels={labels} pcbX={0} pcbY={4}','pinLabels={labels} pcbX={0} pcbY={-24.05}')
t=t.replace('''    if(y>20){rx=Math.sign(x)*12;ry=17}''','''    if(y>20){rx=Math.sign(x)*12;ry=17}
    // Rev C: D6/D7 pushed out to r 28.8 to clear the module headers; R6/R7 moved beside the headers
    let lx=x, ly=y, rrot=deg
    if(i===5||i===6){lx=28.8*Math.cos(a); ly=28.8*Math.sin(a); rx=i===5?-12:12; ry=-17.5; rrot=90}''')
t=t.replace('pcbX={x} pcbY={y} pcbRotation={deg-90}','pcbX={lx} pcbY={ly} pcbRotation={deg-90}')
t=t.replace('pcbX={rx} pcbY={ry} pcbRotation={deg}','pcbX={rx} pcbY={ry} pcbRotation={rrot}')
t=t.replace('footprint="0805" pcbX={5} pcbY={-11}','footprint="0805" pcbX={8.6} pcbY={-10.6}')
t=t.replace('text="REV A - 5V USB"','text="REV C - 5V USB"')
open(dst,'w').write(t)
for k in ['pcbY={-24.05}','Rev C','pcbX={8.6}','rrot=90','pcbY={-14.15}']: print(k, k in t)
