"""Regenerate/check the isolated Stage 03c Xschem hierarchy."""
import argparse
from functools import partial
from netlist_stage03 import regenerate as base_regenerate
regenerate=partial(base_regenerate,stage='stage03c')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--xschem',default='xschem');p.add_argument('--check',action='store_true');a=p.parse_args();regenerate(a.xschem,a.check)
