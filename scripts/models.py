"""Generate runtime includes for either an installed PDK or upstream core MOS models."""
import hashlib
import os
import subprocess
from pathlib import Path
from fetch_models import MODEL_COMMIT, ROOT

CORNERS = ("tt", "ss", "ff", "sf", "fs")


def resolve_models(raw=None, library=None):
    if raw and library:
        raise ValueError("Select --raw-models OR --pdk-library, not both")
    if not raw and not library and os.environ.get("PDK_ROOT"):
        library = Path(os.environ["PDK_ROOT"]) / "sky130A/libs.tech/ngspice/sky130.lib.spice"
    if library:
        path = Path(library).expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError(path)
        return {"kind": "installed", "path": str(path), "library_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    path = Path(raw or ROOT / "_deps/sky130_fd_pr").expanduser().resolve()
    if not path.is_dir():
        raise FileNotFoundError("Run python scripts/fetch_models.py first, or specify --pdk-library PATH.")
    sha = subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"], text=True).strip()
    if sha != MODEL_COMMIT:
        raise ValueError(f"Raw model revision {sha} differs from the pinned {MODEL_COMMIT}")
    dirty = subprocess.check_output(["git", "-C", str(path), "status", "--porcelain", "--untracked-files=no"], text=True)
    if dirty.strip():
        raise ValueError("Raw model checkout has modified tracked files; use unmodified upstream models.")
    return {"kind": "upstream_core_mos_only", "path": str(path), "commit": sha}


def include_text(source, corner):
    if corner not in CORNERS:
        raise ValueError(corner)
    path = Path(source["path"])
    if source["kind"] == "installed":
        return f'.lib "{path}" {corner}\n'
    lines = ["* Unmodified upstream 1.8 V core MOS subset; see models/README.md", ".option scale=1u",
             f'.include "{path}/models/parameters/lod.spice"']
    for device in ("nfet_01v8", "pfet_01v8"):
        # Exactly the zero defaults defined by upstream models/all.spice.
        lines.append(f".param sky130_fd_pr__{device}__dlc_rotweak=0")
        for suffix in (f"{corner}.corner.spice", "mismatch.corner.spice"):
            file = path / f"cells/{device}/sky130_fd_pr__{device}__{suffix}"
            if not file.is_file():
                raise FileNotFoundError(file)
            lines.append(f'.include "{file}"')
    return "\n".join(lines) + "\n"
