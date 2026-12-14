"""Guard the receiver integration, stored traces and independent 05D reference."""
import contextlib
import io
import shutil
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from antenna_stage05 import extract
import area_stage03
from netlist_stage03 import logical_netlist
import replay_stage05b as replay
import run_stage05e as fixture
import run_stage05e_receiver as sim
import review_stage05e_receiver as review
from test_stage05c import waveform


class IntegratedReceiverTests(unittest.TestCase):
    def test_only_the_agc_cell_changes(self):
        old = logical_netlist(sim.radio.BASE.read_text())
        new = logical_netlist(sim.BASE.read_text())
        short = logical_netlist(fixture.BASE.read_text())
        cell = extract(short, "agc_s5e")
        self.assertEqual(extract(new, "agc_s5e"), cell)
        expected = old.replace(extract(old, "agc_s5d"), cell)
        self.assertEqual(new, expected.replace("05d", "05e").replace("s5d", "s5e"))
        self.assertIn("XAGC isolated net2 boost1 bp VDD VGND agc_s5e", new)
        self.assertNotIn("ITEST", new)
        self.assertNotIn("VAMP ", new)

    def test_inventory_and_six_analog_paths(self):
        circuit = sim.BASE.read_text()
        p = sim.radio.rf.settings(sim.arguments([]))[0]
        rows = area_stage03.inventory(circuit, p, "receiver_stage05e_core")
        self.assertEqual(extract(circuit, "receiver_stage05e_chip").count("tt_analog_path"), 6)
        self.assertEqual(sum("/XAGC/" in row["instance"] for row in rows), 13)
        report = area_stage03.report(rows)
        self.assertAlmostEqual(report["capacitance_pf"], 70.5)
        self.assertAlmostEqual(report["planning_area_um2"], 71033.23, places=2)

    def test_no_fixture_only_flags(self):
        self.assertEqual(sim.arguments([]).analysis, "receiver")
        for extra in (["--fixed-gain"], ["--if-mv", "5.4"], ["--analysis", "step"],
                      ["--floor-gate", "supply"], ["--delay-ms", "-1"],
                      ["--read-gui", "--prepare-only"]):
            with self.subTest(extra=extra), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    sim.arguments(extra)

    @patch.object(sim.bench, "resolve_models", return_value={"kind": "installed", "path": "pdk"})
    def test_delayed_gui_keeps_startup_and_moves_fft(self, _):
        options = ["--delay-ms", "4", "--emf-uv", "6"]
        args = sim.arguments([*options, "--prepare-only"])
        _, signals, _, _, files, stop, nodes = sim.setup(args, True)
        self.assertAlmostEqual(stop, .0075)
        self.assertEqual(args.delay_ms, 4)
        self.assertEqual(signals["A_WANTED"], 6e-6)
        self.assertEqual(nodes[-4:], ["audio", "filtered", sim.radio.CTRL, sim.radio.SENSE])
        ctrl = files["stage05e_control.inc"]
        self.assertIn("tran 15.2587890625n 0.0075 0 ", ctrl)
        self.assertIn("wrdata receiver_stage05e_time.dat", ctrl)
        self.assertIn("v(filtered)[360448,491519]", ctrl)
        self.assertNotIn("stage05d", ctrl)
        self.assertEqual(files["circuit.spice"], sim.BASE.read_text())
        batch = sim.setup(sim.arguments(options))[4]
        self.assertIn("tran 10n 0.0075 0 ", batch["stage05e_control.inc"])
        self.assertEqual(batch["stage05e_params.inc"], files["stage05e_params.inc"])

    def test_matching_05d_inputs(self):
        args = sim.arguments(["--case", "adjacent", "--spacing-khz", "-9"])
        with patch.object(sim.bench, "resolve_models", return_value={"kind": "installed", "path": "pdk"}):
            old = sim.radio.setup(args)
            new = sim.setup(args)
        self.assertEqual(old[:4], new[:4])
        self.assertEqual(old[5:], new[5:])
        for name, text in old[4].items():
            if name != "circuit.spice":
                self.assertEqual(text, new[4][name.replace("05d", "05e")])

    @patch.object(sim.bench, "resolve_models", return_value={"kind": "installed", "path": "pdk"})
    def test_trial_changes_only_the_two_board_capacitors(self, _):
        standard = sim.setup(sim.arguments([]))
        trial = sim.setup(sim.arguments(["--trial-filter"]))
        self.assertEqual(trial[0], standard[0] | sim.TRIAL_FILTER)
        self.assertEqual(standard[0]["CFA"], 3.6e-9)
        self.assertEqual(standard[0]["CGA"], 1.3e-9)
        for name, text in standard[4].items():
            if name != "stage05e_params.inc":
                self.assertEqual(text, trial[4][name])
        self.assertEqual(standard[4]["stage05e_params.inc"], sim.setup(sim.arguments([]))[4]["stage05e_params.inc"])

    def test_if_diagnostics_follow_the_actual_lo(self):
        t = np.arange(sim.bench.COUNT) * (.002 / sim.bench.COUNT)
        angle = 2 * np.pi * 1000 * t
        envelope = .060 * (1 + .50*np.cos(angle) + .015*np.cos(2*angle))
        for frequency in (455000., 455017., 454748.):
            carrier = np.exp(2j * np.pi * frequency * t)
            sense = .65 + envelope * carrier.real
            result = sim.if_envelope(sense, carrier.conjugate())
            self.assertAlmostEqual(result["carrier_peak_mv"], 60., delta=.01)
            self.assertAlmostEqual(result["depth_percent"], 50., delta=.03)
            self.assertAlmostEqual(result["h2_h5_percent"], 3., delta=.05)

    def test_early_and_late_screens_use_the_same_record(self):
        args = sim.arguments(["--delay-ms", "4"])
        t = np.linspace(0, .0075, 375001)
        y = np.zeros((len(t), 20))
        y[:, 0], y[:, 1] = t, 1.8
        y[:, 2] = .9 + .35*np.sin(2*np.pi*1455000*t)
        y[:, 7] = 1.8*(y[:, 2] > .9)
        y[:, 8], y[:, 9] = 1.8-y[:, 7], y[:, 7]
        y[:, 15] = .71 + .004*np.cos(2*np.pi*1000*t)
        y[:, 16] = y[:, 15] + np.where(t < .004, .00032, .00008)*np.cos(2*np.pi*2000*t)
        y[:, 17] = 1.2 + 12*t
        y[:, 18] = .64 + .1*np.sin(2*np.pi*455000*t)
        y[:, 19] = -.00056
        params = sim.radio.rf.settings(args)
        result = sim.analyze(y, args, *params, .0075)
        first = result["reference_window"]
        self.assertEqual(first["window_start_ms"], 1.5)
        self.assertEqual(result["original_window"]["window_start_ms"], 4.5)
        self.assertEqual(result["window_start_ms"], 5.5)
        self.assertFalse(first["pass"])
        self.assertTrue(result["pass"])
        self.assertAlmostEqual(first["audio"]["harmonic_ratio_percent"], 8., places=4)
        self.assertAlmostEqual(result["audio"]["harmonic_ratio_percent"], 2., places=4)
        self.assertAlmostEqual(result["agc"]["mean_control_v"] - first["agc"]["mean_control_v"], .048)
        self.assertEqual(y[0, 0], 0)
        trace = sim.trajectory(y, result)
        self.assertEqual(trace.shape, (750, 5))
        np.testing.assert_allclose(trace[:, 2], 200., atol=.1)
        for bad in (y[50000:], y[:-100], y[:, :-1]):
            with self.assertRaises(ValueError):
                sim.analyze(bad, args, *params, .0075)

    def test_adjacent_target_is_stricter_than_receiver_screen(self):
        args = sim.arguments(["--case", "adjacent", "--spacing-khz", "10"])
        base = waveform()
        data = np.column_stack((base[:, :17], np.ones((len(base), 2)), base[:, -1]))
        result = sim.analyze(data, args, *sim.radio.rf.settings(args), .0035)
        self.assertTrue(result["pass"])
        self.assertFalse(result["meets_target"])
        self.assertNotIn("isolated", result["agc"])
        self.assertNotIn("reference_window", result)

    def test_first_gui_read_creates_its_output_directory(self):
        args = sim.arguments(["--read-gui", "--case", "adjacent", "--spacing-khz", "-9"])
        base = waveform()
        data = np.column_stack((base[:, :17], np.ones((len(base), 2)), base[:, -1]))
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            work = Path(folder) / "gui" / "adjacent"
            with patch.object(sim.np, "loadtxt", return_value=data), \
                    patch.object(sim, "comparison"), patch.object(sim, "plot_trajectory"):
                sim.measure(work, None, {"source": "Xschem"}, .0035, sim.radio.rf.settings(args), args)
            self.assertTrue((work / "result.json").is_file())
            self.assertTrue((work / "trajectory.csv").is_file())


class PublishedRadioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = review.DOCS / "measurements"
        cls.records = review.read(cls.folder)
        cls.trial = review.read(review.DOCS / "trial", trial=True)

    def test_metrics_match_the_published_spectral_lines(self):
        for name, result in [*self.records.items(), *self.trial.items()]:
            for win in (result, result["original_window"], result.get("reference_window")):
                if win is None:
                    continue
                for key in ("raw_audio", "audio"):
                    with self.subTest(name=name, start=win["window_start_ms"], node=key):
                        a = win[key]
                        line = a["stations"][result["selected"]]
                        tone = line["tone_hz"]//500
                        bins = np.r_[0., a["peaks_v_500hz_to_20khz"]]
                        self.assertEqual(len(bins), 41)
                        np.testing.assert_allclose(line["audio_peak_v"], bins[tone], rtol=1e-7)
                        if "strongest_other" in a:
                            other = np.argmax(np.where(np.arange(len(bins)) == tone, 0, bins))
                            margin = 20*np.log10(bins[tone]/bins[other])
                            self.assertEqual(a["strongest_other"]["hz"], other*500)
                            self.assertAlmostEqual(a["strongest_other"]["below_selected_db"], margin)
                        else:
                            ratio = 100*np.linalg.norm(bins[tone*np.arange(2, 6)])/bins[tone]
                            self.assertAlmostEqual(a["harmonic_ratio_percent"], ratio, places=5)

    def test_loaded_comparisons_hold_the_chip_and_stimulus_fixed(self):
        for name, test in self.trial.items():
            base = self.records[name]
            self.assertEqual(test["params"], base["params"] | sim.TRIAL_FILTER)
            self.assertEqual(test["signals"], base["signals"])
            self.assertEqual(test["simulation"]["models"], base["simulation"]["models"])
            self.assertNotEqual(test["simulation"]["sha256"], base["simulation"]["sha256"])
            self.assertEqual(test["window_start_ms"], base["window_start_ms"])
        self.assertFalse(review.approved(self.trial["mid9"]))
        self.assertTrue(review.approved(self.trial["plus9"]))

    def test_endpoint_projections_are_separate_from_receiver_screens(self):
        from copy import deepcopy
        original = deepcopy(self.trial)
        lo, hi = review.endpoints(self.trial, .001, .01)
        self.assertTrue(np.all(lo < hi))
        self.assertLess(hi[0], 5)
        self.assertGreater(lo[1], 30)
        self.assertEqual(self.trial, original)

    def test_full_duration_and_listening_review(self):
        for name in ("strong", "cold_strong"):
            r = self.records[name]
            self.assertEqual(r["reference_window"]["window_start_ms"], 1.5)
            self.assertEqual(r["window_start_ms"], 5.5)
            trace = np.loadtxt(self.folder / f"{name}.csv", delimiter=",", skiprows=1)
            self.assertEqual(trace.shape, (750, 5))
            np.testing.assert_allclose(trace[:, 0], .005 + .01*np.arange(750))
            self.assertTrue(np.isfinite(trace).all())
            self.assertGreater(r["agc"]["isolated"]["carrier_peak_mv"], 0)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.wav"
            review.listen(self.records, path)
            with wave.open(str(path)) as stream:
                self.assertEqual(stream.getframerate(), 48000)
                self.assertEqual(stream.getnframes(), 307200)
                audio = np.frombuffer(stream.readframes(stream.getnframes()), dtype="<i2")
                self.assertGreater(abs(audio).max(), 4000)
                self.assertLess(abs(audio).max(), 5000)
                for start, name in zip((0, 105600, 211200), ("nominal", "plus9", "hot9")):
                    expected = self.records[name]["audio"]["peaks_v_500hz_to_20khz"]
                    clip = audio[start+4800:start+4800+96]
                    self.assertEqual(np.argmax(abs(np.fft.rfft(clip))), np.argmax(expected)+1)

    @unittest.skipUnless(shutil.which("ngspice"), "ngspice required for board replay")
    def test_cold_replay_uses_the_measured_pad_for_both_filters(self):
        r = self.records["cold_strong"]
        trial = {**r, "params": r["params"] | sim.TRIAL_FILTER}
        with tempfile.TemporaryDirectory() as folder:
            ref = replay.replay(r, Path(folder) / "ref", "ngspice")
            alt = replay.replay(trial, Path(folder) / "trial", "ngspice")
        self.assertAlmostEqual(ref["pad"]["tone_v"], alt["pad"]["tone_v"], delta=1e-7)
        self.assertAlmostEqual(ref["output"]["harmonic_ratio_percent"],
                               r["audio"]["harmonic_ratio_percent"], delta=.05)
        self.assertLess(alt["output"]["harmonic_ratio_percent"], 5)
        self.assertFalse(r["pass"])


if __name__ == "__main__":
    unittest.main()
