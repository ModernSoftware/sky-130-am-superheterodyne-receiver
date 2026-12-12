"""Reproduce short solver/bias-bypass diagnostics without a long RF run.

These first 2 us are not settled audio or full AM recovery. The optional
2 pF bypass is a rejected diagnostic, not part of the selected schematic.
"""
import argparse,json,os,re
from pathlib import Path
import numpy as np
from run_stage03d import configure
from probe_stage03d import simulate
s=configure()
CASES={'trap':('precision',False,''),'gear':('precision',False,'.options method=gear maxord=2\n'),'bypass':('precision',True,''),'quick':('quick',False,''),'audit':('audit',False,'')}
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--raw-models',type=Path);ap.add_argument('--pdk-library',type=Path);ap.add_argument('--ngspice',default=os.environ.get('NGSPICE','ngspice'));ap.add_argument('--reuse',action='store_true');a=ap.parse_args()
 p=json.load(open(s.ROOT/'config/stage03d.json'));model=s.resolve_models(a.raw_models,a.pdk_library);signals=s.stimulus('single','wanted',json.load(open(s.ROOT/'config/rf_signals.json')));rows=[]
 for name,(profile,bypass,extra) in CASES.items():
  files=s.includes(p,signals,model,profile);vec=s.VECTORS+' v(xic1.xcore.xif.bp)';files['stage03d_control.inc']=s.control(f'save {vec}\ntran 10n 2u 0 20n\nwrdata time.dat {vec}')
  files['stage03d_params.inc']+=extra;text=s.BASE.read_text()
  if bypass:text=text.replace('XBIAS bp VDD VGND if_bias_s3d','XBIAS bp VDD VGND if_bias_s3d\nXCBP bp VGND stage03_cap CVAL=2p')
  files['circuit.spice']=text;w,meta=simulate('solver_'+name,files,a.ngspice,a.reuse);d=np.loadtxt(w/'time.dat',skiprows=1)
  if d[-1,0]<2e-6-1e-15:raise ValueError('Incomplete short probe')
  rows.append({'case':name,'profile':profile,'extra_bias_cap_pf':2 if bypass else 0,'duration_s':float(d[-1,0]),'time_points':len(d),'median_step_s':float(np.median(np.diff(d[:,0]))),'minimum_step_s':float(np.diff(d[:,0]).min()),'bias_peak_to_peak_v':float(np.ptp(d[:,-1])),'provenance':meta})
  print(name,len(d),meta['elapsed_s'],flush=True)
 s.dump(s.ROOT/'docs/stage03/bias/solver_probe_results.json',rows)
