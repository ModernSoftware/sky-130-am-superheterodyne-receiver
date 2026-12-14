"""Regression checks for Stage 05C timing, tuning and selectivity metrics."""
import contextlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import check_stage05c as ac
import replay_stage05b as replay
import run_stage05c as sim

board = sim.board
DOCS = sim.ROOT/"docs/stage05c"


def adjacent(spacing, *extra):
    return sim.arguments(["--case", "adjacent", "--spacing-khz", str(spacing), *extra])


def waveform():
    t = np.arange(350001)*1e-8
    data = np.zeros((len(t), 18))
    data[:, 0], data[:, 1] = t, 1.8
    data[:, 2] = .9 + .35*np.sin(2*np.pi*1455000*t)
    data[:, 7] = 1.8*(data[:, 2] > .9)
    data[:, 8], data[:, 9] = 1.8-data[:, 7], data[:, 7]
    data[:, 15] = .71 + .004*np.cos(2*np.pi*1000*t) + .002*np.sin(2*np.pi*10000*t)
    # Early interference is intentionally large. Late margin is 32.04 dB.
    data[:, 16] = (.71 + .004*np.cos(2*np.pi*1000*t)
                   + np.where(t < .0015, .002, .0001)*np.sin(2*np.pi*5500*t))
    data[:, 17] = -.00055
    return data


