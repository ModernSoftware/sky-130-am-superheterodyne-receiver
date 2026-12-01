"""Run named Stage 03c full-chain screens; retains each result and failure."""
import argparse,json,concurrent.futures
from pathlib import Path
from types import SimpleNamespace
from run_stage03c import configure
from summarize_stage03 import functional
s=configure()
JOBS={
 'nominal':('single','wanted',{}, {},'tt','quick'),
 'low_supply':('single','wanted',{'VDDVAL':1.71},{},'tt','quick'),
 'high_supply':('single','wanted',{'VDDVAL':1.89},{},'tt','quick'),
 'ss_cold':('single','wanted',{'TEMP_C':-20},{},'ss','quick'),
 'tt_cold':('single','wanted',{'TEMP_C':-20},{},'tt','quick'),
 'tt_hot':('single','wanted',{'TEMP_C':85},{},'tt','quick'),
 'ss_room':('single','wanted',{}, {},'ss','quick'),
 'ss_low_cold':('single','wanted',{'TEMP_C':-20,'VDDVAL':1.71},{},'ss','quick'),
 'ss_low_cold_reference':('single','wanted',{'TEMP_C':-20,'VDDVAL':1.71},{},'ss','reference'),
 'ss_low_cold_300u':('single','wanted',{'TEMP_C':-20,'VDDVAL':1.71},{'A_WANTED':.0003},'ss','quick'),
 'load_10k':('single','wanted',{'AUDIOLOAD':10000},{},'tt','quick'),
 'three_wanted':('three','wanted',{}, {},'tt','quick'),
 'three_low_4k':('three','low',{}, {'FM_LOW':4000},'tt','quick'),
 'three_high':('three','high',{}, {},'tt','quick'),
 'no_rf':('no_rf','wanted',{}, {},'tt','quick'),
 'lo_off':('lo_off','wanted',{}, {},'tt','quick'),
 'band_low':('band_low','wanted',{}, {},'tt','quick'),
 'band_high':('band_high','wanted',{}, {},'tt','quick'),
 'nominal_reference':('single','wanted',{}, {},'tt','reference'),
 'low_supply_precision':('single','wanted',{'VDDVAL':1.71},{},'tt','precision'),
 'nominal_precision':('single','wanted',{}, {},'tt','precision'),
 'no_rf_precision':('no_rf','wanted',{}, {},'tt','precision'),
 'lo_off_precision':('lo_off','wanted',{}, {},'tt','precision'),
}

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--raw-models',type=Path);ap.add_argument('--pdk-library',type=Path);ap.add_argument('--ngspice',default='ngspice');ap.add_argument('--only',nargs='+',choices=JOBS,required=True);ap.add_argument('--workers',type=int,default=1);ap.add_argument('--reuse',action='store_true');a=ap.parse_args()
 if not 1<=a.workers<=4:ap.error('--workers must be 1..4')
 model=s.resolve_models(a.raw_models,a.pdk_library);p=json.loads((s.ROOT/'config/stage03c.json').read_text());signals=json.loads((s.ROOT/'config/rf_signals.json').read_text())
 args=SimpleNamespace(ngspice=a.ngspice,reuse=a.reuse,timeout_seconds=0,solver='auto',profile='quick')
 def run(name):
  case,station,po,so,corner,profile=JOBS[name]
  try:
   r=s.run(name,p|po,s.stimulus(case,station,signals)|so,station.upper(),model,args,profile,corner)
   check=functional(r);print('SCREEN',name,check,flush=True);return name,check
  except Exception as e:print('ERROR',name,str(e),flush=True);return name,{'pass':False,'error':str(e)}
 with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as ex:result=dict(ex.map(run,a.only))
 # Each invocation writes only its own named summary; concurrent batches do not clobber.
 s.dump(s.OUT/('batch_'+'_'.join(a.only)+'.json'),result)
 if not all(r['pass'] for r in result.values()):raise SystemExit('Some screens failed; inspect the recorded results.')
if __name__=='__main__':main()
