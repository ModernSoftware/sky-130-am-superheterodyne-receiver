"""Guard Stage 05D wiring, measurement windows, and recovery criteria."""
import contextlib
import io
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import area_stage03
from antenna_stage05 import extract
import check_stage05d as fixture
from netlist_stage03 import logical_netlist
import run_stage05d as sim
from test_stage05c import waveform


class GainControlTests(unittest.TestCase):
    def test_default_and_invalid_combinations(self):
        self.assertEqual(sim.arguments([]).analysis, "am")
        self.assertEqual(sim.arguments(["--prepare-only"]).analysis, "receiver")
        for opts in (["--case", "adjacent"], ["--if-mv", "nan"], ["--if-mv", "0"],
                     ["--analysis", "step", "--if-mv", "3"], ["--emf-uv", "2"],
                     ["--analysis", "receiver", "--fixed-gain"],
                     ["--prepare-only", "--analysis", "am", "--floor-gate", "bias"],
                     ["--fixed-gain", "--floor-gate", "bias"],
                     ["--analysis", "receiver", "--floor-gate", "replica"],
                     ["--analysis", "am", "--fixed-gain", "--prepare-only"]):
            with self.subTest(opts=opts), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    sim.arguments(opts)

    def test_hierarchy_and_fixture_match(self):
        full = logical_netlist(sim.BASE.read_text())
        short = logical_netlist(fixture.BASE.read_text())
        for name in ("if_bias_s3d", "if_boost_s3d", "if_isolate_s3d", "agc_s5d"):
            self.assertEqual(extract(full, name), extract(short, name))
        cell = extract(full, "agc_s5d")
        self.assertEqual(cell.count("sky130_fd_pr__"), 8)
        self.assertNotRegex(cell, r"(?m)^[BVEGI]")
        self.assertIn("XFB OP ctrl IP VGND", cell)
        self.assertIn("XH ctrl VGND stage03_cap CVAL=12e-12", cell)
        self.assertEqual(full.count(" VGND tt_analog_path"), 6)
        # The fixture only omits the front end, IF output driver and demodulator.
        chain = extract(full, "receiver_if_s5d")
        cards = chain[chain.index("XCIF "):chain.index("XLIMIT ")]
        cards += chain[chain.index("XBIAS "):chain.index(".ends")]
        cards = re.sub(r"\bnet(\d+)\b", lambda m: f"net{int(m[1])-1}", cards)
        cards = cards.replace("VGND", "0").replace("IF_OUT", "if_out")
        self.assertEqual(cards, short[short.index("XCIF "):short.index("**** begin")])

    def test_area_inventory_includes_on_chip_agc_only(self):
        p = sim.rf.settings(sim.arguments([]))[0]
        rows = area_stage03.inventory(sim.BASE.read_text(), p, "receiver_stage05d_core")
        added = [x for x in rows if "/XAGC/" in x["instance"]]
        self.assertEqual(len(added), 11)
        self.assertAlmostEqual(area_stage03.report(added)["capacitance_pf"], 13)
        self.assertLess(area_stage03.report(rows)["planning_area_um2"], 75150)

    @patch.object(sim.bench, "resolve_models", return_value={"kind": "installed", "path": "pdk"})
    def test_separate_gui_files_and_probes(self, _):
        args = sim.arguments(["--prepare-only", "--case", "adjacent", "--spacing-khz", "9"])
        p, _, _, _, files, stop, nodes = sim.setup(args, True)
        self.assertEqual(stop, .0035)
        for k, v in sim.selectivity.overrides(False).items():
            self.assertEqual(p[k], v)
        self.assertEqual(nodes[-4:], ["audio", "filtered", sim.CTRL, sim.SENSE])
        ctrl = files["stage05d_control.inc"]
        self.assertIn("wrdata receiver_stage05d_time.dat", ctrl)
        self.assertIn("v(filtered)[98304,229375]", ctrl)
        self.assertIn(f"plot v({sim.CTRL})", ctrl)
        args = sim.arguments(["--prepare-only", "--analysis", "step"])
        _, inputs, stop, nodes = fixture.fixture(args, True)
        self.assertEqual(stop, .032)
        self.assertEqual(nodes[-1], "xagc.ctrl")
        self.assertIn("wrdata receiver_stage05d_step_time.dat", inputs["stage05d_step_control.inc"])
        self.assertEqual(set(inputs) & set(files), {".spiceinit", "circuit.spice"})

    @patch.object(sim.bench, "resolve_models", return_value={"kind": "installed", "path": "pdk"})
    def test_fixed_gain_removes_only_agc_instance(self, _):
        args = sim.arguments(["--fixed-gain"])
        _, files, _, nodes = fixture.fixture(args)
        self.assertNotIn("xagc.ctrl", nodes)
        self.assertEqual(files["circuit.spice"].replace("* XAGC ", "XAGC "), fixture.BASE.read_text())
        self.assertNotIn("\nXAGC ", files["circuit.spice"])

    def test_receiver_late_window_with_control_ramp(self):
        base = waveform()
        t = base[:, 0]
        data = np.column_stack((base[:, :17], 1.2+10*t, .64+.1*np.cos(2*np.pi*455000*t),
                                base[:, -1]))
        args = sim.arguments(["--analysis", "receiver", "--case", "adjacent", "--spacing-khz", "9"])
        r = sim.analyze(data, args, *sim.rf.settings(args), .0035)
        self.assertTrue(r["meets_target"])
        self.assertFalse(r["original_window"]["pass"])
        self.assertAlmostEqual(r["agc"]["control_change_mv_per_ms"], 10)
        self.assertAlmostEqual(r["agc"]["mean_supply_ma"], .55)
        self.assertAlmostEqual(r["agc"]["isolated_pp_mv"], 200, places=2)
        self.assertEqual(t[0], 0)
        with self.assertRaises(ValueError):
            sim.analyze(base, args, *sim.rf.settings(args), .0035)

    @patch.object(sim.bench, "resolve_models", return_value={"kind": "installed", "path": "pdk"})
    def test_bias_experiment_only_changes_floor_gate(self, _):
        for option, node in (("bias", "BP"), ("replica", "pb")):
            _, files, _, _ = fixture.fixture(sim.arguments(["--floor-gate", option]))
            expected = fixture.BASE.read_text().replace("XFLOOR VDD VDD", "XFLOOR VDD "+node)
            self.assertEqual(files["circuit.spice"], expected)
            self.assertNotEqual(files["circuit.spice"], fixture.BASE.read_text())

    def test_envelope_rejects_bias_and_detects_distortion(self):
        t = np.arange(300001)*2e-8
        carrier = np.sin(2*np.pi*455000*t+.87)
        am = 1 + .5*np.cos(2*np.pi*1000*t)
        for h2 in (0., .04):
            y = .7 + .05*carrier*(am+h2*np.sin(2*np.pi*2000*t))
            data = np.column_stack((t, t*0+.0054, .65+.0054*carrier*am, y, t*0+1.4, t*0))
            r, _ = fixture.analyze(data, sim.arguments([]))
            self.assertAlmostEqual(r["depth_percent"], 50, places=3)
            self.assertAlmostEqual(r["envelope_h2_h5_percent"], 200*h2, places=3)
            self.assertEqual(r["envelope_screen"], h2 == 0)
            with self.assertRaises(ValueError):
                fixture.analyze(data[:-1000], sim.arguments([]))

    def test_recovery_must_return_to_original_gain(self):
        blocks = np.tile([0., .54, 40., 1.2], (160, 1))
        blocks[10:50, 1:] = [5.4, 60, 1.4]
        blocks[10:15, 2] = 120
        blocks[50:65, 2] = 20
        r = fixture.step(blocks)
        self.assertTrue(r["step_screen"])
        self.assertEqual(r["attack_ms"], 1)
        self.assertEqual(r["recovery_ms"], 3)
        blocks[-2, 2] = 15
        self.assertIsNone(fixture.step(blocks)["recovery_ms"])
        blocks[50:, 2] = 10
        self.assertFalse(fixture.step(blocks)["step_screen"])
        blocks[10:50, 1] = .54
        with self.assertRaises(ValueError):
            fixture.step(blocks)

    def test_longer_observation_is_explicit(self):
        args = sim.arguments(["--analysis", "receiver", "--delay-ms", "4"])
        with patch.object(sim.bench, "resolve_models", return_value={"kind": "installed", "path": "pdk"}):
            p, signals, station, _, files, stop, _ = sim.setup(args)
        self.assertAlmostEqual(stop, .0075)
        self.assertIn("tran 10n 0.0075 0.00399", files["stage05d_control.inc"])
        data = waveform()
        data[:, 0] += .004
        data = np.column_stack((data[:, :-1], data[:, 1], data[:, 2], data[:, -1]))
        result = sim.analyze(data, args, p, signals, station, stop)
        self.assertEqual(result["window_start_ms"], 5.5)
        self.assertAlmostEqual(data[0, 0], .004)
        for mode in (["--analysis", "step"], ["--read-gui"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                sim.arguments([*mode, "--delay-ms", "2"])

    def test_reference_measurements(self):
        import json
        docs = sim.bench.ROOT / "docs/stage05d"
        saved = json.loads((docs / "fixture.json").read_text())
        trace = np.loadtxt(docs / "step.csv", delimiter=",", skiprows=1)
        measured = fixture.step(trace)
        for key in ("attack_ms", "recovery_ms", "gain_reduction_db"):
            self.assertAlmostEqual(measured[key], saved["step"][key], places=6)
        for corner in ("step", "ffstep", "ssstep"):
            self.assertTrue(saved[corner]["step_screen"])
        self.assertFalse(saved["5.4fixed"]["envelope_screen"])
        self.assertTrue(saved["5.4"]["envelope_screen"])
        self.assertLess(abs(saved["0.54"]["gain_db"]-saved["0.54fixed"]["gain_db"]), .1)
        self.assertLess(saved["5.4"]["gain_db"], saved["0.54"]["gain_db"]-15)
        self.assertLess(abs(saved["5.4"]["depth_percent"]-saved["fine"]["depth_percent"]), .1)
        for key in ("cold", "cold_late", "cold_fine"):
            self.assertFalse(saved[key]["envelope_screen"])

    def test_full_radio_control_and_stress_cases(self):
        import json
        radio = json.loads((sim.bench.ROOT/"docs/stage05d/receiver.json").read_text())
        fixed, agc = radio["strong_05c"], radio["strong"]
        self.assertEqual(fixed["signals"], agc["signals"])
        self.assertEqual(fixed["params"], agc["params"])
        self.assertEqual(fixed["window_start_ms"], agc["window_start_ms"])
        self.assertGreater(agc["agc"]["mean_control_v"], radio["nominal"]["agc"]["mean_control_v"]+.1)
        self.assertLess(agc["audio"]["harmonic_ratio_percent"],
                        fixed["audio"]["harmonic_ratio_percent"]/2)
        self.assertTrue(radio["nominal"]["pass"])
        for name in ("plus9", "plus10"):
            self.assertTrue(radio[name]["meets_target"])
        self.assertTrue(radio["blocker"]["pass"])
        self.assertFalse(radio["hot9"]["pass"])
        self.assertLess(radio["hot9"]["audio"]["strongest_other"]["below_selected_db"], 0)
