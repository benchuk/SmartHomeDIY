import type {} from "tscircuit"
import { Fragment } from "react"

// Rev C: module moved onto a tab at the south (-y) edge so its USB-C sits at the PCB/case edge. Top view: USB faces south. Socketed module, 15.24 mm row spacing.
const modulePins = ["IO21","IO20","IO10","IO9","IO8","IO7","IO6","IO5",
  "IO0","IO1","IO2","IR_RX","IR_TX","V3V3","GND","V5"]
const labels = Object.fromEntries(modulePins.map((name,i) => [`pin${i+1}`,name]))
// Rev C outline (from KiCad): r 27.5 circle + module tab at -y (x +-9.7 to y -34.8) + bumps for the moved D6/D7.
const boardOutline = [
  {x:-14.479,y:-25.390},
  {x:-14.210,y:-24.656},
  {x:-14.190,y:-24.265},
  {x:-14.273,y:-23.882},
  {x:-14.351,y:-23.702},
  {x:-14.574,y:-23.380},
  {x:-14.873,y:-23.127},
  {x:-16.028,y:-22.346},
  {x:-17.436,y:-21.265},
  {x:-18.141,y:-20.667},
  {x:-19.437,y:-19.454},
  {x:-20.080,y:-18.790},
  {x:-21.265,y:-17.436},
  {x:-22.346,y:-16.028},
  {x:-22.872,y:-15.268},
  {x:-23.359,y:-14.511},
  {x:-24.247,y:-12.974},
  {x:-25.054,y:-11.338},
  {x:-25.733,y:-9.698},
  {x:-26.044,y:-8.828},
  {x:-26.560,y:-7.129},
  {x:-26.779,y:-6.257},
  {x:-26.974,y:-5.353},
  {x:-27.263,y:-3.602},
  {x:-27.369,y:-2.683},
  {x:-27.485,y:-0.912},
  {x:-27.485,y:0.912},
  {x:-27.369,y:2.683},
  {x:-27.263,y:3.602},
  {x:-26.974,y:5.353},
  {x:-26.784,y:6.233},
  {x:-26.560,y:7.129},
  {x:-26.044,y:8.828},
  {x:-25.733,y:9.698},
  {x:-25.054,y:11.338},
  {x:-24.658,y:12.174},
  {x:-23.822,y:13.739},
  {x:-23.346,y:14.532},
  {x:-22.360,y:16.008},
  {x:-21.810,y:16.751},
  {x:-20.684,y:18.123},
  {x:-20.063,y:18.808},
  {x:-18.808,y:20.063},
  {x:-18.123,y:20.684},
  {x:-16.751,y:21.810},
  {x:-16.008,y:22.360},
  {x:-14.532,y:23.346},
  {x:-13.739,y:23.822},
  {x:-12.174,y:24.658},
  {x:-11.338,y:25.054},
  {x:-9.698,y:25.733},
  {x:-8.828,y:26.044},
  {x:-7.129,y:26.560},
  {x:-6.233,y:26.784},
  {x:-4.492,y:27.130},
  {x:-3.577,y:27.266},
  {x:-1.811,y:27.440},
  {x:-0.888,y:27.485},
  {x:0.888,y:27.485},
  {x:1.811,y:27.440},
  {x:3.577,y:27.266},
  {x:4.492,y:27.130},
  {x:6.233,y:26.784},
  {x:7.129,y:26.560},
  {x:8.828,y:26.044},
  {x:9.698,y:25.733},
  {x:11.338,y:25.054},
  {x:12.174,y:24.658},
  {x:13.739,y:23.822},
  {x:14.532,y:23.346},
  {x:16.008,y:22.360},
  {x:16.751,y:21.810},
  {x:18.123,y:20.684},
  {x:18.808,y:20.063},
  {x:20.063,y:18.808},
  {x:20.684,y:18.123},
  {x:21.810,y:16.751},
  {x:22.360,y:16.008},
  {x:23.346,y:14.532},
  {x:23.822,y:13.739},
  {x:24.658,y:12.174},
  {x:25.054,y:11.338},
  {x:25.733,y:9.698},
  {x:26.044,y:8.828},
  {x:26.560,y:7.129},
  {x:26.784,y:6.233},
  {x:27.130,y:4.492},
  {x:27.266,y:3.577},
  {x:27.440,y:1.811},
  {x:27.485,y:0.888},
  {x:27.485,y:-0.888},
  {x:27.440,y:-1.811},
  {x:27.266,y:-3.577},
  {x:27.130,y:-4.492},
  {x:26.784,y:-6.233},
  {x:26.560,y:-7.129},
  {x:26.044,y:-8.828},
  {x:25.733,y:-9.698},
  {x:25.054,y:-11.338},
  {x:24.658,y:-12.174},
  {x:23.822,y:-13.739},
  {x:23.346,y:-14.532},
  {x:22.346,y:-16.028},
  {x:21.250,y:-17.455},
  {x:20.063,y:-18.808},
  {x:18.808,y:-20.063},
  {x:17.455,y:-21.250},
  {x:16.028,y:-22.346},
  {x:14.715,y:-23.244},
  {x:14.452,y:-23.534},
  {x:14.273,y:-23.882},
  {x:14.190,y:-24.265},
  {x:14.210,y:-24.656},
  {x:14.500,y:-25.461},
  {x:14.593,y:-26.085},
  {x:14.540,y:-26.626},
  {x:14.327,y:-27.220},
  {x:14.025,y:-27.672},
  {x:13.744,y:-27.952},
  {x:13.496,y:-28.136},
  {x:13.096,y:-28.346},
  {x:10.507,y:-29.419},
  {x:10.333,y:-29.525},
  {x:10.035,y:-29.804},
  {x:9.824,y:-30.152},
  {x:9.714,y:-30.545},
  {x:9.700,y:-33.563},
  {x:9.656,y:-33.905},
  {x:9.496,y:-34.266},
  {x:9.292,y:-34.495},
  {x:8.992,y:-34.691},
  {x:8.805,y:-34.756},
  {x:8.463,y:-34.800},
  {x:-8.463,y:-34.800},
  {x:-8.661,y:-34.784},
  {x:-8.959,y:-34.707},
  {x:-9.224,y:-34.551},
  {x:-9.395,y:-34.392},
  {x:-9.591,y:-34.092},
  {x:-9.656,y:-33.905},
  {x:-9.700,y:-33.563},
  {x:-9.700,y:-30.749},
  {x:-9.755,y:-30.345},
  {x:-9.918,y:-29.971},
  {x:-10.175,y:-29.654},
  {x:-10.507,y:-29.419},
  {x:-13.293,y:-28.254},
  {x:-13.688,y:-27.999},
  {x:-14.025,y:-27.672},
  {x:-14.209,y:-27.424},
  {x:-14.396,y:-27.073},
  {x:-14.500,y:-26.783},
  {x:-14.578,y:-26.393},
  {x:-14.593,y:-26.085},
  {x:-14.554,y:-25.690},
]

