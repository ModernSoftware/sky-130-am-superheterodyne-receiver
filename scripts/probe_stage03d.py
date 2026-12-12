"""Fast DC/AC and startup screens of the Stage 03d IF chain.

The AC fixture replaces only the RF mixer with a 100 kohm source at its
output; it retains pad RC, all three cans and the physical downstream chain.
It is not a conversion-gain, noise, antenna or real-oscillator simulation.
"""
import argparse,hashlib,json,re,subprocess,time,csv,os
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from run_stage03d import configure
s=configure();OUT=s.ROOT/'docs/stage03/bias';WORK=s.ROOT/'build/probe-stage03d'
BLOCKS=('xgain1','xgain2','xboost1','xboost2','xisobuf')
NODES=('xic1.if_drive','xic1.if_out','xic1.xcore.xif.boost1','xic1.xcore.xif.det_in','xic1.xcore.xif.isolated')
CORNERS=('tt','ss','ff','sf','fs')
BAD=s.BAD+'|singular matrix|out of range'

def fixture(text,baseline=False):
 mixer='rf_mixer_s3b'
 old='XMIX RF_IN LO_IN mix_out VDD VGND '+mixer
 if text.count(old)!=1:raise ValueError('Unexpected RF mixer topology')
 text=text.replace(old,'VIF probe VGND DC 0 AC 1\nRIF probe mix_out 100k')
 # The unused RF pad needs a DC path after the mixer is removed from this fixture.
 return text.replace('VSUPPLY net1 0 {VDDVAL}','VSUPPLY net1 0 {VDDVAL}\nRRFDC rf_in 0 1Meg')

def simulate(name,files,ngspice,reuse=False):
 work=WORK/name;work.mkdir(parents=True,exist_ok=True)
 version=subprocess.check_output([ngspice,'--version'],text=True)
 if 'Compiled with KLU' in version:
  for f in list(files):
   if f.endswith('_params.inc'):files[f]+='.options klu\n'
 fingerprint=hashlib.sha256(json.dumps(files,sort_keys=True).encode()+version.encode()).hexdigest()
 stamp=work/'complete.json';needed=re.findall(r'(?m)^wrdata (\S+)', '\n'.join(files.values()))
 if reuse and stamp.exists() and json.loads(stamp.read_text()).get('sha256')==fingerprint and all((work/f).exists() for f in needed):return work,json.loads(stamp.read_text())
 stamp.unlink(missing_ok=True)
 for f in needed:(work/f).unlink(missing_ok=True)
 for f,t in files.items():(work/f).write_text(t)
 start=time.monotonic();rc,log=s.run_logged([ngspice,'-b','circuit.spice'],work,timeout=0)
 if rc or re.search(BAD,log) or not all((work/f).exists() for f in needed):raise RuntimeError('Incomplete/invalid simulation: '+str(work/'ngspice.log'))
 meta={'sha256':fingerprint,'elapsed_s':time.monotonic()-start,'ngspice':next(x.strip('* ') for x in version.splitlines() if 'ngspice-' in x)};s.dump(stamp,meta);return work,meta

def setup(model,corner,vdd,temp,baseline=False):
 p=json.load(open(s.ROOT/f'config/stage03{"c" if baseline else "d"}.json'))|{'VDDVAL':vdd,'TEMP_C':temp}
 signals=s.stimulus('no_rf','wanted',json.load(open(s.ROOT/'config/rf_signals.json')));signals['LO_LEVEL']=0
 files=s.includes(p,signals,model,'precision',corner)
 text=(s.ROOT/'xschem/simulation/receiver_stage03c_tb.spice').read_text().replace('stage03c','stage03d') if baseline else s.BASE.read_text()
 files['circuit.spice']=fixture(text,baseline)
 return files,p

