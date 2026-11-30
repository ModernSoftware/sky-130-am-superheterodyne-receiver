"""White-background SVG views of the Stage 02 Xschem hierarchy."""
import argparse
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIEWS = {
    'receiver_board': ('receiver_rf_tb', (-100, -360, 2350, 1450)),
    'chip_hierarchy': ('receiver_rf_chip', (-50, -380, 1300, 1040)),
    'signal_chain': ('receiver_rf_core', (-50, -360, 1400, 1080)),
    'mos_mixer': ('rf_mixer', (-100, -660, 2650, 1230)),
    'lo_buffer': ('lo_buffer', (-50, -260, 620, 250)),
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--xschem', default=os.environ.get('XSCHEM', 'xschem'))
    a = p.parse_args()
    out = ROOT/'docs/stage02/schematics'
    out.mkdir(parents=True, exist_ok=True)
    for name, (drawing, bounds) in VIEWS.items():
        target = out/(name+'.svg')
        command = f'xschem print svg {{{target}}} 2400 1800 ' + ' '.join(map(str, bounds))
        subprocess.run([a.xschem, '--rcfile', str(ROOT/'xschem/xschemrc'), '-x', '-q', '-r',
                        '--tcl', 'set dark_colorscheme 0', '--command', command,
                        str(ROOT/'xschem'/(drawing+'.sch'))], check=True, timeout=60)
        if not target.exists():
            raise RuntimeError(f'Xschem did not produce {target}')
        print(target.relative_to(ROOT))


if __name__ == '__main__':
    main()
