"""SKY130 RF mixer -> three-pin IF filter -> MOS detector, with a controlled LO."""
import os
os.environ['OPENBLAS_NUM_THREADS'] = os.environ.get('STAGE03_BLAS_THREADS', '1')
os.environ['MKL_NUM_THREADS'] = os.environ.get('STAGE03_BLAS_THREADS', '1')
import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from models import resolve_models, include_text
import passives_stage03
from metrics import fit_tones
from simulation_process import run_logged
from netlist_stage03 import regenerate

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'stage03'
GUI = ROOT / 'xschem/simulation'
BASE = GUI / 'receiver_stage03_tb.spice'
OUT = ROOT / 'docs/stage03/results'
WORK = ROOT / 'build/stage03'
DURATION = .002
COUNT = 131072
DT = DURATION / COUNT
PROFILES = {
    'quick': {'step': 20e-9, 'start': .0005},
    'reference': {'step': 5e-9, 'start': .001},
    'fine': {'step': 2.5e-9, 'start': .001},
    'settled': {'step': 20e-9, 'start': .0025},
    'precision': {'step': 20e-9, 'start': .0005},
    'gear': {'step': 20e-9, 'start': .0005},
    'gear_reference': {'step': 5e-9, 'start': .001},
    'gear_precision': {'step': 20e-9, 'start': .0005},
}
STRICT_PROFILES = ('fine', 'precision', 'gear_precision')
STRICT_OPTIONS = '.options reltol=1e-5 vntol=1e-8 abstol=1e-14 chgtol=1e-16\n'
STATIONS = ('LOW', 'WANTED', 'HIGH')
NODES = ['src', 'xic1.xcore.mix_out', 'xic1.if_out',
         'xic1.xcore.xif.isolated', 'audio', 'xic1.lo_in',
         'xic1.xcore.xmix.lo_a', 'xic1.xcore.xmix.lo_b',
         'xic1.xcore.xmix.tail', 'xic1.xcore.xmix.nb', 'xic1.xcore.xmix.vb',
         'xic1.xcore.xif.limited', 'xic1.xcore.xif.xdet.lp2', 'xic1.audio_core',
         'xic1.xcore.xif.det_in']
VECTORS = ' '.join(f'v({n})' for n in NODES) + ' i(VSUPPLY)'
BAD = r'(?im)^\s*(?:error[: ]|fatal|timestep too small|doanalyses:|run simulation\(s\) aborted)|coupling.*(?:invalid|not positive)'


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def parameters(p):
    return ''.join(f'.param {k}={v:.16g}\n' for k, v in p.items())


def stimulus(case, station, base):
    s = base.copy()
    selected = station.upper()
    if case in ('band_low', 'band_high'):
        s['FC_' + selected] = 530000 if case == 'band_low' else 1800000
    s['FLO'] = s['FC_' + selected] + 455000
    if case != 'three':
        for name in STATIONS:
            if name != selected:
                s['A_' + name] = 0
    if case == 'no_rf':
        for name in STATIONS:
            s['A_' + name] = 0
    if case == 'lo_off':
        s['LO_LEVEL'] = 0
    if case == 'image':
        s['FC_' + selected] = s['FLO'] + 455000
    return s


def control(body):
    return '.control\nset wr_vecnames\nset wr_singlescale\nset numdgt=15\n' + body + '\n.endc\n'


def transient_body(profile):
    p = PROFILES[profile]
    stop = p['start'] + DURATION - DT
    return f'save {VECTORS}\ntran {DT:.16g} {stop:.16g} {p["start"]:.16g} {p["step"]:.16g}\nwrdata time.dat {VECTORS}'


