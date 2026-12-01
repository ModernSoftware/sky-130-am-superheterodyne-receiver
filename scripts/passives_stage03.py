"""Stage 03 SKY130 MIM and high-sheet-resistance poly model support.

Only the upstream fallback needs these includes. An installed PDK library
already supplies its own passive corners and model preparation.
"""
from pathlib import Path
import hashlib

FILES = [
 'models/r+c/res_typical__cap_typical.spice',
 'models/r+c/res_typical__cap_typical__lin.spice',
 'models/sky130_fd_pr__model__r+c.model.spice',
 'cells/res_xhigh_po/sky130_fd_pr__res_xhigh_po__base.model.spice',
 'cells/res_xhigh_po/sky130_fd_pr__res_xhigh_po_0p35.model.spice',
 'cells/cap_mim_m3/sky130_fd_pr__cap_mim_m3_1.model.spice',
]

def include_text(source):
 if source['kind']=='installed':return ''
 path=Path(source['path'])
 # Read the upstream interconnect constants, stopping before unrelated device models.
 constants=(path/FILES[2]).read_text().split('.include',1)[0]
 text='* Stage 03: typical R/C process, explicit zero mismatch (not a Monte Carlo run).\n'
 text+=''.join(f'.include "{path/f}"\n' for f in FILES[:2])
 text+=constants+'\n'
 text+=''.join(f'.include "{path/f}"\n' for f in FILES[3:])
 text+='.param sky130_fd_pr__res_high_po__slope_spectre=0 sky130_fd_pr__res_high_po__con_slope_spectre=0\n'
 return text

def provenance(source):
 if source['kind']=='installed':return {'passives':'installed PDK library; corner follows its definitions'}
 path=Path(source['path'])
 return {'passives':'upstream SKY130 MIM m3 and xhigh poly; typical R/C, zero mismatch',
         'passive_model_sha256':{f:hashlib.sha256((path/f).read_bytes()).hexdigest() for f in FILES}}

# Parameterized geometry wrappers: VALUE denotes the requested nominal R or C.
# The PDK models, rather than ideal R/C elements, determine simulated behavior.
WRAPPERS = '''
.subckt stage03_res A B SUB RVAL=100k
.param RW=.35 RCON={-46.62/RW/RW+331.73/RW+20.576}
.param LENGTH={(RVAL-RCON)*RW/2000}
XR A B SUB sky130_fd_pr__res_xhigh_po_0p35 l={LENGTH}
.ends stage03_res
.subckt stage03_cap A B CVAL=1p
.param SIDE={(sqrt((.76e-15)^2+8e-15*CVAL)-.76e-15)/4e-15+.025}
XC A B sky130_fd_pr__cap_mim_m3_1 w={SIDE} l={SIDE}
.ends stage03_cap
'''
