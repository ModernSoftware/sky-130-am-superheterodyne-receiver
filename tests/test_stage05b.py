"""Check the filter, the reusable audio experiment and the switched receiver."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import run_stage05b as sim
import check_stage05b as ac
import replay_stage05b as replay
from netlist_stage03 import logical_netlist
from test_stage02 import blocks

SPICE = shutil.which(os.environ.get("NGSPICE", "ngspice"))


def args(*opts):
    return sim.rf.arguments(list(opts), board_filter=True)


def circuit():
    p, _, _ = sim.rf.settings(args())
    p.update(sim.CONFIG)
    return p


class FilterTests(unittest.TestCase):
    def test_existing_six_pin_hierarchy_unchanged(self):
        full = logical_netlist(sim.BASE.read_text())
        prev = blocks(logical_netlist(sim.rf.BASE.read_text()))
        new = blocks(full)
        extra = blocks(logical_netlist(replay.BASE.read_text()))
        self.assertEqual(set(extra), {"audio_lpf_s5b", "follower_s5b"})
        self.assertEqual(new, {**prev, **extra})
        self.assertEqual(new["receiver_stage04_chip"].count("tt_analog_path"), 6)
        self.assertIn("RTERM audio 0 {RTERM}", full)
        for line in ("XLP audio filtered 0 audio_lpf_s5b",
                     "RLOAD filtered 0 {AUDIOLOAD}", "CLINE filtered 0 {CLINE}"):
            self.assertIn(line, full)
            self.assertIn(line, replay.BASE.read_text())
        self.assertEqual(sim.CONFIG["RTERM"], circuit()["AUDIOLOAD"])

    def test_default_is_fast_and_modes_are_separate(self):
        self.assertEqual(args().analysis, "ac")
        self.assertEqual(args("--prepare-only").analysis, "receiver")
        self.assertEqual(args("--read-gui").analysis, "receiver")
        with contextlib.redirect_stderr(io.StringIO()):
            for opts in ("--case three_low", "--analysis mixer", "--reuse",
                         "--input old.json --prepare-only", "--corner ss"):
                with self.subTest(opts=opts), self.assertRaises(SystemExit):
                    args(*opts.split())

    def test_response_and_adjacent_projection(self):
        _, h = ac.transfer(ac.BINS, circuit())
        self.assertGreater(ac.db(h[7]), -1)
        self.assertLess(ac.db(h[19]), -24)
        adjacent = json.loads(ac.REFERENCE.read_text())["adjacent"]
        r = ac.projection(adjacent, h)
        self.assertNotIn("pass", r)
        self.assertEqual(r["before"]["hz"], 10000)
        self.assertEqual(r["estimated"]["hz"], 6500)
        self.assertAlmostEqual(r["estimated"]["below_selected_db"], 24.73, delta=.02)
        endpoints = ac.corners(circuit(), adjacent)
        low, high = endpoints["estimated_adjacent_margin_db"]
        self.assertTrue(20 < low < 24 < high)
        adjacent["audio"]["peaks_v_500hz_to_20khz"].pop()
        with self.assertRaises(ValueError):
            ac.projection(adjacent, h)

    def test_switched_screen_uses_measured_output_and_saves_phase(self):
        opt = args("--analysis", "receiver", "--case", "adjacent")
        p, signals, station = sim.rf.settings(opt)
        t = np.linspace(0, .0025, 250001)
        d = np.zeros((len(t), 18))
        d[:, 0], d[:, 1] = t, 1.8
        d[:, 2] = .9 + .35*np.sin(2*np.pi*p["FTARGET"]*t)
        d[:, 7] = 1.8*(d[:, 2] > .9)
        d[:, 8], d[:, 9] = 1.8-d[:, 7], d[:, 7]
        d[:, 15] = .709 + .003*np.cos(2*np.pi*1000*(t-.0005) + .74) + .001*np.sin(2*np.pi*10000*t)
        d[:, 16] = .708 + .0029*np.cos(2*np.pi*1000*t) + .0002*np.sin(2*np.pi*6500*t)
        d[:, 17] = -.00055
        r = sim.analyze(d, opt, p, signals, station, .0025)
        self.assertFalse(r["raw_pass"])
        self.assertTrue(r["pass"])
        self.assertEqual(r["audio"]["strongest_other"]["hz"], 6500)
        self.assertNotIn("what_if_4pole_4800hz", r["audio"])
        self.assertAlmostEqual(r["raw_audio"]["phase_rad_500hz_to_20khz"][1], .74, places=6)
        self.assertAlmostEqual(r["lo"]["supply_ua"], 550)
        d[:, 16] += .0005*np.sin(2*np.pi*5500*t)
        self.assertFalse(sim.analyze(d, opt, p, signals, station, .0025)["pass"])
        with self.assertRaises(ValueError):
            sim.analyze(d[:, :-1], opt, p, signals, station, .0025)

    def test_separate_gui_includes_and_trace(self):
        opt = args("--prepare-only", "--case", "three_low")
        p, signals, _ = sim.rf.settings(opt)
        files, stop, nodes = sim.inputs(opt, {**p, **sim.CONFIG}, signals,
                                        {"kind": "installed", "path": "pdk"}, True)
        self.assertEqual(stop, .0025)
        self.assertEqual(nodes[-2:], ["audio", "filtered"])
        ctl = files["stage05b_control.inc"]
        self.assertIn("wrdata receiver_stage05b_time.dat", ctl)
        self.assertIn("v(audio)[32768,163839]", ctl)
        self.assertIn("v(filtered)[32768,163839]", ctl)
        self.assertIn("let after = after - mean(after)", ctl)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/"receiver_stage05_gui.spice").write_text(sim.BASE.read_text())
            (folder/"receiver_stage05_time.dat").write_text("old")
            with self.assertRaises(FileNotFoundError):
                sim.rf.read_gui(folder, {}, nodes, sim.BASE, stage="stage05b")

    @unittest.skipUnless(SPICE, "ngspice unavailable")
    def test_gui_fft_removes_bias_and_startup(self):
        # Give the GUI a large DC bias, a known 4 kHz sine and a startup pulse.
        # Run its actual commands headlessly and read the displayed vectors.
        source = """Audio FFT control
