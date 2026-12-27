# IR360 Rev C: USB-C opening moved to the very edge

Date: 16 December 2026. Folder: `rev-c-usb-edge/` (new, next to `rev-b-tsop-move/`).

All work was done on copies. Ben's original repo and files were not changed, nothing was deployed or published, and no PCB was ordered.

## 1. Ben's feedback

Ben reported that the USB-C cable "does not really go in". He asked:

> "Put the USB-C opening right at the very edge, so the cable stays outside and the USB-C socket sits exactly on the case opening."
>
> "This should reposition the board and move it to the other edge."

### Why the cable couldn't go in before

- The carrier PCB is a 55 mm disc (radius 27.5 mm). It sits inside a case with an outer diameter of 78 mm (wall inner radius 37 mm, outer radius 39 mm).
- In Rev B the SuperMini was in the centre of the board: U1 at board (0, 4), USB-C pointing toward −y. Its receptacle face was at about y −8.6, around 28 mm behind the inner wall.
- The −y wall had only a cable slot, open at the top (14 × 8 mm, z 20–28). The plug had to go deep into the case to reach the port, so a normal straight cable couldn't reach it properly.

## 2. Options considered

| Option | Result |
|---|---|
| Move the module forward on the same footprint with no outline change | Not possible. The PCB edge is 9–10 mm from the inner wall, so the receptacle can't reach the wall unless the PCB extends outward. |
| **−y edge, rotation 0°, new PCB tab (chosen)** | The "other edge" from the current module position. The USB keeps pointing through the existing −y wall opening. Rotation 0 means the pin order stays the same, so no firmware change. |
| +y edge, rotation 180°, fill the old antenna notch | Possible, but it turns the USB toward the opposite wall, which would need a new wall opening. D2/D3 would also have to move. |
| ±x edges | The TSOP receiver is on the +x wall (Rev B). On either side, the LED ring blocks the header rows unless LEDs are moved, and a 90° turn moves the pins' side. |

### Why the tab is needed

A PCB tab is needed on any edge. The module can't sit at the board centre and reach the wall.

### Why D6/D7 had to move

On any edge, the two LEDs next to the module (at ±22.5° from the edge direction) have their pads only about 8.8 mm from the axis. That overlaps the header rows (x 6.35–8.89 mm). So D6 and D7 were moved radially outward.

## 3. What moved (PCB, copy `kicad-project-revC/`, from the final Rev B board)

Positions are in the KiCad frame (y points down, centre at (100, 100)). Board frame: x = kx − 100, y = 100 − ky.

| Part | Rev B | Rev C | Note |
|---|---|---|---|
| U1 (SuperMini sockets) | (100, 96), rot 0, board (0, 4) | **(100, 124.05), rot 0, board (0, −24.05)** | −y edge, on the new tab |
| D6 | (−8.80, −21.25) | (−11.02, −26.61) | radial out to r 28.8, PCB bump added |
| D7 | (8.80, −21.25) | (11.02, −26.61) | radial out to r 28.8, PCB bump added |
| R6 | (−6.89, −16.63) | (−12.0, −17.5), rot 90 | next to the header row |
| R7 | (6.89, −16.63) | (12.0, −17.5), rot 90 | next to the header row |
| C3 (100 nF, V5) | (5, −11) | (8.6, −10.6) | made room for the reroute |
| Antenna keep-out | +y notch, x 93.7–106.3, y 69.5–90.5 | x 95.0–105.0, y 109.8–118.5, under the module antenna | narrowed to 10 mm so the 5 V trace can leave between the header rows |
| Board outline | r 27.5 circle with +y antenna notch | r 27.5 circle, the notch filled, a tab x ±9.7 down to y −34.8 (rounded corners), bumps around D6/D7 | 155 outline segments |

### Where the USB-C receptacle ends up

- The module end is at y −35.31.
- The receptacle overhangs the module end by 1.35 mm, so its face is at **y −36.65**.
- That is 1.85 mm past the PCB tab edge (y −34.8).
- It is 0.35 mm behind the inner wall face (y −37.0) and 2.35 mm behind the outer wall face (y −39.0).
- The module PCB corners are 0.56 mm from the inner wall. This is what stops the module from going further out, so the receptacle sits just inside the wall rather than flush with the outer face.

### Pins and firmware

No change. U1 pad 12 is still IR_RX (GPIO3) and pad 13 is still IR_TX (GPIO4), the same as in Rev B.

### Routing

- The nets ripped up and rerouted were D6_ANODE, D7_ANODE, DRAIN_A, DRAIN_B, GND, IR_RX, IR_TX, V3V3 and V5.
- After that, three dangling vias and one stale GND segment were removed.
- One redundant DRAIN_A branch was removed.
- One GND stitching via was added at R12 pad 2.
- The C2/C3 GND island was joined to the main bottom pour.
- The bottom GND pour was kept and refilled in KiCad.
- Silkscreen: the D6/D7 reference text was moved inside the board. The bottom legend now reads "IR 360 - REV C" / "REV C - 5V USB".

