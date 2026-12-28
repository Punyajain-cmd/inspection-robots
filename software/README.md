# inspectkit

Design calculations, localization, inspection records, and mission planning for the inspection-robot study. Python 3.10 or later, standard library only.

Everything here is a design calculation or a simulation. The fleet figures are design targets. No output is a field measurement.

## Modules

| Module | What it does |
|---|---|
| `physics` | Traction, wall-press, magnet and suction hold, tether capstan, TE11 cutoff, drag, buoyancy, pressure, drive power, hover power, camera scale, UT thickness, bend force, opening and elbow fit |
| `chainage` | Particle filter on arc length with a slip bias, updates from payout, structural events, sonde, and acoustic range, and a batch smoother |
| `records` | Inspection records with calibration and uncertainty, validation, severity grading, JSON, CSV, and GeoJSON export, and comparison between surveys |
| `fleet` | Catalog of the 30 inspection machines |
| `planner` | Machine selection, mission length, link choice, support equipment, and a pre-survey checklist |
| `safety` | Rule-based monitor for gas, tension, battery, link, and position uncertainty |
| `simulate` | Synthetic survey with wheel slip, used to exercise the filter and the record format |

## Use

From this folder:

```
python -m inspectkit fleet
python -m inspectkit checks
python -m inspectkit plan culvert --access 600 --length 120 --water flooded --defects DEF,SED
python -m inspectkit simulate --length 60 --out out
python -m inspectkit validate out/survey.json
python -m unittest discover -s tests
```

## Record format

Each record carries an asset id, chainage in metres, position uncertainty, a timestamp with time zone, the sensor, a value with its unit, and the calibration. Defect codes and severity grades are a study convention. They are not EN 13508-2 or PACP codes.