V1 audio step sin(.7085 2.894m 4000)
V2 filtered 0 sin(.707 2m 4000)
V3 step 0 PWL(0 .1 300u .1 400u 0)
.control
set wr_singlescale
set numdgt=15
tran 488.28125n 4m 0 100n
linearize v(audio) v(filtered)
"""
        body = sim.audio_plots(4096, 8191)
        body = "\n".join(x for x in body.splitlines() if not x.startswith("plot "))
        tail = "\nwrdata bins.dat pad_dbuv filtered_dbuv\n.endc\n.end\n"
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp)/"control.spice").write_text(source + body + tail)
            subprocess.run([SPICE, "-b", "control.spice"], cwd=tmp, check=True,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
            bins = np.loadtxt(Path(tmp)/"bins.dat")
        self.assertAlmostEqual(bins[8, 0], 4000, delta=2)
        self.assertAlmostEqual(bins[8, 1], 20*np.log10(2894), delta=.02)
        self.assertAlmostEqual(bins[8, 2], 20*np.log10(2000), delta=.02)
        self.assertLess(bins[0, 1], -40)
        self.assertLess(bins[20, 1], -40)

    @unittest.skipUnless(SPICE, "ngspice unavailable")
    def test_ngspice_against_independent_nodal_solution(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = circuit()
            freq, pad, out = ac.sweep(Path(tmp), args(), p, None)
            a, b = ac.transfer(freq, p)
            np.testing.assert_allclose(pad, a, rtol=1e-5)
            np.testing.assert_allclose(out, b, rtol=1e-5)
            r = ac.characterize(freq, pad, out)
            self.assertAlmostEqual(r["cutoff_hz"], 4845, delta=3)
            self.assertLess(r["max_pad_change_db"], .15)

    @unittest.skipUnless(SPICE, "ngspice unavailable")
    def test_fast_replay_preserves_actual_pad_beats(self):
        record = json.loads(replay.SOURCE.read_text())["plus10"]
        with tempfile.TemporaryDirectory() as tmp:
            r = replay.replay(record, Path(tmp), SPICE)
        self.assertEqual(r["pad"]["other"]["hz"], 10000)
        self.assertEqual(r["output"]["other"]["hz"], 6500)
        for key, k in (("pad", "raw_audio"), ("output", "audio")):
            expected = record[k]["stations"]["WANTED"]["audio_peak_v"]
            self.assertAlmostEqual(r[key]["tone_v"], expected, delta=2e-6)
        self.assertAlmostEqual(r["output"]["other"]["below_selected_db"],
                               record["audio"]["strongest_other"]["below_selected_db"], delta=.2)
        record["raw_audio"]["phase_rad_500hz_to_20khz"].pop()
        with self.assertRaises(ValueError):
            replay.include(record)
