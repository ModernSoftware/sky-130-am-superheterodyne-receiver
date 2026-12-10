"""Regenerate/check the current-biased Stage 03d Xschem hierarchy."""
import argparse,os
from functools import partial
from netlist_stage03 import regenerate as base_regenerate
regenerate=partial(base_regenerate,stage='stage03d')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--xschem',default=os.environ.get('XSCHEM','xschem'));p.add_argument('--check',action='store_true');a=p.parse_args();regenerate(a.xschem,a.check)