def gui_body(profile):
    body = transient_body(profile).replace('time.dat', f'receiver_{PREFIX}_time.dat')
    fft_vectors = ' '.join(f'v({n})' for n in NODES[:5])
    return body + f'''
write receiver_{PREFIX}.raw {VECTORS}
plot v(audio)
linearize {fft_vectors}
set specwindow=rectangular
fft {fft_vectors}
let rf_peak=mag(v(src))
let mixer_peak=mag(v(xic1.xcore.mix_out))
let if_peak=mag(v(xic1.if_out))
let audio_peak=mag(v(audio))
let if_bin=floor(455k/(frequency[1]-frequency[0])+0.5)
let mixer_dbc=db((mixer_peak+1e-30)/(mixer_peak[if_bin]+1e-30))
let if_dbc=db((if_peak+1e-30)/(if_peak[if_bin]+1e-30))
wrdata receiver_{PREFIX}_fft.dat rf_peak mixer_peak if_peak audio_peak
plot rf_peak xlimit 500k 2meg
plot mixer_dbc if_dbc xlimit 405k 505k ylimit -90 5
plot audio_peak xlimit 500 20k'''


def includes(p, s, model, profile, corner='tt', gui=False):
    return {
        PREFIX+'_params.inc': parameters(p) + ('.options method=gear maxord=2\n' if profile.startswith('gear') else '') + (STRICT_OPTIONS if profile in STRICT_PROFILES else ''),
        PREFIX+'_signals.inc': parameters(s) + '.func amwave(a,m,fc,fm,t) {a*(1+m*cos(2*pi*fm*t))*sin(2*pi*fc*t)}\n',
        PREFIX+'_models.inc': include_text(model, corner) + passives_stage03.include_text(model) + passives_stage03.WRAPPERS,
        PREFIX+'_control.inc': control(gui_body(profile) if gui else transient_body(profile)),
        '.spiceinit': 'set ngbehavior=hsa\nset ng_nomodcheck\n',
    }


def execute(name, p, s, model, args, profile, corner='tt', gui=False):
    work = WORK / name / profile
    work.mkdir(parents=True, exist_ok=True)
    files = includes(p, s, model, profile, corner, gui)
    if gui:
        files[PREFIX+'_control.inc'] = re.sub(r'(?m)^plot .*\n', '', files[PREFIX+'_control.inc'])
    files['circuit.spice'] = BASE.read_text()
    executable = shutil.which(args.ngspice)
    if executable is None:
        raise FileNotFoundError('Cannot find ngspice executable: '+args.ngspice)
    executable = str(Path(executable).resolve())
    version = subprocess.check_output([executable, '--version'], text=True)
    solver=getattr(args,'solver','auto')
    if solver=='klu' and 'Compiled with KLU' not in version:
        raise RuntimeError('This ngspice build does not advertise KLU support')
    use_klu=solver!='sparse' and 'Compiled with KLU' in version
    if use_klu:
        files[PREFIX+'_params.inc'] += '.options klu\n'
    fingerprint = hashlib.sha256(json.dumps({'files': files, 'model': model, 'version': version}, sort_keys=True).encode()).hexdigest()
    stamp = work / 'complete.json'
    outputs = re.findall(r'(?mi)^wrdata\s+(\S+)', files[PREFIX+'_control.inc'])
    if args.reuse and stamp.exists():
        old = json.loads(stamp.read_text())
        if old['sha256'] == fingerprint and all((work / x).is_file() for x in outputs):
            print(f'Reusing {name}/{profile}', flush=True)
            return work, old
    stamp.unlink(missing_ok=True)
    for f in work.glob('*.dat'):
        f.unlink()
    for name_, text in files.items():
        (work / name_).write_text(text)
    start = time.monotonic()
    rc, log = run_logged([executable, '-b', 'circuit.spice'], work,
                         timeout=args.timeout_seconds,
                         stop_time=PROFILES[profile]['start']+DURATION-DT)
    elapsed = time.monotonic()-start
    if rc or re.search(BAD, log) or not all((work / x).is_file() for x in outputs):
        raise RuntimeError(f'Simulation failed; inspect {work}/ngspice.log')
    meta = {'matrix_solver': 'KLU' if use_klu else 'SPARSE', 'sha256': fingerprint, 'simulator_elapsed_seconds': elapsed,
            'ngspice': next(x.strip('* ') for x in version.splitlines() if 'ngspice-' in x),
            'models': {k: v for k, v in model.items() if k != 'path'} | passives_stage03.provenance(model)}
    dump(stamp, meta)
    return work, meta


