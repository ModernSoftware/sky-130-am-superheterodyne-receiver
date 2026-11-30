"""Fetch the unmodified, pinned upstream core MOS models (not a layout PDK)."""
import argparse
import subprocess
from pathlib import Path

MODEL_COMMIT = "f62031a1be9aefe902d6d54cddd6f59b57627436"
MODEL_URL = "https://github.com/google/skywater-pdk-libs-sky130_fd_pr.git"
ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=ROOT / "_deps/sky130_fd_pr")
    args = parser.parse_args()
    dest = args.destination.resolve()
    if dest.exists():
        actual = subprocess.check_output(["git", "-C", str(dest), "rev-parse", "HEAD"], text=True).strip()
        if actual != MODEL_COMMIT:
            raise SystemExit(f"Existing checkout is {actual}; expected {MODEL_COMMIT}. Refusing to change it.")
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", str(dest)], check=True)
        subprocess.run(["git", "-C", str(dest), "fetch", "--depth=1", MODEL_URL, MODEL_COMMIT], check=True)
        subprocess.run(["git", "-C", str(dest), "checkout", "--detach", "FETCH_HEAD"], check=True)
    print(f"Models: {dest}\nCommit: {MODEL_COMMIT}")


if __name__ == "__main__":
    main()
