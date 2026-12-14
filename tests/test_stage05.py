"""Guard loaded antenna tuning, RF scenes and the link back from Xschem."""
import contextlib
import io
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_stage05 as sim
import antenna_stage05 as ant
import check_stage05 as check
from netlist_stage03 import logical_netlist
from test_stage02 import blocks
import numpy as np


def scene(*options):
    return sim.settings(sim.arguments(["--analysis", "receiver", *options]))


class Stage05Tests(unittest.TestCase):
    def test_board_only_change(self):
        old = blocks(logical_netlist(sim.lo.BASE.read_text()))
        text = logical_netlist(sim.BASE.read_text())
        new = blocks(text)
        self.assertEqual(set(new) - set(old), {"antenna_s5"})
        for name, body in old.items():
            self.assertEqual(new[name], body, name)
        self.assertEqual(new["receiver_stage04_chip"].count("tt_analog_path"), 6)
        self.assertIn("XANT src ant 0 antenna_s5", text)
        self.assertIn("CRFEXT rf_in ant {CRFEXT}", text)
        self.assertNotIn("RSRC ", text)
        self.assertNotIn("VLO ", text)
        self.assertIn("RCOIL net1 EMF {RANT}", new["antenna_s5"])
        self.assertIn("L1 ANT net1 {LANT}", new["antenna_s5"])
        self.assertIn("RATT ANT VGND {RSHUNT}", new["antenna_s5"])

    def test_loaded_rf_and_lo_move_together(self):
        prior = float("inf"), float("inf")
        dials = check.dials()
        self.assertEqual(len(set(row[0] for row in dials)), 31)
        for f, previous_lo_pf, _ in dials:
            p, signals, name = scene("--rf-khz", str(f))
            self.assertEqual(p["FTARGET"] - signals["FC_"+name], 455000)
            self.assertAlmostEqual(p["CTUNE"]*1e12, previous_lo_pf, places=3)
            self.assertTrue(0 < p["CANT"] < prior[0] and 0 < p["CTUNE"] < prior[1])
            prior = p["CANT"], p["CTUNE"]
            y = (1/(p["RANT"]+2j*np.pi*f*1000*p["LANT"]) + ant.load_path(f*1000, p)[0]
                 + 2j*np.pi*f*1000*(p["CANT"]+p["CANTSTRAY"]))
            self.assertAlmostEqual(y.imag, 0, places=14)

    def test_gain_trim_and_noise(self):
        p, _, _ = scene()
        pad, _, _ = scene("--gain", "local")
        trim, _, _ = scene("--trim-pf", "3")
        self.assertAlmostEqual(p["CANT"]*1e12, 92.26929, places=4)
        self.assertEqual(p["CTUNE"], trim["CTUNE"])
        self.assertLess(abs(ant.transfer(1e6, trim)), abs(ant.transfer(1e6, p)))
        gate = abs(ant.transfer(1e6, p))
        self.assertAlmostEqual(gate, 54.26, places=2)
        self.assertGreater(ant.db(gate / ant.transfer(1e6, pad)), 19)
        self.assertAlmostEqual(float(ant.db(gate / ant.transfer(1910e3, p))), 43.16, places=2)
        self.assertAlmostEqual(float(ant.thermal_asd(1e6, p))*1e9, 36.92, places=2)

    def test_station_mapping(self):
        for name, f, tone in (("low", 980, 4000), ("wanted", 1000, 1000), ("high", 1020, 3500)):
            p, signals, station = scene("--case", "three_"+name)
            self.assertEqual(station, name.upper())
            self.assertEqual(signals["FM_"+station], tone)
            self.assertEqual(p["FTARGET"], (f+455)*1000)
            for other in sim.bench.STATIONS:
                self.assertAlmostEqual(signals["A_"+other], .6e-6)
        p, s, station = scene("--case", "image", "--rf-khz", "530")
        self.assertEqual(s["FC_HIGH"], 1440e3)
        self.assertEqual(s["FC_HIGH"]-p["FTARGET"], p["FTARGET"]-s["FC_WANTED"])
        self.assertEqual(station, "WANTED")
        self.assertEqual(scene("--case", "image_only")[1]["A_WANTED"], 0)
        self.assertEqual(scene("--case", "adjacent", "--spacing-khz", "-9")[1]["FC_HIGH"], 991000)
        _, s, _ = scene("--case", "blocker")
        self.assertEqual(s["A_HIGH"]/s["A_WANTED"], 10)
        self.assertTrue(all(scene("--case", "no_rf")[1]["A_"+n] == 0 for n in sim.bench.STATIONS))

    def test_no_accidental_transient_or_inconsistent_options(self):
        self.assertEqual(sim.arguments([]).analysis, "ac")
        with contextlib.redirect_stderr(io.StringIO()):
            for opts in ("--case powerup", "--analysis ac --prepare-only", "--coil-q 0",
                         "--case three_high --rf-khz 530", "--emf-uv nan", "--delay-ms 10",
                         "--analysis receiver --case blocker --spacing-khz 9", "--gain full"):
                with self.subTest(opts=opts), self.assertRaises(SystemExit):
                    sim.arguments(opts.split())
            with self.assertRaises(SystemExit):
                check.main(["--suite", "receiver"])
        with self.assertRaises(ValueError):
            scene("--rf-khz", "1800", "--trim-pf", "-20")

    def test_delayed_cold_start_retains_the_zero_supply_solution(self):
        args = sim.arguments("--analysis receiver --case powerup --delay-ms 20".split())
        p, signals, _ = sim.settings(args)
        self.assertEqual(p["VSTART"], 0)
        files, stop, nodes = sim.inputs(args, p, signals, {"kind": "installed", "path": "pdk"})
        self.assertAlmostEqual(stop, .0225)
        self.assertIn("tran 10n 0.0225 0.01999", files["stage05_control.inc"])
        self.assertEqual(nodes[-3:], ["ant", "xic1.rf_in", "audio"])
        self.assertNotIn(".nodeset", files["stage05_params.inc"])

    def test_gui_reanalysis_requires_the_same_inputs(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            net = folder/"receiver_stage05_gui.spice"
            net.write_text(sim.BASE.read_text())
            files = {"stage05_params.inc": ".param CANT=92p\n"}
            params = folder/"stage05_params.inc"
            params.write_text(files[params.name])
            data = folder/"receiver_stage05_time.dat"
            data.write_text("time v(pad) i(VSUPPLY)\n")
            self.assertEqual(sim.read_gui(folder, files, ["pad"]), data)
            with self.assertRaises(ValueError):
                sim.read_gui(folder, files, ["audio"])
            with self.assertRaises(ValueError):
                sim.read_gui(folder, {params.name: ".param CANT=91p\n"}, ["pad"])
            os.utime(data, (1, 1))
            with self.assertRaises(ValueError):
                sim.read_gui(folder, files, ["pad"])
            net.write_text(net.read_text().replace("XANT src", "XANT rf_in"))
            with self.assertRaises(AssertionError):
                sim.read_gui(folder, files, ["pad"])

    def test_switched_window_and_interferer_scoring(self):
        args = sim.arguments(["--analysis", "receiver", "--case", "image"])
        p, signals, station = sim.settings(args)
        t = np.linspace(0, .0025, 250001)
        data = np.zeros((len(t), 17))
        data[:, 0], data[:, 1] = t, 1.8
        data[:, 2] = .9 + .35 * np.sin(2*np.pi*p["FTARGET"]*t)
        data[:, 7] = 1.8 * (data[:, 2] > .9)
        data[:, 8], data[:, 9] = 1.8 - data[:, 7], data[:, 7]
        data[:, 11] = .6e-6*np.sin(2*np.pi*1e6*t)
        data[:, 14] = 54*data[:, 11]
        data[:, 15] = .709 + .003*np.sin(2*np.pi*1000*t) + .00003*np.sin(2*np.pi*3500*t)
        result = sim.analyze(data, args, p, signals, station, .0025)
        self.assertTrue(result["pass"])
        self.assertAlmostEqual(result["rf"]["WANTED"]["gate_peak_v"], 32.4e-6, delta=.1e-6)
        self.assertAlmostEqual(result["audio"]["stations"]["HIGH"]["below_selected_db"], 40., places=2)
        # A strong beat can hide behind an acceptable station-tone margin.
        data[:, 15] += .0008*np.sin(2*np.pi*10000*t)
        beat = sim.analyze(data, args, p, signals, station, .0025)
        self.assertTrue(beat["audio"]["passes_station_tones"])
        self.assertEqual(beat["audio"]["strongest_other"]["hz"], 10000)
        self.assertGreater(beat["audio"]["what_if_4pole_4800hz"]["below_selected_db"], 20.)
        self.assertFalse(beat["pass"])
        data[:, 15] -= .0008*np.sin(2*np.pi*10000*t)
        data[:, 15] += .0005*np.sin(2*np.pi*3500*t)
        self.assertFalse(sim.analyze(data, args, p, signals, station, .0025)["pass"])
        with self.assertRaises(ValueError):
            sim.analyze(data[:-10], args, p, signals, station, .0025)

    @unittest.skipUnless(shutil.which(os.environ.get("NGSPICE", "ngspice")), "ngspice unavailable")
    def test_passive_ngspice_crosscheck(self):
        args = sim.arguments([])
        p, _, _ = sim.settings(args)
        with TemporaryDirectory() as tmp, patch.object(ant, "WORK", Path(tmp)):
            m, _, _ = ant.inspect_ac(ant.simulate_ac(args, p), p)
            self.assertLess(m["max_complex_relative_error"], 1e-5)
            self.assertLess(m["max_noise_relative_error"], 1e-4)
            self.assertAlmostEqual(m["bandwidth_hz"]/1000, 18.41, places=2)


if __name__ == "__main__":
    unittest.main()
