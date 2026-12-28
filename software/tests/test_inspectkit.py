import io
import json
import math
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from inspectkit import physics  # noqa: E402
from inspectkit.chainage import ChainageFilter, smooth_track  # noqa: E402
from inspectkit.cli import design_checks, main  # noqa: E402
from inspectkit.fleet import FLEET, get  # noqa: E402
from inspectkit.planner import SUPPORT_NAMES, Asset, plan  # noqa: E402
from inspectkit.records import DEFECT_CODES, Calibration, Record, Survey, compare_surveys, severity_from_wall_loss  # noqa: E402
from inspectkit.safety import Telemetry, assess  # noqa: E402
from inspectkit.simulate import run_survey  # noqa: E402


def record(**kw):
    base = dict(
        asset_id="A1", chainage_m=10.0, uncertainty_m=0.2, timestamp="2026-12-28T10:00:00+00:00",
        sensor="camera", value=1.0, unit="mm", calibration=Calibration("C1", "2026-12-01"), code="CRK", severity=2,
    )
    base.update(kw)
    return Record(**base)


class PhysicsTests(unittest.TestCase):
    def test_capstan(self):
        self.assertAlmostEqual(physics.capstan_ratio(0.3, math.pi), math.exp(0.3 * math.pi))
        n = physics.max_bends(2.0, 0.2, 15.0)
        self.assertLessEqual(physics.tether_tension(2.0, 0.2, n), 15.0)
        self.assertGreater(physics.tether_tension(2.0, 0.2, n + 1), 15.0)

    def test_te11(self):
        self.assertAlmostEqual(physics.te11_cutoff(0.6) / 1e6, 293, delta=2)

    def test_wall_press(self):
        f = physics.wall_press_force(1.0, 0.5, safety=1.0, arms=3)
        self.assertAlmostEqual(3 * f * 0.5, physics.G)

    def test_suction_and_foam(self):
        self.assertAlmostEqual(physics.suction_force(50000, 0.06), 50000 * math.pi * 0.0009)
        v = physics.foam_volume(10, 0.008)
        self.assertAlmostEqual((10 + 200 * v), 1000 * (0.008 + v))

    def test_misc(self):
        self.assertTrue(physics.fits_opening(0.3, 0.2, 0.45))
        self.assertFalse(physics.fits_opening(0.4, 0.3, 0.45))
        self.assertAlmostEqual(physics.ut_thickness(4e-6), 0.0118)
        self.assertGreater(physics.elbow_max_length(0.1, 0.07, 0.15), 0)
        self.assertEqual(physics.elbow_max_length(0.1, 0.1, 0.15), 0)
        self.assertTrue(math.isinf(physics.traction_margin(0.5, 10, 0)))
        with self.assertRaises(ValueError):
            physics.te11_cutoff(0)

    def test_design_checks(self):
        checks = design_checks()
        self.assertLess(checks["brake_force_kn"], 150)
        self.assertLess(checks["riser_hover_w"], 400)


class ChainageTests(unittest.TestCase):
    def test_update_reduces_spread(self):
        f = ChainageFilter(s0=5.0, s0_sigma=1.0)
        before = f.estimate().sigma
        f.update_payout(5.5, 0.2)
        after = f.estimate()
        self.assertLess(after.sigma, before)
        self.assertAlmostEqual(after.s, 5.5, delta=0.2)

    def test_event_gate(self):
        f = ChainageFilter(s0=10.0)
        self.assertEqual(f.update_event([0.0, 10.1, 20.0]), 10.1)
        self.assertIsNone(f.update_event([50.0]))

    def test_smoother(self):
        obs = [(0.0, 0.01), (0.0, math.inf), (2.0, 0.01)]
        x = smooth_track(obs, [1.0, 1.0])
        self.assertAlmostEqual(x[1], 1.0, places=3)

    def test_simulation_beats_odometry(self):
        m = run_survey(length_m=40).metrics()
        self.assertLess(m["filter_rmse_m"], 0.3)
        self.assertLess(m["filter_rmse_m"], m["odometry_rmse_m"])
        self.assertLess(m["smoothed_rmse_m"], 0.3)
        self.assertTrue(m["simulated"])


class RecordTests(unittest.TestCase):
    def test_validation(self):
        self.assertEqual(record().problems(), [])
        self.assertIn("calibration expired", record(calibration=Calibration("C1", "2020-01-01")).problems())
        self.assertTrue(record(uncertainty_m=0).problems())
        self.assertTrue(record(timestamp="2026-12-28T10:00:00").problems())

    def test_roundtrip_and_exports(self):
        s = Survey("S1", "A1", "Section", 100)
        s.add(record())
        self.assertEqual(Survey.from_json(s.to_json()).records[0], s.records[0])
        self.assertIn("CRK", s.to_csv())
        geo = s.to_geojson([(80.0, 13.0), (80.001, 13.0)])
        self.assertGreater(geo["features"][0]["geometry"]["coordinates"][0], 80.0)
        with self.assertRaises(ValueError):
            s.add(record(asset_id="B2"))

    def test_compare(self):
        a = Survey("S1", "A1", "Section", 100, [record(), record(chainage_m=50)])
        b = Survey("S2", "A1", "Section", 100, [record(chainage_m=10.3, severity=3), record(chainage_m=80)])
        diff = compare_surveys(a, b)
        self.assertEqual((len(diff["grown"]), len(diff["new"]), len(diff["not_seen"])), (1, 1, 1))
        self.assertEqual(severity_from_wall_loss(10, 6), 5)


class PlannerTests(unittest.TestCase):
    def test_catalog_consistent(self):
        self.assertEqual(len({r.sheet for r in FLEET}), len(FLEET))
        for r in FLEET:
            self.assertTrue(set(r.defects) <= set(DEFECT_CODES), r.name)
            self.assertTrue(set(r.support) <= set(SUPPORT_NAMES), r.name)
            self.assertLess(r.min_access_mm, r.max_access_mm)
        self.assertEqual(get("flood").sheet, "IR-23")

    def test_selection(self):
        self.assertEqual(plan(Asset("C", "culvert", 600, 100, "wet"))["robot"], "Section")
        self.assertEqual(plan(Asset("C", "culvert", 600, 100, "flooded"))["robot"], "Flood")
        self.assertEqual(plan(Asset("P", "small_pipe", 90, 20))["robot"], "Elbow")
        self.assertEqual(plan(Asset("T", "hydrocarbon_tank", 600, 30, "wet", hazardous=True))["robot"], "Sump-C")

    def test_rejection(self):
        result = plan(Asset("B", "ballast", 600, 30, hazardous=True))
        self.assertIsNone(result["robot"])
        self.assertTrue(result["rejected"])

    def test_legs(self):
        self.assertEqual(plan(Asset("C", "culvert", 600, 450))["legs"], 3)


class SafetyAndCliTests(unittest.TestCase):
    def test_safety(self):
        self.assertEqual(assess(Telemetry()).action, "continue")
        self.assertEqual(assess(Telemetry(lel=20)).action, "stop")
        self.assertEqual(assess(Telemetry(lel=20), hazardous_rated=True).action, "continue")
        self.assertEqual(assess(Telemetry(battery=10, o2=18)).action, "return")

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["simulate", "--length", "20", "--out", tmp]), 0)
            self.assertTrue(json.loads(out.getvalue())["metrics"]["simulated"])
            self.assertEqual(main(["validate", str(Path(tmp) / "survey.json")]), 0)
            self.assertEqual(main(["plan", "manhole", "--access", "600", "--length", "8"]), 0)


if __name__ == "__main__":
    unittest.main()
