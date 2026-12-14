"""Guard the AGC experiment, archived window measurements and GUI diagnosis."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from antenna_stage05 import extract
from netlist_stage03 import check_agreement, logical_netlist
import review_stage05e as review
import run_stage05e as sim


class MarginTests(unittest.TestCase):
    def test_child_sheet_and_real_wiring_error_are_distinct(self):
        with tempfile.TemporaryDirectory() as folder:
            gui = Path(folder) / "gui.spice"
            gui.write_text("** sch_path: agc_s5d.sch\n**.subckt agc_s5d SENSE IP OP BP VDD VGND\n")
            with self.assertRaisesRegex(AssertionError, r"agc_s5d.sch.*receiver_stage05d_tb.sch"):
                check_agreement(sim.radio.BASE, gui)
            gui.write_text(sim.BASE.read_text().replace("XAGC isolated", "XAGC wrong"))
            with self.assertRaisesRegex(AssertionError, r"Schematic/SPICE drift"):
                check_agreement(sim.BASE, gui)

    def test_matched_bench_and_divider_pins(self):
        old = logical_netlist(sim.short.BASE.read_text())
        new = logical_netlist(sim.BASE.read_text())
        for name in ("if_boost_s3d", "if_isolate_s3d", "if_bias_s3d"):
            self.assertEqual(extract(old, name), extract(new, name))
        self.assertEqual(old.split("**** begin")[0].replace("05d", "05e").replace("s5d", "s5e"),
                         new.split("**** begin")[0])
        self.assertIn("XFLOOR VDD VDD ctrl VGND", old)
        self.assertIn("XFLOOR VDD floor_bias ctrl VGND", new)
        self.assertIn("XTOP floor_bias VGND VDD VDD", new)
        self.assertIn("XBOT VGND VGND floor_bias VDD", new)
        self.assertIn("XFB OP ctrl IP VGND sky130_fd_pr__nfet_01v8 w=0.5 l=3 ", new)
        self.assertIn("XFEED nb BP VDD VDD sky130_fd_pr__pfet_01v8 w=0.7 l=18 ", new)
        self.assertAlmostEqual(review.area_delta(), 39.525)

    def test_batch_interventions_are_explicit(self):
        deck = sim.BASE.read_text()
        self.assertNotIn("ITEST", deck)
        for case, pa in sim.LEAK_PA.items():
            self.assertEqual(sim.arguments(["--case", case]).analysis, "step")
            changed = sim.add_leak(deck, pa)
            self.assertEqual(changed.replace(f"ITEST ctrl VGND DC {pa}p\n", ""), deck)
        with self.assertRaises(ValueError):
            sim.add_leak(deck + deck, 100)
        for opts in (["--case", "step_sink", "--prepare-only"],
                     ["--case", "step_source", "--variant", "fixed"],
                     ["--case", "cold", "--variant", "05d", "--read-gui"],
                     ["--read-gui"], ["--reuse"]):
            with self.subTest(opts=opts), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    sim.arguments(opts)

    def test_am_recipes(self):
        for case in sim.CASES:
            for variant in ("05d", "05e"):
                args = sim.arguments(["--case", case, "--variant", variant])
                self.assertEqual(args.measurement, case)
                self.assertEqual(args.variant, variant)
        self.assertEqual(sim.arguments(["--case", "cold_fine"]).profile, "fine")
        self.assertEqual(sim.arguments(["--case", "cold_late"]).delay_ms, 6)
        self.assertEqual(sim.arguments(["--case", "cold"]).temp, -20)
        self.assertEqual(sim.arguments(["--case", "fast_high"]).vdd, 1.95)

    def test_noise_power_integral_and_referral(self):
        f = np.linspace(450e3, 460e3, 201)
        gain = np.column_stack((f, np.full_like(f, -3), np.full_like(f, 4)))
        density = 1e-9 * np.sqrt(np.linspace(1., 3., len(f)))
        spec = np.column_stack((f, 5*density, density))
        r = sim.measure_noise(gain, spec)
        self.assertAlmostEqual(r["input_uv_rms"], np.sqrt(2)*.1)
        self.assertAlmostEqual(r["output_uv_rms"], np.sqrt(2)*.5)
        for bad in (spec[:-1], spec[::-1], spec * [1, 2, 1],
                    spec * [1, -1, 1], spec * [1, np.nan, 1]):
            with self.assertRaises(ValueError):
                sim.measure_noise(gain, bad)

    def test_saved_audio_bins(self):
        early = json.loads((review.DOCS.parent / "stage05d/receiver.json").read_text())["strong"]
        late = json.loads((review.DOCS / "strong_settled.json").read_text())
        rows = review.windows(early, late)
        np.testing.assert_allclose(rows, [[1.5, 6.8611, 6.5592], [4.5, 6.4251, 3.9275],
                                          [5.5, 6.3974, 3.8200]], atol=.0001)
        self.assertTrue(late["raw_pass"] and late["pass"])
        late["audio"]["peaks_v_500hz_to_20khz"][3] = 0.
        with self.assertRaises(ValueError):
            review.windows(early, late)

    def test_saved_results_cover_both_variants(self):
        data = json.loads((review.DOCS / "fixture.json").read_text())
        for v in review.STAGES:
            self.assertEqual(set(data[v]), set(sim.CASES))
            for case, row in data[v].items():
                self.assertEqual((v, case), (row["variant"], row["measurement"]))
                self.assertEqual(len(row["simulation"]["sha256"]), 64)
                if row["analysis"] == "am":
                    self.assertEqual(row["envelope_screen"], 45 <= row["depth_percent"] <= 55
                                     and row["envelope_h2_h5_percent"] < 5)
        self.assertFalse(data["05d"]["cold"]["envelope_screen"])
        self.assertFalse(data["05d"]["step_source"]["step_screen"])
        for case in ("step", *sim.LEAK_PA):
            step = data["05e"][case]
            self.assertTrue(step["step_screen"])
            self.assertLessEqual(step["recovery_ms"], 20)
            self.assertEqual(step.get("test_sink_pa", 0), sim.LEAK_PA.get(case, 0))
        self.assertTrue(all(r["envelope_screen"] for r in data["05e"].values()
                            if r["analysis"] == "am"))
        self.assertGreater(data["05e"]["fast_high"]["output_peak_mv"],
                           .85*data["fixed"]["fast_high"]["output_peak_mv"])


if __name__ == "__main__":
    unittest.main()
