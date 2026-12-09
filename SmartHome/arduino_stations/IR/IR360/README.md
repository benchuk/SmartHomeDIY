# IR360: an AI-generated ESP32 IR blaster prototype

> The entire project idea and project-specific design were 100% AI-generated.
> This device has not been tested on real hardware. The enclosure has not been physically fit-tested.
> The recorded results below are software, CAD and simulator checks. Real AC compatibility remains unverified.

IR360 is a proposed USB-powered, Wi-Fi-capable infrared blaster for an ESP32-C3 SuperMini.
Eight infrared LEDs point outward around a circular printed circuit board (PCB).
The 360-degree name describes the intended horizontal arrangement; room coverage has not been measured.
Wi-Fi control firmware and the real air-conditioner protocol are unfinished.

## Files to open or download

| File | Purpose |
|---|---|
| [KiCad PCB](hardware/manufacturing/ir360.kicad_pcb) | Routed carrier board |
| [KiCad schematic](hardware/manufacturing/ir360.kicad_sch) | Electrical drawing |
| [Component list](hardware/manufacturing/bom.csv) | Bill of materials (BOM), quantities and part numbers |
| [Gerbers and drill files](hardware/manufacturing/gerbers/) | PCB fabrication data |
| [FreeCAD model](enclosure/IR360-Enclosure.FCStd) | Editable assembled enclosure |
| [Exploded FreeCAD model](enclosure/IR360-Enclosure-Exploded.FCStd) | Lid raised for inspection |
| [STEP assembly](enclosure/exports/ir360-enclosure-assembly.step) | Solid geometry for other CAD programs |
| [Base STL](enclosure/exports/ir360-base.stl) | Floor-down print mesh |
| [Lid STL](enclosure/exports/ir360-lid.stl) | Outside-face-down print mesh |
| [Fit coupon STL](enclosure/exports/ir360-pcb-fit-coupon.stl) | Small mounting/hole test print |
| [Combined print plate](enclosure/delivery/ir360-print-plate.stl) | Both parts, separate closed shells |
| [Manufacturing PDF](enclosure/drawings/IR360-Mechanical-Manufacturing-RevA.pdf) | Five A3 sheets, dimensions and proposed tolerances |
| [Inspection CSV](enclosure/drawings/IR360-inspection-plan.csv) | Blank first-article measurement record |
| [Assembly movie](enclosure/animation/ir360-assembly.mp4) | CAD animation of PCB insertion and lid closure |
| [Simulator](simulation/) | ESP32-C3 diagnostic source and circuit |
| [Chat summary](blog/chat-summary.md) | Copyable context for another AI |
| [Blog writing brief](blog/blog-brief.md) | Specifications, chronology, evidence and costs |
| [Blog draft](blog/blog-post-draft.md) | Editable article with disclosure |
| [Images and captions](blog/assets.md) | Relative links, captions and alt text |

These relative links work from this checkout and from the repository after the commit is pushed.
The ZIP created by `python3 scripts/package_release.py` contains the source and media.
The generated ZIP is ignored by Git; upload it as a release attachment if a public download is needed.
See the [release privacy and integrity checks](docs/release-checks.md) for their scope.

## Hardware and mechanical details

The carrier is nominally 55 mm across, with two copper layers and a 1.6 mm FR4 substrate.
It has an antenna notch and two 3.2 mm mounting holes. GPIO4 drives two AO3400A MOSFETs
(electronic switches), with four TSAL6400 940 nm LEDs per switch. Both banks transmit together.
Each LED has its own 56 ohm, 0.5 W resistor. A TSOP38438 38 kHz receiver connects to GPIO3.
The intended supply is regulated 5 V through the module's USB-C socket, with at least 1.5 A available.
Actual supply current, USB routing and temperature still require measurements.

The proposed black PETG enclosure is 78 mm in diameter and 30.4 mm high, excluding screw heads.
It has a 2 mm nominal wall, 2.4 mm floor/roof, eight emitter windows, a receiver opening and a cable exit.
The lid uses four M3 x 10 steel screws. The board uses two M3 x 6 nylon screws.
See [assembly details](enclosure/README.md) and [electrical assumptions](docs/hardware.md).

## Software used and installation

The versions used for the original digital work were KiCad 10.0.7, FreeCAD 1.1.4 and
tscircuit 0.0.2959. These identify the recorded environment, not a requirement to install obsolete software.
Choose official supported installers for the operating system and record the actual versions used.

| Work | Software | Official source |
|---|---|---|
| PCB editing and export | KiCad and its bundled Python | https://www.kicad.org/download/ |
| Mechanical CAD | FreeCAD, including Part, MeshPart, Draft and TechDraw | https://www.freecad.org/downloads.php |
| Circuit source | Node.js/npm, Bun, tscircuit | https://nodejs.org/ and https://bun.sh/docs/installation |
| Drawings and verification | Python 3, ReportLab, pdfplumber, pypdf | https://www.python.org/downloads/ and requirements-maker.txt |
| PDF page rendering | Poppler (`pdftoppm`) | https://poppler.freedesktop.org/ |
| Video encoding | FFmpeg and ffprobe | https://ffmpeg.org/download.html |
| Simulator | Wokwi, PlatformIO and IRremote | https://wokwi.com/ and https://docs.platformio.org/ |
| Browser launcher | Node/npm and pinned Playwright CLI | https://github.com/microsoft/playwright-cli |

