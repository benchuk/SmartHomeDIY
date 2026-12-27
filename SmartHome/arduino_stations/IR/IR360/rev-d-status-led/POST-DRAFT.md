# IR360 Rev D: A Status LED That Breathes Through the Lid

*Draft blog post for 2bitornot2bit.com. Everything here was done on a copy of the Rev C design. Nothing has been ordered, deployed or published.*

The IR360 is a small round infrared hub: an ESP32-C3 SuperMini, eight TSAL6400 IR emitters around the edge, and a TSOP38438 receiver. Rev C moved the USB-C port to the edge of the case. Rev D adds one thing Ben asked for: **a cool RGB status LED** that shows what the device is doing.

- **Powered on:** a short rainbow sweep.
- **Standby:** a slow blue "breathing" glow, one breath every 4 seconds.
- **Receiving IR:** a cyan blip with a small echo ripple.
- **Transmitting IR:** an orange/red burst.
- **Learn mode:** a purple heartbeat.
- **Error:** three red blinks, repeated.

The LED is a single WS2812B on the board. Its light comes out through a small **light pipe** in the lid, so you can see it from outside the closed case. Below are the part choice, the PCB and enclosure changes, the firmware, simulated videos of every state, and all the checks with their numbers.

**Videos in this post**

| Video | What it shows |
|---|---|
| simulation/videos/02_standby_breathing.mp4 | Standby breathing, 3 cycles (12 s) |
| simulation/videos/04_ir_transmit.mp4 | Breathing, two IR transmit bursts, back to breathing (12 s) |
| simulation/videos/03_ir_receive.mp4 | Cyan receive blips |
| simulation/videos/01_boot.mp4, 05_learn_mode.mp4, 06_error.mp4 | Boot, learn mode, error |
| simulation/videos/00_demo_all_states.mp4 (+ .gif) | Combined demo of all states with English labels |
| simulation/videos/glow_turntable_revD.mp4 | The closed device turning around, with the light pipe glowing in each status colour |
| simulation/videos/pcb_before_after_wipe.mp4 | PCB Rev C to Rev D wipe |
| simulation/videos/pcb_turntable_revD.mp4 | Rev D PCB turntable |

---

## 1. Choosing the LED and the level shifter

![Schematic before (Rev C)](process/D01_schematic_before_revC.png)
*Figure 1. The Rev C schematic: no status indicator, and GPIO10 unused.*

![Schematic after (Rev D)](process/D02_schematic_after_revD.png)
*Figure 2. Rev D adds a status-LED block at the bottom: U3, R14, D9, C6 and C7.*

![Status LED block](process/D03_schematic_status_led_zoom.png)
*Figure 3. GPIO10 goes to the SN74AHCT1G125 buffer (powered at 5 V). The buffer output goes through R14 (330 ohm) to the WS2812B data input. DOUT is not connected.*

**The LED: WS2812B-5050 (D9).** It is one addressable RGB LED in a 5 x 5 mm package, runs from 5 V, and needs only one data wire. One LED is enough for a status window, and the colours and animations are set in firmware.

**The problem: 3.3 V data into a 5 V LED.** The WS2812B datasheet sets the input-high threshold at **0.7 x VDD**. With VDD = 5 V that is **3.5 V**. The ESP32-C3 GPIO outputs 3.3 V, and as little as 2.64 V in the worst case (0.8 x VDD). I compared three options:

| Option | LED input high | Threshold | Margin | Verdict |
|---|---|---|---|---|
| 3.3 V GPIO straight to DIN | 3.3 V | 3.5 V | -0.2 V | Fails the spec. It works on many LEDs by luck, but not reliably. |
| LED VDD through a diode (about 4.3 V) | 3.3 V | 3.01 V | +0.29 V typical, +0.05 V at 5.25 V input, **-0.37 V** at worst-case GPIO output | Marginal, and it depends on the diode drop and the supply voltage. |
| **SN74AHCT1G125 buffer at 5 V (chosen)** | about 5.0 V | 3.5 V | **+1.5 V** | Clean. The buffer accepts 3.3 V because its own input threshold is 2.0 V (margin +1.3 V, or +0.64 V worst case). |

A 3.3 V-native addressable LED such as the SK6805 would also work. I kept the common WS2812B plus a cheap buffer, because the buffer gives a guaranteed margin and the 5 V rail is already on the board.

