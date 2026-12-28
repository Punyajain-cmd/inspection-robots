"""Catalog of the inspection machines used by the planner.

Figures are design targets from the study, not measured performance.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Robot:
    sheet: str
    name: str
    role: str
    assets: tuple[str, ...]
    defects: tuple[str, ...]
    locomotion: str
    min_access_mm: int
    max_access_mm: int
    range_m: float
    speed_mps: float
    water: tuple[str, ...]
    power: str
    mass_kg: float
    sensors: tuple[str, ...]
    support: tuple[str, ...] = ()
    hazardous: bool = False

    def to_dict(self) -> dict:
        return asdict(self)


DRY = ("dry",)
WET = ("dry", "wet")
FLOODED = ("flooded",)
ANY_WATER = ("dry", "wet", "flooded")

FLEET: tuple[Robot, ...] = (
    Robot("IR-01", "Section", "Culvert crawler", ("culvert", "tunnel"), ("DEF", "SED", "CRK", "JNT", "GAS"), "tracked", 450, 3000, 200, 0.15, WET, "tether", 25, ("laser profiler", "profiling sonar", "camera", "gas module"), ("FS-01", "FS-02", "FS-04", "FS-06")),
    Robot("IR-02", "Plate", "External hull crawler", ("hull",), ("COR", "CRK"), "magnetic", 400, 100000, 100, 0.1, FLOODED, "tether", 12, ("UT", "CP half-cell", "camera"), ("FS-02", "FS-06")),
    Robot("IR-03", "Bay", "Ballast-tank crawler", ("ballast",), ("COR", "CRK"), "magnetic", 450, 100000, 60, 0.08, DRY, "tether", 6, ("UT", "camera"), ("FS-02", "FS-03")),
    Robot("IR-04", "Skin", "Blade contact crawler", ("blade",), ("DEL", "CRK"), "suction", 500, 100000, 80, 0.05, DRY, "tether", 8, ("UT wheel probe", "thermography", "camera"), ("FS-02",)),
    Robot("IR-05", "Sheath", "Cable rider", ("cable",), ("LEK", "COR"), "clamp", 200, 2000, 100, 0.05, DRY, "tether", 4, ("thermal camera", "camera"), ("FS-02",)),
    Robot("IR-06", "Index", "Tubesheet machine", ("tubesheet",), ("COR", "OBS"), "indexer", 400, 100000, 12, 0.2, DRY, "tether", 20, ("IRIS or ECT probe", "camera"), ("FS-02",)),
    Robot("IR-07", "Stride", "Vessel-wall crawler", ("vessel",), ("COR", "WLD"), "magnetic", 500, 100000, 50, 0.08, DRY, "tether", 10, ("UT", "camera"), ("FS-02", "FS-03")),
    Robot("IR-08", "Skid", "Flooded-conduit survey", ("conduit", "penstock"), ("DEF", "SED", "COR"), "tracked", 650, 8000, 300, 0.1, FLOODED, "tether", 60, ("profiling sonar", "UT", "camera"), ("FS-02", "FS-06")),
    Robot("IR-09", "Dredge", "Conduit cleaning", ("conduit", "penstock"), ("SED", "OBS"), "tracked", 1100, 8000, 200, 0.05, FLOODED, "tether", 90, ("sonar", "cutter load"), ("FS-02", "FS-06")),
    Robot("IR-10", "Cess", "Rail-culvert crawler", ("rail_culvert", "culvert"), ("DEF", "SED", "CRK"), "tracked", 400, 2000, 60, 0.2, WET, "tether", 12, ("camera", "lidar"), ("FS-01", "FS-02")),
    Robot("IR-11", "Cell", "Concrete box-girder crawler", ("concrete_girder",), ("CRK", "LEK"), "tracked", 500, 4000, 150, 0.2, DRY, "battery", 20, ("lidar", "camera"), ("FS-02",)),
    Robot("IR-12", "Diaphragm", "Steel box-girder climber", ("steel_girder",), ("COR", "WLD", "CRK"), "inchworm", 450, 4000, 80, 0.03, DRY, "tether", 10, ("UT", "camera"), ("FS-02",)),
    Robot("IR-13", "Row", "Irrigation survey platform", ("drip_line",), ("LEK",), "wheeled", 500, 100000, 500, 0.5, DRY, "battery", 15, ("thermal camera", "camera"), ("FS-02",)),
    Robot("IR-14", "Duct", "Duct hygiene crawler", ("duct",), ("SED", "LEK"), "wheeled", 220, 800, 30, 0.1, DRY, "tether", 2, ("camera", "humidity"), ("FS-02", "FS-04")),
    Robot("IR-15", "Ward", "Air-sampling platform", ("room",), ("GAS",), "wheeled", 800, 100000, 500, 0.4, DRY, "battery", 20, ("particle counter", "CO2 cell"), ("FS-02",)),
    Robot("IR-16", "Void", "Search snake", ("rubble",), ("GAS",), "snake", 100, 1000, 10, 0.02, DRY, "tether", 3, ("camera", "CO2 cell", "microphone"), ("FS-02",)),
    Robot("IR-18", "Elbow", "Small-pipe crawler", ("small_pipe",), ("CRK", "JNT", "OBS"), "wall_press", 75, 100, 40, 0.03, WET, "tether", 0.8, ("camera",), ("FS-02", "FS-04")),
    Robot("IR-19", "Sump-C", "Hydrocarbon tank cleaner", ("hydrocarbon_tank",), ("SED",), "tracked", 600, 100000, 60, 0.05, WET, "hydraulic", 60, ("sonar",), ("FS-02", "FS-05", "FS-06"), True),
    Robot("IR-21", "Sump-B", "Ballast mud dredge", ("ballast",), ("SED",), "tracked", 600, 100000, 60, 0.05, WET, "tether", 40, ("sonar",), ("FS-02", "FS-03", "FS-04")),
    Robot("IR-22", "Main", "Irrigation-main leak tractor", ("water_main",), ("LEK", "JNT"), "wall_press", 200, 600, 150, 0.1, ANY_WATER, "tether", 4, ("hydrophone", "pressure tap", "camera"), ("FS-02", "FS-04")),
    Robot("IR-23", "Flood", "Surcharged-culvert sonar vehicle", ("culvert", "tunnel"), ("DEF", "SED", "OBS"), "swimming", 450, 4000, 150, 0.2, FLOODED, "tether", 10, ("imaging sonar", "camera", "depth"), ("FS-02", "FS-04", "FS-06")),
    Robot("IR-24", "Probe", "Void sled", ("culvert", "tunnel"), ("DEF",), "towed", 450, 3000, 200, 0.1, DRY, "tether", 6, ("GPR", "impact echo"), ("FS-01", "FS-02")),
    Robot("IR-25", "Riser", "Caged duct flyer", ("riser",), ("LEK", "SED"), "flying", 400, 3000, 60, 0.5, DRY, "battery", 1.2, ("camera", "thermal camera", "lidar"), ("FS-02",)),
    Robot("IR-26", "Shaft", "Manhole scanner", ("manhole",), ("CRK", "DEF", "LEK", "GAS"), "lowered", 600, 3000, 20, 0.05, WET, "tether", 8, ("lidar", "cameras", "gas module"), ("FS-02", "FS-03", "FS-04")),
    Robot("IR-27", "Stack", "Flue climber", ("flue",), ("CRK", "DEF", "COR"), "wall_press", 400, 700, 60, 0.05, DRY, "tether", 10, ("camera", "laser ring", "gas module"), ("FS-02", "FS-06")),
    Robot("IR-28", "Silo", "Silo pendant", ("silo",), ("CRK", "COR", "SED"), "lowered", 400, 20000, 40, 0.1, DRY, "tether", 7, ("lidar", "camera", "dust sensor"), ("FS-02", "FS-06")),
    Robot("IR-29", "Tower", "Wind-tower weld crawler", ("wind_tower",), ("WLD", "COR"), "magnetic", 600, 8000, 120, 0.05, DRY, "tether", 9, ("ACFM or PAUT", "camera"), ("FS-02", "FS-06")),
    Robot("IR-30", "Gallery", "Dam-gallery crawler", ("gallery",), ("CRK", "LEK"), "tracked", 800, 4000, 300, 0.2, WET, "battery", 22, ("scaled camera", "thermal camera", "moisture probe", "lidar"), ("FS-02",)),
    Robot("IR-31", "Bore", "Well-casing sonde", ("well",), ("COR", "CRK", "OBS"), "lowered", 100, 600, 300, 0.2, FLOODED, "tether", 3, ("down camera", "side camera", "conductivity"), ("FS-02", "FS-04", "FS-06")),
    Robot("IR-32", "Pile", "Bridge-pile crawler", ("pile",), ("COR", "CRK"), "clamp", 300, 500, 20, 0.03, ANY_WATER, "tether", 20, ("camera", "imaging sonar", "UT"), ("FS-02", "FS-06")),
)

BY_SHEET = {r.sheet: r for r in FLEET}
BY_NAME = {r.name.lower(): r for r in FLEET}


def get(key: str) -> Robot:
    if key in BY_SHEET:
        return BY_SHEET[key]
    try:
        return BY_NAME[key.lower()]
    except KeyError:
        raise KeyError(f"unknown robot {key}") from None


def asset_types() -> list[str]:
    return sorted({a for r in FLEET for a in r.assets})
