# Inspection Robots for Confined Infrastructure

A working design document for ten challenges. For each one: the environment and the defects that matter, what industry actually fields, what academia has demonstrated, where the gap is, and a design derived from the constraints rather than from a catalogue.

Compiled 14 December 2026. Vendor numbers below are vendor specifications or vendor claims, and are labelled as such. Academic results are labelled as demonstrated, simulated, or proposed. Where a number is a design choice in this document, it is labelled as a target.

---

## How to use this document

Read Section 1 once. It is the shared physics. Then each challenge stands alone: state of the art first, design second.

The ten designs, and the one-line reason each exists:

| # | Name | Job | The constraint that decides the machine |
|---|---|---|---|
| 1 | **Section** | Culvert and small-tunnel condition survey | Mixed water, silt, and a section that is not a round sewer |
| 2 | **Plate** and **Bay** | Hull thickness and CP afloat; ballast close-up | Ferrous plate, class-society evidence, manhole access |
| 3 | **Skin** and **Sheath** | Blade subsurface defects; cable-corridor health | Contact ultrasound for composites; fibers beat robots for cable temperature |
| 4 | **Index** and **Stride** | Tube-bundle clean and NDE; vessel-wall crawl | A 19 mm tube is not a crawler problem; a manway is |
| 5 | **Skid** and **Dredge** | Flooded conduit survey; biofouling removal | Turbid water makes cameras secondary; debris must be pumped, not carried |
| 6 | **Cess**, **Cell**, **Diaphragm** | Rail culvert; concrete box; steel box girder | Possession time, a floor with steps, or diaphragms with no floor |
| 7 | **Row**, **Duct**, **Ward**, **Void** | Irrigation, HVAC, hospital air, collapsed buildings | Four different signals; four different machines |
| 8 | **Chainage** | Position, filtering, and links for all of the above | A pipe is a 1-D manifold; GPS does not exist inside it |
| 9 | **Elbow** | Visual crawl through sub-100 mm pipe with sharp 90° bends | Rigid length versus bend chord, and tether capstan drag |
| 10 | **Sump** | Petroleum sludge out of ship and storage tanks | Yield stress, Zone 0, and a 600 mm manhole |

Shared hardware shows up again in Section 12. Build order is in Section 13.

---

## 1. Shared frame

### 1.1 What the robot is for

The useful output is a measurement tied to a place on an asset, good enough that someone can decide to dig, weld, plug a tube, clean, or walk away. A video with no chainage is a recording. A thickness reading with no plate number is a number. Every design below is judged on whether it produces `(asset id, position, time, sensor value, calibration)` and whether the vehicle can be retrieved if it dies.

### 1.2 Locomotion follows the surface

The standard academic split, stable since Roh and Choi’s surveys and repeated in later reviews (Rusu and Tatar, *Applied Sciences*, 2022; John and Shafeek, *IOP Conf. Ser.*, 2022), is:

| Type | How it moves | Where it is the right answer |
|---|---|---|
| PIG | Pushed by the product | Long, constant-diameter, fluid-filled lines with launchers and receivers. No steering. |
| Wheeled, free | Like a small car | Dry or shallow horizontal floors: ducts, concrete boxes, culvert inverts |
| Wheeled, wall-pressed | Springs or actuators push wheels into the wall at 120° | Round pipes from about 70 mm up, including vertical |
| Tracked | Large contact patch | Silt, steps, debris, sludge |
| Inchworm | Clamp, extend, release | Very small bores, or steel boxes full of diaphragms |
| Screw / helical | Angled wheels roll forward as the body spins | Simple mechanics, awkward to reverse |
| Legged / suction | Feet with cups or magnets | Curved composites, complex steel |
| Magnetic wheel or track | Permanent magnets supply the normal force | Any ferrous wall, any orientation |
| Swimming | Thrusters, near-neutral buoyancy | Fully flooded volumes with no reliable floor |
| Snake / continuum | The body is the propulsor | Rubble voids and irregular gaps |

Wall-press is the most common research architecture because a round pipe gives you a normal force you can design. Rusu and Tatar’s review makes the practical distinction: a spring adapts to diameter and is simple, and it cannot change contact force when the pipe goes vertical or slimy. An actuator can, and it costs space, power, and failure modes. At sub-100 mm there is often no room for the actuator, so the spring is sized for the worst case (vertical, wet, pulling tether) and the elbow is handled by compliance rather than by force control on every arm.

Hybrid machines are common in papers and rare as products. The hybrids that have earned their complexity are specific: floor-drive plus magnet feet inside a steel box girder, and a tubesheet indexer that is not a mobile robot at all.

### 1.3 Adhesion and traction, as inequalities

Write these down before choosing motors.

**Traction.** Drawbar pull is at most `μ N`, where `N` is the normal force and `μ` is the friction coefficient of the real surface, not the dry-lab one. Wet plastic and slime are often `μ ≈ 0.2–0.4`. Oily steel can be lower. If `μ N` is below the sum of weight component, tether drag, and process force (brush, auger, probe), the vehicle slips or stalls.

**Wall-press.** For three radial arms, `N_total` is set by springs. Too high and the robot jams in an elbow and wastes power. Too low and it falls in the vertical. Size for vertical plus tether, then check the elbow packing separately.

**Magnets.** Holding force must cover submerged or overhead weight, current or wind drag, and a safety factor. Wheeled magnets usually fail by peel at the trailing contact, not by clean pull-off, so the magnet circuit and the wheelbase matter as much as the datasheet pull force. Permanent magnets hold with the power off. That is the right default overhead and underwater. Electromagnets let go when the cable is cut.

**Suction on composites.** A cup holds `ΔP × area`, limited by leakage on curvature and by the coating’s tolerance for shear. Redundant cups, each with its own reservoir or check valve, so one leak is not a fall. Blade leading-edge radius near the tip sets the maximum cup diameter.

**Tether capstan.** Tension multiplies around bends as `T_out / T_in = e^{μ θ}`, with `θ` in radians summed along the path. This, more than battery or motor torque, sets the range of every small tethered crawler. A low-friction sheath is a locomotion component.

**Retrieval.** The tether’s break strength, or a separate recovery line, must exceed the pull needed to drag a dead robot back. Gearboxes need a clutch or a freewheel so that pull does not strip teeth. Eddyfi’s VersaTrax clutch is the industrial version of this idea; a small crawler needs the same logic.

### 1.4 Match the sensor to the defect

| Defect | Physical change | Sensor that measures it | Sensor that only suggests it |
|---|---|---|---|
| Section loss, ovality, sediment | Geometry | LiDAR in air, profiling sonar in water, laser ring | A forward camera |
| Crack width | A gap on the surface | Camera with a scale target or laser calipers, at known range | “Looks cracked” |
| Steel wall loss under coating | Thickness | UT with couplant, ART, EMAT, PEC | Visual rust |
| Surface-breaking crack in a weld | Local electromagnetic or acoustic disturbance | ACFM, eddy current, phased-array UT | A camera, unless the crack is open |
| Composite delamination or disbond | An interface that reflects sound, or a thermal barrier | Pulse-echo UT for deep laminate and bondlines; thermography or shearography for near-surface and sandwich core | A drone photo |
| Water in cable insulation | Moisture, partial discharge, local heat | Dielectrometry, acoustic or UHF PD, DTS if a fiber exists | Jacket appearance |
| Leak in a buried main | Pressure, sound, surface wetness | Hydrophone or correlator, pressure, thermal of the surface | An internal camera, unless the leak is a visible joint |
| Sludge volume | A yield-stress pile | Auger load plus sonar bathymetry of the floor | A camera in black oil |
| Survivor in rubble | Sound, CO₂, a view | Microphone, speaker, CO₂, camera | A gas drone flying the street |

Coding standards turn observations into comparable records: EN 13508-2 in Europe and NASSCO PACP/MACP/LACP in North America for sewers and manholes. Class-society hull surveys (ABS, DNV, Lloyd’s Register, Bureau Veritas and others) define what counts as underwater inspection in lieu of dry-docking. API 653 and API 510 frame tank and pressure-vessel inspection. IEC 60079 / ATEX / IECEx frame ignition risk. MARPOL Annex I frames where oily residues are allowed to go. A robot that ignores the record format does not replace the inspection; it creates a second, unofficial one.

### 1.5 Hazard class decides the powertrain

- **Wet, non-flammable** (culvert, penstock, ballast that is truly water): electric drives, IP68, tether power.
- **Gas-freed confined space**: electric is acceptable, and the win is that no person enters. Gas monitoring stays at the entry.
- **Zone 0 / Class I Division 1** (crude tank, some cargo tanks, some sumps): keep ignition sources out. Hydraulic or pneumatic actuation with the power pack outside, Ex-rated cameras if any, surface temperature inside the T-class, and a certification path (ATEX `Ex h` for non-electrical equipment is how Gerotto and KOKS field tank robots). A camera ROV is not a Zone 0 machine because it has a camera.

### 1.6 Localization is mostly one-dimensional

Inside a pipe, tunnel, culvert, or girder, the cross-section is known and the free variable is arc length `s`. Wheel odometry drifts with slip. Vision aliases because the walls repeat. The measurements that do not drift are: tether payout, acoustic range to a portal or manhole, a sonde tracked from the surface, a counted structural feature (stiffener, diaphragm, joint), and a prior centerline from GIS or an as-built drawing. Section 8 designs this as a filter. Every vehicle in this document uses it.

---

## 2. Underground and subterranean culverts and tunnels

### 2.1 The environment

A culvert is a short buried conduit under a road, railway, or embankment. Sections are circular, box, arch, or egg-shaped. Diameters and box sizes commonly start around 400 mm and run to a few metres. The invert holds silt, rubble, water from a trickle to a surcharge, and sometimes roots or debris at the inlet. The defects that cause a road or embankment failure are not only the cracks a camera sees. They include joint separation, invert abrasion, section loss from sediment, infiltration, and voids in the soil behind the lining. Atmosphere can be low oxygen, hydrogen sulphide, methane, or carbon monoxide. Entry on foot is confined-space work: ventilation, gas test, a surface watch, and often a flow plan.

Longer interceptors and transport tunnels are a different scale. They justify large multi-sensor platforms. Most culverts do not.

### 2.2 What industry fields

**Sewer CCTV tractors** are the default and they are often the wrong shape for a culvert, then used anyway.

- Envirosight ROVVER X (vendor): steerable six-wheel drive, lines from 6 in to 96 in depending on lift and wheel carriage, reels of 984 ft or 1,640 ft, cable break strength 2,000 lb, pan/tilt/zoom with laser calipers, inclinometer for grade, optional side-scan and laser profiling. A smaller RX95 is quoted for relined 4 in. This is a mature, tethered, operator-driven visual tool. Thousands are in service.
- The same class includes IBAK (T76 and others), iPEK ROVION, Rausch, CUES, and Minicam Proteus. European practice codes defects to EN 13508-2. North American practice uses PACP. The camera is raised toward the pipe axis in large sections. The operator drives.