**Support parts**
- **R14, 330 ohm**, in series with the data line. It damps ringing and limits the current into the LED's input protection diodes.
- **C6, 100 nF**, right at D9 between VDD and GND.
- **C7, 100 nF**, at U3 VCC.
- U3's output-enable pin (OE) is tied to GND, so the buffer is always on.

**Choosing the GPIO: GPIO10.**

| Pin | Why not / why |
|---|---|
| GPIO2, GPIO8, GPIO9 | Strapping pins. The chip reads them at reset to choose the boot mode, so an LED load on them can stop the board from booting. |
| GPIO20, GPIO21 | UART0, used for the boot log and serial. |
| GPIO18, GPIO19 | USB D-/D+, not broken out on the SuperMini headers. |
| GPIO3, GPIO4 | Kept as IR receive and IR transmit, as before. |
| **GPIO10** | Free, not a strapping pin, not USB, not UART0. It is U1 pin 3 on the left header row. |

## 2. PCB changes

![PCB before](process/D04_pcb_before_revC_top.png)
*Figure 4. Rev C board, top.*

![PCB after](process/D05_pcb_after_revD_top.png)
*Figure 5. Rev D board. D9 is at the 12 o'clock edge, board (0, 22). The TSOP receiver is at 3 o'clock.*

![Status LED corner](process/D06_pcb_status_led_closeup.png)
*Figure 6. Close-up of the new parts: D9 (WS2812B-5050), U3 (SOT-23-5), and R14, C6 and C7 (0805). The silk dot marks D9 pin 1 (VDD).*

![Angled](process/D07_pcb_angled_revD.png)
*Figure 7. Rev D board, angled view.*

![Before / after](process/D08_pcb_before_after.png)
*Figure 8. Rev C vs Rev D. Only the status-LED block changed. The IR ring, the receiver and the USB-C edge are untouched.*

*Video: simulation/videos/pcb_before_after_wipe.mp4 wipes from Rev C to Rev D. simulation/videos/pcb_turntable_revD.mp4 shows the Rev D board turning.*

**Placement.** D9 sits at board (0, 22) on the top layer, under the new lid window. U3 is at (4.2, 15.6), R14 at (5.2, 20.6), C6 at (-5.0, 21.8) and C7 at (0.2, 15.6). The router added 47 track segments and 4 vias for the new nets (V5, GND, LED_DATA_3V3, LED_DATA_5V, LED_DIN).

**Keeping the LED away from the receiver.** D9 is 34.3 mm from the TSOP lens and **139 degrees off the lens axis**, so it sits behind the receiver. Three more things help:
- The TSOP38438 is filtered for about 940 nm, while the WS2812B emits at about 465, 525 and 625 nm.
- The WS2812B's internal PWM runs at about 1-2 kHz, far from the 38 kHz IR carrier.
- The light pipe keeps the LED's light inside, and the status window faces up while the receiver window faces sideways.

**Checks after the change, including the LCSC fix (D9 = C114586):**
- DRC: **0 violations** (all severities)
- Unconnected pads: **0**
- Schematic parity: **0**
- ERC: **0 errors, 0 warnings**

The fabrication files were regenerated: gerbers, drill files, BOM with an LCSC column, pick-and-place files, PDFs, and ir360-revD-fabrication.zip (12 files).

## 3. Enclosure: a light pipe through the lid

![Lid window](process/D09_lid_window_top.png)
*Figure 9. Top view of the lid. Left: LED off. Right: standby blue glowing through the light-pipe cap.*

![Exploded](process/D10_enclosure_exploded.png)
*Figure 10. Exploded view. The light pipe sits above the lid, and D9 is on the board below the window.*

![Cutaway](process/D11_cutaway_light_pipe.png)
*Figure 11. Cutaway through the light-pipe axis. The pipe runs from 0.4 mm above D9 up to the lid.*

**Lid**
- A **5.4 mm through hole** at (0, 22).
- A **8.4 mm x 0.8 mm counterbore** on the top face, which holds the light-pipe cap.
- The four lid vents were **shortened from 11 mm to 9 mm** (now y 7-16). At 11 mm they ran into the counterbore. Now there is a 1.8 mm web between the vents and the counterbore.

**Light pipe** (a separate print in translucent or white PETG, enclosure-revD/exports/ir360-status-light-pipe.stl)
- A **5.0 mm rod** starting at z 11.0, which is 0.4 mm above the top of the LED (z 10.6).
- A **8.0 mm x 1.2 mm cap** that sits in the counterbore and stands about 0.45 mm proud of the lid, so it is also visible from the side.
- Total length 19.85 mm. Print it **cap down**.
- Radial clearance is 0.2 mm, both for the rod in the hole and for the cap in the counterbore.

