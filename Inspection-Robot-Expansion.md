# Inspection Robots: Expansion

Revision F, 28 December 2026. Companion to `Inspection-Robot-Challenges.md`.

This document adds ten inspection machines, six pieces of field-support equipment, three test rigs, two shop machines, and the `inspectkit` software. It follows the same rules as the original survey: locomotion follows the surface, the sensor is chosen for the defect, the atmosphere decides the powertrain, every reading is tied to a position with an uncertainty, and the vehicle must come back out.

This is a design study. None of these machines has been built or tested. Masses, ranges, and speeds are design targets. Envelopes are bounding boxes of the CAD layouts. Simulation results are labelled as simulations.

## 1. Why these additions

The original survey named several tools it did not draw:

- A small imaging-sonar vehicle for a fully surcharged culvert. That is **Flood**.
- A GPR antenna or impact-echo tool for voids under a culvert invert. That is **Probe**.
- A flying cage for vertical risers larger than about 400 mm. That is **Riser**.
- An external power pack for Sump-C. That is **FS-05**.
- A transparent elbow and tee course for Elbow, an adhesion test on painted and rusty plate, and a Chainage bench in a transparent pipe. Those are **TR-01**, **TR-02**, and **TR-03**.

The other seven machines cover neighbouring confined assets that the original ten challenges did not reach: manholes, flues, silos, wind-turbine towers, dam galleries, wells, and bridge piles. Each one was kept only if an existing machine could not do the job.

## 2. New machines

### 2.1 IR-23 Flood: surcharged-culvert sonar vehicle

**Problem.** When a culvert runs full there is no air gap for a laser profiler and often no reliable floor for tracks. The water is usually turbid.

**Design.** A near-neutrally buoyant vehicle with four horizontal thrusters and one vertical thruster. The pressure tube carries the electronics, and a foam block on top trims buoyancy. An imaging sonar at the nose is the main sensor. A camera is used only when the water clears. A depth sensor and an IMU hold attitude. The tether carries power and data and is the retrieval line.

**Checks.** At 0.3 m/s the drag on the frontal area is about 3.4 N, so small thrusters can hold station. At 30 m depth the gauge pressure is about 294 kPa.

**Limits.** Above 0.3 m/s of current, wait. Debris that can snag the tether ends the run.

**Layout.** 410 x 332 x 226 mm. Enters a 450 mm culvert.

### 2.2 IR-24 Probe: dry-invert void sled

**Problem.** A void under a culvert floor is invisible to a camera.

**Design.** A sled towed behind Section on a second pass. A GPR antenna rides just above the invert. An impact-echo solenoid confirms a suspected void at a stopped station. Position is Section's chainage minus the fixed drawbar offset.

**Limits.** Standing water ruins the GPR return. The procedure refuses a void call on a wet invert.

**Layout.** 400 x 244 x 140 mm.

### 2.3 IR-25 Riser: caged duct flyer

**Problem.** Duct is a floor crawler. A vertical riser has no floor.

**Design.** A small quadrotor inside a 320 mm spherical cage. The cage lets the flyer touch the wall without striking a rotor. A camera, a thermal camera, and a 2D lidar look at the duct wall. A thin safety line is paid out from the hatch.

**Checks.** Momentum theory gives about 250 W to hover at 1.2 kg with four 96 mm rotors. Eight minutes is about 34 Wh delivered, which is a large share of the mass budget. Endurance is the first number to challenge on this machine.

**Limits.** Downwash stirs dust, so the survey is visual and thermal. Thermal leak finding needs a real temperature difference.

### 2.4 IR-26 Shaft: manhole scanner

**Problem.** Manholes are inspected by lowering a person or by a camera on a pole. A pole view has no reliable depth or geometry.

**Design.** A scanner lowered from the FS-03 davit through a 600 mm cover. A rotating ring carries four cameras and lamps, and a lidar sits above it. A gas module at the bottom reads the air near the benching. Depth is the payout on the davit sheave encoder.

**Output.** Wall images and geometry against depth, for manhole coding.

**Layout.** 300 x 300 x 468 mm.

### 2.5 IR-27 Stack: flue climber

**Problem.** Chimney and flue linings crack and lose section. Access from the top is slow and dangerous for people.

**Design.** A wall-press climber with two levels of three actuated arms at 120 degrees. Each arm carries a drive wheel. A laser ring measures the section and a camera head looks at the lining. A safety line from the top takes the weight if an arm loses contact.

**Checks.** For 10 kg, friction 0.4, 20 N of tether drag, and a safety factor of 1.5, each of the six arms needs about 74 N.

**Limits.** Only in a flue that is isolated, cooled, and gas-tested. Bore 400 to 700 mm.

### 2.6 IR-28 Silo: roof-hatch pendant

**Problem.** Silo walls and hoppers wear and crack. Grain dust can explode and bridged grain can collapse.

**Design.** A pendant hung from the roof hatch. A pan-tilt camera head and a lidar inspect from the centreline. A dust and gas sensor is on the body. The pendant never rests on stored material.

**Limits.** The silo is emptied and ventilated first. The pendant needs dust-ignition protection before any real use.

**Layout.** 260 x 260 x 407 mm.

### 2.7 IR-29 Tower: wind-tower weld crawler

**Problem.** The welds inside a steel wind-turbine tower are long and high up.

**Design.** A magnetic four-wheel crawler with an ACFM or phased-array probe under the chassis and a weld-tracking sensor at the front. A mechanical release lets the magnets go. Height is tether payout from the door.

**Checks.** To resist sliding on a vertical wall at 9 kg, friction 0.5, 10 N drag, and a safety factor of 2, the magnets need about 390 N of normal force in total.

**Limits.** The turbine is stopped and locked out.

**Layout.** 343 x 228 x 137 mm.

