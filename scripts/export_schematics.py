"""Export the editable drawings as white-background SVGs (requires Xschem)."""
import argparse
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIEWS = {
    "receiver_board": ("receiver_tb", (-100, -360, 2300, 1450)),
    "chip_hierarchy": ("receiver_chip", (-50, -380, 1300, 1040)),
    "silicon_core": ("receiver_core", (-30, -450, 2020, 860)),
    "envelope_detector": ("envelope_detector", (-20, -300, 1550, 450)),
    "transformer_windings": ("can_42if104", (-100, -330, 1400, 1000)),
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--xschem", default=os.environ.get("XSCHEM", "xschem"))
    a = p.parse_args()
    out = ROOT / "docs/schematics"
    out.mkdir(parents=True, exist_ok=True)
    for name, (drawing, bounds) in VIEWS.items():
        target = out / (name + ".svg")
        command = f"xschem print svg {{{target}}} 2200 1800 " + " ".join(map(str, bounds))
        subprocess.run(
            [a.xschem, "--rcfile", str(ROOT / "xschem/xschemrc"), "-x", "-q", "-r",
             "--tcl", "set dark_colorscheme 0", "--command", command,
             str(ROOT / "xschem" / (drawing + ".sch"))], check=True, timeout=60,
        )
        if not target.exists():
            raise RuntimeError(f"Xschem did not produce {target}")
        print(target.relative_to(ROOT))


if __name__ == "__main__":
    main()
