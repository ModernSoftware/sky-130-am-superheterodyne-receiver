"""Run named Stage 03d full-chain screens; retains each result and failure."""
import argparse,json,concurrent.futures
from pathlib import Path
from types import SimpleNamespace
from run_stage03d import configure
from summarize_stage03 import functional
s=configure()
JOBS={
 'nominal':('single','wanted',{}, {},'tt','quick'),
 'ss_low_cold':('single','wanted',{'TEMP_C':-20,'VDDVAL':1.71},{},'ss','quick'),
 'ff_high_hot':('single','wanted',{'TEMP_C':85,'VDDVAL':1.89},{},'ff','quick'),
 'ss_low_hot':('single','wanted',{'TEMP_C':85,'VDDVAL':1.71},{},'ss','quick'),
 'three_wanted':('three','wanted',{}, {},'tt','quick'),
 'three_low_4k':('three','low',{}, {'FM_LOW':4000},'tt','quick'),
 'three_high':('three','high',{}, {},'tt','quick'),
 'load_10k':('single','wanted',{'AUDIOLOAD':10000},{},'tt','quick'),
 'no_rf':('no_rf','wanted',{}, {},'tt','audit'),
 'lo_off':('lo_off','wanted',{}, {},'tt','audit'),
 'no_rf_ss_low_cold':('no_rf','wanted',{'TEMP_C':-20,'VDDVAL':1.71},{},'ss','audit'),
 'nominal_audit':('single','wanted',{}, {},'tt','audit'),
 'ss_low_cold_audit':('single','wanted',{'TEMP_C':-20,'VDDVAL':1.71},{},'ss','audit'),
 'nominal_accurate':('single','wanted',{}, {},'tt','accurate'),
 'ss_low_cold_accurate':('single','wanted',{'TEMP_C':-20,'VDDVAL':1.71},{},'ss','accurate'),
 'nominal_fine':('single','wanted',{}, {},'tt','fine'),
 'ss_low_cold_fine':('single','wanted',{'TEMP_C':-20,'VDDVAL':1.71},{},'ss','fine'),
}


def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--raw-models',type=Path);ap.add_argument('--pdk-library',type=Path);ap.add_argument('--ngspice',default='ngspice');ap.add_argument('--only',nargs='+',choices=JOBS,required=True);ap.add_argument('--workers',type=int,default=1);ap.add_argument('--reuse',action='store_true');a=ap.parse_args()
 if not 1<=a.workers<=4:ap.error('--workers must be 1..4')
 model=s.resolve_models(a.raw_models,a.pdk_library);p=json.loads((s.ROOT/'config/stage03d.json').read_text());signals=json.loads((s.ROOT/'config/rf_signals.json').read_text())
 args=SimpleNamespace(ngspice=a.ngspice,reuse=a.reuse,timeout_seconds=0,solver='auto',profile='quick')
 def run(name):
  case,station,po,so,corner,profile=JOBS[name]
  try:
   r=s.run(name.removesuffix('_fine').removesuffix('_audit').removesuffix('_accurate'),p|po,s.stimulus(case,station,signals)|so,station.upper(),model,args,profile,corner)
   check=functional(r);print('SCREEN',name,check,flush=True);return name,check
  except Exception as e:print('ERROR',name,str(e),flush=True);return name,{'pass':False,'error':str(e)}
 with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as ex:result=dict(ex.map(run,a.only))
 # Each invocation writes only its own named summary; concurrent batches do not clobber.
 s.dump(s.OUT/('batch_'+'_'.join(a.only)+'.json'),result)
 if not all(r['pass'] for r in result.values()):raise SystemExit('Some screens failed; inspect the recorded results.')
if __name__=='__main__':main()
