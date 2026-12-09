# Writing brief: IR360

The entire project idea and project-specific design were 100% AI-generated.
The device has not been tested on real hardware. Keep both statements near the start of the article.

## What the article can describe

The useful story is how an AI-generated device concept became a set of inspectable files:
a routed PCB, an editable enclosure, manufacturing drawings, a CAD assembly movie and a running
ESP32-C3 diagnostic simulation. The work reached the digital prototype stage.

Codex generated and revised project-specific files and operated native engineering tools on a Mac.
KiCad and FreeCAD performed their own geometry/export operations. A personal DIY-Maker skill was
also created for later Codex/Claude projects; the private skill is not included in this release.
Do not imply that existing tools, upstream component libraries or supplier datasheets were AI-created.

## Technical facts

The design has an ESP32-C3 SuperMini on a nominal 55 mm, two-layer carrier. Eight 940 nm
TSAL6400 emitters point outward. Two AO3400A switches share GPIO4; a TSOP38438 receiver uses GPIO3.
The intended input is regulated 5 V USB. The [BOM](../hardware/manufacturing/bom.csv) contains exact
quantities and manufacturer part numbers. [Hardware notes](../docs/hardware.md) state the assumptions.

The enclosure is a proposed black PETG print, 78 mm in diameter and 30.4 mm high. The model includes
mounting posts, a locating lip, eight emitter windows, receiver/cable openings and lid vents.
It uses four steel M3 x 10 lid screws and two nylon M3 x 6 board screws. Printable base/lid files
and a small fit coupon are supplied. [Enclosure notes](../enclosure/README.md) explain assembly.

The five A3 drawing sheets specify dimensions and proposed finished-part tolerances.
The nominal mating clearance is 0.35 mm radially. Hole finishing is explicit: the lid's nominal
3.4 mm printed pilots are finished to 3.60 +0.20/-0.00 mm. No printer has demonstrated these tolerances.

The assembly movie is a 14-second render of actual CAD placements, with the board lowered into the
base and the lid positioned and closed. It is not footage of a physical assembly.

## Evidence the article can quote

The retained October 19, 2026 PCB report records zero design-rule violations and zero unconnected
items for the enabled rules. It also records matching pad/net/drill data after PCB finishing.
Source warnings remained; schematic electrical-rule validation was not independently certified.

The CAD reports record valid final solids, STEP re-import and zero nominal intersections with the
modeled component envelopes. All eight nominal emitter cones cleared the apertures.
These results establish geometric properties of the saved models, not a successful print or optical test.

The Wokwi browser report records 12 passed checks. The waveform analysis decoded seven NEC frames
and measured a median 37,986.7 Hz carrier with 32.81% duty. The simulator rejects bad temperature
input and rapid repeat sends, captures remote commands and replays a captured NEC command.
The eight visible LEDs are activity indicators; MOSFET current and IR optics are not simulated.

Requested power and temperature are internal demo values. The simulator does not receive an AC
acknowledgement, and its synthetic messages are not a verified Electra protocol implementation.
A fresh simulation showed an initial GPIO4 high interval of about 180 ms. Physical startup behavior
and gate bias are unresolved checks. Do not describe reset behavior as physically safe or validated.

The relevant records are [PCB validation](../docs/validation.md),
[CAD validation](../enclosure/evidence/validation.json),
[browser checks](../simulation/evidence/browser-validation.json) and
[waveform analysis](../simulation/evidence/waveform-validation.json).
These are historical checks. Preparing the writing package did not rerun the full engineering workflow.

## Cost language

Use these only as the earlier planning estimates: USD 21 to 36 for parts with self-printing,
or ILS 150 to 310 including outsourced local printing. Shipping, tax and assembly labor were extra.
These were not receipts, orders or refreshed December prices. Minimum quantities can change checkout cost.

AliExpress listing prices came from archived trackers, with selected variants and Israel delivery
unverified. JLCPCB/PCBWay promotions were conditional coupon offers. A free bare-board fabrication
promotion did not establish a free assembled controller or free shipping. Recheck current offers if cost
will be a claim in the published article.

## Suggested article order

1. Put the AI-generation and hardware-untested disclosure before the first result claim.
2. Explain the proposed device and why a ring of emitters was chosen by the AI-generated design.
3. Show the circuit/PCB and explain the common transmit signal and receiver.
4. Show the enclosure and the manufacturing PDF, with a clear prototype label.
5. Embed the assembly movie and label it as a CAD animation.
6. Describe the browser tests and measured simulated waveform.
7. List the source downloads and licenses, then state the remaining physical tests.

Do not invent a build duration, order history, successful AC demonstration, printed-part photo,
energy-saving result, range measurement, certification or personal anecdote.

## Links and media

The [project README](../README.md) links the editable files and exports.
[Assets and captions](assets.md) contains captions that distinguish renders from photos.
[The article draft](blog-post-draft.md) is an editable starting point, not a published post.
Use a public repository or release URL only after the commit/asset has actually been uploaded.