**Tracked robots for bad ground** exist because wheeled tractors stall in silt and at steps.

- Easy-Sight T300L2 and the closely related UZX-T300 (vendor): tracks, removable front and rear swing arms, DN400 and above, up to about 13 m/min, 45° slopes, obstacles about 300 mm, ditches about 450 mm, IP68, front and rear HD cameras, motorised reel around 180 m, optional 3D laser and an 8 kHz sonde. This is the right locomotion family for a culvert invert.
- Dakk’s Trak Dakk Mini was built with railway examiners for culverts where standard tractors fail, including runs that are not dewatered.

**Multi-sensor platforms for large interceptors** measure geometry, not just appearance.

- RedZone Responder (vendor): hydraulic tracks, 36–240 in, access about 24 in, operates from dry to full pipe, 3D LiDAR, sonar, CCTV, gas and temperature. Deliverables include corrosion, debris, alignment, flow height, ovality, and a virtual mandrel. It is aimed at high-consequence interceptors, not at a 600 mm highway culvert.

**Manned entry** is still common in walk-in boxes and short culverts because the robot fleet on site is a CCTV van configured for round sewers.

### 2.3 What academia has shown

DARPA Subterranean Challenge (2018–2021) is the autonomy benchmark for unknown underground space: mixed legged, wheeled, and aerial robots, artifact search, degraded communications. CERBERUS won the final event. The course is caves, tunnels, and urban underground, not a silted culvert, and the robots are not inspection products. The transferable results are communications fallbacks, multi-robot search, and the habit of reporting confidence. They do not replace a tether and a laser profile.

Pipe and culvert research that does transfer:

- Laser profiling plus CCTV is already industrial; academic work adds crack quantification and registration of images onto a 3-D mesh.
- Profiling sonar for the wetted part of a partially filled pipe, fused with a laser above the waterline, is the correct way to get one cross-section. RedZone commercialised the large-pipe version.
- Ground-penetrating radar and impact-echo detect voids and thickness in concrete. They are routine as hand tools and unusual as crawler payloads, because a GPR sled wants contact and a reasonably dry invert.
- Gas sensing on the robot protects a later human entry and, as a survey product, maps infiltration and stagnant pockets.

### 2.4 The gap

CCTV answers “what does the wall look like from the invert, if the tractor got there.” It answers poorly: “how much of the waterway is blocked,” “is the soil behind this crack gone,” and “what is the shape of this box at chainage 40 m.” Large MSI platforms answer the geometry question for big round and near-round interceptors, at a cost and an access size that excludes most culverts. Tracked swing-arm robots answer mobility and still ship, by default, a camera.

### 2.5 Design: Section

**Mission.** From one portal, survey a culvert from about 450 mm round or box up to about 2 m, partially or fully wetted, and deliver a cross-section, a located image set, an atmosphere log, and, on a dry invert, a void screen. No person enters.

**Chassis.** Tracked, with front and rear flippers, because steps, ledges, and silt are the culvert, not exceptions. Stowed envelope about 340 mm wide, 650 mm long, 200 mm high, so it enters a 450 mm opening and a typical headwall. Mass target 20–30 kg, liftable by two people onto a headwall without a crane. Flippers give the obstacle numbers already demonstrated by the UZX class: on the order of 250–300 mm steps and slopes to about 45°, which is enough for inlets and broken inverts. Speed target 8–12 m/min while scanning, faster in transit only if the tether and the silt allow it.

**Water.** Two regimes, one chassis.

- Water below the track height: crawl on the invert. The sensor mast stays above the surface.
- Water deep enough to float the hull: seal the hull, add small pontoons or rely on a designed freeboard, and drive as a slow surface vehicle with a submerged sonar looking at the invert. A separate swimming ROV is the wrong default for a culvert that has an invert most of the year. If the culvert is fully surcharged and has no air gap, the crawl stops and a small imaging-sonar ROV is a second payload, not the primary machine. State this limit in the procedure.

**Sensor mast.** Raise the geometry sensors to the section axis. A camera in the invert of a 1.5 m box photographs sludge and guesses the crown. The mast is a simple lead-screw or folding link, travel about 1.2 m, with a known encoder so the scan plane is a number.

**Sensors, by defect.**

- Airborne geometry: a compact scanning LiDAR or a motorised laser profiler. One cross-section per metre is enough for sediment volume and ovality. Denser if a joint or a crack is flagged.
- Underwater geometry: a mechanical profiling sonar or a small multibeam, time-synchronised with the LiDAR so the two arcs are one section. This is the RedZone idea scaled to a culvert.
- Appearance: forward and rear cameras, plus a zoom still camera on the mast for joints and cracks. Crack width only when a laser pair or a scale is in the same frame and the range is known. Otherwise record “crack, unscaled” and do not invent a millimetre.
- Atmosphere: O₂, LEL, H₂S, CO, logged against chainage. Alarms are for the crew at the portal.
- Voids, optional module: a small GPR antenna on a skid that is lowered onto a dry invert, or an impact-echo solenoid. Run it on a second pass over joints the camera flagged. Do not make the first pass depend on it.

**Tether and power.** 300 m of buoyant or neutral tether, fiber for video and a copper pair for 48 V. Break strength above 4 kN so a dead vehicle comes home. A clutch in the drivetrain. The reel measures payout; that measurement is the primary chainage (Section 8).

**Autonomy.** The operator drives. The vehicle holds a heading, levels the mast, and triggers a cross-section on a distance tick. Full autonomy in a culvert full of unknown debris adds a loss mode (a robot that is now a blockage) and does not remove the person who must stand at the portal anyway.

**Product.** A section every metre: area, sediment depth, water depth, minimum clearance. Stills at joints and at anything the operator marks. Gas trace. Chainage from the inlet, tied to a surface coordinate of the inlet and outlet. Export that can be coded in EN 13508-2 or PACP, with the quantitative fields filled where the sensors measured them.

**Left out.** Manipulation, cleaning, and wireless operation. Cleaning a culvert is a jetter or a dredge. Wireless video through wet soil is a research project; the tether already carries power and the most accurate odometry.

**Risks.** Tether snag on exposed reinforcement and on debris at the inlet. Sonar and LiDAR fusion needs a shared clock and a known mast pose; otherwise the section has a step at the waterline. GPR over a wet invert will lie. The procedure should refuse a void call in standing water rather than file one.

---

## 3. Underwater hulls and ballast tanks

### 3.1 The environment

Two jobs are bundled in the challenge, and they do not want the same vehicle.

**External hull, vessel afloat.** Painted steel, curvature from flat bottom to bilge radius, welds, sea chests, bilge keels, rope guards. Drafts of cargo ships are often 8–15 m; some hulls and offshore units sit deeper. Biofouling from slime to shell. The vessel may be alongside, at anchor, or on dynamic positioning. Classification societies allow defined underwater inspections in lieu of dry-docking when the vessel, the scope, and the provider meet their rules. The evidence they want is repeatable: visual of specified areas, steel thickness where diminution is in question, cathodic-protection potentials, and crack detection on selected welds. A diver with a UT gauge still does much of this. Dry dock still does the rest, at a cost of days off hire.

**Ballast tanks.** Coated steel, stiffeners, manholes often 450–600 mm, residual water and mud, overhead structure, and sometimes hydrocarbon vapour if the tank is adjacent to fuel or if cargo has leaked. Human entry means gas-free, ventilation, lighting, and a rescue plan. A flooded tank can be swum. A drained tank cannot. The structure repeats: bay after bay of the same stiffener spacing, which is good for localisation and bad for a camera-only SLAM system that has nothing unique to look at.

### 3.2 What industry fields

**Swimming ROVs** (VideoRay, Blueye, Subsea Tech, and many others) do general visual inspection, laser scaling, and, with a skilled pilot and a probe on a manipulator or a diver, spot UT and anode checks. Subsea Tech’s published shipping scope includes hull and propeller visual, laser scaling, UT, and CP, plus mini-ROVs through ballast manholes so the tank need not be fully drained. Proceanic publishes ballast general visual inspection and UT gauging with class recognition (ABS, BV, DNV, LR) and a magnetic hull crawler used for cleaning with a cavitation dome fed from deck. A swimming vehicle is the right tool for a propeller and a poor tool for a thickness map: it cannot hold a probe still.

**Magnetic crawlers** hold the probe.

- Eddyfi VersaTrax M-series (vendor): magnetic, ferrous surfaces including hulls, access envelope down to about 310 mm on the small model, tether range up to about 1,000 m depending on model, depth rating about 60 m, vertical payload up to about 24 kg on larger models, optional track canting for curves.
- TSC Subsea ORCA (vendor; not the DSI desilting robot of the same name): deck-launched crawler, Acoustic Resonance Technology for thickness through typical marine coatings, used for hull corrosion mapping on FPSOs without a diver. Their MagCrawler carries ACFM for surface-breaking cracks at bilge-keel welds and can be delivered by an ROV.
- Innvotek’s Amphibian concept adapts magnetic adhesion for hull and internal tank inspection with cameras, cleaning, and NDT. Treat it as a development platform unless a class-witnessed job is in hand.

**Hull cleaning is a neighbouring product, and it is not an inspection.**

- HullWiper (described in the Memorial University OERC 2020 review): eight thrusters generate suction, high-pressure water jets and disks, about 1,275 kg, fouling captured for disposal, vessel stationary, TRL 9 in that review.
- Jotun HullSkater: a grooming robot paired with a compatible antifouling coating. Lloyd’s Register in 2025 issued a type approval for the cleaning equipment and a Recognised Enhanced Antifouling Type Approval for the coating system. The published limitations matter: early-stage fouling (rating 1), no capture, not for niche areas, not for hazardous areas, and only on approved coatings. It is a fuel-and-biosecurity tool.
- CLIIN HCR (vendor data sheet): magnetic tracks, about 89 kg, about 747 × 562 × 310 mm, 200–500 m²/h, light slime through heavy fouling, above and below the waterline, an ATEX Zone 2 variant offered. It does not do niche areas. Keelcrab is a small suction-and-track unit for yachts, on the order of 10 kg.
- Ports increasingly care whether removed fouling is captured. A cleaning head and a UT head should not be the same pass: abrasion changes the surface a thickness method just measured, and captured sludge is an environmental waste stream.

### 3.3 What academia has shown

Magnetic adhesion, thrust-suction, and Bernoulli adhesion are all published. The durable results are: permanent magnets for fail-safe hold on steel; force-controlled probes so the shoe couples without skating; coating-tolerant thickness (ART, EMAT, PEC) because grinding a hull afloat to bare metal is a different job; ACFM or eddy current for surface cracks through paint. Localization papers usually fuse wheel odometry, IMU, and a prior hull mesh, sometimes with USBL from a tender. The open problem is not “can it stick.” It is coverage with an audit trail a surveyor will sign, including sea chests and the flat of bottom without claiming niche areas the crawler cannot enter.

