# IR360 enclosure — Rev A prototype

Custom two-piece enclosure for the existing ESP32 IR360 carrier PCB.
Designed in FreeCAD 1.1.4. Body diameter **78 mm**, assembled plastic body height **30.4 mm**.
The case includes eight open IR emitter windows, separate USB cable and receiver openings,
a locating lip, four lid screws, two PCB mounting posts and four lid ventilation slots.
It is an indoor prototype enclosure. It is not sealed or weatherproof.

## Files

| File | Purpose |
|---|---|
| `IR360-Enclosure.FCStd` | Editable native CAD, assembled view |
| `IR360-Enclosure-Exploded.FCStd` | Same design with lid raised for inspection |
| `exports/ir360-base.stl` | Base, already oriented floor-down |
| `exports/ir360-lid.stl` | Lid, already oriented outside-face-down |
| `exports/ir360-pcb-fit-coupon.stl` | Small first-print mounting and hole-fit test |
| `exports/ir360-base.step` | Base in assembled CAD coordinates |
| `exports/ir360-lid.step` | Lid in assembled CAD coordinates |
| `exports/ir360-enclosure-assembly.step` | Both plastic parts in assembled positions |
| `parameters.json` | Authoritative editable dimensions in millimetres |
| `build_enclosure.FCMacro` | Regenerates native CAD, STEP, STL, previews and checks |
| `pcb-input.json` | Exact board outline and component placements with PCB file hash |
| `evidence/validation.json` | Solid, STEP, component-clearance and light-cone checks |
| `evidence/stl-readback.json` | Independent STL topology and print orientation checks |

## Print the small test piece first

Print the fit coupon before printing the full case. It reproduces the two PCB mounting posts
at **34 mm center spacing**, with a **5 mm standoff** and **2.6 mm pilot holes**.
The three through-holes, left to right along X, are 2.4, 2.6 and 2.8 mm.
Check the actual PCB fits and determine the drill/tap cleanup needed on your printer.

Starting print profile: **PETG, 0.4 mm nozzle, 0.2 mm layers, four walls, 20% infill**.
These are starting settings, not a tested printer profile. Both STLs are supplied in print orientation;
keep scale at 100% and units in millimetres. The case has 2 mm walls and a 2.4 mm floor and lid.
LED windows have 45-degree roof faces. Inspect the small rectangular USB and receiver bridges in
slicer preview and use local support if your printer needs it. Do not fill the emitter openings.
The lid lip has **0.35 mm radial clearance** (0.7 mm diameter clearance).
Clean the lip and mating rim before trying to close the enclosure.

## Fasteners and assembly

- Lid: **four M3 × 10 mm pan-head machine screws**. Tap the four 2.6 mm blind pilots M3 first.
  Pilots are 11 mm deep. Check the actual screw-head diameter against the 6.4 mm counterbores.
  Screw heads may stand above the stated plastic body height.
- PCB: **two M3 × 6 mm nylon screws**. Tap the two post pilots M3 gently before assembly.
  Nylon is specified because the PCB does not reserve clearance for metal screw heads.
- Fit the module on its approximately 8 mm tall sockets. The PCB underside is 7.4 mm above the base bottom,
  leaving 5 mm inside clearance below the board. Trim underside solder leads appropriately.
- Install the PCB with its USB socket and receiver facing the two rectangular openings.
- Connect the USB cable with the lid removed, then route it through the **upper opening**.
  The module's USB socket is inside the case; the wall opening is a cable exit, not a panel-mounted socket.
  Use a compact plug or an upward-facing right-angle USB-C plug and route the cable above the receiver.
  The modeled receiver reaches 19 mm above the base bottom. The cable exit center is at 23.5 mm.
  The actual cable bend and plug housing must be checked physically; no purchased cable was modeled.
- The **lower opening** exposes the receiver toward the original AC remote.
- Bend all eight LED leads to the PCB drawing's outward directions and approximately 3.5 mm axis height
  above the PCB. Vertical LEDs will not align with the case windows.
- Test optical transmission and Wi-Fi with the lid fitted before final tightening.

## What was checked

Both plastic parts are single valid solids. STEP files were reloaded and checked for valid solids, zero added/removed geometry,
volume integration agreement within 0.01%, and bounding-box agreement within 0.08 mm.
The three delivered STLs have closed, consistently oriented manifold surfaces and sit at Z=0 for printing.
The base and lid do not intersect each other or the modeled PCB/component envelopes.
The nominal **25-degree half-angle** emitter envelopes clear all eight case openings in CAD.
That is a geometric aperture check, not a measured optical or whole-room coverage result.

The PCB outline, LED placements and mounting holes come from the current board source.
The SuperMini, receiver, sockets, capacitors and LEDs are simplified dimensional envelopes based on
this project's earlier PCB models. The actual assembled hardware has not been measured, printed or test-fitted.
Print the coupon, check the real component heights and USB cable, then make the full prototype.

## Edit and regenerate

Open either `.FCStd` file in FreeCAD. `PRINTABLE PARTS` contains the final base and lid.
`Construction` contains the native cylinder, box, fuse and cut features. `PCB reference` is for fit inspection.
The Dimensions sheet documents values and drives the main primitive dimensions.

For a coordinated design change, edit `parameters.json`, then run `build_enclosure.FCMacro`
in FreeCAD: open the macro file, then choose **Macro → Execute macro**.
Alternatively use **Macro → Macros**, select this enclosure folder as the macro location,
select the macro, then choose **Execute**. Regeneration rebuilds the model and replaces its exports.
Some derived opening tools use the input values during generation, so use this regeneration flow
rather than expecting every feature to follow an isolated spreadsheet edit automatically.
The macro uses Arial on this Mac for the recessed label; the saved native CAD and STEP do not require the font.
If Arial is unavailable on another system, regeneration omits the label.

After regeneration run `python3 enclosure/verify_meshes.py` from the project root.
The source and generated enclosure use the project's CERN-OHL-P-2.0 license.

## Tool and material references

- FreeCAD: https://www.freecad.org/
- PETG material guide: https://help.prusa3d.com/article/petg_2059
