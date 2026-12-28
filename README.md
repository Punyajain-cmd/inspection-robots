# Inspection robots for confined infrastructure

Design study by Punya Malaiya Jain, IIT Madras.

Ten confined-infrastructure inspection jobs, each with a machine derived from the constraint rather than from one shared chassis, plus an expansion of ten more machines. The set includes 53 parametric CAD layouts, first-angle design sheets, editable FreeCAD documents, field-support equipment, test rigs, a shop route from wrought stock, design software, a website, and a design-study paper.

This is a design study. The machines have not been built or tested for this work. The sheets are marked DESIGN LAYOUT, NOT FOR MANUFACTURE.

## Published copies

- Study page: https://inspection-robots.vercel.app/
- Portfolio page: https://punyajain.vercel.app/inspection-robots/
- Personal site: https://punya-personal-site.vercel.app/inspection-robots/
- Dataset: https://huggingface.co/datasets/punyajain/inspection-robots
- Paper: `papers/inspection-robots-design-study.pdf`
- Manufacturing route: `papers/manufacturing-route.pdf`

## What is here

- `Inspection-Robot-Challenges.md` — survey and first-principles designs, compiled 14 December 2026.
- `Inspection-Robot-Expansion.md` — Revision F additions, 28 December 2026.
- `papers/inspection-robots-design-study.pdf` — public design-study paper, 25 December 2026, expanded 28 December 2026.
- `papers/manufacturing-route.pdf` — stepwise route from wrought stock, 28 December 2026. Not a qualified process.
- `papers/engineering-calculations.pdf` — design checks and a localization simulation.
- `papers/operations-and-validation.pdf` — fleet, survey sequence, safety defaults, and a validation plan.
- `cad/` — CadQuery source for the robots (`robots.py`, `expansion.py`), field support and test rigs (`support.py`), and the shop machines (`machines.py`).
- `cad/out/` — STEP, STL, PDF, PNG, DXF, pictorials, FreeCAD, manifest, and the drawing index. Sheets are Revision F, 28 December 2026. Shop machines are sized to the measured robot blanks.
- `software/` — `inspectkit`, a standard-library Python package for design checks, Chainage localization, inspection records, planning, safety, and simulation.
- `web/` — the static study website.

## Machines

| Sheet | Name | Job |
| --- | --- | --- |
| IR-01 | Section | Culvert and small-tunnel survey |
| IR-02 | Plate | Hull thickness and CP afloat |
| IR-03 | Bay | Ballast-tank close-up |
| IR-04 | Skin | Blade contact ultrasound |
| IR-05 | Sheath | Cable-rider closer look |
| IR-06 | Index | Tubesheet clean and NDE |
| IR-07 | Stride | Vessel-wall crawl |
| IR-08 | Skid | Flooded-conduit survey |
| IR-09 | Dredge | Conduit cleaning |
| IR-10 | Cess | Rail-culvert inspection |
| IR-11 | Cell | Concrete box girder |
| IR-12 | Diaphragm | Steel box-girder inchworm |
| IR-13 | Row | Irrigation drip-line survey |
| IR-14 | Duct | HVAC hygiene crawl |
| IR-15 | Ward | Hospital air sampling |
| IR-16 | Void | Collapsed-building search snake |
| IR-17 | Chainage | Position kit: sonde, reel, receiver |
| IR-18 | Elbow | Sub-100 mm pipe, bends and a tee |
| IR-19 | Sump-C | Hydrocarbon tank cleaner |
| IR-20 | Reel | Survey tether reel |
| IR-21 | Sump-B | Ballast-mud dredge |
| IR-22 | Main | Buried irrigation-main leak tractor |
| IR-23 | Flood | Surcharged-culvert sonar vehicle |
| IR-24 | Probe | Dry-invert void sled |
| IR-25 | Riser | Caged vertical-duct flyer |
| IR-26 | Shaft | Manhole scanner |
| IR-27 | Stack | Flue climber |
| IR-28 | Silo | Silo roof-hatch pendant |
| IR-29 | Tower | Wind-tower weld crawler |
| IR-30 | Gallery | Dam-gallery crawler |
| IR-31 | Bore | Well-casing camera sonde |
| IR-32 | Pile | Bridge-pile clamp crawler |
| FS-01 to FS-06 | Field support | Ramp, console, davit, wash-down tray, power pack, recovery winch |
| TR-01 to TR-03 | Test rigs | Elbow course, adhesion rig, Chainage bench |
| MF-01 to MF-08 | Shop machines | Saw, lathe, furnace, quench, spring tool, proof stand, press brake, weld bench |

## Software

```text
cd software
python -m inspectkit plan culvert --access 600 --length 120 --water flooded
python -m inspectkit simulate
python -m unittest discover -s tests
```

## Rebuild

CadQuery needs Python 3.12. From this folder:

```text
cad\.venv\Scripts\python.exe cad\build_all.py
"C:\Program Files\FreeCAD 1.0\bin\freecadcmd.exe" cad\to_freecad.py
cad\.venv\Scripts\python.exe papers\build_paper.py
cad\.venv\Scripts\python.exe papers\build_route.py
cad\.venv\Scripts\python.exe papers\build_expansion_docs.py
cad\.venv\Scripts\python.exe cad\audit_capacity.py
cad\.venv\Scripts\python.exe web\build_site.py
```

Rebuilding from the Python source overwrites the FreeCAD documents.

## Limits

Vendor numbers in the survey are vendor claims. Layout envelopes are CAD bounding boxes. Heat-treatment times on the shop sheets are design checks, not furnace logs. Software localization results are simulations.
