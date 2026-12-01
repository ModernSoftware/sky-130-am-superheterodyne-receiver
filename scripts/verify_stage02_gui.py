"""Run the real Stage 02 GUI controls headlessly and verify ngspice FFT amplitudes."""
import argparse
import json
from pathlib import Path

import run_stage02 as sim


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw-models', type=Path)
    p.add_argument('--pdk-library', type=Path)
    p.add_argument('--ngspice', default='ngspice')
    p.add_argument('--reuse', action='store_true')
    p.add_argument('--timeout-seconds', type=float, default=0)
    a = p.parse_args()
    params = json.loads((sim.ROOT/'config/stage02.json').read_text())
    base = json.loads((sim.ROOT/'config/rf_signals.json').read_text())
    signals = sim.stimulus('three', 'wanted', base)
    model = sim.resolve_models(a.raw_models, a.pdk_library)
    work, meta = sim.execute('gui/three_wanted', params, signals, model, a, 'quick', gui=True)
    r, _ = sim.analyze(work, params, signals, 'WANTED', 'quick', meta, 'receiver_rf_time.dat')
    data = sim.np.loadtxt(work/'receiver_rf_fft.dat', skiprows=1)
    errors = []
    for tone in r['rf_to_if_lines']:
        for col, key, frequency in ((1, 'input_peak_v', tone['rf_hz']),
                                    (2, 'mixer_peak_v', tone['if_hz']),
                                    (3, 'if_peak_v', tone['if_hz'])):
            measured = data[sim.np.argmin(abs(data[:, 0]-frequency)), col]
            errors.append(float(abs(20*sim.np.log10(measured/tone[key]))))
    audio_errors = []
    for tone in r['audio_lines']:
        # Tiny numerical residues are not meaningful amplitude comparisons.
        if tone['peak_v'] >= 1e-6:
            measured = data[sim.np.argmin(abs(data[:, 0]-tone['frequency_hz'])), 4]
            audio_errors.append(float(abs(20*sim.np.log10(measured/tone['peak_v']))))
    result = {'rf_mixer_if_max_difference_db': max(errors),
              'audio_lines_max_difference_db': max(audio_errors),
              'native_fft_bins': len(data), 'bin_spacing_hz': float(data[1, 0]-data[0, 0]),
              'pass': bool(max(errors)<.05 and max(audio_errors)<.05 and r['numerical_checks_pass']),
              'provenance': meta}
    sim.dump(sim.OUT/'gui_fft_validation.json', result)
    print(json.dumps(result, indent=2))
    if not result['pass']:
        raise AssertionError('GUI FFT and Python spectrum disagree; inspect saved report')


if __name__ == '__main__':
    main()