def fit(t, y, freq):
    stride = max(1, int(np.ceil(len(t)/60000)))
    return fit_tones(t[::stride], y[::stride], freq)


def project_tone(t, y, frequency, start, duration):
    """Fourier coefficient from exact integration of piecewise-linear trace segments.

    Close a coherent, settled window periodically. Unlike an unweighted fit on
    adaptive timestamps, this does not overweight the many samples at LO edges.
    """
    t = np.concatenate(([start], t, [start+duration]))
    y = np.concatenate(([y[0]], y, [y[0]]))
    keep = np.r_[True, np.diff(t)>1e-15]
    t, y = t[keep], y[keep]
    dt = np.diff(t)
    x = 2*np.pi*frequency*dt
    sinc = np.sinc(x/(2*np.pi))
    derivative = np.empty_like(x)
    small = abs(x)<1e-3
    derivative[small] = -x[small]/12+x[small]**3/480
    derivative[~small] = (x[~small]*np.cos(x[~small]/2)-2*np.sin(x[~small]/2))/x[~small]**2
    integral = np.sum(dt*np.exp(-2j*np.pi*frequency*(t[:-1]+dt/2))*
                      ((y[:-1]+y[1:])/2*sinc+1j*np.diff(y)*derivative))
    return float(2*abs(integral)/duration)