### 2.8 IR-30 Gallery: dam-gallery crawler

**Problem.** Dam galleries are long, wet, and stepped. Cracks and seepage are logged by walking crews.

**Design.** A tracked crawler with flippers. A mast carries a camera with a laser pair that gives scale at a known range, and a thermal camera. A moisture probe on a side arm touches the wall. A lidar maps the gallery.

**Checks.** A 60 degree, 3840 pixel camera at 0.5 m gives about 0.15 mm per pixel, so cracks near 0.3 mm are only two pixels wide. Fine cracks need a closer station or a narrower lens.

**Layout.** 528 x 347 x 339 mm.

### 2.9 IR-31 Bore: well-casing sonde

**Problem.** Water-well casings and screens corrode, crack, and clog.

**Design.** A 60 mm sonde lowered on a cable. Spring centralisers hold it on the axis. A down-view camera leads and a rotating side-view camera inspects the casing. A conductivity cell logs the water.

**Checks.** At 300 m of water the thin-wall hoop stress in a 60 mm tube with a 3 mm wall is about 29 MPa. Buckling under external pressure and the seal design still need a proper check.

**Limits.** Disinfect before and after a drinking-water well.

### 2.10 IR-32 Pile: bridge-pile crawler

**Problem.** Bridge piles deteriorate at the splash zone and below the waterline.

**Design.** Two hinged half-rings close around a round pile. Rubber rollers drive the frame along it. A camera and an imaging sonar look at the surface, and a UT shoe checks steel piles.

**Limits.** Pile diameter 300 to 500 mm. Work in slack water. The pile in the layout is a reference body.

## 3. Field support

| Sheet | Equipment | Purpose |
|---|---|---|
| FS-01 | Culvert portal ramp | Gets a tracked crawler over the step into a culvert and keeps the tether off the edge |
| FS-02 | Operator console | Video, chainage, gas, and tension display, with a hard-wired emergency stop |
| FS-03 | Manhole davit and tripod | Lowers equipment through a manhole and measures payout. Not person-rated |
| FS-04 | Wash-down tray | Rinses and disinfects a robot after retrieval |
| FS-05 | External hydraulic power pack | Drives Sump-C from outside the classified space |
| FS-06 | Recovery winch | Pulls a stalled robot out, with a load-cell limit |

## 4. Test rigs

| Sheet | Rig | What it tests | Proposed pass criterion |
|---|---|---|---|
| TR-01 | Elbow and tee course | Elbow through two 90 degree bends and a tee in 100 mm clear pipe | Ten runs through each feature and a power-off pull-out |
| TR-02 | Adhesion rig | Magnet and suction hold on clean, painted, and rusted steel and on concrete, from flat to overhead | Worst-surface hold exceeds the design requirement |
| TR-03 | Chainage bench | Position estimate against a tape in a 3 m clear pipe with joints and a slip section | Error inside the published uncertainty at each station |

These criteria are proposals for a future build. No rig has been built.

## 5. Shop additions

The original route had a saw, a lathe, a furnace, a quench tank, a spring tool, and a proof stand. Hulls and guards are folded and joined shells, so two machines were added.

- **MF-07 sheet press brake.** 800 mm bed, 3 mm 6061 sheet. An air bend of 0.8 m of 3 mm sheet over a 24 mm die is estimated at about 132 kN, inside the 150 kN rating. Bend in the soft temper before heat treatment.
- **MF-08 weld and fixture bench.** TIG welding on a flat fixture table with a screen and fume extraction.

The lathe tool post now stands on a riser, so the turning tool is held at centre height.

All made bodies on the new robots fit the existing saw, lathe, furnace, and quench capacities. Larger frames on the field-support equipment and test rigs are bought as cut stock.

## 6. Software

`software/inspectkit` is a standard-library Python package.

- **Physics.** The inequalities in Section 1.3 of the survey, written as functions.
- **Chainage.** A particle filter on arc length with a slip bias, and a batch smoother.
- **Records.** The record tuple from Section 1.1 of the survey, with uncertainty and validation.
- **Planner.** Picks a machine from the asset type, access size, length, water, defects, and hazard class, and explains why others were rejected.
- **Safety.** A rule-based monitor that returns continue, hold, return, or stop.
- **Simulation.** A synthetic survey with wheel slip.

In the default simulation, a 60 m run with 12 percent wheel slip, raw odometry has an RMS error of about 5.1 m and the filter about 0.08 m. The simulation generates its own measurements from the same assumptions the filter uses, so this shows that the code works. It does not show field accuracy.

## 7. Findings from the calculations

- With a 2 N base tension and friction 0.2, ten 90 degree bends raise tether tension to about 46 N. At the low end of Elbow's 40 N traction target, nine bends is the limit. A lower-friction sheath or a relay is needed for longer runs.
- Riser's hover power makes its endurance target tight.
- Gallery's camera resolves cracks of about 0.3 mm only marginally at 0.5 m.

## 8. Build order for the additions

1. TR-03 Chainage bench, alongside Chainage.
2. TR-01 elbow course, alongside Elbow.
3. TR-02 adhesion rig, before any magnetic or suction crawler.
4. FS-02 console and FS-06 recovery winch, before the first field trial.
5. Shaft and Bore, which are lowered and have the simplest motion.
6. Probe, Gallery, and Tower, which reuse existing chassis ideas.
7. Flood, Stack, Pile, Silo, and Riser last.

## 9. Assumptions to challenge

- Friction coefficients of 0.2 to 0.5 used in the checks.
- The mass targets, which have not been weighed.
- Whether a 320 mm cage fits and flies stably in a 400 mm riser.
- Whether GPR on a towed sled gives a usable return through a culvert floor.
- The range and speed figures in the fleet catalog.
