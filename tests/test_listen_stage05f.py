"""Playback checks using only the saved records and the Python dependencies."""
import base64
import json
from pathlib import Path
import re
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import listen_stage05f as listen


class ListeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.records, _ = listen.review.read()
        cls.tones = listen.tone_set(cls.records)

    def test_saved_phases_and_levels_survive_reconstruction(self):
        self.assertEqual(len(self.tones), 7)
        for (info, y), (key, name, tap, _, _) in zip(self.tones, listen.TONES):
            with self.subTest(key=key):
                self.assertEqual(info['key'], key)
                self.assertEqual(len(y), 2 * listen.RATE)
                actual = np.fft.rfft(y) * 2 / len(y)
                if name is None:
                    self.assertEqual(np.argmax(abs(actual)), 2000)
                    self.assertAlmostEqual(abs(actual[2000]), .003918, places=6)
                    continue
                saved = self.records[name][tap]
                amps = np.array(saved['peaks_v_500hz_to_20khz'])
                phases = np.array(saved['phase_rad_500hz_to_20khz'])
                np.testing.assert_allclose(actual[1000:40001:1000],
                                           amps*np.exp(1j*phases), atol=1e-14)
                self.assertAlmostEqual(np.mean(y), 0, places=12)

    def test_neighbor_and_beat_are_distinct(self):
        pad, out = (self.tones[i][0] for i in (2, 3))
        self.assertEqual((pad['beat'], out['beat']), (416.30, 4.21))
        self.assertEqual((pad['residual'], out['residual']), (10000, 3500))
        self.assertEqual((pad['margin'], out['margin']), (19.19, 42.45))
        self.assertEqual(self.tones[6][0]['margin'], -7.09)

    def test_high_side_mixing_reverses_the_neighbor_offset(self):
        record = self.records['plus10']
        t = np.arange(listen.RATE) / listen.RATE
        source = np.cos(2*np.pi*1000*t)
        rf = np.ones_like(listen.OFFSETS, dtype=complex)
        af = np.ones((len(listen.AF), 3), dtype=complex)
        # The upper neighbor and both sidebands land below the IF center.
        reject = (listen.OFFSETS >= -5000).astype(complex)
        original, clean = listen.speech_pad(source, (rf, reject, af), record)
        np.testing.assert_allclose(clean, original, atol=1e-11, rtol=0)
        # Open the lower skirt and the beat should reappear, even without a filter.
        _, both = listen.speech_pad(source, (rf, rf, af), record)
        residual = np.fft.rfft(both - clean)
        self.assertEqual(np.argmax(abs(residual)), len(both)*10000//listen.RATE)

    def test_player_matches_tour_and_source(self):
        page = (listen.PUBLIC / 'radio.html').read_text(encoding='utf-8')
        cues = json.loads(re.search(r'^const cues = (.*);$', page, re.M).group(1))
        mp3 = (listen.PUBLIC / '05f-tour.mp3').read_bytes()
        embedded = re.search(r"data:audio/mpeg;base64,([^']+)'", page).group(1)
        self.assertEqual(base64.b64decode(embedded, validate=True), mp3)
        self.assertEqual(page, listen.make_player(cues, mp3))
        self.assertEqual([c['key'] for c in cues], [s[0] for s in listen.TONES + listen.SPEECH])
        end = 0
        for c in cues:
            self.assertLessEqual(end, c['start'])
            self.assertLess(c['start'], c['clip'])
            self.assertLess(c['clip'], c['end'])
            self.assertEqual(len(c['db']), 481)
            self.assertEqual(max(c['db']), 0)
            end = c['end']
        for cue, (info, _) in zip(cues, self.tones):
            self.assertEqual(info, {k: cue[k] for k in info})
        self.assertLess(cues[9]['reduction'], cues[10]['reduction'])


if __name__ == '__main__':
    unittest.main()
