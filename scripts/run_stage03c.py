"""Stage 03c: isolated IF path, one restored carrier control, external RF coupling."""
import run_stage03 as sim
from netlist_stage03c import regenerate

def configure():
 sim.PREFIX='stage03c'
 sim.BASE=sim.ROOT/'xschem/simulation/receiver_stage03c_tb.spice'
 sim.OUT=sim.ROOT/'docs/stage03/rework/isolated_receiver'
 sim.WORK=sim.ROOT/'build/stage03c'
 sim.NODES[3]='xic1.xcore.xif.isolated'
 sim.VECTORS=' '.join(f'v({n})' for n in sim.NODES)+' i(VSUPPLY)'
 sim.regenerate=regenerate
 return sim
if __name__=='__main__':configure().main()
