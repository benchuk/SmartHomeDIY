# IR360 Rev D: RGB status LED with lid light pipe - process log

Date: 16 December 2026. Folder: rev-d-status-led/ (copy of rev-c-usb-edge/).

All work was done on copies. Ben's originals and the Rev B / Rev C folders were not changed. Nothing was deployed, ordered, emailed or published. All text is in English.

## 1. Request
Ben asked for a cool RGB LED that shows status (powered on, receiving IR, transmitting IR), with a small animation per state and breathing in standby, visible from outside through an enclosure window. He also asked for a simulation of how it looks, many USB-C, LED and SPICE checks, and as much blog material as possible.

## 2. Part choice
- D9: WS2812B-5050 on 5 V. LCSC C114586 (WS2812B-B/W). The earlier number C2761795 was WS2812B-B/T and was corrected in this pass.
- U3: SN74AHCT1G125DBVR, powered at 5 V, OE tied to GND. LCSC C7484.
  - WS2812B VIH = 0.7 x VDD = 3.5 V at 5 V, so a 3.3 V GPIO fails by 0.2 V.
  - The diode-drop trick gives only +0.29 V typical and -0.37 V at the worst-case GPIO output.
  - AHCT VIH is 2.0 V, and its output reaches about 5 V: +1.5 V margin.
- R14: 330 ohm data resistor (C17630). C6 and C7: 100 nF (C1711).
- GPIO10 (U1 pin 3). GPIO2/8/9 are strapping pins, GPIO20/21 are UART0, GPIO18/19 are USB. GPIO3 = IR RX and GPIO4 = IR TX are unchanged.

## 3. PCB (kicad-project-revD)
- Placements (board frame): D9 (0, 22), U3 (4.2, 15.6), R14 (5.2, 20.6), C6 (-5.0, 21.8), C7 (0.2, 15.6).
- Stages: D00 Rev C final, D01 LED added, D02 routed + schematic, D03 refilled, D04 silk, D05 final Rev D.
- Scripts: k_add_status_led.py, l_make_schematic_revD.py, m_lib_footprints.py, n_fix_silk_revD.py, g_export_fab_revD.sh.
- LCSC fix in this pass: the D9 LCSC field was changed from C2761795 to C114586 in the board, schematic, library footprint D9 and stage files. The BOM export now includes an LCSC column.
- Checks after the fix, run with kicad-cli 10 on a local copy in /tmp on the Mac, because Box Drive had evicted some library files and kicad-cli hung reading them:
  - DRC 0 violations, 0 unconnected pads, 0 footprint errors, 0 schematic parity issues.
  - ERC 0 messages.
- Fab outputs regenerated: gerbers, drill files, BOM, CPL, PDFs, ir360-revD-fabrication.zip (12 files).

## 4. Enclosure (enclosure-revD)
- Script: scripts/o_setup_enclosure_revD.py patches the Rev C macro.
- Lid: 5.4 mm through hole at (0, 22) plus an 8.4 x 0.8 mm counterbore.
- Light pipe: 5.0 mm rod from z 11.0, 8.0 mm cap, 0.45 mm proud. STL: exports/ir360-status-light-pipe.stl.
- Lid vents shortened from 11 to 9 mm, leaving a 1.8 mm web to the counterbore.
- FreeCAD build: passed, interference 0/0/0, meshes closed.
- verification/status_led_optics_check.py:
  - Pipe interference 0 against everything.
  - Pipe mesh watertight.
  - Line of sight 4000/4000 rays clear.
  - TSOP: 34.3 mm, 139 degrees off axis.
- verification/usb_plug_check_revD.py: all three plugs reach the full 6.5 mm with 0 interference.

## 5. Electrical checks and SPICE
- verification/status_led_electrical_checks.py writes status_led_electrical_checks.json: current budget, VBUS, CC note, logic levels, timing, thermal, brightness cap.
- verification/spice/run_status_led_revD.py writes revD_status_led_spice_results.json and the plots revD_status_led_on_5V.png and revD_led_data_edge.png.

## 6. Firmware (firmware/)
- IR360_StatusLED/: sketch plus StatusLed.h (Adafruit NeoPixel, GPIO10, brightness cap 64).
- PlatformIO build checks in pio-build/ (default) and pio-build-irremote/ (USE_IRREMOTE 1): both succeed for the ESP32-C3. IrSender.begin() was corrected to the no-argument IRremote 4.x form.
- host-sim/: compiles StatusLed.h on Linux and writes led_timeline.csv and led_timeline_clips.csv (50 fps LED colours).

## 7. Simulation and media
- Blender 5.2 on the Mac (/tmp/ir360bl), script scripts/p_blender_scene.py: off/lit pairs for hero, top, low, closeup, exploded and cutaway, plus 72 turntable frames, using the new lid. Output is in simulation/blender_v2/.
- simulation/glow.py: toned-down glow compositor.
  - The clipped cap is rebuilt as a coloured dome.
  - A blown-out unlit cap is darkened.
  - Soft highlight shoulder.
  - Edge-based cap segmentation, with a neighbour fallback for turntable frame 71.
- simulation/s3_standby.py: 02_standby_breathing.mp4.
- simulation/s4_clip.py: the other state clips and the demo, MP4 + GIF, same style.
- simulation/s5_glow_turntable.py: glow_turntable_revD.mp4/.gif.
- scripts/q_process_images_revD.py: D01-D08 and the PCB videos. scripts/r_process_images_D09_D16.py: D09-D16 and refreshed stills.

## 8. Blog material
- process/D01-D16 numbered images.
- simulation/videos/: per-state clips, combined demo, glow turntable, PCB turntable, before/after wipe.
- POST-DRAFT.md: full English post draft.

## 9. Known limitations
- The renders are an impression, not colour-accurate photos. The hero view's unlit cap was blown out by the lighting and is darkened in the composite.
- The firmware was compiled but not flashed to hardware.
- The timeline charts (D15, D16) come from the earlier per-state sequences in led_timeline.csv.