Ballast-tank papers overlap confined-space magnetic crawlers (the BIKE class in Section 5). The specific ballast problem is repetitive geometry and access through one manhole into a forest of stiffeners.

### 3.4 The gap

Visual UWILD is commercially routine. Quantitative thickness without coating removal is commercially available and still specialist (TSC and peers), not a standard ship’s tool. Ballast inspection is still mostly people in tanks, with mini-ROVs used when the owner can flood and accept a visual survey. A single “underwater robot” does not cover a drained tank, a propeller, and a thickness map.

### 3.5 Design: Plate (external hull)

**Mission.** Deck-launched thickness and visual survey of shell plating while afloat, plus CP potentials, as a package a class surveyor can witness remotely. Cleaning is a different head, used on a different day.

**Adhesion.** Permanent-magnet wheels or short tracks. Target hold 400 N on a 12 kg vehicle, which is about three times the submerged weight, with margin for a 0.5 m/s local current. Design the magnet shoes for peel along the bilge radius, and state a minimum bilge radius (target: 1 m) rather than implying the whole hull. Depth rating target 30 m, which covers most commercial drafts and is a deliberate limit; deeper offshore hulls stay with the 60 m industrial machines.

**Envelope.** About 400 × 280 × 160 mm so it can be landed on the boot-top from a small davit and can pass a bilge-keel opening only if the geometry allows. Do not claim sea chests. Those remain an ROV or a diver.

**Thickness.** A coating-tolerant method: ART or a dry-coupled EMAT wheel, force-controlled at roughly 10–20 N, scanned in lanes. Probe calibration block on deck before launch and after recovery, logged. Spot UT with a water-coupled probe remains the check when the coating-tolerant method flags diminution. ACFM is a module for a weld the survey scope names, not a default on every plate.

**CP.** A silver/silver-chloride half-cell at a known standoff, logged with plate position. This is a cheap measurement and it is one of the things the survey actually asks for.

**Localization.** A simplified hull model (stations and plate seams from the structural drawing) is the map. Odometry plus IMU tracks motion on that surface. The operator confirms plate seams visually; those confirmations reset along-track drift. An acoustic beacon is optional if a tender is already in the water. The record is frame number and distance off centerline, not a free-floating point cloud.

**Tether.** To a deck winch, with strain relief at the rail. Power and fiber. The tether is also the retrieval path if a magnet is fouled.

**Witness.** Live video and the thickness overlay go to a screen a surveyor can watch. Stills and readings are immutable once marked. This is a procedure design as much as a mechanism.

**Left out.** Propeller crack inspection (diver or ROV-delivered ACFM, as TSC already splits it), heavy fouling removal, and any claim of niche areas.

### 3.6 Design: Bay (ballast and similar internal tanks)

**Mission.** Close visual and spot thickness inside a drained or damp ballast tank, through one manhole, no inspector inside.

**Chassis.** Four magnetic wheels in two axles, mass under 6 kg, envelope under 300 × 180 × 140 mm so it passes a 450 mm manhole in a person’s hands. The wheel pairs can yaw or the body can fold so a 90° toe from web to plate is a designed transition, following the same corner logic as the Waygate BIKE (vendor: passes convex and concave corners up to 90°, under 10 kg, 300 mm manway). Bay is the small end of that family, with a single UT pencil and a camera, not a 10 kg payload.

**Couplant.** A small onboard water reservoir and a drip to the probe shoe. Gels and a tank full of residues do not mix, and a swimming ROV’s “the tank is the couplant” only works when the tank is flooded.

**Localization by counting.** Stiffener spacing is on the drawing. Each web crossing is a discrete event from a short-range sensor or from the magnet load. The state is `(bay index, distance from the last web, which plate: inner bottom, side shell, overhead)`. Odometry fills the distance inside a bay. This beats visual SLAM in a tank where every bay looks the same.

**Hazard.** Two procedures, chosen before the hatch opens. If the tank is gas-freed and monitored, Bay is a sealed electric crawler. If it is not, Bay does not enter. Making a 6 kg UT crawler Zone 0 is a certification project; borrowing a non-Ex crawler because the job is behind schedule is how people get killed. The design refuses the second path.

**Left out.** Flooded-tank general visual inspection, which a mini-ROV already does well, and mud removal, which is Sump-B in Section 11.

---

## 4. Wind-turbine blades and underground cable corridors

### 4.1 Blades: environment and defects

A blade is a bonded composite beam. Spar caps are thick unidirectional laminate, glass or carbon. Shells are sandwich, with foam or balsa between skins. Shear webs are bonded to the spar caps. Leading and trailing edges are bonded joints. Roots are very thick.

Defects fall into two groups.

- **Manufacturing and fatigue inside the laminate:** delamination, ply wrinkles, porosity, adhesive voids and disbonds in the shear-web and edge bondlines, dry fiber.
- **In-service surface and lightning:** leading-edge erosion, coating cracks, impact, and lightning damage that is larger inside the laminate than the scar on the surface.

Sandia’s blade NDI summary (OSTI) is still the right method map: pulse-echo and phased-array ultrasound are strong on spar caps, bondlines, and deep flaws, and weak on sandwich; thermography and shearography are strong on sandwich and near-surface flaws, and weak on deep bondlines. Air-coupled ultrasound wants access to both sides, which an in-service blade does not offer. A camera, including a drone camera, sees erosion, cracks that have reached the surface, and lightning entry points. It does not see a spar-cap delamination that has not opened the skin.

### 4.2 Blades: what is fielded and what has been demonstrated

- **Rope access and telephoto or drone visual** (SkySpecs and many others) is the volume business. Turbines are stopped, or sometimes not, and the product is a surface finding with a station along the blade.
- **BladeBUG** (vendor): six-legged crawler, suction feet, carries contact ultrasonic payloads on the outer surface for delamination, bondline failure, voids, cracks, and fiber wrinkles. It can be placed up-tower, including by drone in published descriptions.
- **Rope Robotics** and similar vacuum crawlers: targeted ultrasonic scans. A 2025 DTU Wind paper (Nielsen, McGugan, Chen) describes suction-adhered robots as the follow-up tool after drone RGB and infrared screening, and reports a 2024 demonstration on a Vestas V52 at Risø under the AINDT project. Their strategic point is the useful one: compare the field scan to the manufacturing ultrasound “birth certificate,” and send the crawler only where the screen or the history says to go.
- **Aerones internal crawler** (vendor): travels inside the blade with adaptive lights, 3D LiDAR, a 360° camera, and a high-resolution root camera, claiming on the order of 90% internal coverage. It sees bondlines, bulkheads, and water. It does not measure residual bond strength.

Academic crawlers beyond these are mostly adhesion studies. The hard parts that remain are cup leakage on the leading-edge radius, tether management in wind, and turning a UT A-scan into a repair decision rather than a screenshot.

### 4.3 Design: Skin

**Do not build one robot for every defect.** Build a two-step inspection and one contact machine.

**Step 1, screen.** Drone RGB and thermal on a stopped rotor, registered to blade station using the known planform and RTK or equivalent. Findings: erosion, surface cracks, thermal anomalies on sandwich. Output: a short list of stations for contact NDT, plus a trend against the last screen.

**Step 2, Skin, only at those stations.** A vacuum crawler.

- Six cups in three pairs. Each pair holds while another repositions. Target mass under 8 kg so placement is a platform or a careful drone, not a crane.
- Cup diameter small enough for the local radius. In practice that means a family of cups, or small cups everywhere and more of them near the tip. Specify the minimum radius (a design input from the blade drawing) before cutting aluminium.
- Independent vacuum with a reservoir sized so a single cup leak for a few seconds does not drop the normal force below the worst-case component of weight. Worst case is the underside of a blade parked near vertical. Compute `ΔP × area` against that component with a factor of 3, and test on a wet, dusty gelcoat panel, not on clean acrylic.
- Payload: a wheel probe, pulse-echo, water-coupled from a small bladder or dry-coupled if the shoe and the frequency match the laminate. Scan the spar and the web bondline. A thermography head is a second payload for shell sandwich, used when Step 1 saw a thermal anomaly and the structure there is core, where ultrasound is the wrong first tool.
- Position: distance from the root along a rail or from a tether payout, plus a lateral offset from the spar, which the operator finds from the bondline indication or from a simple edge-following camera. Blade station in metres is the coordinate maintainers already use.
- Compare to the factory scan when it exists. The stored product is a delta at a station, not a new photo album.

**Internal visual** stays a separate soft-wheeled crawler, Aerones-class, sent when the question is “is the bond paste missing, is there water, did the web peel in a way I can see.” It is not a substitute for Skin.

**Left out.** Cleaning, leading-edge repair, and crawling in high wind. Erosion depth is a profile measurement; a structured-light or laser line on a rope-access tool or on Skin’s camera does it on the same visit if the crawler is already there.

### 4.4 Cables: environment and defects

The challenge asks about underground high-voltage corridors: overheating, water ingress, and delamination.

- **Overheating** is `I²R` plus thermal resistance of the soil, duct, or tunnel. A bad joint, a dry thermal backfill, or a blocked duct shows up as a hot spot. Distributed temperature sensing on an optical fiber in or beside the cable measures temperature versus distance continuously, over kilometres, to about a degree. KEPCO KDN’s published conduit system is this class: DTS on the order of 15 km, about ±1.5 °C, plus online partial-discharge location.
- **Water ingress** into XLPE grows water trees and ends in breakdown. It is an insulation phenomenon. A jacket camera does not see it. Dielectric or moisture-sensitive measurements and partial discharge do, indirectly.
- **Delamination** of a sheath or a screen changes local electric and thermal behaviour. PD and a thermal pattern on a loaded cable are the symptoms. Visual inspection sees a damaged jacket in a tunnel and sees nothing on a direct-buried cable.

Only a minority of underground cable is in an accessible pipe or tunnel. The University of Washington crawler work (Mamishev and colleagues, mid-2000s) said this explicitly: their robot rides cables in pipes and tunnels, on the order of 4–8 cm diameter, and most underground cable is direct-buried. Their prototype was segmented, with thermal, acoustic PD, and dielectric sensors, plus a camera. Press accounts describe a multi-mile field run after Katrina. It did not become how utilities monitor cables. Fixed DTS and PD systems did.

### 4.5 Design: Sheath

**Default.** For any corridor that can take a fiber, install or use DTS, and add online PD at joints and terminations. A robot that rediscovers temperature along an instrumented cable is a worse thermometer with a tether.

**Robot, only as a closer look, and only in a walkable tunnel or a spare duct.** Two variants:

