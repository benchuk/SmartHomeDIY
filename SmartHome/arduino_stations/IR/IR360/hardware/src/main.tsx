import type {} from "tscircuit"
import { Fragment } from "react"

// Top view: USB faces south; antenna faces north. Socketed module, 15.24 mm row spacing.
const modulePins = ["IO21","IO20","IO10","IO9","IO8","IO7","IO6","IO5",
  "IO0","IO1","IO2","IR_RX","IR_TX","V3V3","GND","V5"]
const labels = Object.fromEntries(modulePins.map((name,i) => [`pin${i+1}`,name]))
// Follow the outer circle from the upper-left lip clockwise to the upper-right lip.
const boardOutline = [
  ...Array.from({length:181},(_,i)=>{
    const a=Math.PI-Math.acos(6/27.5)+i*(Math.PI+2*Math.acos(6/27.5))/180
    return {x:27.5*Math.cos(a), y:27.5*Math.sin(a)}
  }),
  {x:6,y:10.5},{x:-6,y:10.5},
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

export default () => <board title="ESP32 IR 360 - Rev A" outline={boardOutline}
  width={55} height={55} thickness={1.6} layers={2} solderMaskColor="black"
  minTraceWidth={0.3} nominalTraceWidth={0.5}
  autorouter={{local:true,traceClearance:0.5,allowViaInPad:false}}
  {...{minTraceWidth:0.3,minTraceToPadEdgeClearance:0.25,
    minPadEdgeToPadEdgeClearance:0.25,minBoardEdgeClearance:0.5,
    minViaHoleDiameter:0.4,minViaPadDiameter:0.8,minViaEdgeToPadEdgeClearance:0.35}}
  pcbStyle={{viaPadDiameter:0.8,viaHoleDiameter:0.4}}
  schTraceAutoLabelEnabled schMaxTraceDistance={4}>
  <keepout shape="rect" pcbX={0} pcbY={20} width={12.6} height={21} layers={["top","bottom"]}/>
  <chip name="U1" manufacturerPartNumber="ESP32-C3-SuperMini" footprint={moduleFootprint}
    pinLabels={labels} pcbX={0} pcbY={4} schX={0} schY={0} schWidth={5} schHeight={9}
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
    const bank=i<4?"DRAIN_A":"DRAIN_B"
    return <Fragment key={i}>
      <led name={`D${i+1}`} manufacturerPartNumber="TSAL6400" footprint={ledFootprint}
        pcbX={x} pcbY={y} pcbRotation={deg-90} schX={13+(i%4)*5} schY={i<4?7:-2}/>
      <resistor name={`R${i+1}`} resistance="56" footprint="1210"
        manufacturerPartNumber="RC1210FR-0756RL" pcbX={rx} pcbY={ry} pcbRotation={deg}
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
  <chip name="U2" manufacturerPartNumber="TSOP38438" pcbX={0} pcbY={-21}
    schX={-12} schY={-7} pinLabels={{pin1:"OUT",pin2:"GND",pin3:"VS"}}
    footprint={<footprint>
      {[1,2,3].map(p=><platedhole key={p} portHints={[`${p}`]} shape="circle"
        pcbX={(p-2)*2.54} pcbY={0} holeDiameter={0.9} outerDiameter={1.8}/>)}
      <silkscreenrect pcbX={0} pcbY={-1.5} width={6.8} height={4.8} strokeWidth={0.15}/>
      <silkscreentext text="U2 LENS" pcbX={0} pcbY={-4.7} fontSize={0.8}/>
    </footprint>}/>
  <resistor name="R13" resistance="100" footprint="0805" pcbX={-2.2} pcbY={-16.5} schX={-12} schY={-3}/>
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
  <capacitor name="C3" manufacturerPartNumber="GRM21BR71C104KA01L" maxVoltageRating="16V" maxDecouplingTraceLength={20} capacitance="100nF" footprint="0805" pcbX={5} pcbY={-11} schX={-17} schY={6}/>
  {["C1","C2","C3"].map(n=><Fragment key={n}>
    <trace from={`${n}.pin1`} to="net.V5" width={0.5}/>
    <trace from={`${n}.pin2`} to="net.GND" width={0.5}/>
  </Fragment>)}
  <capacitor name="C4" manufacturerPartNumber="GRM21BR61A475KA73L" maxVoltageRating="10V" capacitance="4.7uF" maxDecouplingTraceLength={15} footprint="0805" pcbX={-2.2} pcbY={-19} schX={-17} schY={-7}/>
  <capacitor name="C5" manufacturerPartNumber="GRM21BR71C104KA01L" maxVoltageRating="16V" capacitance="100nF" maxDecouplingTraceLength={8} footprint="0805" pcbX={3.7} pcbY={-18.6} schX={-21} schY={-7}/>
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
  <silkscreentext text="REV A - 5V USB" pcbX={0} pcbY={-4} fontSize={0.85}/>
  <silkscreentext text="BEND LEDs OUTWARD" pcbX={0} pcbY={-6} fontSize={0.75}/>
</board>
