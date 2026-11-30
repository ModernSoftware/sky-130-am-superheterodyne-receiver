"""Guard actual mixer topology, preserved IF circuitry and conversion measurements."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import run_stage02 as sim


def blocks(text):
    return {m[1]: m[2] for m in re.finditer(r'(?ms)^\.subckt (\S+) (.*?)^\.ends.*?$', text)}


class Stage02Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = sim.BASE.read_text()
        cls.blocks = blocks(cls.text)
        cls.signals = json.loads((ROOT/'config/rf_signals.json').read_text())

    def test_original_if_detector_and_transformer_circuits_unchanged(self):
        original = blocks((ROOT/'xschem/simulation/receiver_tb.spice').read_text())
        for name in original.keys() - {'receiver_chip'}:
            self.assertEqual(original[name], self.blocks[name], name)
        old = json.loads((ROOT/'config/stage01.json').read_text())
        new = json.loads((ROOT/'config/stage02.json').read_text())
        for key in old:
            self.assertEqual(old[key], new[key], key)

    def test_six_analog_connections_and_one_lo_input(self):
        chip = self.blocks['receiver_rf_chip']
        self.assertEqual(chip.splitlines()[0].split(), [f'io_a{i}' for i in range(6)]+['VDD', 'VGND'])
        self.assertEqual(len(re.findall(r'(?m)^XP\d+ ', chip)), 6)
        self.assertIn('XP1 io_a1 lo_in VGND tt_analog_path', chip)
        self.assertIn('XMIX RF_IN LO_IN mix_out VDD VGND rf_mixer', self.blocks['receiver_rf_core'])

    def test_mixer_uses_transistors_and_correct_switch_polarity(self):
        mix = self.blocks['rf_mixer']
        self.assertEqual(len(re.findall(r'(?m)^X.* sky130_fd_pr__nfet_01v8 ', mix)), 8)
        self.assertNotRegex(mix, r'(?m)^[BMEFGH]')
        for connection in ('XS1 OUT lo_a rf_d1 VGND', 'XS2 mix_neg lo_b rf_d1 VGND',
                           'XS3 mix_neg lo_a rf_d2 VGND', 'XS4 OUT lo_b rf_d2 VGND',
                           'XLO1 LO lo_a VDD VGND lo_buffer', 'XLO2 lo_a lo_b VDD VGND lo_buffer'):
            self.assertIn(connection, mix)

    def test_no_passive_short_and_no_external_active_mixer(self):
        for line in self.text.splitlines():
            if re.match(r'^[RCL]\S*\s', line):
                tokens = line.split()
                self.assertNotEqual(tokens[1], tokens[2], line)
        top = self.text.split('\n.subckt', 1)[0]
        self.assertEqual(len(re.findall(r'(?m)^X', top)), 4)  # IC1 and three cans.
        self.assertEqual(len(re.findall(r'(?m)^B', top)), 1)  # RF test generator only.

    def test_high_side_station_selection_reverses_frequency_order(self):
        s = sim.stimulus('three', 'wanted', self.signals)
        self.assertEqual(s['FLO'], 1455000)
        self.assertEqual([abs(s['FLO']-s['FC_'+n]) for n in sim.STATIONS], [475000, 455000, 435000])
        for name in sim.STATIONS:
            s = sim.stimulus('three', name.lower(), self.signals)
            self.assertEqual(s['FLO']-s['FC_'+name], 455000)
        s = sim.stimulus('image', 'wanted', self.signals)
        self.assertEqual(s['FC_WANTED'], 1910000)
        self.assertEqual(abs(s['FLO']-s['FC_WANTED']), 455000)

    def test_negative_controls(self):
        s = sim.stimulus('no_rf', 'wanted', self.signals)
        self.assertTrue(all(s['A_'+n] == 0 for n in sim.STATIONS))
        self.assertEqual(sim.stimulus('lo_off', 'wanted', self.signals)['LO_LEVEL'], 0)

    def test_fourier_projection_on_nonuniform_samples_with_large_other_tone(self):
        rng = sim.np.random.default_rng(17)
        t = sim.np.arange(0, .002, 10e-9)
        t[1:] += rng.uniform(-1e-9, 1e-9, len(t)-1)
        y = 1.4+.2*sim.np.cos(2*sim.np.pi*1455000*t)+70e-6*sim.np.cos(2*sim.np.pi*455000*t)
        amp = sim.project_tone(t, y, 455000, 0, .002)
        # Bounded nonuniform intervals leave a small interpolation error.
        self.assertAlmostEqual(amp/70e-6, 1, delta=.003)


if __name__ == '__main__':
    unittest.main()