- **Tunnel patrol.** A floor vehicle, not a cable rider. Thermal camera of the jackets and joints, UHF PD antennas, visual of supports, water, and fire load. Riding an energized HV cable adds induced-voltage and clearance problems that the inspection does not need. De-energised riding is acceptable when the question is the jacket of one circuit and the tunnel is too cluttered to see it.
- **Cable rider, de-energised.** A short articulated carriage with soft rollers, sized to the jacket, able to pass saddles. Sensors: jacket temperature (the cable is off, so this is only useful if a load test is planned; otherwise skip it), visual, and a dielectric probe for damp jacket and joints. Range is set by the tunnel segment between access shafts, not by a fantasy of kilometres. The UW architecture (two body modules, arms to stay on the cable) is still the right kinematics.

**Direct-buried cable.** No robot. Fault location from the ends (thumpers, time-domain reflectometry, sheath testing) and DTS if a fiber was buried with it.

**Left out.** An autonomous crawler as the primary protection system. The corridor is static enough that a fiber is the sensor, and a person with a robot is the response.

---

## 5. Chemical and heavy-industrial tubes and vessels

### 5.1 The environment

Two geometries again.

**Tubes.** Heat-exchanger and boiler tubes are often 12–25 mm inside diameter, sometimes up to about 50 mm, and 6–20 m long, straight or with U-bends. Deposits are scale, biofilm, coke, polymer, or corrosion product. Defects are pitting, wall loss, cracking, and baffle wear. People do not crawl in these tubes. They push tools from the tubesheet.

**Vessels and waterwalls.** Towers, drums, boilers, and tanks have manways from about 300 mm upward, ferrous walls, nozzles, and tray rings or tubes welded side by side. Defects are wall loss, pitting, cracking at welds, and fouling that hides them. Human entry is confined-space work, often hot, sometimes inerted or hydrocarbon-bearing.

Ignition: a vessel that has held flammables is Zone 0 until it is cleaned and gas-freed. Water jets at 40,000 psi are a stored-energy hazard even when the atmosphere is safe. The cleaning problem and the inspection problem share an access point and should not share a person in the line of fire.

### 5.2 What industry fields

**Tube inspection** is a probe on a push-rod, selected by material.

- Eddy current for non-ferrous tubes.
- Remote-field, near-field, and magnetic-flux leakage variants for ferrous tubes.
- IRIS, an internal rotary ultrasonic probe, for remaining wall in a wide range of materials, and it wants a clean bore and couplant.

**Tube cleaning** is a flex lance.

- Automated indexers (USA DeBusk’s automated tube cleaning, Clean Harbors’ Viper, and others) clamp to the channel head, find or follow the tube pitch, and feed one or many lances. Vendor claims of 40,000 psi are typical for hard deposits. USA DeBusk’s VBX paper (AIChE Spring 2024) reports a cleaning method aimed at passing eddy-current and IRIS on the first inspection attempt, with a claim of that result on a large tube count. The important idea is the acceptance test: clean until NDE can see, not until the water looks clear.
- Clean Harbors also fields a hands-free boiler-tube cleaner that pushes through bends from outside the drum, and larger hydroblast manipulators (Sidewinder, Cobra) that are vehicles or arms outside the small tube.

**Vessel and waterwall crawlers.**

- Waygate (Baker Hughes) BRIC (vendor): four magnetic rollers, swivel so it can cross a 90° wall transition, waterjet nozzles fed by an external pump, about 80 kg, a deployment crane, visual and UT after cleaning. It was built so boiler waterwalls do not need scaffolding for a partial inspection.
- Waygate BIKE (vendor): under about 10 kg, through a 300 mm manway, magnetic wheels, convex and concave 90° corners, payloads including UT, eddy current, and a camera. This is the general “walk the steel” platform for vessels, pipes, and girders.
- Diakont’s tethered crawlers for unpiggable plant piping (vendor case material): roughly 8–14 in and other sizes, bends, tees, verticals, and reducers, up to about half a mile, hazardous-vapour options, payloads including visual, EMAT-UT, PEC, ACFM, and laser. This is the in-pipe answer when the bore is a pipe, not a heat-exchanger tube.
- Eddyfi VersaTrax covers the long horizontal, the wall-pressed vertical, and the magnetic cases as a catalogue, which is itself a lesson: one chassis does not span those three.

### 5.3 What academia has shown

The in-pipe literature (MRINSPECT wall-press series, screw-drive reviews, inchworm micro-robots) is aimed at pipes you can put a body in. Almost none of it beats a push-probe in a 19 mm tube, because the probe does not have to carry traction, a computer, and a tether connector inside the bore. Academic value here is in weld-following, force-controlled probes, and Ex-safe actuation, not in a smaller tracked vehicle.

### 5.4 The gap

Cleaning and NDE are still often separate contractors with separate setups, so tubes get inspected dirty and cleaned again. Vessel crawlers exist and are under-used relative to scaffolding, because mobilization and the Ex case are heavier than the brochure. The design task is an indexer that owns both steps, and a wall crawler that is honest about certification.

### 5.5 Design: Index (tubesheets)

**This is a machine fixed to the exchanger, not a crawler.**

**Setup.** A frame clamps to the channel-head flange or the tubesheet outer ring. It stays out of the tube. A camera and a known pitch map identify every tube mouth, including plugs and partial blockages. The operator confirms the map once.

**Clean.** A lance feeder, one or several lances, pressure set by the deposit and the tube wall. Soft scale does not need 40,000 psi; thin titanium does not want to be eroded by a cleaning pass. The lance is the walking stick. It does not need wheels. For U-tubes, the lance is the flexible element that already negotiates the bend; do not put a jointed robot behind it.

**Prove.** The same indexer inserts the NDE probe: IRIS or eddy current as the metallurgy dictates. A tube is “done” when the probe data are interpretable. If they are not, the lance repeats that tube. USA DeBusk’s acceptance idea is the right process control.

**Record.** A tubesheet map: row, column, wall-loss summary, and a plug/sleeve/leave decision. That map is the job.

**People.** No one in the blast path. The pump and the indexer are interlocked. Confined-space permits remain for anyone who breaks containment; they are not required for an inspector sitting in the channel head if the indexer is truly remote.

**Ex.** Prefer to clean, drain, gas-free, and then run electric NDE. If NDE must happen in a hazardous atmosphere, the probe pusher is pneumatic and the instrument is outside, which is how a lot of field NDE already works.

### 5.6 Design: Stride (vessels and waterwalls)

**Mission.** Visual and UT on ferrous vessel walls and boiler waterwalls, deployed through a manway, corners included, person outside.

**Chassis.** BIKE-class: four magnetic wheels, two axles, mass about 8–10 kg, corner transitions of 90° concave and convex, payload about 5 kg. Permanent magnets. A mechanical cam or gear segment rotates or shunts the magnet to release, so “power off” means “still on the wall,” and “release” is a deliberate act. The UTS CROC work (Section 7) showed why: adhesion that depends on continuous power is how climbing robots fall, and how they fail acceptance on a real structure.

**Probe.** A UT wheel or a small phased-array shoe on a spring, plus a camera with a light that does not blind the operator. Cleaning, if needed, is a separate nozzle bar fed by an external pump, used before the UT pass, with the probe parked. BRIC already combines these on an 80 kg machine for waterwalls; Stride keeps them separable so a 10 kg inspection entry is not dragging a hose full of water unless the job is cleaning.

**Navigation.** The vessel drawing is the map. Nozzles and weld seams are landmarks. An IMU and wheel odometry fill the space between landmarks. In a boiler, tube membranes are a texture the wheels can follow; BRIC’s published behaviour of detecting tubes and correcting path is the right servo.

**Left out.** Internal tube bores (that is Index) and any electric drive inside a tank that has not been gas-freed (that is Sump’s hydraulic rule).

---

## 6. Dams, reservoirs, and coastal water conduits

### 6.1 The environment

Large conduits: penstocks, dam outlet tunnels, cooling-water intakes, desalination intake and brine lines, reservoir scour pipes. Diameters from about 600 mm to several metres. Often full, often silty, often biologically fouled. Steel penstocks corrode and the coating fails. Concrete linings crack, joints open, and reinforcement cover is lost. Cavitation eats steel downstream of gates. Biofouling (slime, mussels, barnacles, oysters) and silt cut the hydraulic section. Dewatering a penstock or an intake is the expensive part: outage, bulkheads, pumps, and then a confined space. Working wet avoids the outage and removes the camera’s easy life, because the water is turbid.

### 6.2 What industry fields

**Inspection while wet.**

- Tracked crawlers on the invert when there is an invert to stand on. Eddyfi has published VersaTrax jobs on hydro penstocks over hundreds of metres downhill, tethered, visual, with retrieval by the tether.
- DSI Marine Trekker (vendor): visual and sonar profiling for seawater intakes, pipes from about 600 mm, single-pass length claimed at 2 km and longer on request, silt up to about 70% of the section, HD video plus sonar because the water is dirty. Silt level and ovality on a metre interval.
- ROV Innovations and similar service firms combine a Deep Trekker DT640-class magnetic and vacuum crawler (vendor-style service claims: rubber or magnetic tracks, camera, vacuum head, UT) with flooded-conduit ROVs and imaging sonar (Blueprint Oculus is a common payload) and, in air-filled large sections, SLAM LiDAR. The pattern is right even when the brochure is ahead of the data: sonar for turbid geometry, magnets and UT for steel, LiDAR only when there is air.
- Free-swimming ROVs for intakes and draft tubes when the section is large and the floor is unreliable.

**Cleaning while wet.**

- Seatools ROCM, operated with partners such as DCN: tracked remotely operated cleaning machine, swinging brush arms, shredder, dredge pump, slurry hose. Published result: a 25 cm biofouling layer in a 400 m cooling-water intake at Black Point, Hong Kong, cleaned in about 80 hours. A DCN specification sheet describes culverts up to about 2.4 m and lengths around 450 m, cleaning speed typically 5 m/h, deployment by crane, crew on the order of three, no dewatering. That 5 m/h is an honest number for thick growth. It is not a CCTV speed.
- DSI ORCA (vendor): tracked desilting robot for seawater intakes, dam and hydro tunnels, industrial intakes and outfalls. Rubber tracks to protect coatings, electro-hydraulic, dredge pumps up to about 180 hp, payload up to about 2 t, cameras and sonar, water jets to fluidize silt. The robot carries the suction mouth. The slurry goes down a hose.

Diver cleaning is still common and is the thing these machines exist to retire: distance limits, decompression, and poor control of what was removed.

### 6.3 What academia has shown

Papers on penstock robots are mostly magnetic crawlers with cameras and UT, which industry already sells, and ROV control in tunnels, which is a tether-management and sonar-navigation problem. Biofouling removal research splits into mechanical fracture, water jets, cavitation, and biocides. For a thick marine layer inside a conduit, mechanical fracture plus pumping is what has actually cleaned hundreds of metres. Ultraviolet and chlorination are plant process choices for prevention, not a robot payload for 25 cm of shell.