def analyze(work, p, s, station, profile, provenance, filename='time.dat'):
    d = np.loadtxt(work / filename, skiprows=1)
    if not np.all(np.isfinite(d)) or not np.all(np.diff(d[:, 0]) > 0):
        raise AssertionError('Invalid simulator time series')
    start = PROFILES[profile]['start']
    grid = start + np.arange(COUNT)*DT
    if not (0 <= d[0, 0]-grid[0] <= PROFILES[profile]['step']*1.1 and d[-1, 0] >= grid[-1]-1e-12):
        raise AssertionError('Incomplete transient window')
    u = np.column_stack([np.interp(grid, d[:, 0], d[:, i]) for i in range(1, 6)])
    spectrum = 2*np.abs(np.fft.rfft(u-u.mean(axis=0), axis=0))/COUNT
    freq = np.fft.rfftfreq(COUNT, DT)
    active = [name for name in STATIONS if s['A_'+name] > 0]
    audio_frequencies = sorted(set([s['FM_'+station]*h for h in range(1, 6)] + [s['FM_'+n] for n in STATIONS]))
    rf_lines = sorted(set(f for n in active for f in (s['FC_'+n]-s['FM_'+n], s['FC_'+n], s['FC_'+n]+s['FM_'+n])))
    if_lines = sorted(set(abs(s['FLO']-f) for f in rf_lines))
    all_lines = rf_lines + if_lines + audio_frequencies + [s['FLO'], 455000]
    if not all(np.isclose(f*DURATION, round(f*DURATION), atol=1e-8, rtol=0) for f in all_lines):
        raise ValueError('Use frequencies on the 500 Hz grid for the 2 ms coherent experiment')
    fm = s['FM_'+station]
    wanted = float(spectrum[round(fm*DURATION), 4])
    reporting_floor = 1e-6
    ratio_valid = wanted >= reporting_floor
    harmonics = [spectrum[round(fm*h*DURATION), 4] for h in range(2, 6)]
    fitted_audio = fit(d[:, 0], d[:, 5], sorted(set(audio_frequencies+[455000, s['FLO']])))[0]
    audio_fit = float(fitted_audio[sorted(set(audio_frequencies+[455000, s['FLO']])).index(fm)])
    mixer_projection = project_tone(d[:, 0], d[:, 2], 455000, start, DURATION)
    if_projection = project_tone(d[:, 0], d[:, 3], 455000, start, DURATION)
    line = round(455000*DURATION)
    error = lambda a, b: float(abs(20*np.log10(max(a, 1e-30)/max(b, 1e-30))))
    check = {'audio_fft_vs_fit_db': error(wanted, audio_fit) if ratio_valid else None,
             'mixer_if_fft_vs_integral_db': error(spectrum[line, 1], mixer_projection) if s['A_'+station] > 0 and s['LO_LEVEL'] > 0 else None,
             'filtered_if_fft_vs_integral_db': error(spectrum[line, 2], if_projection) if s['A_'+station] > 0 and s['LO_LEVEL'] > 0 else None}
    tones = []
    for n in active:
        fc, fmod = s['FC_'+n], s['FM_'+n]
        for kind, f in (('lower', fc-fmod), ('carrier', fc), ('upper', fc+fmod)):
            iff = abs(s['FLO']-f)
            inp = float(spectrum[round(f*DURATION), 0])
            mx = float(spectrum[round(iff*DURATION), 1])
            out = float(spectrum[round(iff*DURATION), 2])
            tones.append({'station': n.lower(), 'line': kind, 'rf_hz': f, 'if_hz': iff,
                          'input_peak_v': inp, 'mixer_peak_v': mx, 'if_peak_v': out,
                          'loaded_mixer_voltage_conversion_db': float(20*np.log10(max(mx, 1e-30)/inp))})
    audio = [{'frequency_hz': f, 'peak_v': float(spectrum[round(f*DURATION), 4]),
              'dbc': float(20*np.log10(max(spectrum[round(f*DURATION), 4], 1e-30)/wanted)) if ratio_valid else None}
             for f in audio_frequencies]
    bias = {}
    for i, node in enumerate(NODES[5:], start=6):
        mean = float(np.trapezoid(d[:, i], d[:, 0])/(d[-1, 0]-d[0, 0])) if hasattr(np, 'trapezoid') else float(np.trapz(d[:, i], d[:, 0])/(d[-1, 0]-d[0, 0]))
        bias[node] = {'min_v': float(d[:, i].min()), 'mean_v': mean, 'max_v': float(d[:, i].max())}
    trap = np.trapezoid if hasattr(np, 'trapezoid') else np.trapz
    result = {'profile': profile, 'parameters': p, 'signals': s, 'selected_station': station.lower(),
              'solver_options': ('Gear order <=2; ' if profile.startswith('gear') else 'trapezoidal; ') + (STRICT_OPTIONS.strip() if profile in STRICT_PROFILES else 'reltol=1e-3'),
              'provenance': provenance, 'audio_tone_hz': fm, 'audio_peak_v': wanted,
              'audio_dc_v': float(u[:, 4].mean()), 'audio_above_1uv_reporting_floor': ratio_valid,
              'harmonic_ratio_2_to_5_percent': float(np.linalg.norm(harmonics)/wanted*100) if ratio_valid else None,
              'mixer_if_peak_v': float(spectrum[line, 1]), 'filtered_if_peak_v': float(spectrum[line, 2]),
              'detector_drive_range_v': [float(d[:, 4].min()), float(d[:, 4].max())],
              'detector_drive_near_rail': bool(d[:, 4].min()<.05 or d[:, 4].max()>p['VDDVAL']-.05),
              'supply_average_a': float(-trap(d[:, -1], d[:, 0])/(d[-1, 0]-d[0, 0])),
              'audio_20khz_peak_v': float(spectrum[round(20000*DURATION), 4]),
              'audio_20khz_relative_db': float(20*np.log10(max(spectrum[round(20000*DURATION), 4], 1e-30)/wanted)) if ratio_valid else None,
              'rf_to_if_lines': tones, 'audio_lines': audio, 'bias_and_lo': bias,
              'checks': check, 'fft': {'duration_s': DURATION, 'samples': COUNT, 'bin_spacing_hz': 1/DURATION,
                                     'window': 'rectangular; DC removed; one-sided peak volts'}}
    result['numerical_checks_pass'] = all(v is None or v < .15 for v in check.values())
    band = (freq >= 500) & (freq <= 20000)
    result['audio_band_500_to_20000_hz'] = {
        'largest_bin_peak_v': float(spectrum[band, 4].max()),
        'largest_bin_hz': float(freq[band][np.argmax(spectrum[band, 4])]),
        'rms_v': float(np.linalg.norm(spectrum[band, 4])/np.sqrt(2)),
        'note': 'Deterministic transient bins, not a noise simulation or noise-floor estimate.',
    }
    result['audio_range_v'] = [float(d[:, 5].min()), float(d[:, 5].max())]
    return result, (freq, spectrum, grid, u)


