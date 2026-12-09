# IR360 mechanical manufacturing package - Revision A

Status: PROTOTYPE / FIRST ARTICLE REQUIRED. Five A3 sheets, dimensions in millimetres.
Prepared for FFF printing in black PETG. These are proposed finished-part requirements;
printer capability and the actual assembled electronics have not yet been physically verified.

## Drawing contents

1. Part identification, envelope, material and mechanical bill of materials.
2. Base dimensions, datum definitions, mounting coordinates and exact section A-A.
3. Cable / receiver openings, emitter aperture profile and all eight axis coordinates.
4. Lid top and underside views, section B-B, lip fit, holes and vent locations.
5. General and specific tolerances, finishing instructions and first-article acceptance.

The views come from the saved native FreeCAD BRep, not traced screen images.
The geometry is read without modifying the source CAD. Small section hatching and annotations
are authored in the PDF. The companion inspection CSV has blank measured / pass-fail columns.

## Manufacturing instructions

Use the STEP geometry for features not explicitly dimensioned. Use the PDF for tolerances and
postprocessing. The STL files retain their original nominal geometry and printing orientation.
In particular, the four lid holes are nominal 3.4 mm in CAD/STL: finish these to
3.60 +0.20/-0.00 mm after printing as called out on the drawing. Tap the six printed
2.6 mm pilots M3 x 0.5. Test the actual screws for retention before using them on the assembly.
Do not break through the outside bottom under the two PCB posts.

Start by printing the fit coupon. For the full parts, begin with a 0.4 mm nozzle, 0.2 mm layers,
four perimeters, 20% infill and solid local screw bosses. Record the agreed material supplier,
grade, printer and settings after the first successful fit. The tight mounting coordinate limits
may require a finishing jig; confirm capability with the printer operator before repeat production.

Main dimensions: 78 mm diameter; assembled plastic body 30.4 mm high. Nominal wall 2.0 mm,
floor / lid roof 2.4 mm. Finished inner diameter 74.00 to 74.20 mm; lip diameter 73.10 to
73.30 mm. This gives 0.35 to 0.55 mm radial clearance, before form / surface deviations.

Hardware: four steel M3 x 10 pan-head lid screws (head diameter 6.0 mm maximum),
and two nylon M3 x 6 PCB screws. Hardware is not included. Check actual screw heads,
PCB clearance, component heights, LED alignment, USB cable bending, IR and Wi-Fi.
The first article must fit and operate before approving repeat production.

Material reference: [Prusa PETG guide](https://help.prusa3d.com/article/petg_2059).
The drawing does not assign a material certification or a guaranteed printer accuracy.

## Reproduce

Run `export_drawing_geometry.FCMacro` in FreeCAD, then run `python3 build_drawings.py`
from this directory using a Python environment with ReportLab. The geometry JSON and
manifest record the source CAD SHA-256 so stale projections are rejected.