### 6.4 The gap

Survey and cleaning are still procured as hero projects. The machines exist. What is weak is a repeatable survey product (a section and a thickness lane tied to chainage) and a cleaning head that does not grind the lining while it removes the shell. They should be different tools on a common deployment system.

### 6.5 Design: Skid (survey) and Dredge (cleaning)

**Shared deployment.** A portal winch, a crane or a dam gallery monorail, and a tether drum sized for the conduit. Target length 500 m as the standard drum and 2 km as a special drum with intermediate tension relief, because a 2 km wet tether is a marine operation, not an accessory. Power from the portal. Fiber for data. The vehicle is always pullable.

**Skid, for condition.**

- Tracks, slight negative or neutral buoyancy so it stays on the invert in low flow and does not need to fly. Mass is whatever the tracks need; this is not a backpack robot. A target of 40–80 kg for a 600 mm-and-up conduit is enough for a sonar head and a UT arm without becoming ORCA’s 2 t pump carrier.
- Primary geometry: a profiling sonar. Primary appearance, when visibility allows: a camera with a short-range lamp, used for coating, cracks, and marine growth type. In zero visibility the camera is a lamp test, and the record says so.
- Steel conduits: a magnetic track option and a UT shoe, lanes at 12 o’clock, 3, 6, and 9, or a denser lane if the first pass shows loss. Concrete: no magnets; the track pattern and the sonar section are the structural screen, and a contact hammer for impact-echo is a second pass in air after a dewatering if the owner needs thickness. Do not promise concrete thickness from a swimming pass.
- Flow: specify a maximum current (target 0.5 m/s) above which the survey waits. A penstock is inspected with the unit off and the conduit isolated enough that the robot is not a projectile.

**Dredge, for section recovery.**

- Same portal gear, different vehicle. Tracks, a cutter or brush arm with force limiting, a dredge pump either on the vehicle (short slurry run) or at the portal with the vehicle steering the suction mouth (long run). Seatools’ swinging arm and DSI’s pump-on-tracks are both valid; pick the pump location from the slurry distance. A 400 m, 25 cm shell layer is a proven duty cycle for an arm-and-pump robot at a few metres per hour.
- Force limit and a torque limit so concrete and coatings survive. The acceptance test is a Skid pass after cleaning, comparing section area, not “the brush was on.”
- Spoil goes to a designated basin or a dewatering bag. Intake cleaning that dumps shell back into the forebay is a short outage and a recurring job.

**Left out.** A single machine that grinds shell and then claims a calibrated UT reading on the same hour, and any untethered operation. Losing a vehicle in a penstock is an outage.

**Risks.** Tether catenary in a vertical shaft. Differential pressure if a gate moves. Biological waste as a regulated material. Rubber tracks on a coated penstock are a coating decision; magnets on a coated penstock are a coating decision too. Make it with the owner’s coating vendor, in writing.

---

## 7. Rail culverts, metro tunnels, and box girders

### 7.1 The environment

**Railway culverts and under-track crossings.** Often short, often wet, often silted, access from the cess during a possession measured in hours. The cost driver is the possession and the confined-space crew, not the camera. Network Rail-style work treats “boots off the ballast” as a safety target. Gas can collect in a sealed crossing. A robot that takes two hours to rig has lost to a person with a torch.

**Metro tunnels.** Larger, drier, with a maintenance window at night, third rail or guideway hazards, and a different problem: lining cracks, water ingress, and gauge. Many already use dedicated survey trains and scanners. A small crawler is for the cross-passages, drains, and voids the train does not enter. This document does not try to replace a tunnel survey train.

**Bridge box girders.**

- Concrete boxes: a floor, cells, access holes, steps, darkness, heat. Defects are cracks, damp, spalling, joint leakage. UTS and the then RTA NSW ran a tracked robot with laser, RGB-D, IMU, and a still camera inside the Huntleys Point overpass box, and registered images to a 3-D map. That is a demonstrated field trial, not a product line.
- Steel boxes: diaphragms, manholes, webs, and overhead plates. The Sydney Harbour Bridge internal arches are the reference case for UTS’s CROC inchworm, a 7-DoF magnetic climber with a permanent-magnet attach/release mechanism, deployed in dozens of site trials over several years inside that bridge. A 2023 Automation in Construction paper (HMICRobot, National Central University) describes a hybrid: large wheels to roll on floors, electromagnetic footpads to climb, and the ability to cross diaphragms inside a steel box. AIRIS sells a light wall-climber (vendor: about 7 kg, magnetic or vacuum versions, 0.1 mm imaging, steel boxes listed as an application). Eddyfi’s magnetic crawlers and the BIKE platform are the general industrial tools when the surface is a simple steel plate rather than a diaphragm maze.

### 7.2 The gap

Rail culvert inspection is limited by setup and by data that never reaches the asset register. Concrete box inspection is a mobility and registration problem that a tracked robot with a good camera already fits. Steel box inspection fails when the robot is a flat magnetic tractor that cannot cross a diaphragm or a manhole. CROC and HMICRobot are the existence proofs. They are not a maintained product an authority can hire on Tuesday.

### 7.3 Design: Cess (rail culvert)

**Mission.** In a short possession, inspect more than one culvert, wet or dry, and file a record against the asset.

**Chassis.** Tracks and flippers, battery if the culvert is under about 100 m, tether if it is longer or if gas monitoring wants a continuous link. Mass liftable over the rail without plant if the site allows, otherwise from the cess with a small arm. Target setup 20 minutes, which is the number Civil Connect’s 2026 white paper uses as the contrast with a two-hour manual entry. Treat their productivity ratios as claims; treat the setup-time target as the design requirement, because it is the right one. Envelope from about 300 mm upward, IP68, sonar puck for silt depth, camera for the lining.

**Gas.** O₂ and LEL on the robot if the crossing can hold gas. An ATEX variant only for crossings classed as hazardous; do not Ex-rate the whole fleet by default.

**Product.** Video, silt depth, and a defect mark, tagged with the asset identifier and chainage from the upstream headwall. If it cannot be ingested by the infrastructure owner’s register, it is not finished. The robot is done when the record is filed, not when the video is saved on a laptop.

**Left out.** LiDAR of every 20 m concrete pipe. A camera and a sonar depth solve the possession problem. Geometry surveys are for culverts already flagged.

### 7.4 Design: Cell (concrete box girder)

**Mission.** Image and map the inside of a concrete box, including steps between cells, and put every still on the drawing.

**Chassis.** Tracks, short wheelbase, flippers for the steps between diaphragms or for debris. No magnets. Mass 15–25 kg. A pan-tilt camera and a compact LiDAR. The Huntleys Point payload list is still sufficient: range, IMU, and a high-resolution camera. Thermal is optional for damp.

**Registration.** Slam a sparse cloud on the first pass, then hang images on it. The next inspection is a comparison at the same chainage, which is the point of the UTS visualization work. Crack width uses a scale at the wall, or it is recorded as unscaled.

**Procedure.** The robot goes in first after an incident, before a person, and the person enters only if the images say the cell is worth entering.

### 7.5 Design: Diaphragm (steel box girder)

**Mission.** Reach both faces of the plates inside a steel box, cross diaphragms and manholes, and take visual and spot thickness without a walker.

**Why an inchworm.** A magnetic tractor lives on one plane. A box girder is a sequence of planes joined by holes. CROC’s kinematics, seven degrees of freedom and a body that can pass a manhole, match the structure. HMICRobot’s hybrid matches the operational annoyance of pure inchworms, which are slow on an open floor.

**Chassis.** Two magnet feet and a central wheeled body.

- On a floor or a wide plate: roll on the wheels, magnets lightly engaged or released.
- At a web, a diaphragm, or an overhead: plant one foot, advance the body, plant the other. Each foot is a permanent-magnet module with a mechanical rotate-to-release, so a power loss leaves the robot attached. CROC’s quarter-gear magnet module is a proven mechanism; use that class of device rather than an electromagnet.
- Envelope: pass a 450 mm manhole. Mass target under 12 kg so the adhesion budget stays honest. Speed is allowed to be slow. A metre per minute while climbing is a success if the alternative is not inspecting that bay.

**Adhesion budget.** Compute peel and shear for the worst foot, overhead, with the body mass at full reach. Factor of 3 on the worst case. Verify on painted, pitted steel, because bridge plate is not a clean pull-test coupon. If the coating is thick, the magnet gap eats the force; the design either accepts a minimum coating system or uses a larger foot.

**Sensors.** Camera at 0.1 mm per pixel at a stated standoff for coating break and cracks. A UT or EMAT pencil for section loss at spots the image flags. Coating thickness gauge as a clip-on.

**Localization.** Diaphragm numbers are cast into the bridge. Count them. Reset odometry at every diaphragm. The record is span, cell, plate, and offset from a diaphragm.

**Left out.** Autonomous “full coverage” as a first release. Teleoperation with foot-state displayed, plus an autonomous step across a diaphragm once that step is boring and reliable. CROC’s years of trials are the warning: reliability of attach and of getting through the hole dominates every other feature.

---

## 8. Irrigation, HVAC, hospital air, and disaster reconnaissance

The challenge groups four sensing problems. They share a sentence and not a chassis.

### 8.1 Irrigation

**What is going on.** A drip line leaks or clogs, and the plant tells you late. A buried irrigation main leaks, and the surface tells you late, as a wet patch, a pressure loss, or a sinkhole. The physics of a leak is pressure, sound, and a thermal or moisture anomaly.

**What exists.** ISEE’s greenhouse robot (vendor): a ground vehicle following rows, thermal camera on the soil beside the drip line, visible camera for the stain, comparison with the last round. That is the right tool for a drip line. An in-pipe robot in a 16 mm tube is not. For distribution mains, the water industry already uses acoustic correlators, ground microphones, and smart pressure meters. In-pipe crawlers (and free-swimming sensors) are justified when the main is large enough to enter and the leak cannot be heard from the surface. Acwa Robotics’ Pathfinder and Canaloc positioning are a commercial version of “inspect the main and geolocate the result” for drinking-water networks.

**Design: Row.** For on-farm drip and laterals, a small ground vehicle or a person with the same thermal camera. Do not develop a robot if a thermal camera on an irrigation bike solves it. The robot version is justified when the greenhouse or the field is already patrolled by an autonomous platform: add the thermal waypoint to that route. Wet soil is cooler than dry soil when evaporation is happening; the comparison is to the neighbouring plants and to last week, not to an absolute temperature.