const moduleFootprint = <footprint>
  {modulePins.map((_,i)=><platedhole key={i} portHints={[`${i+1}`]} shape="circle"
    pcbX={i<8?-7.62:7.62} pcbY={8.89-(i%8)*2.54} holeDiameter={1} outerDiameter={1.8}/>) }
  <silkscreenrect pcbX={0} pcbY={0} width={18} height={22.5} strokeWidth={0.15}/>
  <silkscreentext text="U1 USB" pcbX={0} pcbY={-10} fontSize={0.9}/>
  <silkscreentext text="ANTENNA" pcbX={0} pcbY={10} fontSize={0.8}/>
</footprint>

const ledFootprint = <footprint>
  <platedhole portHints={["2","cathode"]} shape="circle" pcbX={-1.27} pcbY={0} holeDiameter={0.9} outerDiameter={1.8}/>
  <platedhole portHints={["1","anode"]} shape="circle" pcbX={1.27} pcbY={0} holeDiameter={0.9} outerDiameter={1.8}/>
  <silkscreenpath route={[{x:-2.5,y:1.5},{x:-2.5,y:6.5},{x:2.5,y:6.5},{x:2.5,y:1.5}]} strokeWidth={0.15}/>
  <silkscreentext text="K" pcbX={-2.6} pcbY={-1.4} fontSize={0.8}/>
</footprint>

const fetFootprint = <footprint>
  <smtpad portHints={["1","gate"]} shape="rect" pcbX={-0.95} pcbY={-1} width={0.6} height={1}/>
  <smtpad portHints={["2","source"]} shape="rect" pcbX={0.95} pcbY={-1} width={0.6} height={1}/>
  <smtpad portHints={["3","drain"]} shape="rect" pcbX={0} pcbY={1} width={0.6} height={1}/>
  <silkscreenpath route={[{x:-1.5,y:-0.35},{x:-1.5,y:0.35},{x:1.5,y:0.35},{x:1.5,y:-0.35}]} strokeWidth={0.15}/>
  <silkscreentext text="{NAME}" pcbX={0} pcbY={2.3} fontSize={0.9}/>
</footprint>

