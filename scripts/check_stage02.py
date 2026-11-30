"""Reproducible Stage 02 station selection, numerical checks and limit screens."""
import argparse
import json
from pathlib import Path

import run_stage02 as sim


def compare(a, b):
    db = lambda x, y: float(abs(20*sim.np.log10(x/y)))
    result = {key+'_difference_db': db(a[key], b[key])
              for key in ('audio_peak_v', 'mixer_if_peak_v', 'filtered_if_peak_v')}
    result['harmonic_ratio_difference_percentage_points'] = abs(a['harmonic_ratio_2_to_5_percent']-b['harmonic_ratio_2_to_5_percent'])
    result['pass'] = all(v < .15 for k, v in result.items() if k.endswith('_db')) and result['harmonic_ratio_difference_percentage_points'] < .2
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw-models', type=Path)
    p.add_argument('--pdk-library', type=Path)
    p.add_argument('--ngspice', default='ngspice')
    p.add_argument('--reuse', action='store_true')
    p.add_argument('--timeout-seconds', type=float, default=0)
    p.add_argument('--group', choices=('core', 'numerical', 'screens', 'limit', 'all'), default='core')
    a = p.parse_args()
    a.profile = 'quick'
    params = json.loads((sim.ROOT/'config/stage02.json').read_text())
    signals = json.loads((sim.ROOT/'config/rf_signals.json').read_text())
    model = sim.resolve_models(a.raw_models, a.pdk_library)
    if a.group in ('core', 'all'):
        summary = {}
        cases = [('single', 'wanted'), ('three', 'wanted'), ('three', 'low'), ('three', 'high'),
                 ('band_low', 'wanted'), ('band_high', 'wanted'), ('no_rf', 'wanted'),
                 ('lo_off', 'wanted'), ('image', 'wanted')]
        for case, station in cases:
            r = sim.run(case+'_'+station, params, sim.stimulus(case, station, signals), station.upper(), model, a)
            if case in ('no_rf', 'lo_off'):
                passed = r['audio_peak_v'] < 1e-6
                criterion = 'Selected audio below 1 uV peak with RF or LO removed'
            else:
                passed = r['audio_peak_v'] > .005 and r['mixer_if_peak_v'] > 10e-6
                criterion = 'Selected audio > 5 mV peak and translated carrier > 10 uV peak'
                if case == 'three':
                    others = [x['peak_v'] for x in r['audio_lines']
                              if x['frequency_hz'] in [signals['FM_'+n] for n in sim.STATIONS]
                              and x['frequency_hz'] != r['audio_tone_hz']]
                    passed = passed and r['audio_peak_v'] > 10*max(others)
                    criterion += '; selected audio > 20 dB above other station-tone bins'
            summary[case+'_'+station] = {'pass': bool(passed), 'criterion': criterion,
                                        'audio_peak_v': r['audio_peak_v'], 'mixer_if_peak_v': r['mixer_if_peak_v']}
            sim.dump(sim.OUT/'functional_validation.json', summary)
            if not passed:
                raise AssertionError(f'Functional regression failed: {case}/{station}: {criterion}')
    if a.group in ('numerical', 'all'):
        comparisons = {}
        for case, station in [('single', 'wanted'), ('three', 'wanted'), ('three', 'low'),
                              ('three', 'high'), ('band_high', 'wanted')]:
            name = case+'_'+station
            s = sim.stimulus(case, station, signals)
            q = sim.run(name, params, s, station.upper(), model, a, 'quick', make_plots=False)
            r = sim.run(name, params, s, station.upper(), model, a, 'reference')
            val = {'quick_vs_reference': compare(q, r),
                   'observed_reference_to_quick_speedup': r['provenance']['simulator_elapsed_seconds']/q['provenance']['simulator_elapsed_seconds']}
            if case == 'single':
                f = sim.run(name, params, s, station.upper(), model, a, 'fine')
                val['reference_vs_fine'] = compare(r, f)
                strict = sim.run(name, params, s, station.upper(), model, a, 'precision', make_plots=False)
                val['quick_vs_precision'] = compare(q, strict)
            if name in ('single_wanted', 'three_wanted'):
                late = sim.run(name, params, s, station.upper(), model, a, 'settled', make_plots=False)
                val['quick_vs_later_window'] = compare(q, late)
            comparisons[name] = val
            sim.dump(sim.OUT/'numerical_validation.json', comparisons)
            if not all(x['pass'] for x in val.values() if isinstance(x, dict)):
                raise AssertionError(f'Profile comparison failed: {name}: {val}')
    if a.group in ('screens', 'all'):
        cases = [('ss', {}, {}, 'ss'), ('ff', {}, {}, 'ff'),
                 ('cold', {'TEMP_C': -20}, {}, 'tt'), ('hot', {'TEMP_C': 85}, {}, 'tt'),
                 ('vdd_low', {'VDDVAL': 1.71}, {}, 'tt'), ('vdd_high', {'VDDVAL': 1.89}, {}, 'tt'),
                 ('input_10u', {}, {'A_WANTED': 10e-6}, 'tt'),
                 ('input_60u', {}, {'A_WANTED': 60e-6}, 'tt'),
                 ('lo_80percent', {}, {'LO_LEVEL': .8}, 'tt')]
        summary = {}
        for name, po, so, corner in cases:
            s = sim.stimulus('single', 'wanted', signals) | so
            r = sim.run('screens/'+name, params | po, s, 'WANTED', model, a, corner=corner, make_plots=False)
            summary[name] = {k: r[k] for k in ('audio_peak_v', 'audio_dc_v', 'harmonic_ratio_2_to_5_percent',
                                              'mixer_if_peak_v', 'filtered_if_peak_v', 'detector_drive_range_v',
                                              'detector_drive_near_rail', 'supply_average_a')}
            summary[name].update(parameter_overrides=po, signal_overrides=so, corner=corner)
            sim.dump(sim.OUT/'screens.json', summary)
    if a.group in ('limit', 'all'):
        s = sim.stimulus('single', 'wanted', signals)
        p = params | {'VDDVAL': 1.89}
        q = sim.run('screens/vdd_high', p, s, 'WANTED', model, a, 'quick', make_plots=False)
        r = sim.run('screens/vdd_high', p, s, 'WANTED', model, a, 'reference', make_plots=False)
        result = {'comparison': compare(q, r),
                  'quick_harmonic_percent': q['harmonic_ratio_2_to_5_percent'],
                  'reference_harmonic_percent': r['harmonic_ratio_2_to_5_percent']}
        sim.dump(sim.OUT/'limit_confirmation.json', result)
        if not result['comparison']['pass']:
            raise AssertionError('High-supply screen needs further numerical investigation')


if __name__ == '__main__':
    main()
