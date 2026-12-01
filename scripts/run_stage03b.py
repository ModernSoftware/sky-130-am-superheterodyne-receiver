"""Stage 03b: one restored carrier control, direct IF path, external RF coupling."""
import run_stage03 as sim
from netlist_stage03b import regenerate

def configure():
 sim.PREFIX='stage03b'
 sim.BASE=sim.ROOT/'xschem/simulation/receiver_stage03b_tb.spice'
 sim.OUT=sim.ROOT/'docs/stage03/rework/receiver'
 sim.WORK=sim.ROOT/'build/stage03b'
 sim.NODES[3]='xic1.xcore.xif.det_in'
 sim.VECTORS=' '.join(f'v({n})' for n in sim.NODES)+' i(VSUPPLY)'
 sim.regenerate=regenerate
 return sim
if __name__=='__main__':configure().main()