def plots(name, r, arrays):
    out = OUT/name/r['profile']
    out.mkdir(parents=True, exist_ok=True)
    f, sp, t, u = arrays
    plt.rcParams.update({'svg.fonttype': 'none', 'svg.hashsalt': 'receiver-stage03'})
    fig, axes = plt.subplots(3, 1, figsize=(10, 10), layout='constrained')
    active_rf = [r['signals']['FC_'+n] for n in STATIONS if r['signals']['A_'+n]>0]
    active_rf = active_rf or [r['signals']['FC_'+r['selected_station'].upper()]]
    for ax, col, low, high, title in ((axes[0], 0, min(active_rf)-30000, max(active_rf)+30000, 'RF input (zoomed around applied carriers)'),
                                    (axes[1], 1, .35e6, 4.2e6, 'Loaded mixer output: conversion + feedthrough'),
                                    (axes[2], 2, .405e6, .505e6, 'Filtered IF')):
        mask = (f>=low)&(f<=high)
        ax.plot(f[mask]/1000, 20*np.log10(np.maximum(sp[mask, col]/1e-6, 1e-12)), lw=.8)
        ax.set(xlabel='Frequency (kHz)', ylabel='dB relative to 1 µV peak', title=title)
        ax.grid(alpha=.25)
    axes[2].axvspan(450, 460, color='green', alpha=.1)
    fig.savefig(out/'spectra.svg', metadata={'Date': None}); plt.close(fig)
    fig, axes = plt.subplots(2, 1, figsize=(10, 7), layout='constrained')
    # Show all 2 ms: this also contains integral cycles of the 2.5/3.5 kHz station tones.
    scale, unit = (1e6, 'µV') if np.ptp(u[:, 4]) < 1e-3 else (1e3, 'mV')
    axes[0].plot((t-t[0])*1000, (u[:, 4]-u[:, 4].mean())*scale, lw=.9)
    axes[0].set(xlabel='Time (ms)', ylabel=f'{unit}, DC removed', title=f"{name}: {r['audio_tone_hz']/1000:g} kHz audio bin, {r['audio_peak_v']*scale:.3g} {unit} peak")
    mask = (f>=500)&(f<=20000)
    axes[1].stem(f[mask]/1000, 20*np.log10(np.maximum(sp[mask, 4]/1e-6, 1e-12)), bottom=-100, basefmt=' ')
    axes[1].set(xlabel='Audio frequency (kHz)', ylabel='dB relative to 1 µV peak', ylim=(-70, 100))
    for ax in axes: ax.grid(alpha=.25)
    fig.savefig(out/'audio.svg', metadata={'Date': None}); plt.close(fig)
    for key in ('rf_to_if_lines', 'audio_lines'):
        if r[key]:
            with (out/(key+'.csv')).open('w', newline='') as stream:
                w = csv.DictWriter(stream, fieldnames=r[key][0].keys()); w.writeheader(); w.writerows(r[key])
    np.savetxt(out/'audio_spectrum.csv', np.column_stack((f[mask], sp[mask, 4])), delimiter=',',
               header='frequency_hz,audio_peak_v', comments='', fmt='%.10g')


