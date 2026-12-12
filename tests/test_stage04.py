"""Check one-pin feedback and guard measurements against false oscillator passes."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from test_stage02 import blocks
import run_stage04 as sim


class Stage04Tests(unittest.TestCase):
    def test_oscillator_drives_the_existing_mixer_through_six_pad_chip(self):
        text = sim.BASE.read_text()
        new = blocks(text)
        old = blocks((sim.bench.GUI / "receiver_stage03d_tb.spice").read_text())
        for name in old.keys() - {"receiver_stage03d_chip", "receiver_stage03d_core"}:
            self.assertEqual(old[name], new[name], name)
        chip = new["receiver_stage04_chip"]
        self.assertEqual(chip.count("tt_analog_path"), 6)
        self.assertIn("XP1 io_a1 tank VGND tt_analog_path", chip)
        core = new["receiver_stage04_core"]
        self.assertIn("XOSC TANK lo_drive VDD VGND oscillator_s4", core)
        self.assertIn("XMIX RF_IN lo_drive mix_out VDD VGND rf_mixer_s3b", core)
        self.assertIn("XRFB drive TANK VGND stage03_res", new["oscillator_s4"])
        self.assertIn("XTANK pad vdd 0 lo_tank_s4", text)
        self.assertNotIn("PULSE(", text.upper())
        self.assertNotIn("VLO ", text.upper())

    def test_clock_loss_and_stuck_mixer(self):
        p, _, _ = sim.settings(sim.arguments([]))
        t = np.arange(0, 180e-6, 10e-9)
        d = np.zeros((len(t), 12))
        d[:, 0], d[:, 1] = t, 1.8
        d[:, 2] = .9 + .35 * np.sin(2*np.pi*p["FTARGET"]*t)
        d[:, 7] = 1.8 * (d[:, 2] > .9)
        d[:, 8], d[:, 9] = 1.8 - d[:, 7], d[:, 7]
        self.assertTrue(sim.oscillator(d, p)["oscillating"])
        d[:, 8] = 0
        self.assertFalse(sim.oscillator(d, p)["oscillating"])
        d[:, 2] = .9
        self.assertFalse(sim.oscillator(d, p)["oscillating"])

    def test_off_grid_if_and_settling_window(self):
        _, signals, station = sim.settings(sim.arguments(["--case", "nominal"]))
        t = np.linspace(0, .0025, 250001)
        d = np.zeros((len(t), 15))
        d[:, 0] = t
        d[:, 10] = 1.4 + 67e-6*np.cos(2*np.pi*455173*t)
        d[:, 12] = .9 + .01*np.cos(2*np.pi*455173*t)
        d[:, 13] = .7 + .0036*np.sin(2*np.pi*1000*t)
        d[t < .00049, 10:14] = 0
        result = sim.reception(d, signals, station, 1455173)
        tone = result["stations"]["WANTED"]
        self.assertTrue(result["passes_audio"])
        self.assertAlmostEqual(tone["mixer_peak_v"], 67e-6, delta=.1e-6)
        self.assertAlmostEqual(tone["audio_peak_v"], .0036, delta=1e-7)
        self.assertAlmostEqual(tone["filtered_peak_v"], .01, delta=.00002)


if __name__ == "__main__":
    unittest.main()