Stage files are in `stages/`: 00 Rev B final → 01 parts moved → 02 zones and outline → 03 routed → … → 12 final Rev C. 12 is identical to `kicad-project-revC/ir360.kicad_pcb` (sha256 a7d8726a…).

## 4. Checks with numbers

### PCB (kicad-cli 10 on the Mac, final board, all severities)

| Check | Result |
|---|---|
| DRC violations | **0** |
| Unconnected items | **0** |
| Schematic parity | **0** |
| ERC (schematic) | **0** |

Reports: `reports/drc_revC.{json,rpt}` and `reports/erc_revC.{json,rpt}`.

Design rules are unchanged from Rev B: clearance 0.2 mm, minimum track 0.2 mm, copper-to-edge 0.5 mm, vias 0.6/0.3 mm.

Fabrication outputs were regenerated: gerbers + drill files, `assembly/*.csv` (CPL), `bom/ir360-revC-bom.csv`, PDFs and `ir360-revC-fabrication.zip` (12 files).

### Enclosure (`enclosure-revC/`, a copy of enclosure-revB, built with headless FreeCAD)

**USB-C opening:**
- In the −y wall: **14.0 mm wide, from z 18.1 up to the lid roof at z 28.0**.
- The lid lip is notched above the opening (LipUSBNotch).

**Tab support:** a Ø4 mm plastic post was added under the PCB tab, under the module.

**pcb-input.json:** updated with the Rev C outline and the new positions of U1, D6, D7, R6, R7 and C3.

**Model stack:** the module envelopes now use the assumed stack of 8.5 mm female header + 2.5 mm male-pin spacer + 1.0 mm module PCB. This puts the USB axis at **z 22.63 mm**.

**Build validation (`enclosure-revC/evidence/validation.json`):**
- Base and lid are valid single solids.
- Meshes are closed.
- Interference: base/components 0.0, lid/components 0.0, base/lid 0.0 mm³.
- All 8 LED optical openings pass.

**Plug check (`verification/usb_plug_check_revC.py` / `.json`):**
- Base and lid meshes are watertight.
- The module, receptacle, headers and carrier PCB have 0 mm³ interference with the enclosure.

| Measurement | Value |
|---|---|
| Receptacle face y | −36.65 mm |
| Receptacle centre height z | 22.63 mm |
| Module corner to inner wall | 0.56 mm |
| Full mating depth (shell inside the receptacle) | 6.5 mm |
| First obstacle for the overmold (module PCB edge) | y −35.31, i.e. 1.49 mm of spare travel beyond full mating |

### Plug-fit table (straight plug inserted from outside)

