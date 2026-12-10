"""Stage 03d: current-biased IF stages; preserve Stage 03c as the reference."""
import run_stage03 as sim
from netlist_stage03d import regenerate
_BASE_INCLUDES=sim.includes
_BASE_ANALYZE=sim.analyze

def configure():
 sim.PREFIX='stage03d'
 sim.BASE=sim.ROOT/'xschem/simulation/receiver_stage03d_tb.spice'
 sim.OUT=sim.ROOT/'docs/stage03/bias/receiver_link100p'
 sim.WORK=sim.ROOT/'build/stage03d_link100p'
 sim.NODES[3]='xic1.xcore.xif.isolated'
 sim.VECTORS=' '.join(f'v({n})' for n in sim.NODES)+' i(VSUPPLY)'
 sim.PROFILES['audit']={'step':10e-9,'start':.0005}
 sim.PROFILES['accurate']={'step':5e-9,'start':.0005}
 def includes(p,s,model,profile,corner='tt',gui=False):
  files=_BASE_INCLUDES(p,s,model,profile,corner,gui)
  files['.spiceinit']+='set num_threads=1\n'
  if profile=='audit':files['stage03d_params.inc']+='.options reltol=1e-4 vntol=1e-7 abstol=1e-13 chgtol=1e-14\n'
  if profile=='accurate':files['stage03d_params.inc']+='.options reltol=3e-5 vntol=3e-8 abstol=3e-14 chgtol=1e-14\n'
  return files
 sim.includes=includes
 def analyze(*args,**kwargs):
  result,arrays=_BASE_ANALYZE(*args,**kwargs)
  if result['profile']=='audit':result['solver_options']='trapezoidal; reltol=1e-4 vntol=1e-7 abstol=1e-13 chgtol=1e-14; maxstep=10ns'
  if result['profile']=='accurate':result['solver_options']='trapezoidal; reltol=3e-5 vntol=3e-8 abstol=3e-14 chgtol=1e-14; maxstep=5ns'
  result['model_evaluation_threads']=1
  result['external_link_cap_f']=result['parameters'].get('CLINKVAL',result['parameters']['CBLOCK'])
  return result,arrays
 sim.analyze=analyze
 sim.regenerate=regenerate
 return sim
if __name__=='__main__':configure().main()