def ac_run(model,corner,vdd,temp,args,baseline=False):
 name=f'{"baseline" if baseline else "link100p"}_{corner}_{vdd:g}_{temp:g}'
 files,p=setup(model,corner,vdd,temp,baseline);keys=[f'v({n})' for n in NODES]+['i(VSUPPLY)'];props=[];lines=['op']
 for block in BLOCKS:
  device='xmn' if baseline else 'xn'
  for prop in ('id','gm','vgs','vds','vth'):
   key=f'{block}_{prop}';props.append(key);lines.append(f'let {key}=@m.xic1.xcore.xif.{block}.{device}.msky130_fd_pr__nfet_01v8[{prop}]')
 lines+=['wrdata op.dat '+' '.join(keys+props),'ac lin 2001 400k 510k','wrdata ac.dat '+' '.join(f'v({n})' for n in NODES)]
 files['stage03d_control.inc']=s.control('\n'.join(lines));work,meta=simulate(name,files,args.ngspice,args.reuse)
 d=np.loadtxt(work/'op.dat',skiprows=1).reshape(-1)[1:];a=np.loadtxt(work/'ac.dat',skiprows=1)
 if len(d)!=len(keys+props) or not np.isfinite(d).all() or not np.isfinite(a).all():raise ValueError('Invalid DC/AC data')
 f=a[:,0];g=abs(a[:,1::2]+1j*a[:,2::2]);at=np.array([np.interp(455000,f,g[:,j]) for j in range(g.shape[1])]);db=20*np.log10(g[:,1]/at[1]);i=np.argmax(g[:,1]);half=20*np.log10(g[:,1]/g[i,1]);above=np.where(half>=-3)[0]
 row={'case':name,'baseline':baseline,'corner':corner,'vdd_v':vdd,'temp_c':temp,'parameters':p,'dc':dict(zip(keys+props,map(float,d))),
      'gain_455_v_per_v':dict(zip(NODES,map(float,at))),
      'filtered_if_peak_hz':float(f[i]),'filtered_if_3db_width_hz':float(f[above[-1]]-f[above[0]]),
      'response_db_relative_455':{str(off):float(np.interp(455000+off,f,db)) for off in (-20000,-10000,-5000,5000,10000,20000)},
      'provenance':meta|{'models':{k:v for k,v in model.items() if k!='path'}|s.passives_stage03.provenance(model)},
      'scope':'AC IF fixture, 100 kohm source; LO off. Not full RF conversion or periodically switched operating point.'}
 s.dump(OUT/'ac'/f'{name}.json',row)
 # Small CSV is sufficient to plot/check the response without repeating SPICE.
 np.savetxt(OUT/'ac'/f'{name}.csv',np.column_stack((f,g)),delimiter=',',header='frequency_hz,'+','.join(NODES),comments='',fmt='%.10g')
 print(name, 'booster_uA',round(row['dc']['xboost1_id']*1e6,3),'IF',round(at[1],3),'det',round(at[4],1),flush=True)
 return row