**Design: Main.** For buried irrigation mains of about 150 mm and up, with a suspected leak and a failed surface search: a tethered wall-press or a flow-carried sensor with a hydrophone, a pressure tap, and a camera, plus a sonde so the surface crew marks the dig. Retrieval at a known outlet is mandatory if it is free-swimming. This is Elbow’s chassis if the bore is small, and a larger CCTV tractor if it is not. The sensor is the hydrophone.

### 8.2 HVAC ducts

**What is going on.** Rectangular and round ducts from about 200 mm to over a metre, sheet metal, turning vanes, dampers, and insulation pins that snag everything. The questions are hygiene (how much dust), leakage (energy and pressure), and sometimes contamination. NADCA-style vacuum tests and visual grades already exist; a robot should feed those grades, not invent a new scale.

**What exists.** Lifa ROVER (vendor): about 120 × 180 × 280 mm, 4-wheel drive, tracks optional, 4K front and back cameras, Wi-Fi with local recording, radio control, payload space for air instruments or a small cleaning head, range past bends on the order of 10 m before the link is the limit. Academic work includes caged hybrids that roll and fly (a 2023 *IEEE/ASME Transactions on Mechatronics* paper on a passive-cage drone for duct leaks, using a 2-D lidar and a thermal camera). Flight is attractive in a vertical riser and expensive everywhere else: downwash stirs the dust you came to measure, and the cage catches on pins.

**Design: Duct.** A tracked or four-wheel body under 120 mm tall and under 200 mm wide, so it enters a residential trunk and a plant duct. Front and rear cameras. A particle counter and a humidity sensor for the air, and a close-up camera with a raking light for dust thickness on the floor of the duct. An optional vacuum or brush module for cleaning, used after the survey, not during the measurement. Tether for runs past a few bends; the Lifa radio range is the honest wireless number. A flying cage is a second tool, used only for vertical risers larger than about 400 mm where a track cannot climb. Leak finding uses a thermal camera when supply air and the plenum differ in temperature, and uses a pressure traverse when they do not. Do not point a thermal camera at an isothermal duct and expect a leak.

### 8.3 Hospital air

**What is going on.** Infection control and comfort are properties of airflow, filtration, and what is shed into the room. CO₂ tracks ventilation. Particles track filtration and activity. Specific pathogens require a sampler and a lab assay, not a metal-oxide gas sensor. Fixed sensors in rooms and at returns are the right continuous layer.

**What exists.** Mobile robots with air-quality payloads are starting to be sold as patrol add-ons (Dogu Robotics with Sensio Air is a 2025 partnership announcement aimed at hospitals among other buildings). That is a product direction, not a clinical validation.

**Design: Ward.** Use an indoor mobile robot the hospital already trusts for logistics or cleaning, or a small dedicated platform, and give it a defined sampling route: patient rooms, corridors, and air returns. Payload: CO₂, PM2.5, temperature, humidity, and a filter or impactor cartridge that is barcoded to the room and time. Localization is ordinary indoor SLAM or UWB, which works in a hospital and does not work in a pipe. The product is a map for an industrial hygienist, plus cartridges for the lab. The robot does not declare a ward “safe.” It collects the samples and the ventilation proxies on a schedule a person cannot keep.

**Left out.** Autonomous diagnosis, UV killing as a side effect of a survey (different machine, different evidence), and any sensor claim that names a pathogen without an assay.

### 8.4 Collapsed buildings

**What is going on.** Voids on the order of 10–30 cm, unstable rubble, dust, no GPS, radio that dies in reinforced concrete, and a survival window measured in hours. The Mexico City earthquake of 2017 is a clear robot data point: CMU’s snake (Whitman, Zevallos, Travers, Choset) went through about a 30 cm opening, used a roll-in-shape gait, looked into voids with a head camera, and helped rescuers decide that one cistern was empty. Drops lasted about five minutes. The tether and the lack of life-signs beyond the camera were the limits. PackBot at Fukushima could not climb the stairs it met; Quince was reconfigured to climb and to measure, and tether management remained a fault. CRASAR’s disaster record says the same thing in bulk: small voids exclude large robots, and large robots exclude themselves by being late or heavy. Cologne’s archive collapse is the cautionary setup: robots on site that could not both fit the void and reach it.

**Design: Void.** A tethered snake, 40–60 mm body diameter, 5–10 m useful reach, head with a camera, a microphone, a speaker, and a CO₂ sensor. Gaits: helix roll for a tubular void, inch for a rubble pile, head look-around while the body anchors. Power and video on the tether. A person manages the tether at the opening, which is a role, not an inconvenience. Localization is metres of tether from a named opening, plus a rough IMU heading. That is the coordinate the rescue lead can use. Two-way audio matters as much as the camera, because a survivor who answers is the finding.

**Left out.** Autonomy, multi-hour endurance, and a promise to “search the building.” The robot searches one void a rescuer points at. Gas-leak search above the rubble with small drones is a different mission (secondary explosion risk) and a different aircraft; it is not this snake.

**Risks.** Tether snag and the decision to abandon the robot rather than destabilize the pile. The procedure includes “cut and leave.” Joints that go limp when unpowered make extraction by pulling possible, which is what the Mexico City team did.

---

## 9. Positioning, filtering, and wireless links

### 9.1 The problem

Every design above fails if the measurement cannot be tied to a place. Underground and in-pipe, GPS is absent. Wheel slip in silt and slime makes odometry a suggestion. Pipe walls look alike, so visual SLAM drifts or jumps. Radio behaves differently in an empty metal tunnel, a water-filled plastic main, and a concrete culvert full of silt. Utilities already have GIS centerlines that are sometimes metres wrong and still better than a blank map. The industry’s working localization tool for a buried crawler is often a low-frequency sonde in the robot and a walker with a receiver. It is inelegant and it digs in the right place.

Pipebots (UK EPSRC programme; Sheffield, Leeds, Birmingham, Bristol and partners) wrote this down as a research theme: SLAM in feature-sparse pipes, GIS as a prior, multi-robot map fusion, and communications by RF, light, or sound, under severe limits on size and power. Their Joey robot (Frontiers in Robotics and AI, 2022) is a 75 mm-class platform that explores a pipe network with simple range sensors and only uses a camera at junctions, because a camera all the time exceeds the power budget. A companion line of work localizes from those junction observations. Separately, an acoustic-visual fusion result reported in the *Journal of Field Robotics* (2026) kept final error under 0.5 m in a real buried sewer by combining optic flow with acoustic echoes from manholes, using a particle filter and a pose graph. A UHF-RFID method (IEEE Sensors, 2022) reached about 2.5 cm over a 50 m equivalent in a field-extracted Sydney Water pipe, with passive tags. That accuracy wants tags. Most owners will not fit them in a sewer; some will fit them in a new water main.

Acwa’s Canaloc is the commercial statement of the same goal: fuse onboard sensors, produce a route, attach every reading to it, and hand a GIS a trace.

### 9.2 Design: Chainage

**State.** For a pipe, culvert, or girder, the estimated state is arc length `s`, a slip bias, and a clock angle if the vehicle can roll. Do not estimate an unconstrained 6-DoF pose and then constrain it. The structure is the constraint.

**Sensors, in the order they should be trusted.**

1. **Tether payout**, if a tether exists. A drum encoder, calibrated, is the best along-track sensor. It measures a length, and it does not slip when the wheels do. Slack and stretch are the errors; a load cell and a known elasticity correct most of the stretch.
2. **Structural events.** Joints, welds, stiffeners, diaphragms, elbows. Each is a reset. Detect them with a short-range range sensor, a magnetometer near a steel joint, or the operator.
3. **Sonde.** An 8–33 kHz coil in the vehicle, a receiver on the surface. This ties `s` to a surface coordinate and catches a wrong GIS centerline. It is a person walking, and for a buried asset that person is the point of the survey.
4. **Acoustic range** to a portal or a manhole, as in the 2026 fusion paper. Sound travels in air-filled and partially filled pipes and reflects off open shafts. It does not drift.
5. **Wheel encoders and IMU**, as the interpolator between the fixes above. Expect slip. Estimate it.
6. **Vision**, at junctions and at defects, not as the primary odometry. Joey’s policy is the right power policy: the camera wakes when the topology might have changed or when a sensor has flagged a defect.

**Filter.** A particle filter on `s`, a few hundred particles, with a motion model that includes slip, and absolute updates from payout, acoustic ranges, sonde fixes, and structural events. A pose graph is the batch version when the survey is processed the same day. Publish uncertainty. A defect at `s = 42.0 m ± 0.3 m` is a dig. A defect at `s = 42 m` with no uncertainty is a hope.

**Target accuracy.** 0.3 m along the asset for a repair location in a culvert or a girder, which payout plus events will meet. For a buried pipe, the surface mark from the sonde is the acceptance test, and 0.5 m in plan at typical sewer depths is a useful dig window. The RFID centimetre result is a special case for instrumented linings, not the requirement.

**Wireless.** Choose the channel from the pipe, not from a radio catalogue.

- **Fiber in the tether** whenever the mission can stand a tether, which is almost every inspection in this document. It carries video and it is the odometry. Untethered operation is a choice you pay for, not a default.
- **Metal, air-filled pipe as a waveguide.** The TE11 cutoff in a circular metal pipe is `f_c = 1.841 c / (π D)`. For a 600 mm tunnel that is about 290 MHz, so UHF propagates. For a 100 mm pipe it is about 1.8 GHz, and slime, water films, and bends then dominate. A large metal tunnel is a friendly radio duct. A small wet pipe is not.
- **Water-filled or plastic pipe.** RF through water and through soil is a short, low-rate channel or it is nothing. Acoustic modems are the low-rate telemetry path (health, `s`, a defect flag). Imagery waits for a tether, a manhole, or a rendezvous.
- **Data mule.** Pipebots’ split between a small Joey and a larger Kanga that carries Joeys is the right architecture if you insist on untethered swarms: the small robots inspect, the large one is the battery, the radio gateway, and the retrieval vehicle. That is a research system for a network. It is not the first product for a culvert crew.
- **What to send.** Always: identity, `s`, uncertainty, battery or tether-loss alarms, and a defect flag. On demand: a still. Continuous video only on fiber or on a high-rate link you have measured in that pipe.

**Digital twin.** The twin is a versioned layer on the network graph: each survey adds condition at chainage, with a time and a sensor. It is not a one-off textured mesh. Point clouds are the evidence inside a survey. The asset database is the memory between surveys.

**Left out.** A universal SLAM stack shipped in a box. Chainage is a small filter and a sensor bill that each vehicle implements. The girder version counts diaphragms. The hull version counts plate seams. The software is the same shape.

---

## 10. Sub-100 mm pipes and sharp 90° bends

### 10.1 The environment

Building drains, small industrial lines, gas services, and instrument tubing approach or sit under 100 mm, with elbows that are short-radius (centerline radius about 1 D to 1.5 D) and with tees. Interiors are PVC, cast iron, or steel, often wet, sometimes greasy. The usual question is visual: a blockage, a bad joint, a root, a corrosion pit. NDT in this bore is a luxury the volume rarely allows. Range is tens of metres, not kilometres, because the tether and the bends stop you first.