export default () => <board title="ESP32 IR 360 - Rev C" outline={boardOutline}
  width={55} height={55} thickness={1.6} layers={2} solderMaskColor="black"
  minTraceWidth={0.3} nominalTraceWidth={0.5}
  autorouter={{local:true,traceClearance:0.5,allowViaInPad:false}}
  {...{minTraceWidth:0.3,minTraceToPadEdgeClearance:0.25,
    minPadEdgeToPadEdgeClearance:0.25,minBoardEdgeClearance:0.5,
    minViaHoleDiameter:0.4,minViaPadDiameter:0.8,minViaEdgeToPadEdgeClearance:0.35}}
  pcbStyle={{viaPadDiameter:0.8,viaHoleDiameter:0.4}}
  schTraceAutoLabelEnabled schMaxTraceDistance={4}>
  <keepout shape="rect" pcbX={0} pcbY={-14.15} width={10} height={8.7} layers={["top","bottom"]}/>
  <chip name="U1" manufacturerPartNumber="ESP32-C3-SuperMini" footprint={moduleFootprint}
    pinLabels={labels} pcbX={0} pcbY={-24.05} schX={0} schY={0} schWidth={5} schHeight={9}
    schPinArrangement={{leftSide:{direction:"top-to-bottom",pins:[1,2,3,4,5,6,7,8]},rightSide:{direction:"top-to-bottom",pins:[9,10,11,12,13,14,15,16]}}}
    noConnect={["IO21","IO20","IO10","IO9","IO8","IO7","IO6","IO5","IO0","IO1","IO2"]}/>
  <trace from="U1.V5" to="net.V5" width={0.5}/>
  <trace from="U1.GND" to="net.GND" width={0.5}/>
  <trace from="U1.V3V3" to="net.V3V3"/>
  <trace from="U1.IR_TX" to="net.IR_TX"/>
  <trace from="U1.IR_RX" to="net.IR_RX"/>
  {Array.from({length:8},(_,i)=>{
    const deg=22.5+45*i, a=deg*Math.PI/180
    const y=23*Math.sin(a), x=23*Math.cos(a)+(y>20?Math.sign(Math.cos(a))*1.2:0)
    let rx=18*Math.cos(a), ry=18*Math.sin(a)
    if(y>20){rx=Math.sign(x)*12;ry=17}
    // Rev C: D6/D7 pushed out to r 28.8 to clear the module headers; R6/R7 moved beside the headers
    let lx=x, ly=y, rrot=deg
    if(i===5||i===6){lx=28.8*Math.cos(a); ly=28.8*Math.sin(a); rx=i===5?-12:12; ry=-17.5; rrot=90}
    const bank=i<4?"DRAIN_A":"DRAIN_B"
    return <Fragment key={i}>
      <led name={`D${i+1}`} manufacturerPartNumber="TSAL6400" footprint={ledFootprint}
        pcbX={lx} pcbY={ly} pcbRotation={deg-90} schX={13+(i%4)*5} schY={i<4?7:-2}/>
      <resistor name={`R${i+1}`} resistance="56" footprint="1210"
        manufacturerPartNumber="RC1210FR-0756RL" pcbX={rx} pcbY={ry} pcbRotation={rrot}
        schX={13+(i%4)*5} schY={i<4?10:1}/>
      <trace from={`R${i+1}.pin1`} to="net.V5" width={0.5}/>
      <trace from={`R${i+1}.pin2`} to={`D${i+1}.anode`} width={0.5}/>
      <trace from={`D${i+1}.cathode`} to={`net.${bank}`} width={0.5}/>
    </Fragment>
  })}
  {[0,1].map(i=><Fragment key={i}>
    <chip name={`Q${i+1}`} pinLabels={{pin1:"gate",pin2:"source",pin3:"drain"}}
      manufacturerPartNumber="AO3400A" footprint={fetFootprint}
      pcbX={i===0?-13:13} pcbY={-5} schX={13+i*10} schY={-8}/>
    <resistor name={`R${9+i}`} resistance="100" footprint="0805"
      pcbX={i===0?-12:12} pcbY={-9} schX={10+i*10} schY={-8}/>
    <resistor name={`R${11+i}`} resistance="100k" footprint="0805"
      pcbX={i===0?-12:12} pcbY={-12} schX={13+i*10} schY={-11}/>
    <trace from={`Q${i+1}.drain`} to={`net.DRAIN_${i===0?"A":"B"}`} width={0.5}/>
    <trace from={`Q${i+1}.source`} to="net.GND" width={0.5}/>
    <trace from={`R${9+i}.pin1`} to="net.IR_TX"/>
    <trace from={`R${9+i}.pin2`} to={`Q${i+1}.gate`}/>
    <trace from={`R${11+i}.pin1`} to={`Q${i+1}.gate`}/>
    <trace from={`R${11+i}.pin2`} to="net.GND"/>
  </Fragment>)}
  {/* Rev B: receiver group moved to the right board edge, out of the USB-C plug path; U2 faces +x */}
  <chip name="U2" manufacturerPartNumber="TSOP38438" pcbX={22.5} pcbY={0} pcbRotation={90}
    schX={-12} schY={-7} pinLabels={{pin1:"OUT",pin2:"GND",pin3:"VS"}}
    footprint={<footprint>
      {[1,2,3].map(p=><platedhole key={p} portHints={[`${p}`]} shape="circle"
        pcbX={(p-2)*2.54} pcbY={0} holeDiameter={0.9} outerDiameter={1.8}/>)}
      <silkscreenrect pcbX={0} pcbY={-1.5} width={6.8} height={4.8} strokeWidth={0.15}/>
      <silkscreentext text="U2 LENS" pcbX={0} pcbY={-4.7} fontSize={0.8}/>
    </footprint>}/>
  <resistor name="R13" resistance="100" footprint="0805" pcbX={18.9} pcbY={4.34} schX={-12} schY={-3}/>
  <trace from="R13.pin1" to="net.V3V3"/>
  <trace from="R13.pin2" to="U2.VS"/>
  <trace from="U2.OUT" to="net.IR_RX"/>
  <trace from="U2.GND" to="net.GND"/>
  <capacitor name="C1" capacitance="220uF" polarized maxVoltageRating="10V" manufacturerPartNumber="EEU-FR1A221"
    pcbX={-17} pcbY={-13} schX={-9} schY={6}
    footprint={<footprint>
      <platedhole portHints={["1"]} shape="circle" pcbX={-1.25} pcbY={0} holeDiameter={0.9} outerDiameter={1.8}/>
      <platedhole portHints={["2"]} shape="circle" pcbX={1.25} pcbY={0} holeDiameter={0.9} outerDiameter={1.8}/>
      <silkscreencircle pcbX={0} pcbY={0} radius={3.3} strokeWidth={0.15}/>
      <silkscreentext text="+" pcbX={-3} pcbY={-2.5} fontSize={1}/>
    </footprint>}/>
  <capacitor name="C2" manufacturerPartNumber="GRM21BR61A106KE19L" maxVoltageRating="10V" capacitance="10uF" footprint="0805" pcbX={5} pcbY={-8} schX={-13} schY={6}/>
  <capacitor name="C3" manufacturerPartNumber="GRM21BR71C104KA01L" maxVoltageRating="16V" maxDecouplingTraceLength={20} capacitance="100nF" footprint="0805" pcbX={8.6} pcbY={-10.6} schX={-17} schY={6}/>
  {["C1","C2","C3"].map(n=><Fragment key={n}>
    <trace from={`${n}.pin1`} to="net.V5" width={0.5}/>
    <trace from={`${n}.pin2`} to="net.GND" width={0.5}/>
  </Fragment>)}
  <capacitor name="C4" manufacturerPartNumber="GRM21BR61A475KA73L" maxVoltageRating="10V" capacitance="4.7uF" maxDecouplingTraceLength={15} footprint="0805" pcbX={22.5} pcbY={-4.8} schX={-17} schY={-7}/>
  <capacitor name="C5" manufacturerPartNumber="GRM21BR71C104KA01L" maxVoltageRating="16V" capacitance="100nF" maxDecouplingTraceLength={8} footprint="0805" pcbX={22.5} pcbY={4.74} schX={-21} schY={-7}/>
  {["C4","C5"].map(n=><Fragment key={n}>
    <trace from={`${n}.pin1`} to="U2.VS"/>
    <trace from={`${n}.pin2`} to="net.GND"/>
  </Fragment>)}
  {[[-17,0],[17,0]].map(([x,y],i)=><hole key={i} name={`H${i+1}`} pcbX={x} pcbY={y} diameter={3.2}/>)}
  {["V5","GND","IR_TX","IR_RX"].map((net,i)=><Fragment key={net}>
    <testpoint name={`TP${i+1}`} pcbX={-4.5+i*3} pcbY={-1} layer="bottom"
      footprintVariant="pad" padDiameter={1.5} schX={-9-i*4} schY={12}/>
    <trace from={`TP${i+1}.pin1`} to={`net.${net}`}/>
  </Fragment>)}
  <silkscreentext text="IR 360" pcbX={0} pcbY={0} fontSize={1.8}/>
  <silkscreentext text="REV C - 5V USB" pcbX={0} pcbY={-4} fontSize={0.85}/>
  <silkscreentext text="BEND LEDs OUTWARD" pcbX={0} pcbY={-6} fontSize={0.75}/>
</board>