On macOS, inspect installed applications and executables first. Homebrew can install missing
KiCad/FreeCAD casks and FFmpeg/Poppler packages after checking their current formula names.
A Python virtual environment keeps the PDF tools out of the system Python:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-maker.txt
```

FreeCAD modules run inside FreeCAD. KiCad's `pcbnew` module normally requires KiCad's bundled Python.
Do not try to satisfy either dependency by installing an unrelated pip package.
The original scripts target macOS app paths. Adapt those application paths for other systems.
The CAD files can be opened directly without running the generation scripts.

### Rebuild and run

1. For the PCB, install Node/npm and Bun, then run `npm --prefix hardware ci`,
   `npm --prefix hardware run build` and `bash hardware/scripts/export.sh` from this directory.
   The export script reads KiCad's bundled CLI/Python from its macOS application location.
2. For the enclosure, edit `enclosure/parameters.json` and execute `enclosure/build_enclosure.FCMacro`
   using FreeCAD's Macro dialog. The macro must receive its real `__file__` path, or set
   `IR360_ENCLOSURE_DIR` inside FreeCAD to the absolute enclosure directory.
   If executing through the Python console, pass `{'__file__': macro_path}` as the globals
   argument to `exec(compile(...))`. Do not replace the path with another person's home directory.
3. Run `python3 enclosure/verify_meshes.py` after generating new STL files.
4. Run the drawing export macro inside FreeCAD, then `python3 enclosure/drawings/build_drawings.py`.
   The original lettering and PDF generator use Arial from macOS. To regenerate elsewhere,
   configure a locally licensed font. Font files are not bundled.
5. Open https://wokwi.com/projects/new/esp32-c3 and load `simulation/sketch.ino`,
   `simulation/diagram.json` and `simulation/libraries.txt`. Or run
   `python3 simulation/run_simulator.py` with Node/npm installed. It opens an unsaved draft.
6. For a local firmware build, install PlatformIO 6.2.0 in a virtual environment and run
   `pio run --project-dir simulation`. No compiled firmware is supplied in this public bundle.
7. For the assembly movie, render frames using `enclosure/animation/render_assembly.FCMacro`
   inside FreeCAD, then run `bash enclosure/animation/encode_movie.sh` with FFmpeg installed.
   That delivery helper intentionally targets the user's Desktop and refuses a conflicting file.

No cloud login, API key or paid plan is included. Wokwi's optional command-line simulator needs
user-provided access; the browser simulator was used for the recorded checks.
Never paste credentials into the source, README, simulator diagram or a chat summary.

## Copy this instruction to an AI

> Work only in the IR360 project directory inside SmartHomeDIY. Read this README, docs/hardware.md,
> enclosure/README.md and simulation/README.md before changing the design.
> Preserve the disclosure: the entire idea and project-specific design were 100% AI-generated;
> the device has not been tested on real hardware. Do not claim real AC compatibility or 360-degree range.
> Inspect the operating system, repository branch, existing edits and installed tools first.
> Use official documentation to download and install only the software needed for the requested task.
> Use KiCad for PCB review, FreeCAD for editable mechanical CAD, Python for drawings/checks,
> FFmpeg for the movie and Wokwi for diagnostic simulation. Keep dependency versions recorded.
> Keep PCB coordinates, mounting positions and component envelopes consistent between CAD and electronics.
> Regenerate manufacturing exports only when required, keep previous evidence and record new checks separately.
> Distinguish compilation, board design rules, CAD fit, simulated signals and physical measurements.
> The simulator uses demo NEC codes; capture the actual remote before implementing a real AC protocol.
> Do not order hardware, start a paid subscription, publish a cloud project or push Git without authorization.
> Do not copy home-directory files, private AI skills, credentials, shell history or unrelated projects.
> Scan source, documents, CAD archives and any release ZIP for private material before a commit.
> Keep source licenses and upstream notices. Show the user the resulting files and the evidence checked.

## Recorded checks and limits

The October 19, 2026 records show zero KiCad design-rule violations and zero unconnected items
for the enabled checks. Source-build warnings remain; a separate schematic electrical-rule review
and full schematic/PCB parity certification were not established.
The CAD reports show valid solids, readable STEP exports and zero nominal component interference.
The Wokwi browser report records 12 passed checks. Independent waveform decoding found seven
NEC frames at 37,986.7 Hz and 32.81% duty. These are historical records, not physical test results.

A fresh simulation initially showed GPIO4 high for about 180 ms before sketch setup; a later
restart started low. The simulator does not model the actual MOSFET gate pulldowns. Physical
power-up, reset, USB current, temperature, optical range and Wi-Fi behavior remain unverified.
The diagnostic firmware is not production firmware for an assembled AC controller.

Print and measure the fit coupon, inspect the actual parts, perform current-limited power tests,
capture the real remote and test the AC with the final enclosure before claiming it works.
The mechanical PDF states proposed finished-part tolerances; a printer has not demonstrated them.
The lid's CAD clearance holes are 3.4 mm pilots; the drawing specifies finishing to 3.60 +0.20/-0.00 mm.

## Open-source terms

Project-specific hardware/CAD and their generation scripts use [CERN-OHL-P-2.0](LICENSE).
Diagnostic software in `simulation/` uses [MIT](simulation/LICENSE).
The new blog prose is [CC0-1.0](LICENSES/CC0-1.0.txt), to the extent rights apply.
KiCad library models retain their upstream terms. See [the license map](LICENSES.md).
The parent SmartHomeDIY MIT license does not replace this subproject's explicit hardware license.
Tools and external services are dependencies, not part of this source release.
