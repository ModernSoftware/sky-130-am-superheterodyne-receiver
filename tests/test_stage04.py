"""Check one-pin feedback and guard measurements against false oscillator passes."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from test_stage02 import blocks
from netlist_stage03 import check_agreement, logical_netlist
import run_stage04 as sim


class Stage04NetlistTests(unittest.TestCase):
    # Different Xschem builds break the same MOS instance at different tokens.
    card = "XS2 mix_neg lo_b rf_d1 VGND sky130_fd_pr__nfet_01v8 w={WSW} ps={2*(WSW+.29)} nf=1 m=1"
    checked = ("** sch_path: mixer.sch\n.include models.inc\n"
               + card.replace(" ps=", "\n+ ps=") + "\n.end\n")
    gui = ("** sch_path: /tmp/board/mixer.sch\n.include models.inc\n"
           + card.replace(" m=1", "\n+ m=1") + "\n.end\n")

    def test_xschem_wrap_and_paths_on_either_side(self):
        with TemporaryDirectory() as tmp:
            dest, fresh = Path(tmp, "saved.spice"), Path(tmp, "fresh.spice")
            dest.write_text(self.checked)
            fresh.write_text(self.gui)
            check_agreement(dest, fresh)
            check_agreement(fresh, dest)
            self.assertEqual(fresh.read_text(), self.gui)
            fresh.write_text(self.gui.replace("lo_b", "lo_a"))
            with self.assertRaisesRegex(AssertionError, r"\+XS2 mix_neg lo_a"):
                check_agreement(dest, fresh)

    def test_real_changes_are_visible(self):
        for old, new in (("m=1", "m=2"), ("+ m=1", "m=1"), ("models.inc", "other.inc"),
                         ("{WSW}", "{WRF}"), ("lo_b rf_d1", "rf_d1 lo_b")):
            with self.subTest(change=new):
                self.assertNotEqual(logical_netlist(self.checked),
                                    logical_netlist(self.gui.replace(old, new)))

    def test_reuse_requires_the_complete_simulation_inputs(self):
        with TemporaryDirectory() as tmp:
            inputs = {"circuit.spice": self.checked, "params.inc": "CTUNE=117.53p"}
            digest = sim.input_digest(inputs, "ngspice", {"model": "tt"})
            saved = Path(tmp, digest[:16])
            saved.mkdir()
            (saved / "circuit.spice").write_text(self.checked)
            (saved / "complete.json").write_text(json.dumps({"sha256": digest}))
            data = saved / "time.dat"
            data.write_text("time pad\n0 0\n")

            def lookup(circuit=self.gui, tune="CTUNE=117.53p", version="ngspice", model="tt"):
                files = {"circuit.spice": circuit, "params.inc": tune}
                work = Path(tmp, sim.input_digest(files, version, {"model": model})[:16])
                return sim.find_completed(work, files, version, {"model": model})

            self.assertEqual(lookup()[0], saved)
            self.assertEqual(lookup(self.checked)[0], saved)
            self.assertIsNone(lookup(self.gui.replace("lo_b", "lo_a")))
            self.assertIsNone(lookup(tune="CTUNE=110p"))
            self.assertIsNone(lookup(version="different"))
            self.assertIsNone(lookup(model="ss"))
            data.unlink()
            self.assertIsNone(lookup())


class Stage04Tests(unittest.TestCase):
    def test_oscillator_drives_the_existing_mixer_through_six_pad_chip(self):
        text = logical_netlist(sim.BASE.read_text())
        new = blocks(text)
        old = blocks(logical_netlist((sim.bench.GUI / "receiver_stage03d_tb.spice").read_text()))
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
