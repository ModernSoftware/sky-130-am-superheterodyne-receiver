"""Compare final-IF local loop estimates for external link-capacitor values.

This changes a board capacitor only in the diagnostic fixture. It does not
rewrite the Xschem design or qualify the complete receiver's stability.
"""
import argparse,os,re
from pathlib import Path
import loop_stage03d as loop

if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--raw-models',type=Path);ap.add_argument('--pdk-library',type=Path)
 ap.add_argument('--ngspice',default=os.environ.get('NGSPICE','ngspice'))
 ap.add_argument('--reuse',action='store_true');a=ap.parse_args()
 probe=loop.probe;base=probe.setup
 model=probe.s.resolve_models(a.raw_models,a.pdk_library);rows=[]
 for cap in (100e-9,10e-9,1e-9,330e-12,100e-12):
  def setup(*args,**kwargs):
   files,p=base(*args,**kwargs)
   files['circuit.spice'],n=re.subn(r'(?m)^CLINK net6 net7 .*$',f'CLINK net6 net7 {cap:.12g}',files['circuit.spice'])
   if n!=1:raise ValueError('Unexpected external link-capacitor topology')
   return files,p
  probe.setup=setup
  r=loop.measure(model,f'cap_sweep_{cap:g}','tt',1.8,27,'xgain2',a)
  r['external_link_cap_f']=cap;rows.append(r)
 probe.s.dump(probe.OUT/'link_cap_probe.json',rows)