class SelectivityTests(unittest.TestCase):
    def test_changes_confined_to_external_components(self):
        self.assertEqual(set(sim.overrides(True)), {*ac.CAPS, "RDL"})
        self.assertEqual(set(sim.overrides(False)), {*ac.CAPS, "RDL", *ac.audio.RC})
        self.assertEqual(board.CONFIG["RA1"], 32400)
        self.assertEqual(sim.overrides(False)["RA1"], 33200)
        self.assertEqual(sim.arguments([]).analysis, "ac")
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            sim.arguments(["--if-only"])

    def test_same_board_with_longer_gui_window(self):
        args = adjacent(-9, "--prepare-only")
        p, signals, _ = board.rf.settings(args)
        model = {"kind": "installed", "path": "pdk"}
        original = p | board.CONFIG
        old, _, _ = board.inputs(args, original, signals, model, True)
        new, stop, nodes = board.inputs(args, original | sim.overrides(False),
                                        signals, model, True, extra_ms=1)
        self.assertEqual(old["circuit.spice"], new["circuit.spice"])
        self.assertEqual(stop, .0035)
        self.assertEqual(nodes[-2:], ["audio", "filtered"])
        self.assertIn("v(filtered)[98304,229375]", new["stage05b_control.inc"])
        self.assertIn("v(filtered)[32768,163839]", old["stage05b_control.inc"])
        self.assertEqual(old["stage05b_signals.inc"], new["stage05b_signals.inc"])
        self.assertNotEqual(old["stage05b_params.inc"], new["stage05b_params.inc"])

    def test_measured_windows_and_signed_goals(self):
        data = waveform()
        for offset in (-10, 9):
            args = adjacent(offset, "--analysis", "receiver")
            p, signals, name = board.rf.settings(args)
            r = sim.analyze(data, args, p, signals, name, .0035)
            self.assertFalse(r["original_window"]["pass"])
            self.assertEqual(r["original_window"]["window_start_ms"], .5)
            self.assertTrue(r["pass"])
            self.assertFalse(r["raw_pass"])
            self.assertEqual(r["window_start_ms"], 1.5)
            self.assertEqual(r["meets_target"], abs(offset) == 9)
            self.assertAlmostEqual(r["audio"]["strongest_other"]["below_selected_db"],
                                   20*np.log10(40), places=3)
        self.assertEqual(data[0, 0], 0)
        with self.assertRaises(ValueError):
            sim.analyze(data[:-1000], args, p, signals, name, .0035)

    def test_known_sideband_phase_and_asymmetry(self):
        h = 1j*np.array([-.5j, 1, .5j])
        self.assertAlmostEqual(ac.am_response(h)[1], .5j)
        h[0] = h[2]
        self.assertAlmostEqual(ac.am_response(h)[1], 0)
        np.testing.assert_allclose(ac.sidebands(np.array([.1, 1, .5]), np.array([-10, 0, 10]), 10),
                                   [-20, 20*np.log10(.5)])

    def test_three_port_coupling_matches_direct_circuit(self):
        p = dict.fromkeys(ac.CAPS, 1e-12) | {"RDL": 100000, "F0": 455000}
        q = dict(p, CCOUP=1.8e-12, RDL=1e6)
        offsets = np.array([-5500, 0, 5500])
        z = np.array([[1e5, 2e3, 0], [0, 2e5, 0], [5e4, 1e4, 1e5]])
        v = np.array([1, 2, 3])
        response = np.broadcast_to(np.column_stack((v, z)), (3, 3, 4))
        got = ac.retune(response, p, q, offsets)
        for row, f in zip(got, offsets+p["F0"]):
            y = 2j*np.pi*f*.8e-12*np.array([[1,-1,0],[-1,1,0],[0,0,0]])
            y[2, 2] = -9e-6
            expected = np.linalg.solve(np.linalg.inv(z)+y, np.linalg.solve(z, v))
            np.testing.assert_allclose(row, expected)

    def test_fixture_keeps_cans_and_requires_expected_mixer(self):
        text = board.BASE.read_text()
        direct = ac.fixture(text, False)
        self.assertIn("RIF probe mix_out {RMIX}", direct)
        self.assertIn("XT3 tank_load", direct)
        self.assertNotIn("ITest", direct)
        with self.assertRaises(ValueError):
            ac.fixture(direct, True)

    def test_saved_sweep_uses_both_sidebands(self):
        r = json.loads((DOCS/"ac.json").read_text())
        self.assertEqual(r["board_changes"], sim.CONFIG)
        self.assertLess(r["max_complex_relative_error"], 1e-4)
        for key in ("5500", "6500"):
            old = np.array(r["05B"]["detector"]["sidebands_db"][key])
            new = np.array(r["05C"]["detector"]["sidebands_db"][key])
            self.assertTrue(np.all(old-new > 3.5))
        est = r["am_estimate_db_re_1k"]
        self.assertLess(est["IF only"]["4000"], -4)
        self.assertGreater(est["05C"]["4000"], -2)
        self.assertNotIn("pass", r)

    def test_tone_reconstruction_preserves_margin_and_reference_level(self):
        import review_stage05c as review
        r = json.loads(replay.SOURCE.read_text())["plus9"]
        wave = review.tone(r)
        self.assertEqual(len(wave), 2*review.RATE)
        samples = wave[review.RATE//2:3*review.RATE//2]/32767
        bins = abs(np.fft.rfft(samples))*2/len(samples)
        self.assertAlmostEqual(bins[1000], .1, delta=1e-5)
        self.assertAlmostEqual(20*np.log10(bins[1000]/bins[5500]),
                               r["audio"]["strongest_other"]["below_selected_db"], delta=.01)

    @unittest.skipUnless(shutil.which("ngspice"), "ngspice unavailable")
    def test_audio_transfer_with_revised_sections(self):
        args = sim.arguments([])
        p = board.rf.settings(args)[0] | board.CONFIG | sim.overrides(False)
        with tempfile.TemporaryDirectory() as tmp:
            hz, pad, out = ac.audio.sweep(Path(tmp), args, p, None)
        a, b = ac.audio.transfer(hz, p)
        np.testing.assert_allclose(pad, a, rtol=1e-5)
        np.testing.assert_allclose(out, b, rtol=1e-5)
        self.assertGreater(ac.db(out[399]), 2.5)
        self.assertLess(ac.db(out[549]), -15)

    def test_switched_results_match_their_configuration(self):
        saved = json.loads((DOCS/"receiver.json").read_text())
        reference = json.loads(replay.SOURCE.read_text())
        self.assertEqual(set(reference), set(saved))
        for name, r in saved.items():
            self.assertEqual(r["signals"], reference[name]["signals"])
            self.assertEqual(r["params"], reference[name]["params"] | sim.overrides(False))
            self.assertEqual(r["variant"], "combined")
            self.assertEqual(r["original_window"]["window_start_ms"], .5)
            self.assertEqual(r["window_start_ms"], 1.5)
            self.assertTrue(r["pass"], name)
            self.assertTrue(r["original_window"]["pass"], name)
            if r["case"] == "adjacent":
                margin = r["audio"]["strongest_other"]["below_selected_db"]
                threshold = 30 if name.endswith("9") else 35
                self.assertEqual(r["target_db"], threshold)
                self.assertGreaterEqual(margin, threshold)
                self.assertTrue(r["meets_target"])
        self.assertGreater(saved["three_low"]["audio"]["stations"]["LOW"]["audio_peak_v"],
                           .9 * reference["three_low"]["audio"]["stations"]["LOW"]["audio_peak_v"])
        controls = json.loads((DOCS/"if_only.json").read_text())
        self.assertEqual(set(controls), {"plus9", "plus10"})
        for name, r in controls.items():
            self.assertEqual(r["params"], reference[name]["params"] | sim.overrides(True))
            self.assertEqual(r["signals"], saved[name]["signals"])

    @unittest.skipUnless(shutil.which("ngspice"), "ngspice unavailable")
    def test_retuned_replay_uses_its_own_components(self):
        r = json.loads((DOCS/"receiver.json").read_text())["plus9"]
        self.assertIn(".param RA1=33200", replay.include(r))
        with tempfile.TemporaryDirectory() as tmp:
            out = replay.replay(r, Path(tmp), "ngspice")["output"]
        self.assertAlmostEqual(out["tone_v"], r["audio"]["stations"]["WANTED"]["audio_peak_v"],
                               delta=20e-6)
