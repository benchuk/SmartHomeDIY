# Rev A validation — 19 October 2026

| Check | Result |
|---|---|
| tscircuit 0.0.2959 build | Passed, one circuit |
| KiCad 10.0.7 DRC | Zero violations |
| KiCad connectivity | Zero unconnected items |
| Raw versus finished pads | All 83 pads match, including nets and drills |
| Raw versus finished tracks and vias | All 317 items match |
| Mounting holes | Two 3.2 mm NPTH holes retained |
| Pin mapping assertions | Passed for module, LED banks, MOSFETs, receiver and C1 |
| SMD placement file | 19 physical SMD parts, virtual test pads excluded |
| Fabrication ZIP | Nine Gerber layers, two drill files and one job file |
| 3D view | Reviewed; custom module, receiver and LED models are envelopes |
| Mac installation | Official KiCad application signature verified |
| tscircuit editor | Local server responds at localhost:3020 |
| Bench, RF, optical tests | Not performed |
| Firmware | Not implemented in this PCB task |

The JSON DRC report records KiCad's enabled and ignored check categories. There are no
project-specific DRC exclusions. Source-build warnings about pin metadata and schematic
conventions remain; the source build exits successfully. ERC and PCB/schematic parity were
not independently certified. Source-to-export pad/net mapping was checked separately.

The fabrication files describe a real routed PCB. They are a prototype package, not evidence
of component sourcing approval, mechanical fit, USB current capability or room coverage.
Follow the prototype acceptance checks in hardware.md before a production order.
