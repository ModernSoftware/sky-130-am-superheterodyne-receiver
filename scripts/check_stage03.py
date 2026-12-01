"""Station selection, numerical checks, and explicit operating-range screens for Stage 03."""
import argparse,json
from pathlib import Path
import run_stage03 as sim
from check_stage02 import compare
from summarize_stage03 import functional

CASES=[
 ('nominal',{}, {},'tt'),('load_10k',{'AUDIOLOAD':10000},{},'tt'),
 ('vdd_low',{'VDDVAL':1.71},{},'tt'),('vdd_high',{'VDDVAL':1.89},{},'tt'),
 ('cold',{'TEMP_C':-20},{},'tt'),('hot',{'TEMP_C':85},{},'tt'),
 ('ss',{}, {},'ss'),('ff',{}, {},'ff'),('sf',{}, {},'sf'),('fs',{}, {},'fs'),
 ('ff_hot',{'TEMP_C':85},{},'ff'),('ss_cold',{'TEMP_C':-20},{},'ss'),
 ('input_10u',{}, {'A_WANTED':10e-6},'tt'),('input_60u',{}, {'A_WANTED':60e-6},'tt'),
]

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--raw-models',type=Path);p.add_argument('--pdk-library',type=Path);p.add_argument('--ngspice',default='ngspice');p.add_argument('--reuse',action='store_true');p.add_argument('--timeout-seconds',type=float,default=0)
 p.add_argument('--group',choices=('core','screens','numerical','all'),default='core');p.add_argument('--only',help='Run just one named case, e.g. vdd_high or three_low')
 p.add_argument('--profile',choices=sim.PROFILES,default='quick');p.add_argument('--solver',choices=('auto','klu','sparse'),default='auto');a=p.parse_args()
 params=json.loads((sim.ROOT/'config/stage03.json').read_text());base=json.loads((sim.ROOT/'config/rf_signals.json').read_text());model=sim.resolve_models(a.raw_models,a.pdk_library)
 touched=[]
 summary={};file=sim.OUT/(a.group+'_validation.json')
 if file.exists():summary=json.loads(file.read_text())
 if a.group in ('core','all'):
  for case,station in [('single','wanted'),('three','wanted'),('three','low'),('three','high'),('no_rf','wanted'),('lo_off','wanted')]:
   name=case+'_'+station
   if a.only and a.only!=name:continue
   touched.append(name)
   r=sim.run(name,params,sim.stimulus(case,station,base),station.upper(),model,a)
   summary[name]={'profile':a.profile,**functional(r),'audio_peak_v':r['audio_peak_v']};sim.dump(file,summary)
 if a.group in ('screens','all'):
  for name,po,so,c in CASES:
   if a.only and a.only!=name:continue
   touched.append(name)
   r=sim.run('screens/'+name,params|po,sim.stimulus('single','wanted',base)|so,'WANTED',model,a,corner=c,make_plots=False)
   summary[name]={k:r[k] for k in ('audio_peak_v','audio_dc_v','harmonic_ratio_2_to_5_percent','detector_drive_range_v','supply_average_a','filtered_if_peak_v')}
   summary[name]['screen_pass']=bool(r['audio_peak_v']>1e-4 and r['harmonic_ratio_2_to_5_percent']<5)
   summary[name]['criterion']='Audio > 100 µV peak; THD2..5 < 5%; this is a chosen screen, not an AM receiver standard'
   sim.dump(file,summary)
 if a.group in ('numerical','all'):
  for name,po,so in [('single_wanted',{},{}),('vdd_high',{'VDDVAL':1.89},{}),('three_low',{}, {})]:
   if a.only and a.only!=name:continue
   touched.append(name)
   station='low' if name=='three_low' else 'wanted';case='three' if name=='three_low' else 'single'
   signals=sim.stimulus(case,station,base)|so
   q=sim.run('numerical/'+name,params|po,signals,station.upper(),model,a,'quick',make_plots=False)
   r=sim.run('numerical/'+name,params|po,signals,station.upper(),model,a,'reference',make_plots=False)
   summary[name]={'quick_vs_reference':compare(q,r)};sim.dump(file,summary)
   if name=='single_wanted':
    strict=sim.run('numerical/'+name,params,signals,station.upper(),model,a,'precision',make_plots=False)
    summary[name]['quick_vs_precision']=compare(q,strict);sim.dump(file,summary)
 print(json.dumps(summary,indent=2))
 if not touched:raise SystemExit('No matching case was run; check --group and --only.')
 failures=[]
 for name in touched:
  val=summary[name]
  if val.get('pass') is False or val.get('screen_pass') is False or any(isinstance(x,dict) and x.get('pass') is False for x in val.values()):failures.append(name)
 if failures:raise SystemExit('Screen/comparison failed: '+', '.join(failures))

if __name__=='__main__':main()
