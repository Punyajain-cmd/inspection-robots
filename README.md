# Inspection robots for confined infrastructure

Design study by Punya Malaiya Jain, IIT Madras.

Ten confined-infrastructure inspection jobs, each with a machine derived from the constraint rather than from one shared chassis. The set includes parametric CAD layouts, first-angle design sheets, editable FreeCAD documents, a shop route from wrought stock, and a design-study paper.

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
- `papers/inspection-robots-design-study.pdf` — public design-study paper, 25 December 2026, sheets revised 27 December 2026.
- `papers/manufacturing-route.pdf` — stepwise route from wrought stock, 27 December 2026. Not a qualified process.
- `cad/` — CadQuery source for the robots and the shop machines.
- `cad/out/` — STEP, STL, PDF, PNG, DXF, FreeCAD, manifest, and the drawing index. Sheets are Revision E, 27 December 2026. Shop machines are sized to the measured robot blanks.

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
| MF-01 to MF-06 | Shop machines | Saw, lathe, furnace, quench, spring tool, proof stand |

## Rebuild

CadQuery needs Python 3.12. From this folder:

```text
cad\.venv\Scripts\python.exe cad\build_all.py
"C:\Program Files\FreeCAD 1.0\bin\freecadcmd.exe" cad\to_freecad.py
cad\.venv\Scripts\python.exe papers\build_paper.py
cad\.venv\Scripts\python.exe papers\build_route.py
```

Rebuilding from the Python source overwrites the FreeCAD documents.

## Limits

Vendor numbers in the survey are vendor claims. Layout envelopes are CAD bounding boxes. Heat-treatment times on the shop sheets are design checks, not furnace logs.
