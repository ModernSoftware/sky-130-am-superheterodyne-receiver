"""Build the 05F listening examples. The speech path is a separate approximation."""
import argparse
import base64
import json
import os
from pathlib import Path
import re
import subprocess
import wave

import numpy as np

import review_stage05f as review
from run_stage05f import ROOT, sim

RATE = 48000
WORK = ROOT / 'build/stage05f/listen'
PUBLIC = ROOT / 'docs/listen'
OFFSETS = np.arange(-20000, 20001, 25)
AF = np.arange(0, 20001, 25)


def run_spice(folder, files, ngspice, outputs):
    folder.mkdir(parents=True, exist_ok=True)
    for name, body in files.items():
        (folder / name).write_text(body)
    for name in outputs:
        (folder / name).unlink(missing_ok=True)
    log = folder / 'ngspice.log'
    with log.open('w') as out:
        result = subprocess.run([ngspice, '-b', 'circuit.spice'], cwd=folder, stdout=out,
                                stderr=subprocess.STDOUT, timeout=180)
    if (result.returncode or re.search(sim.bench.BAD, log.read_text(errors='replace'))
            or not all((folder / f).is_file() for f in outputs)):
        raise RuntimeError(f'Check {log}')


def response(args, folder, record):
    """Three linear probes of the locked circuit. No switched frequency translation in AC."""
    options = sim.arguments(['--trial-filter'])
    options.raw_models, options.pdk_library = args.raw_models, args.pdk_library
    p, _, _, _, files, _, _ = sim.setup(options)
    if p != record['params']:
        raise ValueError('Use the nominal 05F board')
    text = files['circuit.spice']
    changes = {
        r'^VSUPPLY .*': 'VSUPPLY vdd 0 {VDDVAL}',
        r'^BSTIM .*\n\+ .*': 'VEMF src 0 DC 0 AC 1',
        r'^XOSC TANK .*': 'VLO lo_drive VGND 0',
        r'^XMIX RF_IN .*': ('XMIX RF_IN lo_drive dummy VDD VGND rf_mixer_s3b\n'
                            'CLOAD dummy VGND {CINT}\n'
                            'VIF probe VGND DC 0 AC 0\nRIF probe mix_out {RMIX}'),
        r'^XRLP1 lp1 raw .*': 'IPAD VGND raw DC 0 AC 0\n' + r'\g<0>',
    }
    for pattern, new in changes.items():
        text, count = re.subn(pattern, new, text, flags=re.M)
        if count != 1:
            raise ValueError('Unexpected deck at ' + pattern)
    files['circuit.spice'] = text
    files['stage05e_control.inc'] = sim.bench.control("""ac lin 1601 980k 1020k
wrdata rf.dat v(xic1.rf_in)
alter @vemf[acmag] = 0
alter @v.xic1.xcore.vif[acmag] = 1
ac lin 1601 435k 475k
wrdata if.dat v(xic1.xcore.xif.isolated)
alter @v.xic1.xcore.vif[acmag] = 0
alter @i.xic1.xcore.xif.xdet.ipad[acmag] = 1
ac lin 801 0.01 20k
wrdata af.dat v(audio) v(xlp.mid) v(filtered)""")
    run_spice(folder, files, args.ngspice, ['rf.dat', 'if.dat', 'af.dat'])

    def read(name, grid, cols):
        raw = np.loadtxt(folder / (name + '.dat'), skiprows=1)
        if (raw.shape != (len(grid), cols*2+1) or not np.isfinite(raw).all()
                or not np.allclose(raw[:, 0], grid, atol=.011, rtol=0)):
            raise ValueError('Incomplete ' + name + ' sweep')
        return raw[:, 1::2] + 1j*raw[:, 2::2]

    rf = read('rf', 1e6+OFFSETS, 1)[:, 0]
    iff = read('if', 455e3+OFFSETS, 1)[:, 0]
    af = read('af', AF, 3)
    if min(abs(rf[len(rf)//2]), abs(iff[len(iff)//2]), abs(af[40, 0])) < 1:
        raise ValueError('Probe did not see gain')
    return rf, iff, af


def fade(y, length=.025):
    y = y.copy()
    n = min(round(length*RATE), len(y)//2)
    ramp = np.sin(np.linspace(0, np.pi/2, n))**2
    y[:n] *= ramp
    y[-n:] *= ramp[::-1]
    return y


def bin_audio(a):
    """Exactly 1000 repeats of the saved 2 ms period, preserving all relative phases."""
    peaks, phase = [np.asarray(a[k+'_500hz_to_20khz']) for k in ('peaks_v', 'phase_rad')]
    if (peaks.shape != (40,) or phase.shape != (40,) or np.any(peaks < 0)
            or not np.isfinite(peaks + phase).all()):
        raise ValueError('Expected 40 finite complex bins')
    n = RATE//500
    bins = np.zeros(n//2+1, dtype=complex)
    bins[1:41] = n/2 * peaks * np.exp(1j*phase)
    return np.tile(np.fft.irfft(bins), 1000)


def sound(source, voice='slt'):
    if isinstance(source, Path):
        inputs = ['-i', str(source.resolve()), '-t', '12']
    else:
        inputs = ['-f', 'lavfi', '-i', f"flite=text='{source}':voice={voice}"]
    raw = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', *inputs,
                                   '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'])
    y = np.frombuffer(raw, dtype='<f4').astype(float)
    if not np.isfinite(y).all() or len(y) < RATE//10 or np.std(y) < 1e-6:
        raise ValueError('Expected audible input')
    y -= y.mean()
    live = np.flatnonzero(abs(y) > .005*max(abs(y)))
    if live[-1] - live[0] < RATE//25:
        raise ValueError('Expected at least 40 ms of non-silent audio')
    return fade(y[live[0]:live[-1]+1], .006)


def speech_pad(audio, response, record):
    """Two AM carriers in a complex envelope. High-side mixing reverses the offsets."""
    rf, iff, af = response
    # Guard the phrase against circular wrap and put the carriers on FFT bins.
    n = (len(audio)//RATE + 2)*RATE
    x = np.zeros(n)
    x[RATE//4:RATE//4+len(audio)] = audio
    f = np.fft.fftfreq(n, 1/RATE)
    # Smooth 4–4.5 kHz rolloff before AM. Do not remove the adjacent channel.
    band = np.cos(np.clip((abs(f)-4000) / 500, 0, 1)*np.pi/2)**2
    x = np.fft.ifft(np.fft.fft(x)*band).real
    if not np.isfinite(x).all() or np.max(np.abs(x)) < 1e-8:
        raise ValueError('No signal in the AM voice band')
    x /= np.max(np.abs(x))
    t = np.arange(n)/RATE
    s = record['signals']
    spacing = s['FC_HIGH'] - s['FC_WANTED']
    neighbor = (1+s['M_HIGH']*np.cos(2*np.pi*s['FM_HIGH']*t))*np.exp(2j*np.pi*spacing*t)
    incoming = 1 + s['M_WANTED']*x + neighbor*(s['A_HIGH']/s['A_WANTED'])
    h = np.interp(f, OFFSETS, rf, left=0, right=0) / rf[len(OFFSETS)//2]
    gate = np.fft.ifft(np.fft.fft(incoming)*h)
    h = np.interp(f, OFFSETS, iff, left=0, right=0) / iff[len(OFFSETS)//2]
    isolated = np.fft.ifft(np.fft.fft(gate.conj())*h)
    # Limit/multiply under ideal phase tracking. No compression or AGC dynamics.
    recovered = np.abs(isolated)
    recovered -= recovered.mean()
    pad_tf = np.interp(np.fft.rfftfreq(n, 1/RATE), AF, af[:, 0], right=0)
    pad_tf /= abs(af[np.searchsorted(AF, 1000), 0])
    pad = np.fft.irfft(np.fft.rfft(recovered) * pad_tf)
    # Only use the saved pad tone to set the illustrative absolute level.
    scale = record['raw_audio']['stations']['WANTED']['audio_peak_v']
    window = slice(RATE//5, RATE//4 + len(audio) + RATE//20)
    return x[window]*scale, pad[window]*scale/s['M_WANTED']


def board_replay(pad, record, folder, ngspice):
    """Feed the actual pad time series to the two linear Xschem follower sections."""
    deck = (sim.bench.GUI/'receiver_stage05b_replay_tb.spice').read_text()
    driver = ('Aplay %v[audio] station\n.model station filesource(file="station.txt" '
              'amploffset=[0] amplscale=[1] amplstep=false)')
    deck, count = re.subn(r'^BREPLAY .*', driver, deck, flags=re.M)
    if count != 1:
        raise ValueError('Expected the audio replay source')
    p = record['params']
    bias = record['raw_audio']['audio_dc_v']
    # Oversample to minimize linear-interpolation loss in the 10 kHz beat.
    m = 4
    bins = np.fft.rfft(pad)
    if len(pad) % 2 == 0:
        bins[-1] *= .5
    v = np.fft.irfft(bins, n=len(pad)*m)*m
    folder.mkdir(parents=True, exist_ok=True)
    np.savetxt(folder/'station.txt', np.column_stack((np.arange(len(v))/(RATE*m), v+bias)),
               fmt='%.14g')
    dt = 1/RATE
    control = sim.bench.control(f"""save v(xlp.mid) v(filtered)
tran {dt:.16g} {len(pad)*dt:.16g} 0 {dt/m:.16g}
linearize v(xlp.mid) v(filtered)
wrdata board.dat v(xlp.mid) v(filtered)""")
    files = {'circuit.spice': deck, '.spiceinit': 'set num_threads=1\n',
             'stage05b_replay.inc': sim.bench.parameters(p) + control}
    run_spice(folder, files, ngspice, ['board.dat'])
    dat = np.loadtxt(folder/'board.dat', skiprows=1)
    if (dat.ndim != 2 or dat.shape[1] != 3 or len(dat) < len(pad) or not np.isfinite(dat).all()
            or not np.allclose(dat[:len(pad), 0], np.arange(len(pad))/RATE, rtol=0, atol=1e-8)):
        raise ValueError('Incomplete board replay')
    return [y-y.mean() for y in dat[:len(pad), 1:].T]


# This is also the transcript in the listening player.
TONES = [
    ('source', None, None, 'Original tone',
     'Start at low volume. This is the original audio. One kilohertz.'),
    ('nominal', 'nominal', 'audio', 'One station',
     'Here is the recovered tone, with no other station on the air.'),
    ('plus10-pad', 'plus10', 'raw_audio', 'Audio pad',
     'Now a second station is ten kilohertz away. Listen for the high whistle before filtering.'),
    ('plus10-out', 'plus10', 'audio', 'Filtered output',
     'The same signal, after the board filter.'),
    ('plus9-pad', 'plus9', 'raw_audio', 'Audio pad',
     'Nine kilohertz apart. Listen for a lower whistle at five point five kilohertz.'),
    ('plus9-out', 'plus9', 'audio', 'Filtered output',
     'Here it is after filtering.'),
    ('hot9', 'hot9', 'audio', 'Stronger neighbor',
     'Now the neighbor is twenty decibels stronger. Its tone wins, even after filtering.'),
]
SPEECH = [
    ('voice-source', 'Original voice',
     'For speech we use a faster radio model. Here is the original voice.'),
    ('voice-pad', 'Audio pad',
     'The demodulated voice, with a station ten kilohertz away.'),
    ('voice-a', 'First filter',
     'After the first filter section.'),
    ('voice-out', 'Final output',
     'And finally, after both sections.'),
]
STATION_ID = 'This is Modern Software Radio. One megahertz, on the A M dial.'


def tone_set(records):
    clips = []
    for key, name, tap, title, line in TONES:
        info = dict(key=key, title=title, text=line)
        if name:
            a = records[name][tap]
            y = bin_audio(a)
            levels = a['peaks_v_500hz_to_20khz']
            i = max((i for i in range(len(levels)) if i != 1), key=levels.__getitem__)
            info.update(margin=round(20*np.log10(levels[1]/levels[i]), 2),
                        residual=(i+1)*500, mv=round(levels[1]*1000, 3),
                        beat=round(levels[19]*1e6, 2))
        else:
            peak = records['nominal']['audio']['stations']['WANTED']['audio_peak_v']
            y = peak*np.cos(2*np.pi*1000*np.arange(2*RATE)/RATE)
        clips.append((info, y))
    return clips


def speech_set(args, record):
    source = sound(args.input or STATION_ID, 'rms')
    h = response(args, WORK/'ac', record)
    x, pad = speech_pad(source, h, record)
    mid, out = board_replay(pad, record, WORK/'voice', args.ngspice)
    # Independently predict both board outputs using the loaded AC sweeps.
    f = np.fft.rfftfreq(len(pad), 1/RATE)
    clips = []
    for i, ((key, title, line), y) in enumerate(zip(SPEECH, (x, pad, mid, out))):
        info = dict(key=key, title=title, text=line)
        if i > 1:
            gain = h[2][:, i-1]/h[2][:, 0]
            spectrum = np.fft.rfft(pad) * np.interp(f, AF, gain, right=0)
            predicted = np.fft.irfft(spectrum, n=len(y))
            window = slice(RATE//50, -RATE//50)
            error = np.std((predicted-y)[window])/max(np.std(y[window]), 1e-15)
            print(f'{title}   transient vs AC, relative RMS difference {error:.3%}')
            if not np.isfinite(error) or error > .02:
                raise ValueError('Check the board waveform against the AC prediction')
        if i == 1:
            beat = abs(np.mean(y * np.exp(-2j*np.pi*10000*np.arange(len(y))/RATE)))
        if i > 1:
            now = abs(np.mean(y * np.exp(-2j*np.pi*10000*np.arange(len(y))/RATE)))
            info['reduction'] = round(20*np.log10(beat/now), 1)
        clips.append((info, y))
    return clips


def spectrum(y):
    """Average 40 ms Hann-window powers, then normalize to the strongest audio bin."""
    n = RATE//25
    windows = np.lib.stride_tricks.sliding_window_view(y, n)[::n//2]
    power = np.mean(abs(np.fft.rfft(windows * np.hanning(n)))**2, axis=0)[:481]
    db = 10*np.log10(np.maximum(power/max(power.max(), 1e-25), 1e-7))
    return np.round(db, 1).tolist()


def write_wave(path, y):
    if not np.isfinite(y).all() or np.max(abs(y)) >= 1:
        raise ValueError('Invalid or clipped waveform')
    with wave.open(str(path), 'wb') as file:
        file.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        file.writeframes(np.rint(y*32767).astype('<i2').tobytes())


def mixdown(groups):
    """Keep a common gain within each experiment. Index the sample-only intervals."""
    pieces, cues = [], []
    frame = 0

    def add(y):
        nonlocal frame
        pieces.append(y)
        frame += len(y)

    for clips, peak in groups:
        gain = peak/max(np.max(abs(y)) for _, y in clips)
        for info, values in clips:
            dry = fade(values*gain, .04)
            write_wave(WORK/(info['key']+'.wav'), dry)
            narration = sound(info['text'])
            narration *= min(.095/np.std(narration), .70/np.max(abs(narration)))
            cue = dict(info, start=frame/RATE, db=spectrum(values))
            add(np.zeros(RATE//8))
            add(narration)
            add(np.zeros(RATE//4))
            cue['clip'] = frame/RATE
            add(dry)
            cue['end'] = frame/RATE
            add(np.zeros(round(.38*RATE)))
            cues.append(cue)
    return np.concatenate(pieces), cues


def make_player(cues, mp3):
    template = Path(__file__).with_suffix('.html').read_text()
    player = template.replace('__CUES__', json.dumps(cues, separators=(',', ':')))
    return player.replace('__AUDIO__', base64.b64encode(mp3).decode('ascii'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument('--raw-models', type=Path)
    choice.add_argument('--pdk-library', type=Path)
    parser.add_argument('--ngspice', default=os.environ.get('NGSPICE', 'ngspice'))
    parser.add_argument('--input', type=Path, help='Replace the station ID with up to 12 s of local audio')
    parser.add_argument('--publish', action='store_true', help='Refresh the checked-in demo with the default ID')
    parser.add_argument('--tones-only', action='store_true', help='Only the seven tone WAVs. No ngspice or FFmpeg.')
    args = parser.parse_args()
    if args.publish and (args.input or args.tones_only):
        parser.error('Use the default station and all samples for --publish')
    if args.tones_only and args.input:
        parser.error('--input requires the speech simulation')
    WORK.mkdir(parents=True, exist_ok=True)
    _, records, _ = review.read()
    tones = tone_set(records)
    if args.tones_only:
        gain = .15/max(np.max(abs(y)) for _, y in tones)
        for info, y in tones:
            write_wave(WORK/(info['key']+'.wav'), fade(y*gain, .04))
    else:
        speech = speech_set(args, records['plus10'])
        tour, cues = mixdown([(tones, .15), (speech, .51)])
        write_wave(WORK/'tour.wav', tour)
        (WORK/'cues.json').write_text(json.dumps(cues, indent=2)+'\n')
        subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-i', WORK/'tour.wav',
                        '-c:a', 'libmp3lame', '-q:a', '2', '-ar', str(RATE),
                        '-metadata', 'title=AM receiver • Signal tour',
                        '-metadata', 'artist=Modern Software', WORK/'05f-tour.mp3'], check=True)
        print(f'Narrated tour   {len(tour)/RATE:.1f} seconds, {len(cues)} clips')
        mp3 = (WORK/'05f-tour.mp3').read_bytes()
        player = make_player(cues, mp3)
        (WORK/'radio.html').write_text(player, encoding='utf-8')
        if args.publish:
            PUBLIC.mkdir(parents=True, exist_ok=True)
            (PUBLIC/'radio.html').write_text(player, encoding='utf-8')
            (PUBLIC/'05f-tour.mp3').write_bytes(mp3)
    print(WORK)


if __name__ == '__main__':
    main()