### 10.2 What industry fields

Push cameras on a fibreglass rod are the volume product. They negotiate bends until the rod’s column strength or the friction says stop, and they have almost no ability to choose a branch.

Wheeled crawlers exist below 100 mm.

- CRAB CRS series (Vinten, vendor table): spring-loaded arms, 12 wheels, planetary gears. The CRS-70/80C and CRS-95/105C are specified for 90° corners and a minimum bend radius of 0.8 D. Body length about 122 mm, mass about 0.6 kg without the camera, speed about 4 m/min, horizontal traction about 46–95 N depending on model, recommended cable 30–50 m. Larger CRS variants trade the tight corner for a gentler 1.5 D bend. This is the industrial baseline: centered, spring wall-press, short body, modest range, a camera.
- Spectis CRXS-75/95 (vendor): 75–95 mm, length 120 mm, mass about 0.54 kg, minimum bend 1.5 D. A small visual crawler for a gentler elbow.

### 10.3 What academia has shown

- **AIRo**, Actuation Lab (Kakogawa and colleagues): an M-shaped articulated wheeled robot. Later versions put a series-elastic actuator in the middle joint because a commercial torque sensor does not fit and does not survive impacts. AIRo-5.2 is reported by the lab to pass bends on joint-torque control and T-branches by switching to combined angle and torque control, with a cosine joint trajectory versus distance. The lab reports a roughly 27 m course in a 4 in (about 100 mm) pipe with 19 bends, and traction on the order of 250 N. They also report transfer toward plant, gas, and drain inspection. Treat the 27 m course as the lab’s demonstration, and treat it as the best published evidence that articulated torque control beats a rigid body in a winding small pipe.
- **COCrIP** (IROS 2017): three compliant omni-crawler modules, links with torsion springs sized from a quasi-static model, aimed at a sharp 90° bend in a 75 mm pipe. The paper is candid that a non-compliant module failed smooth elbows, that a folding module was built to address 90° bends, and that a single-axis compliant joint still has to be rolled into the plane of the bend. Holonomic roll of a circular crawler module is the proposed way to aim that joint.
- **MRINSPECT** (Choi, Roh, and colleagues): the classic wall-press, 120° wheel modules, differential drive, elbow and branch strategies, generally in diameters from about 100 mm upward (MRINSPECT IV is discussed for 4 in gas pipe). The adapting-mechanism lesson, surveyed by Rusu and Tatar, is that spring preload is simple and active preload is how you keep traction when diameter and inclination change, if you have the volume.
- **Pipebots Joey**: 75 mm-class, wheel-legs, autonomous exhaustive exploration of a lab network with minimal sensing. The contribution is control and energy, not bend-packing or NDT.
- **Inchworm and pneumatic micro-robots** (a long line from Fukuda, Suzumori, and others): they fit tiny bores and they are slow. A 28 mm step in tens of seconds is a different product from a drain survey.

The bend itself is a packing problem. A rigid body of length `L` must fit inside the toroidal volume of the elbow. Vendors who publish both body length and a minimum bend radius (CRAB: 122 mm body, 0.8 D corner on the small corner models) are the empirical evidence. An articulated robot shortens the rigid piece. Three modules, each shorter than the bore, with joints that can fold through a right angle, can take a corner that a 122 mm rigid body only just survives.

The tether is a friction problem. With capstan gain `e^{μ θ}`, ten 90° elbows are `θ = 5π` radians. At `μ = 0.2` the tension ratio is about 23. At `μ = 0.08`, with a slick sheath, it is about 3.5. A robot that pulls 15 N of drag at the nose then asks the reel for either 350 N or 50 N. The sheath is the difference between a 40 m survey and a robot that stalls at the third bend.

### 10.4 Design: Elbow

**Mission.** Colour video and a sonde trace through 75–100 mm pipe, including sharp 90° elbows and a simple tee choice, over about 40 m and about ten elbows. Retrieve it every time.

**Modules.** Three rigid modules. For an 80–100 mm pipe, each module length 50–60 mm, so each rigid piece is under 0.7 D. Overall length under about 220 mm including joints. Outer diameter of the body about 45 mm, with arms that reach the wall.

**Joints.** Two passive joints with torsion springs, stiffness taken from a quasi-static balance in the elbow (the COCrIP calculation: the spring should fold under the drive force available in that bend, and should still straighten the robot in a straight pipe). One middle joint is active, series-elastic, so torque is known without a fragile sensor (the AIRo calculation). Bend passage is torque control: comply, do not fight. A tee is angle control: a planned joint trajectory versus payout, then torque control again once the nose has committed.

**Roll.** One driven roll degree of freedom so the active joint’s bending plane can be aligned with the elbow. Without it, a single-axis joint misses any bend that is not already in its plane. COCrIP states this limitation clearly. A roll encoder and a simple “bend is to the left” detection from the passive joint’s deflection are enough; a full vision stack is not required to aim the joint.

**Drive.** Three driven wheel pairs, spring arms at 120°, rubber chosen for wet PVC. Springs sized so total normal force satisfies `μ N > weight + nose drag` on a vertical wet wall. With mass under 0.8 kg, weight is under 8 N. At `μ = 0.3`, `N` above about 40 N is a comfortable vertical. That is on the order of 15 N per arm, which a small spring can do. Check the same preload in the elbow: the arms must collapse enough to pass, so the spring stroke, not just the preload, is the design variable. Traction target 40–80 N continuous. The 250 N research figure from AIRo is a demonstration of gearbox and motor capability, not the requirement for a camera crawl.

**Tether.** Diameter 4–6 mm, fiber plus power, PTFE or equivalent sheath, payout encoder, break strength high enough to pull a jammed robot (target above 200 N), and a drivetrain clutch so a pull does not destroy the gears. Forty metres is the design range. More elbows mean a slicker sheath or a shorter run, and the procedure says so before the launch.

**Nose.** Forward camera, LEDs, and a sonde coil. No pan-tilt. There is no volume for it, and a forward view plus the sonde is the product a drain crew can use. An IMU in the middle module supports the roll alignment and the Chainage filter.

**Control.** Default: drive forward, let the passive joints comply, if a passive joint deflects and progress drops, roll to put the active joint in that plane and ease the torque limit. At a junction (detected by a sudden drop in wall contact on one arm, or by the camera if power allows): stop, show the operator the branch, accept a choice, execute the joint trajectory. Autonomy is junction logic, not a wandering explorer. Joey-style exhaustive exploration is a later mode for an empty, mapped building drain, not the first mode.

**Left out.** Ultrasound, cleaning cutters, and battery operation. A cutter belongs on a separate spring-arm module only after the camera vehicle is reliable, because a stall with a cutter engaged is a different recovery. At this diameter the information payload is a camera, a sonde, and `s`.

**Risks.** Grease that drops `μ` below the vertical design. A tee with a reduced branch that accepts the nose and traps the shoulders: the procedure backs out on a current spike. Spring corrosion. The first prototype should be tested in a transparent 90° elbow and a transparent tee before it sees a building.

---

## 11. Tank cleaning for ships and oil and gas

### 11.1 The environment

Petroleum sludge is a yield-stress mixture of wax, asphaltene, sediment, water, and oil. It does not flow to a drain because someone hopes it will. It has to be broken, fluidized, and pumped. The vapour space of a crude or fuel tank is often Zone 0 (typical robot certificates are IIB, T4). Access is a manhole of about 600 mm (24 in). Floors are uneven. Ship tanks add longitudinals, webs, swash bulkheads, and a MARPOL obligation: oily residue goes to a slop system or a reception facility, and it is recorded. A ship tank is smaller and more subdivided than a refinery tank, and the robot that cleaned a 50 m crude tank may not turn around between frames.

Two neighbouring jobs get confused with this one.

- **Cargo-hold washing** of dry bulk (coal, ore, cement) is a wall-washing problem on ferrous plate. CLIIN’s cargo-hold robot and AKA’s WallHiker CH-02 (vendor: magnetic, about 60 kg, 500 bar water, on the order of 800–1,000 m²/h) clean walls. CLIIN’s own FAQ is explicit that their magnetic tank robot does not remove floor sludge.
- **Butterworth and similar tank-washing machines** are fixed or portable nozzles. They are the ship’s standard for cargo-tank washing. They use a lot of water, they miss shadow zones behind structure, and they are already installed. A robot earns its place where nozzles do not reach, or where filling the tank with wash water is unacceptable.

### 11.2 What industry fields

**Offline, no person in the tank.**

- Gerotto Lombrico family: ATEX and IECEx Zone 0 robots (certificates of the `Ex h` type, non-electrical) for refinery and terminal tanks, with augers, nozzles, and tracks, and an external screw pump so a vacuum truck is optional. The system is packaged in containers that separate the Zone 0 robot from a Zone 1 control room and a power unit in a safe area. Variants exist for underground diesel tanks and for tighter access.
- KOKS ADEX and the ESOT package (vendor): Zone 0 robot, 24 in manhole, magnetic abrasive tracks, traction quoted as 3,000 N on an oily 10 mm steel plate, speed about 14 m/min, submersible to about 250 mm, arm force quoted at 2,000 Nm, range about 100 m, stainless body, used with a vacuum truck and a ventilated control cabin. This is a floor robot for heavy crude and product tanks.

**Online, tank still in service.**

- Genrobotics Draco (vendor, with IndianOil): an amphibious machine intended to work submerged in a live crude tank, about 2.09 m long, width 0.96 m open and 0.58 m closed, height 0.42 m, propellers, a stirrer, a hydraulic screw pump, sonar mapping. The vendor states that explosion-protection certification (PESO) was still in process at the time of the published page. Treat Draco as a serious prototype of “do not empty the tank,” not as a certified routine tool, until the certificate and a job record say otherwise.

**Ship-specific** remote dredges are offered by specialist builders (Coolrich describes submersible desludging for ship and FSO cargo tanks; several Chinese dredge makers publish tracked robots for ballast and bunker sludge). The pattern is the same as Gerotto: tracks, a cutter or suction mouth, a hose, a person outside. Quality and certification vary more than the concept.

### 11.3 What academia has shown

Most “tank cleaning robot” papers are magnetic wall crawlers or small tracked vehicles in a clean lab tank. The problems that dominate the real job are yield stress, ignition certification, hose management, and waste handling. Those are under-represented in robotics journals and over-represented in the Gerotto and KOKS hardware. Academic contribution that does transfer is sonar in opaque liquid, and force control of a cutter so structure is not eaten.

### 11.4 The gap

Refinery-tank robots are real and certified. Ship tanks are structurally fussier, the reception path for slop is part of the ship, and online cleaning is not yet a certified routine. Wall-washing crawlers are being asked, in marketing, to do a floor-sludge job they do not do.