| Plug overmold | Achieved mating depth | Interference | Side gap each side | Gap below (to opening bottom z 18.1) | Gap above (to lid roof z 28.0) |
|---|---|---|---|---|---|
| **12.5 × 7.0 mm (Ben's spec)** | **6.5 mm (full)** | **0 mm³** | 0.75 mm | 1.03 mm | 1.87 mm |
| 12.35 × 6.5 mm (USB-IF recommended maximum, from memory, not confirmed online) | 6.5 mm (full) | 0 mm³ | 0.825 mm | 1.28 mm | 2.12 mm |
| 13.0 × 7.5 mm (bulky plug) | 6.5 mm (full) | 0 mm³ | 0.50 mm | 0.78 mm | 1.62 mm |

At full insertion, the overmold front face is at y −36.8. That is 2.2 mm inside the outer wall, so the overmold sits inside the wall opening and only the cable stays outside.

Plug model: metal shell 8.25 × 2.4 × 6.65 mm, overmold 20 mm long, strain relief.

## 5. SPICE results

The receiver filter parts (R13, C4, C5) and their copper did not move. Only the traces from the module got longer.

Trace lengths, Rev B → Rev C:

| Path | Rev B | Rev C |
|---|---|---|
| 3.3 V feed U1.14 → R13.1 | 12.18 mm | 36.31 mm |
| IR_RX U2.1 → U1.12 | 17.44 mm | 48.03 mm |
| IR_TX U1.13 → R10.1 | 13.17 mm | 19.91 mm |
| 5 V U1.16 → C1 (bulk) | 42.6 mm | 62.7 mm |
| 5 V U1.16 → LED resistors, average | 34.4 mm | 57.1 mm |

### Receiver supply filter (`verification/spice/run_tsop_filter_revC.py`)

| Case | Attenuation at 38 kHz | Worst above 5 MHz | VS dip, Wi-Fi spikes | VS ripple, TX only |
|---|---|---|---|---|
| Rev B layout + 3.3 V feed | −41.205 dB | −35.40 dB | 11.856 mV | 0.506 mVpp |
| **Rev C layout + 3.3 V feed** | **−41.208 dB** | **−35.56 dB** | **11.861 mV** | **0.508 mVpp** |
| Rev C, parasitics ×3 | −41.257 dB | −27.29 dB | 11.860 mV | 0.508 mVpp |

### 5 V feed (`verification/spice/run_v5_feed_revC.py`)

| Case | LED-rail minimum | LED-rail ripple | 3.3 V ripple |
|---|---|---|---|
| Rev B | 4.9677 V | 73.98 mVpp | 0.500 mVpp |
| **Rev C** | **4.9589 V** | **76.73 mVpp** | 0.483 mVpp |

**Conclusion:** no meaningful change. The filter and the 5 V margin stay as they were in Rev B.

## 6. Image captions

| Image | Caption |
|---|---|
| `process/C01_top_before_after.png` | Top view, KiCad 3D render. Left: Rev B, with the SuperMini in the centre and its USB-C inside the PCB. Right: Rev C, with the SuperMini on the new −y tab and the USB-C at the board edge. |
| `process/C02_angled_before_after.png` | Angled 3D view, Rev B (left) vs Rev C (right). Rev C shows the socket stack of 8.5 mm header + 2.5 mm spacer. |
| `process/C03_layout_before_after.png` | Copper layout before and after. Orange marks the moved parts (U1, D6, D7, R6, R7, C3). It shows the new outline with the tab and LED bumps, the moved antenna keep-out, and the receptacle face at y −36.65. |
| `process/C04_usb_edge_3d.png` | Rev C angled 3D render from the USB side. The receptacle reaches past the tab edge. |
| `process/C05_enclosure_usb_opening.png` | Enclosure before (Rev B slot) and after (Rev C opening). Top: 3D views of the base. Bottom: front view of the −y wall with the lid on. The Rev C opening is 14 mm wide from z 18.1 to 28, and the receptacle and the 12.5 × 7 mm overmold are overlaid on it. |
| `process/C06_assembly_plug_inserted.png` | Assembly close-up. Left: straight USB-C plug fully inserted from outside. Right: cutaway showing the plug shell inside the receptacle and the overmold in the wall opening. |
| `process/C07_usb_section.png` | Sections through the USB axis. Left: side section at x = 0 with the 6.5 mm mating depth, the wall and the module stack. Right: top section at z 22.63 showing the receptacle on the opening and the side gaps. |
| `process/C08_spice_recheck.png` | SPICE re-check of the receiver filter and 5 V feed after the module move. |
| `renders/revB_top.png`, `renders/revB_angled.png` | Rev B renders used as "before" images. |
| `renders/revC_top.png`, `renders/revC_angled.png`, `renders/revC_angled_usb_side.png`, `renders/revC_bottom.png` | Raw Rev C KiCad renders (top, angled, USB side, bottom). |

## 7. Process steps (scripts in `scripts/`)

1. `a_geometry.py`: build the Rev C outline (circle + tab + LED bumps) → `stages/revC_geometry.json`.
2. `b_move_parts.py` (pcbnew on the Mac): move U1, D6, D7, R6, R7 and C3 and replace Edge.Cuts.
3. `b2_zones.py`: move the antenna keep-out and grow the pour rectangle.
4. `c_route_revC.py`: rip up and reroute the affected nets (grid A* router, generalised from Rev B).
5. `d_fix_silk.py`, `e_fix_connectivity.py`: silkscreen text and the last GND/DRAIN_A fixes.
6. KiCad DRC/ERC with zone refill.
7. `f_setup_enclosure.py`: set up enclosure-revC, then build it with freecadcmd.
8. `verification/usb_plug_check_revC.py`: plug insertion and clearance check.
9. `verification/path_lengths_revC.py` and `verification/spice/*`: SPICE.
10. `g_export_fab_revC.sh` (Mac): fabrication outputs.
11. `h_supermini_envelope.py`: 3D model with the real socket stack.
12. `i_images_revC.py`: process images.
13. `j_tscircuit_revC.py`: tscircuit copy. `tscircuit-revC/main.tsx` is updated but was **not compiled**.

## 8. Open checks for Ben

1. **Header height.** The assumed stack is an 8.5 mm female header + a 2.5 mm male-pin spacer, so the module sits 11 mm above the carrier PCB. If the real stack differs, the USB axis moves by the same amount. The opening's margin below the overmold is only about 1 mm, so check the real height.
2. **Module dimensions.** These could not be confirmed online. Assumed: USB-C overhang 1.35 mm past the module end, module PCB 1.0 mm, receptacle 8.94 × 3.26 mm, module 22.52 × 18 mm. Please measure them.
3. **Antenna.** The antenna no longer overhangs the board edge. It sits over the carrier PCB, with a smaller 10 mm keep-out under it, so expect some loss of Wi-Fi range.
4. **Tab strength.** The tab sticks out about 7 mm past the 27.5 mm circle. Check that it holds up when the plug is pushed in. The support post under the tab helps.
5. **Plug fit.** Print a test piece of the opening and try the real cable. A bulky 13 × 7.5 mm overmold leaves only 0.5 mm per side.
6. **tscircuit.** The tscircuit copy was not compiled or re-exported. The KiCad project is the manufacturing master.