**Enclosure checks** (verification/status_led_optics_check.json, enclosure-revD/evidence/validation.json)

| Check | Result |
|---|---|
| FreeCAD assembly interference (base/components, lid/components, base/lid) | 0 / 0 / 0 mm3, passed |
| Light pipe vs base, lid, D9, U3, R2, R3, emitters D2 and D3 | 0 mm3 each |
| Watertight meshes: base, lid, light pipe | yes / yes / yes |
| Line of sight, LED to window (4000 rays from the LED surface) | 4000 clear, 0 blocked (steepest ray 12.5 degrees from vertical) |
| LED to TSOP lens | 34.3 mm, 139 degrees off axis |

The case is **not airtight or watertight**. The vents, the IR windows and the 0.2 mm clearance around the light pipe all let air through. If you want it splash-proof, glue the pipe in with a little clear silicone or UV resin.

## 4. Firmware

The sketch is firmware/IR360_StatusLED/IR360_StatusLED.ino with StatusLed.h. It uses the **Adafruit NeoPixel** library, drives GPIO10, and never blocks, so statusLed.update() can be called from the main IR loop.

| State | Animation | Call |
|---|---|---|
| Boot | 1.2 s hue sweep, a white flash, then fade into standby | automatic at begin() |
| Standby | Blue breathing, 4 s period, raised cosine with gamma 2.2, never fully off | automatic |
| IR receive | Cyan blip plus a smaller echo (ripple), 0.6 s, then back to standby | statusLed.irReceived() |
| IR transmit | Orange/red burst chase at 12.5 Hz while sending, 250 ms fade-out | statusLed.irTransmitStart() / irTransmitEnd() |
| Learn mode | Purple heartbeat (lub-dub) every 1.2 s | statusLed.learn(true/false) |
| Error | Three red blinks, 0.8 s pause, repeat | statusLed.error() |

**Brightness limit.** STATUS_LED_MAX_BRIGHTNESS is **64 of 255 (25%)**. That brings full white down from about 61 mA to about 16 mA, and keeps the glow pleasant in a dark room. Raise it to 128 if the device sits in a bright room.

**Build check.** The sketch was compiled for the ESP32-C3 with PlatformIO (arduino-esp32 3.20017, Adafruit NeoPixel 1.16.0):
- Default build: OK. RAM 4.3% (14,084 bytes), flash 21.0% (275,282 bytes).
- With USE_IRREMOTE 1 (IRremote 4.4.1, real IR receive drives the LED): OK. RAM 4.7%, flash 23.6%.
- One fix during the build: IrSender.begin() in IRremote 4.x takes no arguments and uses IR_SEND_PIN.

Nothing was flashed to a board.

**Driving the simulations.** The same StatusLed.h was compiled on Linux with small stubs (firmware/host-sim/). It wrote the LED colour every 20 ms to led_timeline.csv and led_timeline_clips.csv. All the animation videos are rendered from those files, so they show exactly what the firmware does.

## 5. Simulation: how it looks through the window

The closed enclosure was rendered in Blender (Cycles) twice for each view: once with the LED off and once with it lit white. Each video frame mixes the two according to the firmware colour for that moment. The glow was **toned down**:
- The light-pipe cap, which the renderer clipped to white, was rebuilt as a coloured dome.
- Highlights roll off softly.
- The result keeps the status colour instead of a white core.

Every clip uses the same layout: the hero view, a close-up inset of the light pipe, an English label, and a timeline of the R, G and B drive values.

![Glow states](process/D12_glow_states_grid.png)
*Figure 12. The six status colours at the peak of each animation, seen through the light pipe.*

*Video: simulation/videos/02_standby_breathing.mp4: blue breathing, 3 cycles, 12 s.*

*Video: simulation/videos/04_ir_transmit.mp4: standby breathing, an IR transmit burst (3.2-4.7 s), breathing, a short burst (8.2-9.1 s), breathing.*

*Videos: 01_boot.mp4, 03_ir_receive.mp4, 05_learn_mode.mp4, 06_error.mp4, and the combined 00_demo_all_states.mp4 / .gif.*

*Video: simulation/videos/glow_turntable_revD.mp4: the closed device turning, with the light pipe glowing blue, cyan, orange, purple and red.*