def startup(model,corner,vdd,temp,args,ramp):
 name=f'startup_{corner}_{vdd:g}_{temp:g}_{ramp:g}_settle{args.startup_settle:g}_link100p_dc_lo'
 files,p=setup(model,corner,vdd,temp);files['stage03d_params.inc']=files['stage03d_params.inc'].replace(s.STRICT_OPTIONS,'.options reltol=1e-4 vntol=1e-7 abstol=1e-13 chgtol=1e-14\n')+'\n.options method=gear maxord=2\n';files['circuit.spice']=files['circuit.spice'].replace('VSUPPLY net1 0 {VDDVAL}',f'VSUPPLY net1 0 PWL(0 0 {ramp:g} {{VDDVAL}})')
 # No nodeset or UIC: initial OP is the fully unpowered circuit.
 files['circuit.spice']=re.sub(r'(?m)^\.nodeset[^\n]*\n(?:\+[^\n]*\n)*','',files['circuit.spice'])
 # LO_LEVEL is zero in this fixture. A zero-amplitude PULSE is identically
 # DC zero, but still schedules millions of unnecessary switching breakpoints.
 files['circuit.spice'],n=re.subn(r'(?m)^VLO net3 0 PULSE\([^\n]+\)$','VLO net3 0 DC 0',files['circuit.spice'])
 if n!=1:raise ValueError('Unexpected startup LO source')
 stop=ramp+args.startup_settle;vectors=' '.join(['v(net1)','v(xic1.xcore.xif.bp)']+[f'v({n})' for n in NODES]+['v(audio)','i(VSUPPLY)'])
 files['stage03d_control.inc']=s.control(f'save {vectors}\ntran 1u {stop:.12g} 0 1u\nwrdata startup.dat {vectors}')
 work,meta=simulate(name,files,args.ngspice,args.reuse);d=np.loadtxt(work/'startup.dat',skiprows=1)
 if d[-1,0]<stop-1e-12 or not np.isfinite(d).all():raise ValueError('Incomplete startup')
 tail=d[d[:,0]>stop-.001];ripple=np.ptp(tail[:,1:],axis=0)
 names=['vdd','bp']+list(NODES)+['audio','supply_current']
 ref=json.load(open(OUT/'ac'/f'link100p_{corner}_{vdd:g}_{temp:g}.json'))
 dc_error=max(abs(tail[:,3+j].mean()-ref['dc'][f'v({node})']) for j,node in enumerate(NODES))
 row={'case':name,'corner':corner,'vdd_v':vdd,'temp_c':temp,'ramp_seconds':ramp,'end_seconds':stop,
      'final_mean':dict(zip(names,map(float,tail[:,1:].mean(axis=0)))),
      'last_1ms_peak_to_peak':dict(zip(names,map(float,ripple))),
      'dc_match_max_error_v':float(dc_error),
      'settled_screen_pass':bool(max(ripple[1:-1])<1e-5 and dc_error<1e-3),
      'criterion':'Last 1 ms peak-to-peak of bias, IF and audio voltages < 10 uV; IF means within 1 mV of independently solved powered DC. No RF or LO.',
      'provenance':meta,'scope':'IF fixture supply ramp from solved zero-supply OP; zero-amplitude test LO replaced by equivalent DC zero. Gear order 2, reltol=1e-4 / vntol=1e-7 / abstol=1e-13 / chgtol=1e-14, 1 us max timestep; not complete receiver/oscillator startup or high-frequency stability proof.'}
 s.dump(OUT/'startup'/f'{name}.json',row)
 thin=d[::max(1,len(d)//3000)];np.savetxt(OUT/'startup'/f'{name}.csv',thin,delimiter=',',header='time,'+','.join(names),comments='',fmt='%.10g')
 print(name,row['settled_screen_pass'],flush=True);return row

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--raw-models',type=Path);ap.add_argument('--pdk-library',type=Path);ap.add_argument('--ngspice',default=os.environ.get('NGSPICE','ngspice'));ap.add_argument('--reuse',action='store_true');ap.add_argument('--mode',choices=('ac','startup'),default='ac');ap.add_argument('--full-grid',action='store_true');ap.add_argument('--startup-settle',type=float,default=.1);ap.add_argument('--startup-case',choices=('nominal','ss_low_cold','ff_high_hot'));ap.add_argument('--ramp',type=float);a=ap.parse_args()
 if not np.isfinite(a.startup_settle) or a.startup_settle<.002:ap.error('--startup-settle must be finite and >= 0.002 s')
 if a.ramp is not None and (not np.isfinite(a.ramp) or a.ramp<=0):ap.error('--ramp must be finite and positive')
 model=s.resolve_models(a.raw_models,a.pdk_library)
 cases=[('tt',1.8,27),('ss',1.71,-20),('ff',1.89,85),('sf',1.71,-20),('fs',1.89,85)]
 if a.mode=='ac':
  if a.full_grid:cases=[(c,v,t) for c in CORNERS for v in (1.71,1.8,1.89) for t in (-20,27,85)]
  results=[ac_run(model,*c,a) for c in cases]
  results += [ac_run(model,*c,a,baseline=True) for c in [('tt',1.8,27),('ss',1.71,-20),('ff',1.89,85)]]
  s.dump(OUT/'ac_summary.json',results)
 else:
  scases={'nominal':('tt',1.8,27),'ss_low_cold':('ss',1.71,-20),'ff_high_hot':('ff',1.89,85)}
  selected=[scases[a.startup_case]] if a.startup_case else list(scases.values())
  ramps=[a.ramp] if a.ramp is not None else (1e-5,.001)
  results=[startup(model,*c,a,ramp) for c in selected for ramp in ramps]
  s.dump(OUT/('startup_summary_'+(a.startup_case or 'all')+'.json'),results)
if __name__=='__main__':main()
