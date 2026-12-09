# IR360: an AI-generated IR blaster, from PCB to CAD simulation

The entire project idea and project-specific design were 100% AI-generated.
The device has not been tested on real hardware.

IR360 is a proposed infrared controller built around an ESP32-C3 SuperMini. Eight infrared LEDs
point outward around a circular board. The intended application is an air-conditioner controller
that can transmit in several horizontal directions from one enclosure.

The files cover the electronics and the box around them. There is a routed PCB, an editable
FreeCAD model, manufacturing drawings, an assembly animation and an ESP32-C3 simulator.
Physical assembly and testing remain ahead of this design.

## The electronics

The carrier board is nominally 55 mm across, with an antenna notch and two mounting holes.
The SuperMini sits on two rows of sockets. Its USB-C connection supplies the proposed device.

Two AO3400A MOSFETs, electronic switches, drive four TSAL6400 infrared LEDs each. Both switches
share the same transmit output, so all eight emitters send the same command. Each LED has its
own 56 ohm, 0.5 W resistor. A TSOP38438 infrared receiver provides an input for remote captures.

The circuit source is written in tscircuit and exported to KiCad. The package includes the final
KiCad board and schematic, manufacturing layers called Gerbers, drill files, a component list and
assembly data. A saved report records zero PCB design-rule violations for the enabled checks.
That report does not establish that the electrical design works on a bench.

![KiCad render of the proposed carrier board](../hardware/manufacturing/ir360-3d.png)

The image is a CAD render. Several component models are simplified dimensional envelopes,
so the purchased module, sockets and connector still need a real fit check.

## A box designed around the board

The proposed enclosure has a 78 mm diameter and a 30.4 mm plastic body height. The base has
mounting posts and eight emitter windows. A separate opening exposes the receiver, and another
opening lets the USB cable leave the case. The lid has a locating lip and four screw positions.

Black PETG was selected as the proposed filament for the first print. A small fit coupon is supplied
to check the mounting pitch and hole behavior before printing the complete enclosure.
The fit has only been checked in CAD, and the drawing tolerances are requirements for a future part.

![FreeCAD render of the closed enclosure](../enclosure/evidence/enclosure-assembled.png)

The editable FreeCAD source, STEP solids for other CAD tools and print-oriented STL meshes are
included. Five A3 drawing sheets add dimensions, proposed tolerances, hardware and inspection notes.
One useful distinction is explicit: the lid has 3.4 mm holes in the print model, with instructions to
finish them to 3.6 mm or slightly larger within the stated drawing limits.

The [assembly movie](../enclosure/animation/ir360-assembly.mp4) shows the board lowering into the
base and the lid closing. It was rendered from the CAD model. It is not a recording of physical parts.

## What the simulator actually tested

The Wokwi project runs ESP32-C3 Arduino diagnostic firmware. A virtual remote sends NEC,
a common infrared message format. The firmware captures a command, then the blue replay button
retransmits it. The green button sends a fixed demo message.

The browser tests checked input validation, transmit rate limiting, capture/replay and the button
controls. Twelve checks passed. An independent decoder examined a recorded digital waveform and
found seven complete NEC frames. The simulated carrier measured about 37.99 kHz, with 32.81% duty,
the share of each carrier cycle spent high.

Those tests cover digital behavior. They do not model LED current, optical transmission, heating,
Wi-Fi performance or the AC unit. The demo power and temperature messages are synthetic examples;
actual AC commands still need to come from the original remote and its protocol.

Startup also needs attention. One fresh simulation initially showed the transmit pin high before
sketch setup, while a later restart began low. The real circuit's bias resistors are not modeled in
that diagram. Actual power-up and reset behavior need a scope measurement on the assembled board.

## Open files and the next physical test

The [project README](../README.md) links the circuit, CAD, drawings, STL files, simulator and movie.
It also contains an instruction block for an AI to inspect the project, install missing software from
official sources and regenerate the requested outputs. The [license map](../LICENSES.md) identifies
the hardware, diagnostic software, article text and upstream library terms.

The first physical step is to print the fit coupon and compare it with the actual components.
After assembly, the board needs current-limited power checks, measurements of the transmit output
and a capture from the original AC remote. Only a test with the real AC can establish compatibility
and useful coverage around the room.
