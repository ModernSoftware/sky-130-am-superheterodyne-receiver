"""Regression checks for the six-pin receiver freeze. No PDK or long transients required."""
import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from antenna_stage05 import extract
import review_stage05f as review
import run_stage05f as radio


class FrozenCircuitTests(unittest.TestCase):
    def test_hierarchy_and_board_filter(self):
        lock = radio.check_freeze()
        self.assertEqual(lock["audio_changes_f"], {"CFA": 3e-9, "CGA": 1.6e-9})
        net = radio.sim.BASE.read_text()
        self.assertIn("io_a0 io_a1 io_a2 io_a3 io_a4 io_a5 VDD VGND", net)
        cans = [line for line in net.splitlines() if line.startswith(("XT1 ", "XT2 ", "XT3 "))]
        self.assertEqual(cans, ["XT1 tank_a net2 0 net6 0 can_42if104",
                                "XT2 tank_b net7 0 net4 0 can_42if106",
                                "XT3 tank_load net8 0 net9 0 can_42if104"])
        for block in ("audio_lpf_s5b", "follower_s5b", "tt_analog_path"):
            self.assertEqual(extract(net, block), extract(review.board.BASE.read_text(), block))

    def test_wiring_or_value_drift_fails_before_simulation(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "changed.spice"
            source = radio.sim.BASE.read_text()
            path.write_text(source.replace("XT2 tank_b", "XT2 tank_a"))
            with patch.object(radio.sim, "BASE", path), self.assertRaisesRegex(ValueError, "netlist"):
                radio.check_freeze()
        with patch.dict(radio.sim.TRIAL_FILTER, {"CGA": 1.3e-9}), \
                self.assertRaisesRegex(ValueError, "audio_changes"):
            radio.check_freeze()

    def test_short_commands_never_start_a_receiver(self):
        with patch.object(radio.sim, "run") as run, contextlib.redirect_stdout(io.StringIO()):
            radio.main([])
            with patch.object(radio.sim, "regenerate") as regenerate:
                radio.main(["--check-netlist"])
                self.assertEqual(regenerate.call_args.kwargs, {"check": True, "stage": "stage05e"})
            run.assert_not_called()

    def test_gui_cold_preset(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            root = Path(folder)
            library = root / "test.lib"  # Only the include path is needed for preparation.
            library.touch()
            with patch.object(radio.sim.bench, "GUI", root):
                radio.main(["--scene", "cold_strong", "--prepare-only", "--pdk-library", str(library)])
            params = (root / "stage05e_params.inc").read_text().splitlines()
            for line in (".param CFA=3e-09", ".param CGA=1.6e-09", ".param TEMP_C=-20",
                         ".param CCOUP=1.8e-12", ".param CTB1=1.728e-10"):
                self.assertIn(line, params)
            self.assertIn("A_WANTED=6e-06", (root / "stage05e_signals.inc").read_text())
            self.assertIn("0.0075", (root / "stage05e_control.inc").read_text())

    def test_replay_rejects_the_wrong_scene_or_board(self):
        with patch.object(radio.replay_stage05b, "replay") as launch:
            for folder, name in (("trial", "cold_strong"), ("measurements", "strong")):
                path = radio.previous.DOCS / folder / f"{name}.json"
                with self.assertRaises(ValueError):
                    radio.replay_pad("cold_strong", path, "ngspice")
            launch.assert_not_called()


class FrozenMeasurementsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.records, cls.rc = review.read()

    def test_final_metrics_and_known_limits(self):
        self.assertEqual(len(self.records), 16)
        misses = {k for k, r in self.records.items() if not radio.previous.approved(r)}
        self.assertEqual(misses, {"mid9", "hot9", "hot_minus9"})
        for name, r in self.records.items():
            with self.subTest(name=name):
                self.assertEqual(len(r["simulation"]["sha256"]), 64)
                self.assertNotEqual(r["simulation"]["sha256"], self.old[name]["simulation"].get("sha256"))
                a = r["audio"]
                bins = np.asarray(a["peaks_v_500hz_to_20khz"])
                self.assertEqual(bins.shape, (40,))
                score = review.metric(r, bins)
                if "strongest_other" in a:
                    self.assertAlmostEqual(score, a["strongest_other"]["below_selected_db"])
                else:
                    self.assertAlmostEqual(score, a["harmonic_ratio_percent"], places=5)
                if r["case"] == "adjacent":
                    target = 30 if name.endswith("9") else 35
                    self.assertEqual(r["target_db"], target)
                    self.assertEqual(r["meets_target"], r["pass"] and score >= target)

    def test_settling_and_rc_limits_are_explicit(self):
        for name in ("strong", "cold_strong"):
            r = self.records[name]
            self.assertEqual(r["window_start_ms"], 5.5)
            self.assertFalse(r["reference_window"]["pass"])
            self.assertTrue(r["pass"])
        self.assertFalse(self.old["cold_strong"]["pass"])
        self.assertAlmostEqual(self.records["cold_strong"]["audio"]["harmonic_ratio_percent"], 4.65, 2)
        self.assertEqual(self.rc, {"resistor": .001, "capacitor": .01})
        ranges = review.tolerance(self.records, self.rc)
        self.assertLess(ranges["cold_strong"][2], 5)
        for name in radio.previous.NEIGHBORS:
            self.assertGreater(ranges[name][1], self.records[name]["target_db"])

    def test_core_inventory_is_unchanged(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "devices.csv"
            old = review.inventory(self.old["nominal"], path)
            before = path.read_bytes()
            new = review.inventory(self.records["nominal"], path)
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(old, new)
            self.assertEqual(round(new["planning_area_um2"]), 71033)


if __name__ == "__main__":
    unittest.main()
