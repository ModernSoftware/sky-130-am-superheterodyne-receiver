"""Quiescent MOS operating-point diagnosis for the completed gain-loss cases."""
import argparse,json,re,subprocess,hashlib
from pathlib import Path
import numpy as np
from run_stage03c import configure
s=configure();BLOCKS=['xgain1','xgain2','xboost1','xboost2','xisobuf']
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--raw-models',type=Path);ap.add_argument('--pdk-library',type=Path);ap.add_argument('--ngspice',default='ngspice');a=ap.parse_args()
 model=s.resolve_models(a.raw_models,a.pdk_library);p=json.load(open(s.ROOT/'config/stage03c.json'));v=s.stimulus('no_rf','wanted',json.load(open(s.ROOT/'config/rf_signals.json')))
 results=[]
 for name,corner,vo,to in [('nominal','tt',1.8,27),('low_supply','tt',1.71,27),('ss_cold','ss',1.8,-20),('ss_low_cold','ss',1.71,-20)]:
  w=s.ROOT/'build/rework-bias'/name;w.mkdir(parents=True,exist_ok=True);lines=['op'];keys=[]
  for block in BLOCKS:
   for kind in ['n','p']:
    device=f'm.xic1.xcore.xif.{block}.xm{kind}.msky130_fd_pr__{kind}fet_01v8'
    for prop in ['gm','id','vgs','vth']:
     key=f'{block}_{kind}_{prop}';keys.append(key);lines.append(f'let {key} = @{device}[{prop}]')
  lines.append('wrdata op.dat '+' '.join(keys));files=s.includes(p|{'VDDVAL':vo,'TEMP_C':to},v,model,'precision',corner)
  files['stage03c_control.inc']=s.control('\n'.join(lines));files['circuit.spice']=s.BASE.read_text()
  for file,text in files.items():(w/file).write_text(text)
  r=subprocess.run([a.ngspice,'-b','circuit.spice'],cwd=w,text=True,capture_output=True);log=r.stdout+r.stderr;(w/'ngspice.log').write_text(log)
  if r.returncode or re.search(s.BAD,log):raise RuntimeError(str(w/'ngspice.log'))
  d=np.loadtxt(w/'op.dat',skiprows=1).reshape(-1)
  if len(d)!=len(keys)+1 or not np.isfinite(d).all():raise ValueError('Invalid operating-point result')
  results.append({'case':name,'corner':corner,'vdd_v':vo,'temperature_c':to,'values':dict(zip(keys,map(float,d[1:]))),'source_sha256':hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest(),'model_commit':model.get('commit'),'scope':'DC quiescent point with RF=0 and LO at initial 0 V. Not the periodically switched operating point.'})
 out=s.ROOT/'docs/stage03/rework';s.dump(out/'quiescent_bias.json',results)
 lines=['# Quiescent bias diagnosis','','DC operating points with no RF and the test LO at its initial 0 V. These complement the measured transient carrier gains; they do not replace them. Currents and transconductances below are magnitudes for the first IF booster.','','| Case | NMOS current (µA) | NMOS gm (µS) | PMOS gm (µS) | NMOS VGS (V) | Model VTH (V) |','|---|---:|---:|---:|---:|---:|']
 for r in results:
  x=r['values'];lines.append(f"| {r['case']} | {abs(x['xboost1_n_id'])*1e6:.4f} | {x['xboost1_n_gm']*1e6:.3f} | {x['xboost1_p_gm']*1e6:.3f} | {x['xboost1_n_vgs']:.4f} | {x['xboost1_n_vth']:.4f} |")
 lines+=['','The transistor model threshold is an operating-point parameter, not a hard on/off boundary. The explicit current and gm changes are the useful evidence. All five active IF/isolation stages and both MOS types are included in [the machine-readable result](quiescent_bias.json).']
 (out/'quiescent_bias.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines))
