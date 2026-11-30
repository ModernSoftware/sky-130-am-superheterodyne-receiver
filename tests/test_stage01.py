"""Guard chip boundaries, coupled-winding validity and spectral measurements."""
import json
from pathlib import Path
import re
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from metrics import fit_tones


class Stage01Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.netlist = (ROOT / "xschem/simulation/receiver_tb.spice").read_text()
        cls.blocks = {
            match[1]: match[2]
            for match in re.finditer(r"(?ms)^\.subckt (\S+) (.*?)^\.ends.*?$", cls.netlist)
        }

    def test_six_analog_paths_and_separate_supply(self):
        chip = self.blocks["receiver_chip"]
        self.assertEqual(chip.splitlines()[0].split(),
                         [f"io_a{i}" for i in range(6)] + ["VDD", "VGND"])
        paths = re.findall(r"(?m)^XP\d+ (\S+) (\S+) VGND tt_analog_path$", chip)
        self.assertEqual([p[0] for p in paths], [f"io_a{i}" for i in range(6)])
        self.assertEqual(len({p[1] for p in paths}), 6)
        self.assertIn("XCORE rf_test lo_reserved audio_core if_drive if_return if_out VDD VGND receiver_core", chip)

    def test_all_active_signal_circuits_are_inside_chip(self):
        top = self.netlist.split("\n.subckt", 1)[0]
        active = [line for line in top.splitlines() if re.match(r"^[XMEFGH]", line)]
        self.assertEqual(len(active), 4)  # IC1 plus exactly three external cans.
        self.assertTrue(active[0].startswith("XIC1 "))
        self.assertEqual(sum(" can_42if" in x for x in active), 3)
        for block in ("receiver_chip", "receiver_core", "envelope_detector", "if_booster"):
            self.assertNotRegex(self.blocks[block], r"(?m)^[BEFGH]")
        det = self.blocks["envelope_detector"]
        self.assertIn("XMDET VDD IN env VGND sky130_fd_pr__nfet_01v8", det)
        self.assertIn("XMAUDIO VGND lp AUDIO VDD sky130_fd_pr__pfet_01v8", det)

    def test_no_passive_is_accidentally_shorted(self):
        # Caught a real drawing error during authoring: a wire passed over a capacitor.
        for line in self.netlist.splitlines():
            if re.match(r"^[RCL]\S*\s", line):
                fields = line.split()
                self.assertNotEqual(fields[1], fields[2], line)

    def test_coupling_matrix_is_physical(self):
        p = json.loads((ROOT / "config/stage01.json").read_text())
        k = np.array([[1, p["KP"], p["KS"]],
                      [p["KP"], 1, p["KS"]], [p["KS"], p["KS"], 1]])
        self.assertGreater(np.linalg.eigvalsh(k).min(), 0)

    def test_fit_recovers_amplitudes_with_dc_and_nonuniform_time(self):
        rng = np.random.default_rng(123)
        t = np.sort(rng.uniform(0.0005, 0.0025, 12000))
        f = [1000, 2500, 3500, 455000]
        expected = np.array([0.06, 0.0001, 0.0002, 0.0004])
        y = 1.51 + sum(a * np.sin(2*np.pi*hz*t + phi)
                       for a, hz, phi in zip(expected, f, [0.2, 1.7, 2.2, 0.9]))
        amp, residual, dc = fit_tones(t, y, f)
        np.testing.assert_allclose(amp, expected, rtol=1e-10, atol=1e-13)
        self.assertAlmostEqual(dc, 1.51, places=12)
        self.assertLess(residual, 1e-12)


if __name__ == "__main__":
    unittest.main()
