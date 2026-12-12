"""Verify that saving selected vectors preserves the transient while reducing memory."""
import argparse,json,re,subprocess,time
from pathlib import Path
import numpy as np
import run_stage03 as s

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--raw-models',type=Path);p.add_argument('--pdk-library',type=Path);p.add_argument('--ngspice',default='ngspice');a=p.parse_args()
 model=s.resolve_models(a.raw_models,a.pdk_library);params=json.loads((s.ROOT/'config/stage03.json').read_text());signals=s.stimulus('three','wanted',json.loads((s.ROOT/'config/rf_signals.json').read_text()))
 version=subprocess.check_output([a.ngspice,'--version'],text=True);data={};elapsed={}
 for selected in (False,True):
  name='selected' if selected else 'all';w=s.ROOT/'build/stage03_save'/name;w.mkdir(parents=True,exist_ok=True)
  f=s.includes(params,signals,model,'quick')
  if 'Compiled with KLU' in version:f['stage03_params.inc']+='.options klu\n'
  body=(f'save {s.VECTORS}\n' if selected else '')+f'tran 10n 40u 0 20n\nwrdata time.dat {s.VECTORS}\nrusage'
  f['stage03_control.inc']=s.control(body);f['circuit.spice']=s.BASE.read_text()
  for key,text in f.items():(w/key).write_text(text)
  start=time.monotonic();rc,log=s.run_logged([a.ngspice,'-b','circuit.spice'],w,timeout=0,stop_time=40e-6);elapsed[name]=time.monotonic()-start
  if rc or re.search(s.BAD,log):raise RuntimeError(w)
  data[name]=np.loadtxt(w/'time.dat',skiprows=1)
 same_shape=data['all'].shape==data['selected'].shape
 err=float(np.max(abs(data['all']-data['selected']))) if same_shape else None
 result={'duration_s':40e-6,'same_shape':same_shape,'max_absolute_difference':err,'pass':same_shape and err<1e-9,'runtime_s':elapsed,'note':'Short full-hierarchy trace equivalence, not receiver settling or a runtime benchmark. Selected saves reduce stored vectors, not circuit complexity.'}
 s.dump(s.OUT/'save_validation.json',result);print(result)
 if not result['pass']:raise SystemExit('Selective-save validation failed')
if __name__=='__main__':main()
