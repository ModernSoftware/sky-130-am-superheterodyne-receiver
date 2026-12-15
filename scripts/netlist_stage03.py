"""Regenerate/check the receiver's SPICE from the editable Xschem hierarchy."""
import argparse
import difflib
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def normalize(text):
    """Keep filenames but remove machine-specific directories in Xschem comments."""
    return re.sub(r'(?m)^(\*\* (?:sch|sym)_path: ).*[/\\]([^/\\\n]+)$', r'\1\2', text)


def logical_netlist(text):
    """Compare Xschem instance cards independently of its line-wrap column."""
    # Only join explicit "+ " continuations on X cards. Keep directives,
    # comments, expressions and pin order intact. Never rewrite simulator input.
    lines = []
    control = False
    for line in normalize(text).splitlines():
        command = line.strip().lower()
        if command == ".control":
            control = True
        elif command == ".endc":
            control = False
        if (not control and line.startswith("+ ") and lines and lines[-1].startswith("X")
                and not any(marker in lines[-1] for marker in ("$", ";", "//"))):
            lines[-1] += line[1:]
        else:
            lines.append(line)
    return "\n".join(lines)


def check_agreement(dest, generated):
    expected = logical_netlist(dest.read_text())
    actual = logical_netlist(generated.read_text())
    if expected != actual:
        # Xschem can reuse the -N filename when netlisting a child sheet.
        def top(text):
            match = re.search(r"(?m)^\*\*\.subckt\s+(\S+)", text)
            return match[1] if match else None

        want, got = top(expected), top(actual)
        if want and got and want != got:
            raise AssertionError(
                f"Wrong top sheet in {generated.name}. Found {got}.sch, expected {want}.sch. "
                f"Return to {want}.sch in Xschem, then netlist and simulate from there. "
                "A new netlist alone cannot validate an older waveform.")
        diff = difflib.unified_diff(expected.splitlines(), actual.splitlines(),
                                    fromfile=str(dest), tofile=str(generated), n=2, lineterm="")
        raise AssertionError(f"Schematic/SPICE drift in {dest.name}\n" + "\n".join(diff))


def regenerate(xschem="xschem", check=False, stage="stage03"):
    work = ROOT / f"build/netlist-{stage}"
    work.mkdir(parents=True, exist_ok=True)
    generated = work / f"receiver_{stage}_tb.spice"
    dest = ROOT / "xschem/simulation" / generated.name
    generated.unlink(missing_ok=True)
    result = subprocess.run(
        [xschem, "-x", "-q", "-r", "-n", "-s", "--rcfile", str(ROOT / "xschem/xschemrc"),
         "-o", str(work), "-N", generated.name, str(ROOT / f"xschem/receiver_{stage}_tb.sch")],
        capture_output=True, text=True, timeout=60)
    log = result.stdout + result.stderr
    (work / "xschem.log").write_text(log)
    if (result.returncode or not generated.is_file()
            or re.search(r"(?im)error:|missing fields|undriven node|warning: open net", log)):
        raise RuntimeError(f"Netlisting failed: {work}/xschem.log")
    if check:
        check_agreement(dest, generated)
        print("Xschem/netlist agreement checked.")
    else:
        dest.write_text(normalize(generated.read_text()))
        print(f"{dest.name} regenerated.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xschem", default=os.environ.get("XSCHEM", "xschem"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    regenerate(args.xschem, args.check)