### 11.5 Design: Sump

**Mission.** Remove sludge from a ship cargo tank, bunker tank, or a shore storage tank, through the existing manhole, no person inside, spoil delivered to a slop tank or a reception facility with a recorded volume.

**Two atmospheres, two powertrains.**

- **Sump-C, hydrocarbon.** Tracks and cutter are hydraulic. The power pack, the pump motor, and the electrics sit outside the classified volume, in a safe area or a Zone 1 cabin, matching the Gerotto split. The in-tank machine is certified as non-electrical equipment for Zone 0, IIB, T4, or it does not enter. Cameras and lights are Ex-rated or they are omitted. In black crude, a camera is often useless; a scanning sonar and the hydraulic pressure of the cutter are the senses. “The auger just loaded up” is a contact sensor.
- **Sump-B, ballast mud with no hydrocarbon vapour.** An electric tracked dredge is acceptable after a gas test. Smaller, because ballast mud is not crude, and a camera works in water. This is the machine for the ballast half of the challenge. It is not a magnetic UT crawler; Bay covers inspection.

**Envelope.** Folds to under 580 mm wide and under 400 mm high for a 600 mm manhole. Mass 40–70 kg, crane or davit deployed. Ship frames are closer than refinery floors: the folded width is also the width between longitudinals the robot must work inside, so the body stays short, on the order of 700–900 mm, rather than Draco’s 2 m research hull. A 2 m vehicle is a shore-tank machine.

**Process head.** A low-speed cutter or auger that fails the yield stress locally and feeds a 75 mm hose. The pump is a progressive-cavity or screw pump outside the tank. The robot is a positioned mouth, not a bucket. Water or a compatible cutter stock can be injected to slurry the pile; the volume injected is metered, because it becomes slop. Do not fill the tank.

**Mobility.** Rubber tracks, low ground pressure, so the vehicle stays on top of soft sludge instead of burrowing and dying. Magnetic inserts are optional for a wall clingage pass and are not the primary drive. Drawbar target 1,000–1,500 N in sludge. KOKS’ 3,000 N on oily plate is a grip number on a hard floor; soft sludge fails in shear under the track, so flotation of the track, not magnet strength, is the limit. Ground pressure is a design requirement, not a brochure line.

**Map.** The tank drawing supplies frames and bays. Sonar or cutter-load marks sludge depth against that grid. The operator cleans by bay. Completeness is “every bay has been traversed and the load dropped,” not “the camera looked clean.”

**Waste and rules.** The hose route, the slop tank, and the Oil Record Book or the terminal’s waste ticket are part of the system design. A robot that pumps to an undocumented overboard connection is not a cleaning system.

**Safety interlocks.** Pump stop and track stop from the cabin. Manhole gas monitoring even when the robot is Zone 0, because the people are at the manhole. Retrieval by the hose bridle or a separate line, with a weak link that is still stronger than the robot’s weight and weaker than the ship’s fitting. Emergency: hydraulics vent, tracks freewheel, pull home.

**Left out.** Online cleaning of a live cargo tank in this revision. The submerged, certified, sonar-guided version is a second programme, and Draco’s open certification status is the reason to keep it second. Also left out: wall washing of dry-bulk holds, which the magnetic water-jet crawlers already cover.

**Risks.** A cutter against a heating coil or a cargo pump suction. The drawing-based map and a no-go zone around fittings are the mitigation. Hose collapse in a long suction run: keep the suction short and the pump close, or push with an in-tank jet and accept the certification cost of that jet. Static electricity in a non-conductive hose: conductive hose, bonded, specified, not assumed.

---

## 12. What is shared, and what must not be shared

| Module | Used by | Do not force it onto |
|---|---|---|
| Tracked chassis with flippers, IP68, tether payout | Section, Cess, Cell, Skid | Elbow, Bay, Skin |
| Permanent-magnet feet, mechanical release | Plate, Bay, Stride, Diaphragm | Concrete, composites, plastic pipe |
| Vacuum-cup feet | Skin | Anything oily or submerged |
| External pump, robot as a mouth | Dredge, Sump, Index (lance) | Inspection passes that need calibrated NDT |
| Chainage filter | All | — |
| Fiber tether | All inspection vehicles | Void only in the sense that the tether is also the extraction handle; the radio is not the backup |
| Hydraulic, Ex h, power outside | Sump-C, and Dredge if the conduit atmosphere requires it | Gas-freed ballast, culverts, blades |
| Sonar as the primary eye | Skid, Sump-C, flooded Section | Air-filled girders and ducts |

A single “modular robot for all ten challenges” would be a vehicle that fits none of the manholes and carries none of the certificates. The shared parts are the tether reel, the filter, the magnet foot, the track module, and the way records are written.

---

## 13. Build order

If these are built rather than only argued:

1. **Chainage**, on a bench and in a transparent pipe. A payout encoder, a sonde, and a particle filter. Every later vehicle is blind without it.
2. **Elbow**, in a clear PVC course with ten elbows and a tee. It is the purest mechanism problem and the fastest to falsify. Success is 40 m, retrieval by pulling, and a video that is sharp enough to see a joint.
3. **Section**, because culverts are available, the failure modes (silt, tether, waterline fusion) show up in a week of field time, and the product is obviously useful if the cross-section is real.
4. **Bay** or **Diaphragm**, whichever steel structure you can put a magnet on. Adhesion on painted, rusty plate is the test. A lab plate is not.
5. **Index**, with a scrapped tubesheet. It is machine design and vision, and it removes people from a high-pressure lance, which is the safety case.
6. **Sump-B**, then **Sump-C**. Ballast mud first, because the process head can be learned without a Zone 0 certificate. Hydrocarbon only with a notified body in the loop from the start.
7. **Skin**, **Dredge**, and **Void** are each a specialist programme: blade access and UT probes, a dredge pump and spoil handling, and a relationship with a rescue team. They should not be side projects of the crawler work.
8. **Sheath** as a robot is last. Spend the same effort on whether the corridor can be fiber-instrumented.

---

## 14. Sources

These are the documents and product pages this survey actually used. Vendor pages describe vendor products. They are not independent trials.

**Culverts and sewers.** Envirosight ROVVER X product page. RedZone Responder product page. Easy-Sight T300L2 and UZINEX UZX-T300 specifications. Robot-distribution overview of large-sewer crawlers (IBAK, iPEK, Envirosight, Minicam). Civil Connect, *Robotic Solutions for Restricted-Access Rail Infrastructure*, January 2026. Dakk CCTV equipment notes. ISEE box-girder and culvert application pages.

**Hulls and tanks, inspection and fouling.** TSC Subsea UWILD / ORCA / MagCrawler pages. Eddyfi VersaTrax M-series. Subsea Tech commercial-shipping applications. Proceanic ballast and hull-cleaning descriptions. Innvotek Amphibian note. Memorial University OERC report 2020-017, *Marine Biofouling Management* (HullWiper, Keelcrab). Lloyd’s Register press release, 3 June 2025, and the HullSkater type-approval particulars (fouling rating, capture, niche areas). CLIIN HCR data sheet and FAQ. AKA WallHiker CH-02.

**Blades and cables.** BladeBUG product pages. Aerones internal inspection page. Nielsen, McGugan, and Chen, DTU Wind / IOP, 2025, hybrid drone and robotic UT strategy, including the 2024 Risø V52 demonstration. Sandia blade NDI summaries (OSTI). CICNDT overview of visual versus ultrasonic blade inspection. University of Washington news release, 4 January 2007, and the MIT Technology Review report of the cable crawler. Jiang and Mamishev, ICAR 2005, autonomous robotic cable monitoring. KEPCO KDN underground cable DTS and PD system description.

**Tubes, vessels, penstocks.** Clean Harbors Hands-Free technologies. USA DeBusk automated tube cleaning and the 2024 AIChE VBX paper. Amerapex HEXIS description. Waygate BRIC and BIKE brochures. Diakont crawler ILI case description. Eddyfi VersaTrax pipeline notes. Seatools ROCM project descriptions and the DCN ROCM specification sheet. DSI ORCA and Marine Trekker pages. ROV Innovations pipeline and penstock service description.

**Small pipes and localization.** Vinten CRAB CRS specifications. Spectis CRXS-75/95. Actuation Lab AIRo-5.2 page. COCrIP, IROS 2017. Rusu and Tatar, *Applied Sciences* 12(12):6191, 2022, adapting mechanisms. John and Shafeek, *IOP Conf. Ser.: Mater. Sci. Eng.* 1272:012016, 2022, pipe-robot review. Roh and Choi, in-pipe steering chapter (Intech). Pipebots position paper, *Intelligent Buried Pipe Infrastructure*, 2019, and the programme’s navigation theme. Frontiers, 2022, Joey autonomous control. *Journal of Field Robotics*, 2026, acoustic-visual fusion in buried pipes. IEEE Sensors, 2022, UHF-RFID in-pipe SLAM. Acwa Canaloc description.

**Girders and rescue.** UTS ePress, robot-assisted inspection of concrete box girders (Huntleys Point). UTS thesis on CROC, magnetic inchworm, Sydney Harbour Bridge trials. HMICRobot, *Automation in Construction* 152, 2023. AIRIS wall-climbing robot page. CMU Biorobotics, snake deployment, Mexico City, 2017 (Whitman, Zevallos, Travers, Choset).

**Cleaning robots, oil and gas.** KOKS ESOT and ADEX pages. Gerotto Zone 0 robots and pump-based tank-cleaning system. Genrobotics Draco page. Coolrich robotic tank-cleaning description. CLIIN FAQ on floor sludge versus wall cleaning.

**Other sensing.** Lifa ROVER specifications. IEEE/ASME Transactions on Mechatronics, 2023, caged duct drone. ISEE irrigation thermal survey. Sensio Air and Dogu Robotics partnership note, 2025.

---

## 15. Assumptions that should be challenged first

- Section’s void module works only on a dry invert. If the owner’s culverts are always wet, drop GPR from the build and keep sonar and laser.
- Plate’s 30 m depth limit is a choice. If the fleet is deep offshore, buy the duty cycle of an existing 60 m crawler and spend the design effort on the audit trail.
- Skin assumes a factory ultrasound scan exists for the blades that matter. If it does not, Skin still measures, and the delta-to-birth-certificate feature is empty.
- Elbow’s 40 m range assumes a slick tether. Measure `μ` of the real sheath in a wet, dirty elbow before freezing the motor torque.
- Sump-C assumes a notified body will certify a hydraulic vehicle of this envelope. Start that conversation before the mechanical design freezes, because the certificate will change the materials and the sensors.
- Chainage assumes someone will walk a sonde for buried assets. If they will not, the survey’s surface accuracy falls back to the GIS centerline plus acoustic fixes, and the dig window must be published as wider.