![Timeline per state](process/D15_timeline_per_state.png)
*Figure 15. Brightness over time for each animation (PWM value, cap 64).*

![Demo timeline](process/D16_timeline_demo.png)
*Figure 16. Timeline of the combined demo sequence.*

Note: in the hero view the unlit light-pipe cap was blown out to white by the render lighting. In the composite it was darkened to a frosted-grey look. Treat the renders as an impression of colour and timing, not as a colour-accurate photo.

## 6. Checks

### USB-C, re-checked with the new lid (verification/usb_plug_check_revD.json)

| Plug | Mating depth | Interference | Side clearance (each side) | Below | Up to lid roof |
|---|---|---|---|---|---|
| Ben spec straight plug, 12.5 x 7.0 mm | 6.5 mm | 0 mm3 | 0.75 mm | 1.03 mm | 1.87 mm |
| USB-IF max overmold, 12.35 x 6.5 mm | 6.5 mm | 0 mm3 | 0.83 mm | 1.28 mm | 2.12 mm |
| Bulky straight plug, 13.0 x 7.5 mm | 6.5 mm | 0 mm3 | 0.50 mm | 0.78 mm | 1.62 mm |

The base and lid meshes are watertight (closed), and the module stack has 0 mm3 interference with the enclosure. The lid window does not affect the USB-C opening.

**CC note.** The ESP32-C3 SuperMini already has **5.1 kohm pull-downs on CC1 and CC2**, so any USB-C source, including C-to-C chargers, turns on VBUS. The carrier board needs no extra CC resistors. Without USB PD, a device can only count on the default USB current (500 mA on USB 2.0, 900 mA on USB 3.x) unless the source advertises 1.5 A or 3 A. The SuperMini 5V pin is VBUS, taken before the on-board BAT60J diode.

### Current budget (verification/status_led_electrical_checks.json)

| Load | Current |
|---|---|
| 8 IR LEDs at peak (65.1 mA each in SPICE) | 521 mA |
| ESP32-C3 Wi-Fi TX peak | 350 mA |
| Status LED, full white, uncapped | 61 mA |
| Status LED, full white, capped at 64 | 16.1 mA |
| **Worst case total, capped** | **887 mA** |
| Worst case total, uncapped | 932 mA |

- The status LED's share of the capped worst case is 1.8%.
- Its average current per animation is 1.8-3.8 mA. Standby breathing averages 2.7 mA, with a peak of 5.4 mA.
- IR bursts last only milliseconds, and the 220 uF C1 covers the peaks.
- Use a charger that advertises at least 1.5 A.

### VBUS drop
The lowest 5 V level during an IR burst is 4.959 V on Rev C, 4.946 V on Rev D with the LED at full white (13 mV more drop), and 4.958 V with the firmware cap. All of these are well inside the WS2812B supply range of 3.5-5.3 V.

### LED checks
- **Logic levels:** with the AHCT buffer, DIN reaches 5.0 V against a 3.5 V threshold, a margin of +1.5 V.
- **Timing:** rise time at DIN is 5.8 ns, and it reaches the threshold 4.6 ns after the edge. With the buffer's worst-case 8.5 ns propagation delay, the total pulse distortion is about 14 ns. That is 9.6% of the WS2812B's +/-150 ns tolerance. Adafruit NeoPixel uses the ESP32 RMT peripheral, which is timed by hardware.
- **Thermal** (assuming 150 C/W):
  - Uncapped full white: 305 mW, about +46 C.
  - Capped full white: about +12 C.
  - Standby breathing: about +2 C.
- **Firmware brightness limit:** 64/255, as described above.

### SPICE (ngspice)

![SPICE 5 V](process/D13_spice_status_led_on_5V.png)
*Figure 13. The WS2812B PWM current on the 5 V rail: V5, the TSOP supply ripple, and the IR LED current.*

- The LED switching 60 mA at 2 kHz (50% duty) changes the IR LED current by **-0.23%**.
- It adds **0.02 mV** peak-to-peak to the TSOP supply ripple (2.84 -> 2.86 mV) and 0.01 mV to the 3.3 V ripple.
- V5 ripple during an IR burst goes from 91 to 99 mV.
- With the 15 mA firmware cap the effect is negligible.

![SPICE data edge](process/D14_spice_data_edge.png)
*Figure 14. Data edge at the WS2812B input: the AHCT buffer plus 330 ohm, direct 3.3 V drive, and the diode trick.*

