
"""Rev D: put the new footprints into the project library IR360.pretty under the reference names used on the board."""
import sys, re, os
P=sys.argv[1]; FP='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints'
for ref,lib,name in [('D9','LED_SMD','LED_WS2812B_PLCC4_5.0x5.0mm_P3.2mm'),('U3','Package_TO_SOT_SMD','SOT-23-5'),('R14','Resistor_SMD','R_0805_2012Metric'),('C6','Capacitor_SMD','C_0805_2012Metric'),('C7','Capacitor_SMD','C_0805_2012Metric')]:
    t=open(f'{FP}/{lib}.pretty/{name}.kicad_mod').read()
    t=re.sub(r'^\(footprint "[^"]*"','(footprint "%s"'%ref,t,count=1)
    open(f'{P}/IR360.pretty/{ref}.kicad_mod','w').write(t); print(ref,len(t))
bad=os.path.join(P,'IR360.pretty','.kicad_mod')
if os.path.exists(bad): os.remove(bad); print('removed empty file')
