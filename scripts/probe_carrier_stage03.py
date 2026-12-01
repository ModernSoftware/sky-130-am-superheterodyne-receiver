"""Isolated netlist experiments for the unresolved Stage 03 carrier path.

Does not edit the Xschem design. Full runs use the regular 2 ms analysis;
--short records only a 200–400 us diagnostic and is not an acceptance test.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
import run_stage03 as sim


def candidate(text, variant):
    if variant == 'current':
        return text
    start = text.index('.subckt carrier_limiter_s3')
    start = text.index('\n', start)+1
    stop = text.index('.ends', start)
    body = text[start:stop]
    if body.count('XL2 FIRST OUT VDD VGND lo_buffer') != 1:
        raise ValueError('Carrier topology changed; review the diagnostic transformation')
    body = re.sub(r'\bFIRST\b', 'pre', body)
    if variant == 'skew4':
        body = body.replace('XL2 pre OUT VDD VGND lo_buffer', 'XL2 pre OUT VDD VGND skew_buffer')
    text = text[:start]+body+'XL3 OUT FIRST VDD VGND lo_buffer\n'+text[stop:]
    if variant == 'skew4':
        start = text.index('.subckt lo_buffer')
        stop = text.index('.ends', start)+len('.ends')
        skew = text[start:stop].replace('.subckt lo_buffer', '.subckt skew_buffer').replace('WLOP', '4')
        text = text.replace('\n.end\n', '\n'+skew+'\n.end\n')
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--variant', choices=('current', 'third', 'skew4'), default='current')
    ap.add_argument('--case', choices=('single', 'no_rf', 'lo_off'), default='no_rf')
    ap.add_argument('--short', action='store_true')
    ap.add_argument('--raw-models', type=Path)
    ap.add_argument('--pdk-library', type=Path)
    ap.add_argument('--ngspice', default='ngspice')
    ap.add_argument('--corner', choices=('tt', 'ff', 'ss', 'sf', 'fs'), default='tt')
    ap.add_argument('--param', action='append', default=[])
    ap.add_argument('--name', required=True, help='Distinct name; preserve prior diagnostic results')
    ap.add_argument('--profile', choices=sim.PROFILES, default='precision')
    ap.add_argument('--solver', choices=('auto', 'klu', 'sparse'), default='auto')
    ap.add_argument('--reuse', action='store_true')
    ap.add_argument('--timeout-seconds', type=float, default=0)
    args = ap.parse_args()
    p = json.loads((sim.ROOT/'config/stage03.json').read_text())
    signals = sim.stimulus(args.case, 'wanted', json.loads((sim.ROOT/'config/rf_signals.json').read_text()))
    for item in args.param:
        k, v = item.split('=', 1)
        if k not in p:
            ap.error('Unknown parameter '+k)
        p[k] = float(v)
    model = sim.resolve_models(args.raw_models, args.pdk_library)
    netlist = candidate(sim.BASE.read_text(), args.variant)
    work = sim.ROOT/'build/stage03_carrier_probes'/args.name
    out = sim.ROOT/'docs/stage03/diagnostics/carrier_probes'/args.name
    work.mkdir(parents=True, exist_ok=True)
    source = work/'candidate.spice'
    source.write_text(netlist)
    sim.BASE = source
    sim.WORK = work
    sim.OUT = out
    if not args.short:
        sim.run(args.case, p, signals, 'WANTED', model, args, corner=args.corner)
        return
    # Fixed, explicitly short diagnostic: do not feed it to the full-run summarizer.
    signals['FM_WANTED'] = 10000
    files = sim.includes(p, signals, model, 'precision', args.corner)
    executable = shutil.which(args.ngspice)
    if executable is None:
        raise FileNotFoundError(args.ngspice)
    executable = str(Path(executable).resolve())
    version = subprocess.check_output([executable, '--version'], text=True)
    use_klu = args.solver != 'sparse' and 'Compiled with KLU' in version
    if args.solver == 'klu' and not use_klu:
        raise RuntimeError('This ngspice build does not advertise KLU support')
    if use_klu:
        files['stage03_params.inc'] += '.options klu\n'
    files['circuit.spice'] = netlist
    files['stage03_control.inc'] = sim.control(f'save {sim.VECTORS}\ntran 10n 400u 200u 20n\nwrdata time.dat {sim.VECTORS}')
    for name, text in files.items():
        (work/name).write_text(text)
    (work/'time.dat').unlink(missing_ok=True)
    start = time.monotonic()
    rc, log = sim.run_logged([executable, '-b', 'circuit.spice'], work, timeout=args.timeout_seconds, stop_time=.0004)
    valid = not(rc or re.search(sim.BAD, log))
    result = {'variant': args.variant, 'case': args.case, 'parameters': p, 'signals': signals, 'corner': args.corner,
              'valid_simulator_exit': valid, 'elapsed_seconds': time.monotonic()-start,
              'netlist_sha256': hashlib.sha256(netlist.encode()).hexdigest(),
              'model_provenance': {k:v for k,v in model.items() if k != 'path'} | sim.passives_stage03.provenance(model),
              'scope': 'Short 200–400 us diagnostic, 10 kHz tone; not an audio-band qualification or full settling test.'}
    if valid:
        d = np.loadtxt(work/'time.dat', skiprows=1)
        result['ranges'] = {node:[float(d[:, i].min()),float(d[:, i].max())] for i,node in enumerate(sim.NODES, 1)}
    sim.dump(out/'short.json', result)
    print(json.dumps(result, indent=2))
    if not valid:
        raise RuntimeError('Invalid simulator run; inspect '+str(work/'ngspice.log'))


if __name__ == '__main__':
    main()