The edge simulation confirms the table in section 1. Only the AHCT option passes with a comfortable margin.

## 7. Build it

### Bill of materials (Rev D additions only)

| Ref | Part | LCSC | AliExpress |
|---|---|---|---|
| D9 | WS2812B-B/W, 5050 addressable RGB LED | [C114586](https://www.lcsc.com/product-detail/C114586.html) | [WS2812B 5050 LED chip (verified listing)](https://www.aliexpress.com/item/4001345875756.html) |
| U3 | SN74AHCT1G125DBVR, SOT-23-5 | [C7484](https://www.lcsc.com/product-detail/C7484.html) | none verified; buy from LCSC |
| R14 | 330 ohm 0805, 0805W8F3300T5E | [C17630](https://www.lcsc.com/product-detail/C17630.html) | generic 330 ohm 0805 |
| C6, C7 | 100 nF 0805, CL21B104KBCNNNC | [C1711](https://www.lcsc.com/product-detail/C1711.html) | generic 100 nF 0805 |
| U1 | ESP32-C3 SuperMini (existing) | n/a | [ESP32-C3 SuperMini (verified listing)](https://www.aliexpress.com/item/1005006391993583.html) |
| Light pipe | Translucent or natural/white PETG, printed | n/a | n/a |

The full board BOM is kicad-project-revD/bom/ir360-revD-bom.csv. The two AliExpress links were checked on 16 Dec 2026: the listing titles match the products. Item 32270351330 is not used anywhere.

### Assembly steps
1. Have the Rev D board made from kicad-project-revD/ir360-revD-fabrication.zip. The Rev D board is the intended route.
2. Solder U3 (SOT-23-5). Pin 1 is marked, and OE goes to GND.
3. Solder R14, C6 and C7 (0805).
4. Solder D9. **Pin 1 (VDD) is marked by the silk dot** next to the LED. Check the orientation against the notch or corner mark on the part.
5. Fit the SuperMini as in Rev C. GPIO10 is on the left header row, third pin from the antenna end.
6. Print the base, the lid and the light pipe.
7. Put the board in the base, fit the light pipe into the lid hole (cap into the counterbore), and screw the lid on.
8. Upload the firmware.

### Print settings
- **Base and lid:** as in Rev C. PETG or PLA, 0.2 mm layers, 3 perimeters, 20% infill.
- **Light pipe:** translucent, natural or white PETG.
  - 0.12-0.16 mm layers for a smooth rod.
  - 100% infill so the light spreads evenly.
  - No supports. Print it cap down on the bed.
  - 230-240 C nozzle, 75-80 C bed, slow outer walls (about 30 mm/s).
  - If it prints too clear and shows a hot spot, sand the bottom face lightly with 400-600 grit to diffuse the light.
- Test the fit. The clearance is 0.2 mm, so if the pipe is tight, scale it to 99% or clean the hole.

### Firmware upload
1. Install Arduino IDE 2.x with the ESP32 board package, or use PlatformIO with firmware/pio-build/platformio.ini.
2. In the Arduino Library Manager, install **Adafruit NeoPixel**. Optionally install **IRremote** and set USE_IRREMOTE 1.
3. Select board **ESP32C3 Dev Module** and set **USB CDC On Boot: Enabled**.
4. Open firmware/IR360_StatusLED/IR360_StatusLED.ino, which must sit next to StatusLed.h, and upload.
5. Open the serial monitor at 115200. Type b boot, s standby, r receive, t transmit, l learn, e error, d demo loop.

### Integrating with Ben's IR code
- Call statusLed.begin() in setup() and statusLed.update() in every loop().
- Call statusLed.irReceived() after a successful decode.
- Call statusLed.irTransmitStart() before sending and statusLed.irTransmitEnd() after.
- Call statusLed.learn(true) when learn mode starts.
- Call statusLed.error() on a fault.

## 8. What Ben should check
- D9 orientation (pin 1 at the silk dot) and that the LED he buys is WS2812B-B/W (LCSC C114586).
- The light-pipe fit (0.2 mm clearance) on a test print, and whether to glue it for splash resistance.
- Whether the brightness cap of 64 is bright enough in his room.
- Real hardware behaviour: the animations have been simulated and the firmware compiled, but not flashed.
- Light leaking through the lid vents. If it bothers him, a dark sleeve around the pipe stops it.