def run(name, p, s, station, model, args, profile=None, corner='tt', make_plots=True):
    profile = profile or args.profile
    work, meta = execute(name, p, s, model, args, profile, corner)
    r, arrays = analyze(work, p, s, station, profile, meta)
    r['corner'] = corner
    dump(OUT/name/(profile+'.json'), r)
    if make_plots:
        plots(name, r, arrays)
    print(f"{name}/{profile}: mixer IF {r['mixer_if_peak_v']*1e6:.2f} µV; audio {r['audio_peak_v']*1000:.3f} mV; harmonic ratio {r['harmonic_ratio_2_to_5_percent']}; checks {r['checks']}", flush=True)
    if not r['numerical_checks_pass']:
        raise AssertionError(f'FFT/fit disagreement in {name}; inspect saved results before relying on them')
    return r


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw-models', type=Path)
    parser.add_argument('--pdk-library', type=Path)
    parser.add_argument('--ngspice', default=os.environ.get('NGSPICE', 'ngspice'))
    parser.add_argument('--xschem', default=os.environ.get('XSCHEM', 'xschem'))
    parser.add_argument('--case', choices=('single', 'three', 'no_rf', 'lo_off', 'image', 'band_low', 'band_high'), default='single')
    parser.add_argument('--station', choices=('low', 'wanted', 'high'), default='wanted')
    parser.add_argument('--profile', choices=PROFILES, default='quick')
    parser.add_argument('--reuse', action='store_true')
    parser.add_argument('--solver', choices=('auto','sparse','klu'), default='auto')
    parser.add_argument('--name', help='Name this result separately from other parameter experiments')
    parser.add_argument('--param', action='append', default=[], metavar='NAME=VALUE')
    parser.add_argument('--signal', action='append', default=[], metavar='NAME=VALUE')
    parser.add_argument('--corner', choices=('tt','ff','ss','sf','fs'), default='tt')
    parser.add_argument('--prepare-only', action='store_true')
    parser.add_argument('--netlist', action='store_true')
    parser.add_argument('--check-netlist', action='store_true')
    parser.add_argument('--timeout-seconds', type=float, default=0)
    a = parser.parse_args()
    if not np.isfinite(a.timeout_seconds) or a.timeout_seconds<0:
        parser.error('Timeout must be finite and >= 0')
    if a.netlist and a.check_netlist:
        parser.error('Choose --netlist or --check-netlist')
    if a.netlist or a.check_netlist:
        regenerate(a.xschem, a.check_netlist)
    p = json.loads((ROOT/f'config/{PREFIX}.json').read_text())
    base = json.loads((ROOT/'config/rf_signals.json').read_text())
    s = stimulus(a.case, a.station, base)
    for item in a.param:
        k,v=item.split('=',1)
        if k not in p: parser.error('Unknown parameter '+k)
        p[k]=float(v)
    for item in a.signal:
        k,v=item.split('=',1)
        if k not in s: parser.error('Unknown signal '+k)
        s[k]=float(v)
    model = resolve_models(a.raw_models, a.pdk_library)
    prepared=includes(p, s, model, a.profile, corner=a.corner, gui=True)
    if a.solver!='sparse' and 'Compiled with KLU' in subprocess.check_output([a.ngspice,'--version'],text=True):
        prepared[PREFIX+'_params.inc'] += '.options klu\n'
    for name, text in prepared.items():
        (GUI/name).write_text(text)
    if a.prepare_only:
        print(f'Prepared RF GUI: LO {s["FLO"]/1000:g} kHz; selected {a.station}.')
        return
    run(a.name or a.case+'_'+a.station, p, s, a.station.upper(), model, a, corner=a.corner)


if __name__ == '__main__':
    main()
