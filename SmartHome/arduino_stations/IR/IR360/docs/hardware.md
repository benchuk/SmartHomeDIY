# Rev A hardware and assembly review

## Fabrication settings

Two copper layers, FR4, 1.6 mm, 1 oz copper, nominal 55 mm circular outline with a 12 mm-wide
antenna notch starting 10.5 mm north of board center. Finish may be lead-free HASL or ENIG.
Gerbers contain the actual polygonal outline, including the notch. Do not replace it with a circle.
Minimum intended copper clearance 0.25 mm, board-edge copper clearance 0.5 mm,
via drill 0.4 mm and pad 0.8 mm. Source traces request 0.5 mm; pad entry neck-downs can be narrower.
Generated geometry is independently checked by KiCad. No copper pours are used in this revision.
RF return currents and emissions have not been simulated or measured.

## Pin contract

Top view, module USB faces south and antenna faces north. The carrier is for the common
18 × 22.5 mm SuperMini with 2.54 mm pin pitch and **15.24 mm between header rows**.
These mechanical dimensions and the actual antenna position must be compared against the purchased module.
SuperMini is sold by multiple suppliers and is not a single controlled Espressif module specification.

| Carrier pads | Function |
|---|---|
| U1 1..8, north to south, west row | GPIO21, GPIO20, GPIO10, GPIO9, GPIO8, GPIO7, GPIO6, GPIO5 |
| U1 9..16, north to south, east row | GPIO0, GPIO1, GPIO2, GPIO3 RX, GPIO4 TX, 3V3, GND, 5V |
| Q1/Q2 1, 2, 3 | Gate, source, drain (AO3400A SOT-23) |
| U2 1, 2, 3 | OUT, GND, VS (TSOP38438) |
| D1..D8 1, 2 | Anode, cathode (tscircuit LED numbering) |
| C1 1, 2 | Positive, negative |
| TP1..TP4 | 5V, GND, TX, RX |

**Do not substitute a VS1838B without checking its pinout.** Receiver packages can differ.
The LED pin numbering is tscircuit's convention; follow net names and the fabrication drawing's K mark.
The two MOSFET gates each have a separate 100 Ω resistor and a 100 kΩ gate-to-source pulldown.
Both banks share GPIO4, ensuring they emit the same carrier.

## Electrical budget

At 5.0 V, LED forward voltage 1.35 V and 56 Ω, nominal pulse-on current is approximately
65 mA per LED, 261 mA per driver and 521 mA total. The 1.35 V figure is an engineering
estimate around this current, not a guaranteed datasheet limit. Measure actual current.

Each LED resistor dissipates approximately 0.238 W if continuously on, or 0.079 W during
continuous 1/3-duty carrier. A 0.5 W 1210 resistor is specified to provide margin.
At 5.25 V, 1.0 V LED drop and -1% resistance, estimated current is 76.7 mA and resistor power
0.326 W. Ambient-temperature derating still applies. The board must not be powered above 5.25 V.

TSAL6400's datasheet allows 100 mA continuous at 25 °C, with temperature derating.
This design does not rely on its high-current pulse rating. A 38 kHz carrier with 1/3 duty
has approximately 8.8 µs LED-on time per cycle; command envelopes further reduce average current.
Do not leave a driver asserted continuously. Firmware must initialize GPIO4 low and enforce
bounded transmissions and a timeout. Those firmware protections are not implemented in this PCB delivery.

AO3400A has specified on-resistance up to 48 mΩ at 2.5 V gate drive. With a 3.3 V GPIO drive,
each bank's estimated static MOSFET loss is only a few milliwatts. Switching edges and GPIO
transient current still need oscilloscope measurements. Avoid a different AO3400 variant without review.

The USB adapter budget includes approximately 0.52 A instantaneous LED load plus ESP32 Wi-Fi peaks.
Use a dedicated regulated 5 V, 1.5 A or greater adapter and an adequate USB cable.
Do not assume a computer USB port supplies that current. Verify the purchased module's USB-C
configuration resistors, connector and VBUS routing can carry the load. No second power connector is fitted.
The ESP32 regulator is on the SuperMini; the carrier does not expose unregulated voltage to ESP32 GPIO.
The receiver draws below 1 mA from 3.3 V through a 100 Ω supply filter with 4.7 µF and 100 nF decoupling.
Its output is consequently within the ESP32 input supply range.

## Mechanical assembly

1. Fit SMD parts first. Check 56 Ω is fitted only at R1..R8, not 56 kΩ.
2. Fit C1, 220 µF / 10 V, **6.3 mm body, 2.5 mm lead pitch**, observing polarity.
3. Fit two 1×8 female sockets with 2.54 mm pitch and approximately 8 mm standoff.
4. Check the exact SuperMini pinout before inserting it. USB south, antenna north.
5. The antenna should sit over the notch. Keep metal, wiring and enclosure fasteners away from it.
   The nearby LED ring can still affect RF performance; this notch is not proof of antenna performance.
6. Bend each LED's leads with a jig, protecting the epoxy seal and leaving at least 2 mm of straight lead
   before the bend. Place the LED axis approximately 3.5 mm above the carrier and point it radially outward.
   Follow the K fabrication mark for the cathode; do not fit LEDs vertically.
7. The LED bodies extend beyond the 55 mm carrier. Allow roughly a 70 mm enclosure envelope and verify it mechanically.
8. Fit U2 with the lens facing south. Its upright body and the bulk capacitor must clear the USB cable.
9. Use nylon mounting screws/standoffs. Metal screw-head clearances have not been reserved.

The module, receiver and bent-LED 3D models are **simplified envelope models**, not supplier-certified
mechanical models. Resistor, capacitor and transistor STEP models come from KiCad's standard library.
The 3D view is useful for orientation; it does not certify connector fit or lead forming.

## Prototype acceptance before fabrication release

Check a 1:1 print against the actual SuperMini, sockets, capacitor, receiver and LEDs.
Before powering, inspect MOSFET pin mapping, all LED polarities and electrolytic polarity.
Start with current-limited 5 V. Measure 3.3 V, receiver idle level, per-LED current and bulk-supply droop.
Verify a 38 kHz waveform, GPIO4 boot behavior and resistor/MOSFET temperature during repeated AC frames.
Capture the real Electra remote and establish which protocol its model uses.
Test Wi-Fi and IR reception with all emitters operating, then test coverage at multiple room angles.
Neither optical range nor Electra compatibility has been demonstrated by this layout work.
